"""Ricerca carte su Scryfall.

  python3 mtg/scryfall.py search 'otag:removal mv<=2' --identity bg --deck mtg/liste/x.txt
  python3 mtg/scryfall.py card 'Sol Ring' 'Cyclonic Rift'
"""
import argparse
import json
import urllib.parse

import decklist
from _net import NetError, get_json, run

API = "https://api.scryfall.com"


def text(card, field):
    if card.get(field):
        return card[field]
    return " // ".join(f.get(field, "") for f in card.get("card_faces", []))


def price(card):
    p = card.get("prices", {})
    for cur, keys in (("eur", ("eur", "eur_foil")), ("usd", ("usd", "usd_foil"))):
        for k in keys:
            if p.get(k):
                return float(p[k]), cur
    return None, None


def compact(card):
    value, cur = price(card)
    return {
        "name": card["name"], "mana_cost": text(card, "mana_cost"), "mv": card.get("cmc", 0),
        "type": card.get("type_line", ""), "identity": "".join(card.get("color_identity", [])),
        "text": text(card, "oracle_text"), "edhrec_rank": card.get("edhrec_rank"),
        "game_changer": card.get("game_changer", False),
        "commander_legal": card.get("legalities", {}).get("commander"),
        "price": value, "currency": cur, "url": card.get("scryfall_uri", "").split("?")[0],
    }


def search(query, limit=20, order="edhrec"):
    """-> (carte, totale). Nessun risultato = ([], 0); gli altri errori sollevano NetError."""
    url = f"{API}/cards/search?" + urllib.parse.urlencode({"q": query, "order": order})
    cards, total = [], 0
    try:
        while url and len(cards) < limit:
            page = get_json(url)
            for w in page.get("warnings", []):
                raise ValueError(f"Scryfall ha ignorato parte della query: {w}")
            total = page.get("total_cards", 0)
            cards += page["data"]
            url = page.get("next_page")
    except NetError as e:
        if e.status == 404:
            return [], 0
        raise
    return cards[:limit], total


def collection(names):
    """-> ({norm(nome): carta}, [nomi non trovati])."""
    names, found, missing = list(names), {}, []
    for i in range(0, len(names), 75):
        chunk = names[i:i + 75]
        ids = [{"name": n.replace("’", "'").split("/")[0].strip()} for n in chunk]
        for card in get_json(f"{API}/cards/collection", {"identifiers": ids})["data"]:
            found[decklist.norm(card["name"])] = card
            found.setdefault(decklist.norm(card.get("flavor_name") or card["name"]), card)
        missing += [n for n in chunk if decklist.norm(n) not in found]
    # nella stessa richiesta Scryfall fonde "Reanimate" con "Grave Researcher // Reanimate": si riprova da soli
    for n in missing[:]:
        ids = [{"name": n.replace("’", "'").split("/")[0].strip()}]
        for card in get_json(f"{API}/cards/collection", {"identifiers": ids})["data"]:
            if decklist.norm(card["name"]) == decklist.norm(n):
                found[decklist.norm(n)] = card
                missing.remove(n)
    for card in {c["name"]: c for c in found.values()}.values():
        if price(card)[0] is None and "Basic" not in card.get("type_line", ""):
            # la stampa restituita può essere solo digitale: prende il prezzo cartaceo più basso
            for alt in search(f'!"{card["name"]}" eur>0 prefer:eur-low', 5)[0]:
                if alt["name"] == card["name"]:
                    card["prices"] = alt["prices"]
    return found, missing


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--identity", help="es. bg, wubrg, c: aggiunge id<=")
    s.add_argument("--deck", help="esclude le carte già in questa lista")
    s.add_argument("--max-eur", type=float)
    s.add_argument("--limit", type=int, default=20)
    s.add_argument("--order", default="edhrec")
    c = sub.add_parser("card")
    c.add_argument("names", nargs="+")
    a = ap.parse_args()
    if a.cmd == "card":
        found, missing = collection(a.names)
        cards = {c["name"]: compact(c) for c in found.values()}
        print(json.dumps({"cards": list(cards.values()), "not_found": missing},
                         ensure_ascii=False, indent=1))
        return 1 if missing else 0
    q = f"({a.query}) legal:commander"
    if a.identity:
        q += f" id<={a.identity.lower()}"
    if a.max_eur is not None:
        q += f" eur<={a.max_eur}"
    owned = set()
    if a.deck:
        cmd, main_ = decklist.load(a.deck)
        owned = {decklist.norm(n) for n in [*cmd, *main_]}
    cards, total = search(q, a.limit + len(owned), a.order)
    fresh = [compact(c) for c in cards if decklist.norm(c["name"]) not in owned][:a.limit]
    print(json.dumps({"query": q, "total": total, "cards": fresh}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    run(main)
