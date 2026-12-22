#!/usr/bin/env python3
"""Agent Radar: mostra gli agenti Claude Code di un progetto.

Legge soltanto file che esistono già: le definizioni degli agenti (.claude/agents,
~/.claude/agents, plugin) e i transcript che Claude Code salva in ~/.claude/projects.
Non scrive nulla nei progetti e non manda dati in rete. Solo libreria standard.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import threading
import time
import urllib.request
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

HERE = Path(__file__).resolve().parent
MAX_TEXT = 20000      # caratteri conservati per prompt e risposte
MAX_TOOLS = 400       # chiamate a strumenti conservate per ogni esecuzione
RUNNING_WINDOW = 300  # secondi senza scritture oltre i quali un agente non è più "in corso"
SPAWN_TOOLS = ("Agent", "Task")  # Task è il nome usato dalle versioni vecchie
DEPTH_VAR = "CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH"
BUILTIN = {"general-purpose", "Explore", "Plan", "claude", "claude-code-guide",
           "statusline-setup", "web-fetch", "fork"}


def config_dir():
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


def read_json(path):
    try:
        value = json.loads(read_text(path) or "{}")
    except ValueError:
        return {}
    return value if isinstance(value, dict) else {}


def clip(text, limit=MAX_TEXT):
    text = text if isinstance(text, str) else json.dumps(text, ensure_ascii=False)
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n[… tagliati {len(text) - limit} caratteri]"


# ---------------------------------------------------------------- definizioni

def unquote(value):
    value = value.strip()
    if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_frontmatter(text):
    """Sottoinsieme di YAML usato negli agenti: scalari, liste e blocchi | o >.

    Le mappe annidate (hooks, mcpServers) restano come testo, da mostrare così come sono.
    """
    match = re.match(r"---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)(.*)", text, re.S)
    if not match:
        return {}, text.strip()
    front, key, blocks = {}, None, {}
    for line in match.group(1).splitlines():
        top = re.match(r"([A-Za-z][\w-]*):(?:\s+(.*)|\s*)$", line)
        if top:
            key = top.group(1)
            front[key] = (top.group(2) or "").strip()
            blocks[key] = []
        elif key:
            blocks[key].append(line)
    for key, lines in blocks.items():
        body = [line for line in lines if line.strip()]
        value = front[key]
        if not body:
            front[key] = unquote(value)
        elif value[:1] in ("|", ">"):
            front[key] = ("\n" if value[0] == "|" else " ").join(x.strip() for x in body)
        elif value:
            front[key] = unquote(" ".join([value] + [x.strip() for x in body]))
        elif all(re.match(r"\s*- ", x) for x in body):
            front[key] = [unquote(x.strip()[2:]) for x in body]
        else:
            front[key] = "\n".join(body)
    return front, match.group(2).strip()


def split_tools(value):
    """Divide `Agent(a, b), Read` rispettando le parentesi. None = campo assente."""
    if value is None:
        return None
    if isinstance(value, list):
        return value
    parts, depth, current = [], 0, ""
    for char in value.strip().strip("[]"):
        depth += (char == "(") - (char == ")")
        if char == "," and depth == 0:
            parts.append(current)
            current = ""
        else:
            current += char
    return [unquote(p) for p in parts + [current] if p.strip()]


def spawn_rule(tools, denied):
    """(può chiamare altri agenti, elenco esplicito oppure None)."""
    if any(t in SPAWN_TOOLS for t in denied or []):
        return False, None
    if tools is None:
        return True, None
    for tool in tools:
        match = re.fullmatch(r"(?:Agent|Task)(?:\((.*)\))?", tool, re.S)
        if match:
            names = match.group(1)
            return True, [n.strip() for n in names.split(",") if n.strip()] if names else None
        if tool == "*":
            return True, None
    return False, None


def load_agent(path, scope, plugin=None):
    front, body = parse_frontmatter(read_text(path))
    name = front.get("name")
    if not isinstance(name, str) or not name:
        # senza name/description non è un agente (es. un README nella cartella)
        if not front:
            return None
        name = path.stem
    tools = split_tools(front.get("tools"))
    can_spawn, allowed = spawn_rule(tools, split_tools(front.get("disallowedTools")))
    return {
        "id": f"{plugin}:{name}" if plugin else name, "scope": scope, "path": str(path),
        "description": front.get("description", ""), "model": front.get("model", ""),
        "tools": tools, "canSpawn": can_spawn, "allowed": allowed,
        "front": front, "body": body,
        "valid": bool(front.get("name") and front.get("description")),
    }


def project_dirs(root):
    """La radice e le cartelle superiori fino al repository git."""
    chain = [root, *root.parents]
    for index, folder in enumerate(chain):
        if (folder / ".git").exists():
            return chain[:index + 1]
    return [root]


def plugin_dirs(root):
    """Plugin attivi: [(nome, cartella)]."""
    base, found, enabled = config_dir(), {}, {}
    for settings in (base / "settings.json", root / ".claude/settings.json",
                     root / ".claude/settings.local.json"):
        value = read_json(settings).get("enabledPlugins")
        if isinstance(value, dict):
            enabled.update(value)
    installed = read_json(base / "plugins/installed_plugins.json").get("plugins")
    for key, entries in (installed if isinstance(installed, dict) else {}).items():
        for entry in entries if isinstance(entries, list) else [entries]:
            if isinstance(entry, dict) and entry.get("installPath") and enabled.get(key):
                found[key.split("@")[0]] = Path(entry["installPath"])
    for manifest in base.glob("plugins/synced/*/*/.claude-plugin/plugin.json"):
        found.setdefault(manifest.parent.parent.name, manifest.parent.parent)
    return sorted(found.items())


def load_definitions(root):
    agents, skills, memory = [], [], []
    folders = [(d / ".claude", "progetto") for d in project_dirs(root)]
    if config_dir().resolve() not in {f.resolve() for f, _ in folders}:
        folders.append((config_dir(), "utente"))
    for folder, scope in folders:
        agents += [load_agent(p, scope) for p in sorted(folder.glob("agents/**/*.md"))]
        for path in sorted([*folder.glob("skills/*/SKILL.md"), *folder.glob("commands/**/*.md")]):
            front, body = parse_frontmatter(read_text(path))
            name = path.parent.name if path.name == "SKILL.md" else path.stem
            skills.append({"id": name, "scope": scope, "path": str(path), "front": front,
                           "description": front.get("description", ""), "body": body})
    for plugin, folder in plugin_dirs(root):
        agents += [load_agent(p, "plugin", plugin) for p in sorted(folder.glob("agents/**/*.md"))]
    paths = [config_dir() / "CLAUDE.md"]
    for folder in reversed(project_dirs(root)):
        paths += [folder / "CLAUDE.md", folder / ".claude/CLAUDE.md", folder / "CLAUDE.local.md"]
    for path in paths:
        if path.is_file():
            memory.append({"path": str(path), "body": clip(read_text(path))})
    return [a for a in agents if a], skills, memory


def spawn_depth(root):
    """Livelli di subagent consentiti, se qualcuno li ha configurati."""
    value = os.environ.get(DEPTH_VAR)
    for settings in (config_dir() / "settings.json", root / ".claude/settings.json",
                     root / ".claude/settings.local.json"):
        env = read_json(settings).get("env")
        if isinstance(env, dict) and DEPTH_VAR in env:
            value = env[DEPTH_VAR]
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def mentions(text, name):
    return re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text) is not None


def declared_edges(agents, skills, memory):
    """Collegamenti scritti nei file, non ancora osservati."""
    local = [a["id"] for a in agents if a["scope"] != "plugin"]
    edges = {}
    for skill in skills:
        for name in local:
            if mentions(skill["body"], name):
                edges[(f"/{skill['id']}", name)] = "citato"
    for name in local:
        if any(mentions(m["body"], name) for m in memory):
            edges[("main", name)] = "citato"
    for agent in agents:
        if not agent["canSpawn"]:
            continue
        for name in local:
            if name != agent["id"] and mentions(agent["body"], name):
                edges[(agent["id"], name)] = "citato"
        for name in agent["allowed"] or []:
            edges[(agent["id"], name)] = "elencato"
    return [{"from": a, "to": b, "kind": kind} for (a, b), kind in edges.items()]


def run_checks(agents, skills, depth):
    """Problemi delle definizioni che Claude Code non segnala."""
    checks, seen = [], {}

    def add(level, agent, text):
        checks.append({"level": level, "agent": agent["id"], "text": text})

    known = {a["id"] for a in agents} | BUILTIN
    called_by_skill = {a["id"] for a in agents
                       if any(mentions(s["body"], a["id"]) for s in skills)}
    for agent in agents:
        if not agent["valid"]:
            add("errore", agent, "Manca `name` o `description`: Claude Code non può usarlo.")
        if agent["id"] in seen:
            add("errore", agent, f"Nome doppio: questo file è coperto da {seen[agent['id']]}.")
        seen.setdefault(agent["id"], agent["path"])
        if agent["scope"] == "plugin":
            continue
        for name in agent["allowed"] or []:
            if name not in known:
                add("errore", agent, f"Elenca `{name}`, che non esiste tra gli agenti trovati.")
        explicit_spawn = agent["canSpawn"] and agent["tools"] is not None
        if explicit_spawn and depth is not None and depth <= 1:
            add("avviso", agent,
                f"{DEPTH_VAR}={depth}: lanciato come subagent non riceve lo strumento Agent e non "
                "può delegare. Funziona solo come agente principale (`claude --agent`)"
                + (" o tramite la skill che lo richiama." if agent["id"] in called_by_skill else "."))
        elif agent["allowed"]:
            add("nota", agent,
                "L'elenco in `Agent(...)` vale solo con `claude --agent`. Come subagent viene "
                "ignorato: può chiamare qualsiasi agente.")
        if agent["tools"] is None:
            add("nota", agent, "Senza `tools` eredita tutti gli strumenti, compresi quelli MCP.")
    return checks


# ---------------------------------------------------------------- transcript

def parse_time(value):
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    except (AttributeError, ValueError):
        return None


def plain_text(content):
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    return "\n".join(b.get("text") or "" for b in content
                     if isinstance(b, dict) and b.get("type") == "text")


def tool_summary(data):
    if not isinstance(data, dict):
        return ""
    for key in ("description", "command", "file_path", "pattern", "url", "query", "skill", "prompt"):
        if isinstance(data.get(key), str) and data[key]:
            return clip(data[key], 200)
    return clip(data, 200) if data else ""


class Transcript:
    """Un file .jsonl letto in modo incrementale: a ogni aggiornamento solo le righe nuove."""

    def __init__(self, path):
        self.path = Path(path)
        self.reset()

    def reset(self):
        self.offset, self.mtime = 0, 0
        self.title = self.cwd = self.agent = self.model = ""
        self.turns, self.tools, self.spawns, self.results = [], {}, {}, {}
        self.usage, self.segments, self.skills = {}, [], []
        self.last_text = self.report = ""
        self.closed = False

    def update(self):
        try:
            stat = self.path.stat()
            if stat.st_size < self.offset:
                self.reset()
            self.mtime = stat.st_mtime
            if stat.st_size == self.offset:
                return self
            with open(self.path, "rb") as handle:
                handle.seek(self.offset)
                data = handle.read()
        except OSError:
            return self
        end = data.rfind(b"\n") + 1  # l'ultima riga può essere ancora in scrittura
        self.offset += end
        for line in data[:end].splitlines():
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if isinstance(record, dict):
                self.feed(record)
        return self

    def feed(self, record):
        kind = record.get("type")
        self.cwd = self.cwd or record.get("cwd") or ""
        if kind == "agent-setting":
            self.agent = record.get("agentSetting") or ""
        elif kind in ("ai-title", "custom-title", "summary"):
            self.title = (record.get("customTitle") or record.get("aiTitle")
                          or record.get("summary") or self.title)
        if kind not in ("user", "assistant") or not isinstance(record.get("message"), dict):
            return
        now = parse_time(record.get("timestamp"))
        if now is None:
            return
        content = record["message"].get("content")
        blocks = [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
        if kind == "user":
            self.feed_user(record, content, blocks, now)
        else:
            self.feed_assistant(record["message"], blocks, now)
        if self.segments:
            self.segments[-1][1] = max(self.segments[-1][1], now)
        else:
            self.segments.append([now, now])

    def feed_user(self, record, content, blocks, now):
        is_result = False
        for block in blocks:
            if block.get("type") != "tool_result":
                continue
            is_result = True
            call = block.get("tool_use_id")
            failed = bool(block.get("is_error"))
            self.results[call] = {"end": now, "error": failed,
                                  "text": clip(plain_text(block.get("content")), 2000)}
            if call in self.tools:
                self.tools[call].update(end=now, error=failed)
        # chi ha lanciato l'agente può riprenderlo con un altro messaggio
        source = record.get("origin") if isinstance(record.get("origin"), dict) else {}
        resumed = source.get("kind") == "coordinator"
        if is_result or record.get("isCompactSummary") or (record.get("isMeta") and not resumed):
            return
        text = plain_text(content).strip()
        if resumed:
            text = re.sub(r"^The coordinator sent a message[^:\n]*:\s*", "", text)
        command = re.search(r"<command-name>/?([^<]+)</command-name>", text)
        if command:
            args = re.search(r"<command-args>(.*?)</command-args>", text, re.S)
            self.skills.append({"id": command.group(1).strip(), "ts": now})
            text = f"/{command.group(1).strip()} {args.group(1).strip() if args else ''}".strip()
        if not text or text.startswith(("<local-command", "<bash-", "<task-notification")):
            return
        self.closed = False
        human = source.get("kind") in (None, "human")
        self.turns.append({"ts": now, "text": clip(text), "human": human})
        self.segments.append([now, now])

    def feed_assistant(self, message, blocks, now):
        self.model = message.get("model") or self.model
        self.closed = message.get("stop_reason") == "end_turn"
        if isinstance(message.get("usage"), dict):
            # più righe condividono lo stesso messaggio: l'id evita di contarlo più volte
            self.usage[message.get("id") or now] = message["usage"]
        for block in blocks:
            if block.get("type") == "text" and (block.get("text") or "").strip():
                self.last_text = clip(block["text"])
            if block.get("type") != "tool_use":
                continue
            data = block.get("input") if isinstance(block.get("input"), dict) else {}
            name, call = block.get("name") or "?", block.get("id")
            self.tools[call] = {"name": name, "ts": now, "end": None, "error": False,
                                "info": tool_summary(data)}
            if name in SPAWN_TOOLS:
                self.spawns[call] = {
                    "type": data.get("subagent_type") or "general-purpose", "ts": now,
                    "description": data.get("description") or "",
                    "prompt": clip(data.get("prompt") or ""),
                    "background": data.get("run_in_background"),
                    "turn": len(self.turns) - 1}
            elif name == "Skill":
                self.skills.append({"id": str(data.get("skill") or ""), "ts": now})
            elif name == "SubagentHandback":
                self.report = clip(data.get("message") or "")

    def tokens(self):
        def total(*keys):
            return sum(u.get(k) or 0 for u in self.usage.values() for k in keys)
        return {"in": total("input_tokens", "cache_creation_input_tokens"),
                "cache": total("cache_read_input_tokens"), "out": total("output_tokens")}


class Radar:
    def __init__(self, max_sessions=50):
        self.max_sessions = max_sessions
        self.cache, self.roots = {}, {}
        self.lock = threading.Lock()

    def transcript(self, path):
        if path not in self.cache:
            self.cache[path] = Transcript(path)
        return self.cache[path].update()

    @staticmethod
    def project_id(root):
        return re.sub(r"[^A-Za-z0-9]", "-", str(root))

    def session_files(self, project):
        files = (config_dir() / "projects" / project).glob("*.jsonl")
        return sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)

    def find_root(self, project):
        """La cartella vera del progetto: il nome in ~/.claude/projects non è reversibile."""
        if project not in self.roots:
            for path in self.session_files(project)[:5]:
                with open(path, encoding="utf-8", errors="replace") as handle:
                    for line, _ in zip(handle, range(200)):
                        match = re.search(r'"cwd":("(?:[^"\\]|\\.)*")', line)
                        if match:
                            self.roots[project] = json.loads(match.group(1))
                            return self.roots[project]
        return self.roots.get(project)

    def projects(self):
        found = []
        base = config_dir() / "projects"
        for folder in base.iterdir() if base.is_dir() else []:
            files = self.session_files(folder.name) if folder.is_dir() else []
            root = self.find_root(folder.name) if files else None
            if root:
                found.append({"id": folder.name, "root": root, "ts": files[0].stat().st_mtime})
        for project, root in self.roots.items():
            if all(p["id"] != project for p in found):
                found.append({"id": project, "root": root, "ts": 0})
        return sorted(found, key=lambda p: -p["ts"])

    def add_root(self, root):
        project = self.project_id(root)
        self.roots[project] = str(root)
        return project

    def session(self, path):
        main = self.transcript(path)
        agents = {}
        for file in sorted(path.with_suffix("").glob("subagents/**/agent-*.jsonl")):
            meta = read_json(file.with_suffix(".meta.json"))
            agents[file.stem[len("agent-"):]] = (self.transcript(file), meta)
        # ogni chiamata può partire dalla sessione o da un altro agente
        spawns = {call: (owner, spawn) for owner, transcript in
                  [("", main)] + [(key, value[0]) for key, value in agents.items()]
                  for call, spawn in transcript.spawns.items()}
        results = dict(main.results)
        for transcript, _ in agents.values():
            results.update(transcript.results)
        runs, matched = [], set()
        for key, (transcript, meta) in agents.items():
            call = meta.get("toolUseId")
            owner, spawn = spawns.get(call, (meta.get("parentAgentId") or "", {}))
            if not transcript.segments:
                continue
            matched.add(call)
            result = results.get(call, {})
            idle = time.time() - transcript.mtime
            if result.get("error"):
                status = "errore"
            elif meta.get("finished") or transcript.closed:
                status = "finito"
            else:
                status = "in corso" if idle < RUNNING_WINDOW else "interrotto"
            tools = sorted(transcript.tools.values(), key=lambda t: t["ts"])
            runs.append({
                "id": key, "session": path.stem, "parent": owner,
                "type": meta.get("agentType") or spawn.get("type") or "sconosciuto",
                "description": meta.get("description") or spawn.get("description") or "",
                "model": transcript.model or meta.get("model") or "",
                "prompt": transcript.turns[0]["text"] if transcript.turns else spawn.get("prompt", ""),
                "followups": [t["text"] for t in transcript.turns[1:]],
                "report": transcript.report or transcript.last_text or result.get("text", ""),
                "status": status, "background": meta.get("requestShape", "") == "background"
                or spawn.get("background") is True,
                "segments": transcript.segments, "ts": transcript.segments[0][0],
                "turn": spawn.get("turn", -1), "tokens": transcript.tokens(),
                "tools": tools[:MAX_TOOLS], "toolCount": len(tools)})
        # chiamate rifiutate prima di partire: non hanno un transcript
        for call, (owner, spawn) in spawns.items():
            result = results.get(call)
            if call in matched or not result or not result["error"]:
                continue
            runs.append({
                "id": call, "session": path.stem, "parent": owner, "type": spawn["type"],
                "description": spawn["description"], "model": "", "prompt": spawn["prompt"],
                "followups": [], "report": result["text"], "status": "errore",
                "background": False, "segments": [[spawn["ts"], result["end"]]],
                "ts": spawn["ts"], "turn": spawn["turn"], "tools": [], "toolCount": 0,
                "tokens": {"in": 0, "cache": 0, "out": 0}})
        by_id = {run["id"]: run for run in runs}
        for run in runs:
            parent = by_id.get(run["parent"])
            run["caller"] = parent["type"] if parent else (main.agent or "main")
            root, depth = run, 0
            while root["parent"] in by_id and depth < 20:
                root, depth = by_id[root["parent"]], depth + 1
            run["rootTurn"], run["depth"] = root["turn"], depth
        used = {run["rootTurn"] for run in runs}
        first = next((t["text"] for t in main.turns if t["human"]), "")
        info = {"id": path.stem, "title": clip(main.title or first or "Sessione senza testo", 120),
                "agent": main.agent, "ts": main.segments[0][0] if main.segments else main.mtime,
                "end": main.mtime, "skills": main.skills,
                "turns": {i: {"ts": t["ts"], "text": clip(t["text"], 600), "human": t["human"]}
                          for i, t in enumerate(main.turns) if i in used}}
        return info, sorted(runs, key=lambda r: r["ts"])

    def snapshot(self, project):
        with self.lock:
            projects = self.projects()
            root = next((p["root"] for p in projects if p["id"] == project), None)
            if root is None:
                raise KeyError(project)
            root = Path(root)
            agents, skills, memory = load_definitions(root)
            files = self.session_files(project)
            sessions, runs = [], []
            for path in files[:self.max_sessions]:
                info, found = self.session(path)
                sessions.append(info)
                runs += found
            depth = spawn_depth(root)
            return {"project": {"id": project, "root": str(root)}, "projects": projects,
                    "agents": agents, "skills": skills, "memory": memory,
                    "edges": declared_edges(agents, skills, memory),
                    "checks": run_checks(agents, skills, depth), "depth": depth,
                    "sessions": sessions, "runs": runs,
                    "hiddenSessions": max(0, len(files) - self.max_sessions)}


# ---------------------------------------------------------------- server

def export_html(data):
    # dentro <script> basta neutralizzare "<" perché il testo non possa chiuderlo
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    payload = payload.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return read_text(HERE / "ui.html").replace("/*DATA*/null", payload, 1)


def make_handler(radar):
    class Handler(BaseHTTPRequestHandler):
        def send(self, status, body, kind="application/json", **headers):
            body = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-cache")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy",
                             "default-src 'none'; style-src 'unsafe-inline'; "
                             "script-src 'unsafe-inline'; connect-src 'self'; "
                             "frame-ancestors 'none'; base-uri 'none'")
            for key, value in headers.items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            # senza questo controllo un sito esterno potrebbe leggere i transcript (DNS rebinding)
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
            if host not in ("127.0.0.1", "localhost"):
                return self.send(403, '{"error": "host non ammesso"}')
            url = urlparse(self.path)
            if url.path == "/":
                return self.send(200, read_text(HERE / "ui.html"), "text/html")
            if url.path == "/api/ping":
                return self.send(200, '{"app": "agent-radar"}')
            if url.path == "/api/data":
                query = parse_qs(url.query)
                project, root = (query.get(k, [""])[0] for k in ("project", "root"))
                # un radar già attivo può ricevere un progetto che non ha ancora transcript
                if root and radar.project_id(root) == project and Path(root).is_dir():
                    radar.add_root(root)
                try:
                    body = json.dumps(radar.snapshot(project), ensure_ascii=False)
                except KeyError:
                    return self.send(404, '{"error": "progetto non trovato"}')
                tag = '"' + hashlib.sha1(body.encode("utf-8")).hexdigest() + '"'
                if self.headers.get("If-None-Match") == tag:
                    self.send_response(304)
                    self.end_headers()
                    return None
                return self.send(200, body, ETag=tag)
            return self.send(404, '{"error": "non trovato"}')

        def log_message(self, *args):
            pass

    return Handler


def is_radar(port):
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(f"http://127.0.0.1:{port}/api/ping", timeout=1) as reply:
            return json.load(reply).get("app") == "agent-radar"
    except (OSError, ValueError):
        return False


class Server(ThreadingHTTPServer):
    daemon_threads = True
    # su Windows SO_REUSEADDR permetterebbe a due server di usare la stessa porta
    allow_reuse_address = os.name != "nt"


def main():
    parser = argparse.ArgumentParser(description="UI per gli agenti Claude Code.")
    parser.add_argument("--project", default=".", help="cartella del progetto (default: corrente)")
    parser.add_argument("--port", type=int, default=7337)
    parser.add_argument("--sessions", type=int, default=50, help="sessioni più recenti da leggere")
    parser.add_argument("--open", action="store_true", help="apre il browser")
    parser.add_argument("--export", metavar="FILE", help="scrive una pagina statica ed esce")
    args = parser.parse_args()
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")

    root = Path(args.project).resolve()
    if not root.is_dir():
        parser.error(f"cartella inesistente: {root}")
    radar = Radar(args.sessions)
    project = radar.add_root(root)
    if args.export:
        data = radar.snapshot(project)
        data["projects"] = [p for p in data["projects"] if p["id"] == project]
        Path(args.export).write_text(export_html(data), encoding="utf-8")
        print(f"Scritto {Path(args.export).resolve()}\n"
              "Contiene in chiaro prompt e risposte degli agenti: rileggilo prima di condividerlo.")
        return
    server = None
    for port in range(args.port, args.port + 20):
        address = f"http://127.0.0.1:{port}/#project={quote(project)}&root={quote(str(root))}"
        if is_radar(port):
            print(f"Agent Radar già attivo: {address}")
            break
        try:
            server = Server(("127.0.0.1", port), make_handler(radar))
        except OSError:
            continue
        print(f"Agent Radar: {address}\nCtrl+C per chiudere.", flush=True)
        break
    else:
        sys.exit("Nessuna porta libera.")
    if args.open:
        webbrowser.open(address)
    if server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
