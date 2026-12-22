"""Dati EDHREC di un comandante (endpoint JSON usati dal sito, non un'API ufficiale).

  python3 mtg/edhrec.py commander "Atraxa, Praetors' Voice" [--theme infect] [--deck lista.txt] [--sort lift]
  python3 mtg/edhrec.py average "Atraxa, Praetors' Voice" [--theme infect] [--deck lista.txt]
  python3 mtg/edhrec.py themes "Atraxa, Praetors' Voice"
  python3 mtg/edhrec.py card "Doubling Season" --list "High Lift"
--theme accetta anche bracket (exhibition, core, upgraded, optimized, cedh) e budget/expensive.
Per i partner passare i due nomi come argomenti separati.
"""
import argparse
import itertools
import json
import re
import unicodedata

from _net import NetError, get_json, run
from decklist import load, norm

API = "https://json.edhrec.com/pages"


def slug(name):
    s = unicodedata.normalize("NFKD", name.split("//")[0]).encode("ascii", "ignore").decode()
    s = re.sub(r"['’,.!?\":]", "", name.split("//")[0] if not s else s).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def fetch(kind, names, theme=None):
    """Prova i partner in entrambi gli ordini."""
    tail = f"/{slug(theme)}" if theme else ""
    last = None
    for order in itertools.permutations(names):
        url = f"{API}/{kind}/{'-'.join(map(slug, order))}{tail}.json"
        try:
            page = get_json(url)
        except NetError as e:
            if e.status not in (403, 404):
                raise
            last = e
            continue
        if page.get("redirect"):
            return get_json(f"{API}{page['redirect']}.json")
        return page
    raise ValueError(f"pagina EDHREC inesistente per {' + '.join(names)}{tail}: {last}")


def metrics(v):
    """synergy = inclusione col comandante - inclusione di base; lift = rapporto tra le due.

    Entrambi arrivano da EDHREC. Le liste di comandanti nelle pagine carta non li hanno.
    """
    decks, pot = v.get("num_decks") or 0, v.get("potential_decks") or 0
    r = lambda x: round(x, 2) if x is not None else None
    return {"name": v["name"], "inclusion_pct": round(100 * decks / pot, 1) if pot else None,
            "num_decks": decks, "synergy": r(v.get("synergy")), "lift": r(v.get("lift"))}


def cardlists(page):
    return page.get("container", {}).get("json_dict", {}).get("cardlists") or []


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("cmd", choices=["commander", "average", "themes", "card"])
    ap.add_argument("names", nargs="+")
    ap.add_argument("--theme")
    ap.add_argument("--list", help="solo le sezioni con questo titolo, es. 'High Lift', 'Lands'")
    ap.add_argument("--deck", help="confronta con questa lista")
    ap.add_argument("--sort", choices=["lift", "synergy", "inclusion_pct"], default="synergy")
    ap.add_argument("--min-decks", type=int, default=50, help="campione minimo (default 50)")
    ap.add_argument("--min-inclusion", type=float, default=5,
                    help="inclusione minima in %% (default 5): sotto, il lift premia carte marginali")
    ap.add_argument("--limit", type=int, default=40)
    a = ap.parse_args()
    owned = set()
    if a.deck:
        cmd, main_ = load(a.deck)
        owned = {norm(n) for n in [*cmd, *main_]}

    if a.cmd == "average":
        page = fetch("average-decks", a.names, a.theme)
        groups = (page.get("deck") or {}).get("cards") or {}
        cards = {n: q for g in groups.values() for n, q in g}
        if not cards:
            raise ValueError("EDHREC non ha restituito un average deck: formato cambiato?")
        out = {"commanders": page["deck"].get("commander"),
               "average_deck": [f"{q} {n}" for n, q in cards.items()]}
        if a.deck:
            avg = {norm(n) for n in cards}
            out = {"in_average_not_in_deck": [n for n in cards if norm(n) not in owned],
                   "in_deck_not_in_average": [n for n in main_ if norm(n) not in avg]}
    elif a.cmd == "themes":
        page = fetch("commanders", a.names)
        links = page.get("panels", {}).get("taglinks") or []
        out = {"themes": [{"theme": t.get("slug"), "name": t.get("value"), "decks": t.get("count")}
                          for t in links[:a.limit]]}
    else:
        page = fetch("commanders" if a.cmd == "commander" else "cards", a.names, a.theme)
        lists = cardlists(page)
        if not lists:
            raise ValueError("nessuna cardlist nella risposta EDHREC: formato cambiato?")
        cards = {}
        for group in lists:
            if a.list and a.list.casefold() not in group.get("header", "").casefold():
                continue
            for v in group.get("cardviews", []):
                row = cards.setdefault(v["name"], {**metrics(v), "lists": []})
                row["lists"].append(group.get("header"))
        rows = [r for r in cards.values() if r["num_decks"] >= a.min_decks
                and (r["inclusion_pct"] or 0) >= a.min_inclusion]
        rows.sort(key=lambda r: (r[a.sort] is not None, r[a.sort] or 0), reverse=True)
        out = {"unique_cards": len(cards), "below_thresholds": len(cards) - len(rows),
               "cards": [r for r in rows if norm(r["name"]) not in owned][:a.limit]}
        if a.theme:
            out["warning"] = ("pagina filtrata: qui il lift usa una base diversa e non è confrontabile "
                              "con quello della pagina generale; ordinare per synergy")
        if a.deck and not a.list:
            seen = {norm(n) for n in cards}
            out["deck_cards_not_on_page"] = [n for n in main_ if norm(n) not in seen]
            out["deck_cards_lowest"] = sorted(
                (r for r in cards.values() if norm(r["name"]) in owned and r["synergy"] is not None),
                key=lambda r: r["synergy"])[:20]
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    run(main)
