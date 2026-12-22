"""Controlla ed esporta il report di un mazzo.

python3 mtg/report.py check  <report.md> <lista.txt>            FAIL se manca una carta, un ragionamento o una fase
python3 mtg/report.py export <report.md> <lista.txt> --out F    testo per Archidekt, con le categorie del report

Formato delle regole, sotto "## Regole" (una per ogni id di mtg/regole.md):
### pesca
Valore: 8-9
Stato: confermata | adattata | sospesa | da chiedere
Motivo: ...
Carte: The One Ring; ...      (chi la soddisfa nella lista finale; non serve se sospesa)

Formato delle categorie, sotto "## Ragionamento per categoria":
### Ramp (20)
Carte: Sol Ring; Birds of Paradise; 6 Forest
Perché questo numero: ...
Verifica: ...
Alternative scartate: ...
Confidenza: ...
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from decklist import load, norm, parse_all

FIELDS = ("Carte", "Perché questo numero", "Verifica", "Alternative scartate", "Confidenza")
STATES = ("confermata", "adattata", "sospesa", "da chiedere")
RULE_FIELDS = ("Valore", "Stato", "Motivo", "Carte")
RULES = Path(__file__).with_name("regole.md")
PHASES = ("Input", "Regole", "Diagnosi", "Ricerca", "Scelta", "Critica", "Verifica finale")


def section(text, title):
    m = re.search(rf"^## {re.escape(title)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m[1] if m else ""


def blocks(text):
    parts = re.split(r"^### +(.+?)\s*$", text, flags=re.M)
    return list(zip(parts[1::2], parts[2::2]))


def fields_of(body, names):
    alt = "|".join(names)
    return {k: v.strip() for k, v in re.findall(rf"^({alt}):(.*?)(?=^(?:{alt}):|\Z)", body, re.M | re.S)}


def card_list(value):
    cards = {}
    for item in filter(None, (x.strip() for x in value.split(";"))):
        q = re.match(r"(\d+)x? +(.+)", item)
        name = q[2] if q else item
        cards[name] = cards.get(name, 0) + (int(q[1]) if q else 1)
    return cards


def rule_ids():
    return re.findall(r"^\| ([a-z]+) \| (?!Regola)", RULES.read_text(), re.M)


def check_rules(text, main):
    errors, have = [], {norm(c): q for c, q in main.items()}
    rules = {t.strip(): fields_of(b, RULE_FIELDS) for t, b in blocks(section(text, "Regole"))}
    for rid in rule_ids():
        f = rules.get(rid)
        if f is None:
            errors.append(f"regola {rid}: non revisionata")
            continue
        state = f.get("Stato", "")
        if state not in STATES:
            errors.append(f"regola {rid}: stato {state!r} non valido")
        if not f.get("Motivo"):
            errors.append(f"regola {rid}: manca il motivo")
        if state == "da chiedere":
            errors.append(f"regola {rid}: in attesa della risposta dell'utente")
        if state not in ("confermata", "adattata"):
            continue
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", f.get("Valore", ""))
        if not m:
            errors.append(f"regola {rid}: valore {f.get('Valore')!r}, serve N oppure N-M")
            continue
        cards = card_list(f.get("Carte", ""))
        errors += [f"regola {rid}: {c} non è in lista ({q})" for c, q in cards.items() if have.get(norm(c), 0) < q]
        n, low, high = sum(cards.values()), int(m[1]), int(m[2] or m[1])
        if not low <= n <= high:
            errors.append(f"regola {rid}: {n} carte, ne servono {f['Valore']}")
    return errors


def categories(text):
    """-> [(nome, numero dichiarato, {carta: quantità}, {campo: testo})]"""
    out = []
    for title, body in blocks(section(text, "Ragionamento per categoria")):
        m = re.fullmatch(r"(.+?)\s*\((\d+)\)", title)
        fields = fields_of(body, FIELDS)
        cards = card_list(fields.get("Carte", ""))
        out.append((m[1] if m else title, int(m[2]) if m else None, cards, fields))
    return out


def check(text, main):
    errors, seen = [], Counter()
    log = [t for t, body in blocks(section(text, "Diario")) if body.strip()]
    errors += [f"diario: manca la fase {p!r}" for p in PHASES if not any(p.casefold() in t.casefold() for t in log)]
    errors += check_rules(text, main)
    cats = categories(text)
    if not cats:
        errors.append("manca '## Ragionamento per categoria'")
    for name, declared, cards, fields in cats:
        if declared != sum(cards.values()):
            errors.append(f"{name}: dichiarate {declared}, elencate {sum(cards.values())}")
        errors += [f"{name}: manca '{f}'" for f in FIELDS if not fields.get(f)]
        for c, q in cards.items():
            seen[norm(c)] += q
    want = Counter({norm(c): q for c, q in main.items()})
    errors += [f"senza categoria: {c}" for c in want - seen]
    errors += [f"in più categorie o non in lista: {c}" for c in seen - want]
    return errors


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=("check", "export"))
    p.add_argument("report")
    p.add_argument("deck")
    p.add_argument("--out")
    a = p.parse_args()
    text = Path(a.report).read_text()
    commanders, cards = load(a.deck)
    errors = check(text, cards) if a.cmd == "check" else []
    if a.cmd == "check":
        print(json.dumps({"result": "FAIL" if errors else "PASS", "errors": errors}, ensure_ascii=False, indent=1))
        sys.exit(bool(errors))
    full = {norm(c): c for c in cards}
    lines = [f"1x {c} [Commander{{top}}]" for c in commanders]
    lines += [f"{q}x {full[norm(c)]} [{name}]" for name, _, cs, _ in categories(text) for c, q in cs.items()]
    lines += [f"{q}x {c} [Sideboard]" for c, q in parse_all(Path(a.deck).read_text())[2].items()]
    out = "\n".join(lines) + "\n"
    Path(a.out).write_text(out) if a.out else print(out, end="")


if __name__ == "__main__":
    main()
