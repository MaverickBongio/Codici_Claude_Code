"""Parser di liste Commander (Moxfield, Archidekt, MTGO/Arena, testo semplice)."""
import re
from pathlib import Path

SECTIONS = {
    "commander": "commander", "commanders": "commander", "comandante": "commander",
    "deck": "main", "mainboard": "main", "main": "main", "mazzo": "main",
    "sideboard": "side", "maybeboard": "side", "considering": "side", "tokens": "tokens",
    "companion": "side",
}
# Intestazioni per tipo usate da molti export: restano nel mazzo principale.
TYPES = {"creature", "creatures", "instant", "instants", "sorcery", "sorceries", "artifact",
         "artifacts", "enchantment", "enchantments", "planeswalker", "planeswalkers",
         "land", "lands", "battle", "battles"}


def norm(name):
    """Chiave di confronto: solo fronte, minuscolo, apostrofi uniformi."""
    return re.split(r"\s*//?\s*", name.replace("’", "'").strip())[0].casefold()


def parse(text):
    """-> (comandanti, {nome: quantità}); i comandanti non sono inclusi nel dict."""
    return parse_all(text)[:2]


def parse_all(text):
    """Come parse, più la sideboard {nome: quantità}, che non conta nelle 100 carte."""
    commanders, main, side, section = [], {}, {}, "main"
    for raw in text.splitlines():
        line = raw.strip().lstrip("\ufeff")
        if not line:
            continue
        head = re.sub(r"^(//|#)\s*", "", line)
        head = re.sub(r"\s*\(\d+\)\s*$", "", head).rstrip(":").strip().casefold()
        if head in SECTIONS or head in TYPES:
            section = SECTIONS.get(head, "main")
            continue
        if line.startswith(("//", "#")):
            continue
        where = section
        if re.match(r"SB:\s*", line):
            line, where = re.sub(r"^SB:\s*", "", line), "side"
        if re.search(r"\*CMDR\*|\[Commander\b[^\]]*\]", line, re.I):
            where = "commander"
        elif re.search(r"\[(Maybeboard|Sideboard)\b[^\]]*\]", line, re.I):
            where = "side"
        line = re.sub(r"\s+(\*[A-Z]+\*|\[[^\]]*\]|\^[^^]*\^|#\S+)", "", line)
        line = re.sub(r"\s+\([A-Za-z0-9]{2,6}\)(\s+\S+)?\s*$", "", line).strip()
        m = re.match(r"(\d+)\s*x?\s+(.+)$", line, re.I)
        qty, name = (int(m[1]), m[2].strip()) if m else (1, line)
        if where == "commander":
            commanders.append(name)
        elif where == "main":
            main[name] = main.get(name, 0) + qty
        elif where == "side":
            side[name] = side.get(name, 0) + qty
    return commanders, main, side


def load(path, commander=None):
    commanders, main = parse(Path(path).read_text(encoding="utf-8"))
    if commander:
        commanders = commander
        keys = {norm(c) for c in commander}
        main = {n: q for n, q in main.items() if norm(n) not in keys}
    if not main and not commanders:
        raise ValueError(f"nessuna carta trovata in {path}")
    return commanders, main
