"""python3 agent-radar/tests/test_radar.py"""
import json
import os
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import radar  # noqa: E402


def stamp(second):
    return f"2026-01-01T10:00:{second:02d}.000Z"


def user(second, content, **extra):
    return {"type": "user", "timestamp": stamp(second), "message": {"content": content}, **extra}


def result(second, call, text="ok", error=False):
    return user(second, [{"type": "tool_result", "tool_use_id": call, "content": text, "is_error": error}])


def reply(second, *blocks, mid="m", stop="tool_use"):
    return {"type": "assistant", "timestamp": stamp(second), "message": {
        "id": mid, "model": "claude-x", "stop_reason": stop, "content": list(blocks),
        "usage": {"input_tokens": 1, "cache_creation_input_tokens": 2,
                  "cache_read_input_tokens": 5, "output_tokens": 10}}}


def call(cid, name, **data):
    return {"type": "tool_use", "id": cid, "name": name, "input": data}


def text(value):
    return {"type": "text", "text": value}


def write(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")


class Base(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        self.config, self.root = base / "cfg", base / "prog"
        (self.root / ".git").mkdir(parents=True)
        self.config.mkdir()
        env = {k: v for k, v in os.environ.items() if k != radar.DEPTH_VAR}
        env["CLAUDE_CONFIG_DIR"] = str(self.config)
        patch = mock.patch.dict(os.environ, env, clear=True)
        patch.start()
        self.addCleanup(patch.stop)
        self.radar = radar.Radar()
        self.project = self.radar.add_root(self.root)
        self.main = self.config / "projects" / self.project / "s1.jsonl"

    def agent(self, name, front="", body="", folder=None):
        path = (folder or self.root / ".claude/agents") / f"{name}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"---\nname: {name}\ndescription: d\n{front}---\n{body}", encoding="utf-8")

    def child(self, key, records, **meta):
        path = self.main.with_suffix("") / "subagents" / f"agent-{key}.jsonl"
        write(path, records)
        path.with_suffix(".meta.json").write_text(json.dumps(meta), encoding="utf-8")
        return path

    def snap(self):
        return self.radar.snapshot(self.project)


class Definitions(Base):
    def test_frontmatter(self):
        front, body = radar.parse_frontmatter(
            '---\nname: "a"\ntools:\n  - Read\n  - Bash\ndescription: >\n  uno\n  due\n'
            "hooks:\n  Stop:\n    - x: 1\nurl: http://x: y\n---\ncorpo\n---\nresto")
        self.assertEqual(front["name"], "a")
        self.assertEqual(front["tools"], ["Read", "Bash"])
        self.assertEqual(front["description"], "uno due")
        self.assertIn("Stop:", front["hooks"])
        self.assertEqual(front["url"], "http://x: y")
        self.assertEqual(body, "corpo\n---\nresto")

    def test_tools_and_spawn(self):
        tools = radar.split_tools("Agent(a, b), Read")
        self.assertEqual(tools, ["Agent(a, b)", "Read"])
        self.assertEqual(radar.spawn_rule(tools, None), (True, ["a", "b"]))
        self.assertEqual(radar.spawn_rule(["Read"], None), (False, None))
        self.assertEqual(radar.spawn_rule(None, None), (True, None))
        self.assertEqual(radar.spawn_rule(None, ["Agent"]), (False, None))

    def test_edges(self):
        self.agent("capo", "tools: Agent(uno, fantasma)\n", "poi `due` ma non due-bis")
        self.agent("uno", "tools: Read\n", "lavoro per capo")
        self.agent("due", "tools: Read\n")
        data = self.snap()
        self.assertEqual({(e["from"], e["to"], e["kind"]) for e in data["edges"]},
                         {("capo", "uno", "elencato"), ("capo", "fantasma", "elencato"),
                          ("capo", "due", "citato")})
        self.assertTrue(any("fantasma" in c["text"] for c in data["checks"]))

    def test_depth_warning(self):
        self.agent("capo", "tools: Agent, Read\n")
        self.assertEqual(self.snap()["checks"], [])
        (self.root / ".claude/settings.json").write_text(
            json.dumps({"env": {radar.DEPTH_VAR: "1"}}), encoding="utf-8")
        self.assertEqual([c["level"] for c in self.snap()["checks"]], ["avviso"])

    def test_duplicate_project_wins(self):
        self.agent("a", "tools: Read\n")
        self.agent("a", "tools: Bash\n", folder=self.config / "agents")
        data = self.snap()
        self.assertEqual([a["scope"] for a in data["agents"]], ["progetto", "utente"])
        self.assertEqual([c["level"] for c in data["checks"]], ["errore"])


class Calls(Base):
    def nested(self):
        write(self.main, [
            user(0, "prima richiesta", cwd=str(self.root)), reply(1, text("ok"), stop="end_turn"),
            user(2, "fai la cosa"),
            reply(3, call("c1", "Agent", subagent_type="capo", description="D", prompt="P"))])
        self.child("A", [
            user(4, "P"), reply(5, call("c2", "Agent", subagent_type="uno", prompt="Q")),
            result(9, "c2"), reply(10, text("fatto"), mid="m2", stop="end_turn")],
            agentType="capo", toolUseId="c1", finished=True)
        self.child("B", [
            user(6, "Q"), reply(7, call("t", "Bash", command="ls"), mid="x"),
            reply(7, text("…"), mid="x"), result(8, "t", error=True)],
            agentType="uno", toolUseId="c2", parentAgentId="A")

    def test_nested(self):
        self.nested()
        capo, uno = self.snap()["runs"]
        self.assertEqual((capo["caller"], uno["caller"]), ("main", "capo"))
        self.assertEqual((capo["depth"], uno["depth"]), (0, 1))
        self.assertEqual((capo["rootTurn"], uno["rootTurn"]), (1, 1))
        self.assertEqual((capo["status"], capo["report"]), ("finito", "fatto"))
        self.assertEqual(uno["status"], "in corso")
        self.assertTrue(uno["tools"][0]["error"])
        self.assertEqual(uno["tokens"], {"in": 3, "cache": 5, "out": 10})  # stesso id, una volta

    def test_interrupted(self):
        self.nested()
        old = time.time() - radar.RUNNING_WINDOW - 10
        os.utime(self.main.with_suffix("") / "subagents/agent-B.jsonl", (old, old))
        self.assertEqual(self.snap()["runs"][1]["status"], "interrotto")

    def test_resume_splits_work(self):
        write(self.main, [user(0, "x"), reply(1, call("c1", "Agent", subagent_type="a"))])
        self.child("A", [
            user(1, "P"), reply(3, text("uno"), mid="1", stop="end_turn"),
            user(20, "nota interna", isMeta=True),
            user(30, "The coordinator sent a message while you were working: ancora",
                 isMeta=True, origin={"kind": "coordinator"}),
            reply(34, text("due"), mid="2", stop="end_turn")], agentType="a", toolUseId="c1")
        run, = self.snap()["runs"]
        self.assertEqual(run["followups"], ["ancora"])
        self.assertEqual(len(run["segments"]), 2)
        self.assertEqual(run["report"], "due")

    def test_refused_call(self):
        write(self.main, [user(0, "x"), reply(1, call("c1", "Agent", subagent_type="boh")),
                          result(2, "c1", "Agent type 'boh' not found", error=True)])
        run, = self.snap()["runs"]
        self.assertEqual((run["type"], run["status"]), ("boh", "errore"))
        self.assertIn("not found", run["report"])

    def test_agent_session_and_command(self):
        write(self.main, [
            {"type": "agent-setting", "agentSetting": "capo"},
            user(0, "<command-name>/mtg</command-name><command-args>x</command-args>"),
            reply(1, call("c1", "Agent", subagent_type="uno"))])
        self.child("A", [user(1, "P")], agentType="uno", toolUseId="c1")
        data = self.snap()
        self.assertEqual(data["runs"][0]["caller"], "capo")
        self.assertEqual(data["sessions"][0]["skills"][0]["id"], "mtg")
        self.assertEqual(data["sessions"][0]["turns"][0]["text"], "/mtg x")

    def test_incremental_and_partial_line(self):
        write(self.main, [user(0, "uno")])
        transcript = radar.Transcript(self.main).update()
        line = json.dumps(user(1, "due")) + "\n"
        with open(self.main, "a", encoding="utf-8") as handle:
            handle.write(line[:20])
        self.assertEqual(len(transcript.update().turns), 1)
        with open(self.main, "a", encoding="utf-8") as handle:
            handle.write(line[20:] + "non json\n")
        self.assertEqual(len(transcript.update().turns), 2)


class Output(Base):
    def test_export_cannot_close_script(self):
        write(self.main, [user(0, "</script><script>alert(1)</script>"),
                          reply(1, call("c1", "Agent", subagent_type="a"))])
        self.child("A", [user(1, "P")], agentType="a", toolUseId="c1")
        page = radar.export_html(self.snap())
        self.assertEqual(page.count("</script>"), 1)
        self.assertNotIn("/*DATA*/null", page)

    def test_server(self):
        server = radar.Server(("127.0.0.1", 0), radar.make_handler(self.radar))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        port = server.server_address[1]
        self.assertTrue(radar.is_radar(port))
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

        def get(path, **headers):
            request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", headers=headers)
            try:
                with opener.open(request) as answer:
                    return answer.status, answer.headers
            except urllib.error.HTTPError as error:
                error.close()
                return error.code, error.headers
        status, headers = get(f"/api/data?project={self.project}")
        self.assertEqual(status, 200)
        self.assertEqual(get(f"/api/data?project={self.project}",
                             **{"If-None-Match": headers["ETag"]})[0], 304)
        self.assertEqual(get("/api/data?project=../..")[0], 404)
        self.assertEqual(get("/", Host="evil.example")[0], 403)


if __name__ == "__main__":
    unittest.main()
