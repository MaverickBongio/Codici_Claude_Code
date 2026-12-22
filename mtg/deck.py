"""Analisi e verifica deterministica di un mazzo Commander.

  python3 mtg/deck.py analyze mtg/liste/x.txt [--commander 'Nome']
  python3 mtg/deck.py check mtg/liste/x.txt --add 'Carta' --cut 'Carta' [--out nuova.txt]
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

import scryfall
from _net import run
from decklist import load, norm, parse_all

ROLES = {  # tag funzionali curati su Scryfall Tagger
    "ramp": "otag:ramp", "card_advantage": "otag:card-advantage", "removal": "otag:removal",
    "sweeper": "otag:sweeper", "tutor": "otag:tutor", "counterspell": "otag:counterspell",
    "recursion": "otag:recursion",
}
WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}


def max_copies(card):
    oracle = scryfall.text(card, "oracle_text")
    if "Basic" in card.get("type_line", "") or "any number of cards named" in oracle:
        return None
    m = re.search(r"up to (\w+) cards named", oracle)
    return WORDS.get(m[1], 1) if m else 1


def validate(commanders, main, cards, missing):
    """-> lista di errori bloccanti."""
    errors = [f"carta non trovata su Scryfall: {n}" for n in missing]
    if not commanders:
        errors.append("comandante non indicato (usa --commander)")
    total = len(commanders) + sum(main.values())
    if total != 100:
        errors.append(f"il mazzo ha {total} carte, non 100")
    known = [cards[norm(c)] for c in commanders if norm(c) in cards]
    identity = {x for c in known for x in c.get("color_identity", [])}
    copies = Counter()
    for name, qty in [*((c, 1) for c in commanders), *main.items()]:
        if norm(name) in cards:
            copies[cards[norm(name)]["name"]] += qty
    by_name = {c["name"]: c for c in cards.values()}
    for name, qty in copies.items():
        card = by_name[name]
        legal = card.get("legalities", {}).get("commander")
        if legal != "legal":
            errors.append(f"{name}: non legale in Commander ({legal})")
        extra = set(card.get("color_identity", [])) - identity
        if known and len(known) == len(commanders) and extra:
            errors.append(f"{name}: fuori identità di colore ({''.join(sorted(extra))})")
        limit = max_copies(card)
        if limit is not None and qty > limit:
            errors.append(f"{name}: {qty} copie, massimo {limit}")
    return errors


def stats(commanders, main, cards):
    entries = [(cards[norm(n)], q) for n, q in [*((c, 1) for c in commanders), *main.items()]
               if norm(n) in cards]
    front = lambda c: c.get("type_line", "").split("//")[0]
    lands = sum(q for c, q in entries if "Land" in front(c))
    spells = [(c, q) for c, q in entries if "Land" not in front(c)]
    n = sum(q for _, q in spells)
    types, curve, pips, sources, cost = Counter(), Counter(), Counter(), Counter(), Counter()
    unpriced = []
    for c, q in entries:
        for t in ("Creature", "Instant", "Sorcery", "Artifact", "Enchantment", "Planeswalker"):
            if t in front(c):
                types[t] += q
        if "Land" in front(c):
            sources.update({x: q for x in c.get("produced_mana", [])})
        else:
            curve[min(int(c.get("cmc", 0)), 7)] += q
            pips.update({x: q * len(re.findall(rf"\{{[^}}]*{x}[^}}]*\}}", scryfall.text(c, "mana_cost")))
                         for x in "WUBRG"})
        value, cur = scryfall.price(c)
        if value is None:
            unpriced.append(c["name"])
        else:
            cost[cur] += value * q
    return {
        "cards": sum(q for _, q in entries), "lands": lands, "types": dict(types),
        "avg_mv_nonland": round(sum(c.get("cmc", 0) * q for c, q in spells) / n, 2) if n else 0,
        "curve": {("7+" if k == 7 else str(k)): curve[k] for k in sorted(curve)},
        "pips": {k: v for k, v in pips.items() if v}, "land_sources": dict(sources),
        "game_changers": sorted({c["name"] for c, _ in entries if c.get("game_changer")}),
        "price": {k: round(v, 2) for k, v in cost.items()}, "unpriced": unpriced,
    }


def matching(query, cards, lands=True):
    """Nomi delle carte date che soddisfano una query Scryfall."""
    names = sorted({c["name"] for c in cards.values()
                    if lands or "Land" not in c.get("type_line", "").split("//")[0]})
    chunks, cur = [], ""
    for n in names:
        term = f'!"{n}"'
        if cur and len(cur) + len(term) > 800:
            chunks.append(cur)
            cur = ""
        cur += (" or " if cur else "") + term
    chunks += [cur] if cur else []
    return sorted({c["name"] for ch in chunks
                   for c in scryfall.search(f"({query}) ({ch})", 200, "name")[0]
                   if norm(c["name"]) in cards})  # !"X" trova anche il retro di altre carte


def roles(cards):
    """Carte per ruolo secondo i tag Scryfall (una carta può avere più ruoli)."""
    return {role: matching(tag, cards, lands=False) for role, tag in ROLES.items()}


def apply_swaps(commanders, main, adds, cuts):
    errors, new = [], dict(main)
    keys = {norm(n): n for n in new}
    for c in cuts:
        k = keys.get(norm(c))
        if norm(c) in {norm(x) for x in commanders}:
            errors.append(f"taglio non ammesso, è il comandante: {c}")
        elif not k or not new.get(k):
            errors.append(f"taglio non presente nella lista: {c}")
        else:
            new[k] -= 1
    new = {n: q for n, q in new.items() if q}
    for a in adds:
        k = next((n for n in new if norm(n) == norm(a)), a)
        new[k] = new.get(k, 0) + 1
    return new, errors


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("cmd", choices=["analyze", "check"])
    ap.add_argument("deck")
    ap.add_argument("--commander", action="append", help="ripetibile per partner/background")
    ap.add_argument("--add", action="append", default=[])
    ap.add_argument("--cut", action="append", default=[])
    ap.add_argument("--out", help="scrive la nuova lista, solo se la verifica passa")
    a = ap.parse_args()
    commanders, deck = load(a.deck, a.commander)
    cards, missing = scryfall.collection([*commanders, *deck, *a.add])
    if a.cmd == "analyze":
        in_deck = [n for n in missing if n not in a.add]
        errors = validate(commanders, deck, cards, in_deck)
        ident = {x for c in commanders for x in cards.get(norm(c), {}).get("color_identity", [])}
        out = {"commanders": commanders, "identity": "".join(x for x in "WUBRG" if x in ident) or "C",
               "errors": errors, **stats(commanders, deck, cards), "roles": roles(cards)}
        out["role_counts"] = {k: len(v) for k, v in out["roles"].items()}
    else:
        if not a.add and not a.cut:
            raise ValueError("check richiede almeno un --add o --cut")
        new, errors = apply_swaps(commanders, deck, a.add, a.cut)
        errors += validate(commanders, new, cards, [n for n in missing if n in new])
        out = {"result": "FAIL" if errors else "PASS", "errors": errors,
               "before": stats(commanders, deck, cards), "after": stats(commanders, new, cards)}
        if a.out and not errors:
            lines = ["Commander", *(f"1 {c}" for c in commanders), "", "Deck",
                     *(f"{q} {n}" for n, q in new.items())]
            used = {norm(n) for n in new}  # una carta promossa nel mazzo esce dalla sideboard
            side = {n: q for n, q in parse_all(Path(a.deck).read_text(encoding="utf-8"))[2].items()
                    if norm(n) not in used}
            lines += ["", "Sideboard", *(f"{q} {n}" for n, q in side.items())] if side else []
            Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
            out["written"] = a.out
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 1 if errors else 0


if __name__ == "__main__":
    run(main)
