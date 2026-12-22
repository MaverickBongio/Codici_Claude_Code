"""Controlla ed esporta il report di un mazzo.

python3 mtg/report.py check  <report.md> <lista.txt>            FAIL se manca una carta, un ragionamento o una fase
python3 mtg/report.py export <report.md> <lista.txt> --out F    testo per Archidekt: mazzo, poi #Commander (senza sideboard)

python3 mtg/report.py impronta <lista.txt> [tag.json]           impronte da copiare in "## Prove"

Formato delle prove, sotto "## Prove". Se lista, tag o simulatore cambiano, l'impronta non coincide e la prova scade:
### tag
Autore: mtg-scryfall          (chi ha controllato i tag, non chi li ha scritti)
File: mtg/tag/x.json
Impronta: tag=...
### misura
Autore: mtg-math
File: mtg/tag/x.json
Impronta: lista=... tag=... modello=...
### critica
Autore: mtg-avversario
File: mtg/critiche/x.md
Impronta: lista=...

Formato delle scelte dell'utente, sotto "## Scelte dell'utente" (se ce ne sono):
### Tenere Gray Merchant
Parere contrario: nessuno | agente e prova
Decisione: ...                ("in attesa" fa fallire il controllo)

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
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

from decklist import load, norm

PROOFS = {"tag": ("mtg-scryfall", ("tag",)), "misura": ("mtg-math", ("lista", "tag", "modello")),
          "critica": ("mtg-avversario", ("lista",))}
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


def digest(data):
    return hashlib.sha256(data).hexdigest()[:8]


def fingerprints(commanders, main, tag_file=None):
    cards = sorted(["*" + norm(c) for c in commanders] + [f"{q} {norm(c)}" for c, q in main.items()])
    model = b"".join(Path(__file__).with_name(f).read_bytes() for f in ("sim.py", "tags.py"))
    out = {"lista": digest("\n".join(cards).encode()), "modello": digest(model)}
    if tag_file:
        out["tag"] = digest(Path(tag_file).read_bytes())
    return out


def check_proofs(text, commanders, main):
    errors = []
    found = {t.strip(): fields_of(b, ("Autore", "File", "Impronta")) for t, b in blocks(section(text, "Prove"))}
    for name, (author, keys) in PROOFS.items():
        f = found.get(name)
        if f is None:
            errors.append(f"prova {name}: manca")
            continue
        if f.get("Autore") != author:
            errors.append(f"prova {name}: autore {f.get('Autore')!r}, deve essere {author}")
        if not Path(f.get("File", "")).is_file():
            errors.append(f"prova {name}: file {f.get('File')!r} inesistente")
            continue
        now = fingerprints(commanders, main, f["File"] if "tag" in keys else None)
        got = dict(re.findall(r"(\w+)=(\w+)", f.get("Impronta", "")))
        errors += [f"prova {name}: scaduta, {k} è cambiato" for k in keys if got.get(k) != now[k]]
    return errors


def check_choices(text):
    errors = []
    for title, body in blocks(section(text, "Scelte dell'utente")):
        f = fields_of(body, ("Parere contrario", "Decisione"))
        if not f.get("Parere contrario"):
            errors.append(f"scelta {title!r}: manca il parere degli agenti")
        if not f.get("Decisione") or "in attesa" in f["Decisione"].casefold():
            errors.append(f"scelta {title!r}: decide l'utente, manca la risposta")
    return errors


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
    p.add_argument("cmd", choices=("check", "export", "impronta"))
    p.add_argument("report")
    p.add_argument("deck", nargs="?")
    p.add_argument("--out")
    a = p.parse_args()
    if a.cmd == "impronta":  # qui il primo argomento è la lista, il secondo i tag
        print(" ".join(f"{k}={v}" for k, v in fingerprints(*load(a.report), a.deck).items()))
        return
    if not a.deck:
        p.error("serve anche la lista")
    text = Path(a.report).read_text()
    commanders, cards = load(a.deck)
    errors = []
    if a.cmd == "check":
        errors = check(text, cards) + check_proofs(text, commanders, cards) + check_choices(text)
    if a.cmd == "check":
        print(json.dumps({"result": "FAIL" if errors else "PASS", "errors": errors}, ensure_ascii=False, indent=1))
        sys.exit(bool(errors))
    lines = [f"{q} {c}" for c, q in cards.items()]
    lines += ["", "#Commander", *(f"1 {c}" for c in commanders)]
    out = "\n".join(lines) + "\n"
    Path(a.out).write_text(out) if a.out else print(out, end="")


if __name__ == "__main__":
    main()
