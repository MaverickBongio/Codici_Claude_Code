"""File dei tag: per ogni carta, i compiti che svolge e le CONDIZIONI che servono.

Le percentuali non si scrivono qui: le calcola mtg/sim.py controllando le condizioni contro la lista.

  python3 mtg/tags.py todo  lista.txt tag.json [--also 'Carta' ...]   carte ancora da taggare, col testo
  python3 mtg/tags.py merge tag.json parte.json                       aggiunge/aggiorna carte
  python3 mtg/tags.py validate lista.txt tag.json [--also 'Carta' ...]

parte.json:
{"plan_tags": {"poison": "mette segnalini veleno sugli avversari"},
 "groups": {"toxic": "t:creature (kw:toxic or kw:infect)"},
 "cards": {"Nome": {"tags": {"poison": {"needs": {"play:toxic": 1}, "when": "next_turn", "opp": 70}},
                    "mana": 0, "cards": 0, "cards_turn": 0, "makes": {"creature": 1}, "mill": 0,
                    "mill_turn": 0, "sac": false, "replay": [],
                    "why": "..."}}}

groups      insiemi di carte definiti da una query Scryfall, applicata alla lista
needs       condizioni tutte vere insieme; una lista di oggetti = basta uno degli oggetti
            chiavi: play:G hand:G graveyard:G library:G (G = gruppo; conta solo ALTRE carte),
            fill:G left:G (carte entrate / uscite dal cimitero DOPO che questa è in gioco),
            milled:G (come fill, ma solo dal grimorio),
            used:T (altre carte già usate per il tag T), mana (mana totale disponibile),
            poison (segnalini veleno dell'avversario che ne ha di più, es. corrupted = 3)
when        any = appena la condizione è vera (default); cast = solo al lancio (ETB);
            next_turn = dal turno dopo (attacco, abilità con tap di una creatura)
opp         % dei casi in cui gli avversari lo permettono: unico numero stimato (default 100)
mana/cards/cards_turn  mana extra per turno / carte nette subito / carte extra ogni turno dopo
makes/mill  pedine create, per gruppo / carte macinate dal proprio grimorio al lancio
mill_turn   carte macinate a ogni turno successivo finché resta in gioco
sac         true se dopo aver svolto il compito si sacrifica (e finisce nel cimitero)
reanimate   quante creature del cimitero mette in gioco (sceglie le più forti); bury = quante ne porta
            dal grimorio al cimitero
hits        danno: lista di {"on": evento, "drain": N, "tokens": forza, "count": pedine, "each": bool, "limit": N}
            on = cast (all'ingresso), turn (fine di ogni tuo turno), upkeep (dal turno successivo), attack (quando attacca), fill:G / left:G / milled:G;
            drain = vita persa da OGNI avversario; tokens = forza delle pedine create; each = una volta
            per carta e non per gruppo di carte; limit = massimo per turno. drain può essere "tokens"
            (numero di creature in gioco) o "graveyard" (creature nel cimitero)
            drain può anche essere "kind:zombie" (pedine create con "kind": "zombie") o "devotion:black"
            reanimate in un hit = rianima N creature a ogni evento; mill / draw = macina / pesca N;
            land = N terre dal cimitero in campo, tappate; exile: G = esilia una carta G dal cimitero (se non
            ce ne sono non succede nulla); sacrifice: true = solo se sacrifica qualcosa di poco valore.
            Le pedine degli hits contano già come creature in gioco: non ripeterle in makes
            if = condizioni come in needs, controllate a ogni innesco: {"graveyard:creature": 3}
            on può essere anche landfall (entra una terra: una per turno più quelle riportate dagli hits,
            non quelle cercate dal ramp) e dies:creature (muore una tua creatura o pedina, solo sacrifici)
cumulative  vero per il mantenimento cumulativo {1}: si paga due volte, poi la carta va al cimitero
sacrifice   per chi rianima: creature da sacrificare prima (Victimize = 1), "all" = tutte (Living Death)
haste       vero se la creatura ha rapidità
mill_cost   costo di un'abilità che macina 1, usata col mana avanzato, es. "{1}{B}"
discard     carte da scartare quando si risolve (Careful Study = 2)
loot        carte da scartare a ogni tuo turno, dal successivo (Merfolk Looter = 1, con cards_turn 1)
outlet      minacce che può scartare gratis in ogni turno, anche subito (Putrid Imp = 9)
overrun     forza extra a ogni creatura nel turno in cui entra ("creatures" = quante ne hai,
            "power" = la forza più alta)
overrun_attack  vero se dà quel bonus ogni volta che attacca (Pathbreaker Ibex)
infect      vero se quel turno i danni da combattimento sono veleno (30 in tutto = vittoria)
palantir    vero per Palantír of Orthanc (un avversario sceglie se farti pescare o macinare)
fling       vero per Jarad: 3 mana, sacrifica una creatura con forza 8+, drain pari alla forza
grave_power vero se la forza è il numero di carte nei cimiteri (conta solo il tuo); "creature" = forza
            stampata più le creature nel tuo cimitero
locked      vero se la creatura rianimata resta tappata (Dance of the Dead): conta l'ingresso, non attacca
double      vero se a fine turno raddoppia la vita persa
x_drain     vero se ogni avversario perde X; si lancia con X >= 6 e usa tutto il mana
power       forza, solo se diversa da quella stampata (es. carte con *)
replay      gruppi da cui, a ogni turno, permette di giocare UNA carta permanente dal cimitero
cost        costo da usare al posto di quello stampato: spree, potenziamenti, costi ridotti, es. "{B}{B}{B}"
as_land     vero per una carta doppia (magia // terra) che il mazzo conta tra le terre: il simulatore la
            gioca solo come terra. I tag restano validi per chi legge, ma non vengono misurati

VELENO (infect e toxic delle creature sono letti da soli dal testo)
hits        in più: poison = N segnalini a OGNI avversario; poison_one = N a uno solo; proliferate = N volte;
            on può essere anche connect (la carta infligge danno da combattimento a un giocatore) e
            cast:G (lanci una carta del gruppo G, es. Hand of the Praetors)
ping        N danni a ogni avversario per ogni tua creatura che attacca (Ingris = 1); veleno se ha infect
ping_x      moltiplica gli inneschi di ping (raddoppio di inneschi = 2)
amp         danno extra a ogni danno NON da combattimento (Tomik = 1); mult = moltiplicatore dello stesso
mult_combat moltiplicatore del danno da combattimento (chi raddoppia tutto il danno ha sia mult sia mult_combat)
pain        1 per Pain for All (il danno subito dalla creatura infect incantata va a ogni avversario);
selfburn    danno che questa carta può fare alla tua stessa creatura (Blasphemous Act = 13): chiude con pain
lord        forza extra alle ALTRE creature infect
grant       quante creature non infect rende infect (permanente: finché è in gioco; magia: solo quel turno)
infectious  vero per una creatura che riceve infect da sola pagando (Vector Asp)
haste_one   creature a cui dà rapidità ogni turno (equipaggiamento = 1); haste_all = true se a tutte
evade_one   creature che rende imbloccabili ogni turno
late        true se i campi qui sopra valgono solo dal turno dopo l'ingresso (creatura che attacca o si tappa)
evade_small come evade_one, ma solo per attaccanti con forza 2 o meno
amp_combat  danno extra a ogni danno DA combattimento (Thor ha sia amp sia amp_combat)
extra_combat / extra_combat_turn   (anche 0.5 = un turno sì e uno no) combattimenti aggiuntivi: solo nel turno in cui entra / a ogni turno
crew        valore di equipaggio di un Veicolo che attacca
copies      mana per ogni copia con rapidità della migliore creatura infect ({X}{X} = 2); usa tutto il mana
ignite      1 per Chandra's Ignition
act         abilità attivata col mana avanzato prima dell'attacco: {"cost": "{4}", "limit": volte per turno,
            "wait": true se la carta si tappa, "discard": true se scarta una carta, "hit": {...}}
            hit = chiavi di hits senza "on", più: rush (rapidità a tutte), strike (la terra stessa attacca 1/1
            volante infect), sneak (creatura infect dalla mano, sacrificata a fine turno).
            Se una TERRA si tappa per l'abilità, il costo deve includere anche il mana che non produce.
"""
import argparse
import json
import re
from pathlib import Path

import deck as deckmod
import scryfall
from _net import run
from decklist import load, norm

CORE = {"ramp", "draw", "tutor", "removal", "sweeper", "counterspell", "protection", "recursion",
        "finisher"}
NUMBERS = ("mana", "cards", "cards_turn", "mill", "mill_turn", "reanimate", "bury", "overrun",
           "discard", "loot", "outlet")
LIMITS = {"reanimate": 99, "bury": 99, "overrun": 20}
HIT_KEYS = {"on", "drain", "tokens", "count", "each", "limit", "reanimate", "kind", "mill", "land", "draw",
            "sacrifice", "exile", "if", "poison", "poison_one", "proliferate"}
ACT_KEYS = {"cost", "limit", "wait", "discard", "hit"}
ACT_HITS = HIT_KEYS - {"on"} | {"rush", "strike", "sneak"}
POISON = ("ping", "ping_x", "amp", "mult", "lord", "grant", "haste_one", "evade_one", "extra_combat",
          "extra_combat_turn", "crew", "copies", "ignite", "mult_combat", "amp_combat", "evade_small", "pain", "selfburn")
DRAINS = ("tokens", "graveyard", "devotion:black")
TYPES = {"creature", "artifact", "enchantment", "planeswalker", "land", "instant", "sorcery",
         "battle", "legendary", "basic"}
BUILTIN = TYPES | {"any", "nonland", "commander"}  # gruppi sempre disponibili
ZONES = {"play", "hand", "graveyard", "library", "fill", "left", "milled"}
WHEN = {"any", "cast", "next_turn"}
SCRYFALL_ROLES = {"card_advantage": "draw"}  # gli altri ruoli hanno lo stesso nome


def read(path):
    p = Path(path)
    data = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    return {k: data.get(k, {}) for k in ("plan_tags", "groups", "cards")}


def number(v, low, high):
    return not isinstance(v, bool) and isinstance(v, (int, float)) and low <= v <= high


def alternatives(tag):
    """needs normalizzato: lista di condizioni, ne basta una."""
    needs = tag.get("needs") or {}
    return needs if isinstance(needs, list) else [needs]


def tag_problems(tag, allowed, groups):
    if not isinstance(tag, dict):
        return ["serve un oggetto con needs/when/opp, non una percentuale"]
    out = [f"campo sconosciuto '{k}'" for k in tag if k not in ("needs", "when", "opp")]
    if tag.get("when", "any") not in WHEN:
        out.append(f"when={tag['when']!r} non valido")
    if not number(tag.get("opp", 100), 1, 100):
        out.append("opp deve essere tra 1 e 100")
    for alt in alternatives(tag):
        if not isinstance(alt, dict):
            out.append("needs non valido")
            continue
        for key, n in alt.items():
            zone, _, what = key.partition(":")
            if not (key in ("mana", "poison") or zone in ZONES and what in groups or zone == "used" and what in allowed):
                out.append(f"condizione sconosciuta '{key}' (gruppo o tag non dichiarato?)")
            if not number(n, 1, 100):
                out.append(f"{key}={n!r} non valido")
    return out


def problems(data):
    """Errori di formato, indipendenti dalla lista."""
    allowed, groups, out = CORE | set(data["plan_tags"]), BUILTIN | set(data["groups"]), []
    out += [f"groups: '{g}' è già un gruppo predefinito" for g in data["groups"] if g in BUILTIN]
    for name, c in data["cards"].items():
        tags = c.get("tags")
        if not isinstance(tags, dict):
            out.append(f"{name}: manca 'tags'")
            continue
        for t, v in tags.items():
            if t not in allowed:
                out.append(f"{name}: tag sconosciuto '{t}' (dichiararlo in plan_tags)")
            out += [f"{name}: {t}: {e}" for e in tag_problems(v, allowed, groups)]
        for g, n in (c.get("makes") or {}).items():
            if g not in groups or not number(n, 0, 20):
                out.append(f"{name}: makes {g}={n!r} non valido")
        for k in NUMBERS:
            v = c.get(k, 0)
            if not (k == "overrun" and v in ("creatures", "power")) and not number(v, 0, LIMITS.get(k, 10)):
                out.append(f"{name}: {k}={v!r}, serve un numero tra 0 e {LIMITS.get(k, 10)}")
        for h in c.get("hits") or []:
            zone, _, what = str(h.get("on")).partition(":")
            if not (h.get("on") in ("cast", "turn", "upkeep", "attack", "landfall", "dies:creature", "connect") or zone in ("fill", "left", "milled", "cast") and what in groups):
                out.append(f"{name}: hits: evento sconosciuto {h.get('on')!r}")
            for key, n in (h.get("if") or {}).items():
                z, _, w = key.partition(":")
                if not (key in ("mana", "poison") or z in ZONES and w in groups) or not number(n, 1, 100):
                    out.append(f"{name}: hits: condizione non valida {key!r}")
            if set(h) - HIT_KEYS or not (number(h.get("drain", 0), 0, 40) or h.get("drain") in DRAINS
                                            or str(h.get("drain")).startswith("kind:")):
                out.append(f"{name}: hits non valido {h}")
        for k in POISON:
            if not number(c.get(k, 0), 0, 99):
                out.append(f"{name}: {k}={c[k]!r} non valido")
        for h in [*(c.get("hits") or []), (c.get("act") or {}).get("hit") or {}]:
            for k in ("poison", "poison_one", "proliferate"):
                if not number(h.get(k, 0), 0, 10):
                    out.append(f"{name}: {k}={h[k]!r} non valido")
        if not isinstance(c.get("as_land", False), bool):
            out.append(f"{name}: as_land deve essere true o false")
        act = c.get("act")
        if act and (set(act) - ACT_KEYS or not re.fullmatch(r"(\{[0-9WUBRG]+\})+", str(act.get("cost")))
                    or not number(act.get("limit", 1), 1, 10) or not act.get("hit") or set(act["hit"]) - ACT_HITS):
            out.append(f"{name}: act non valido {act}")
        if c.get("sacrifice", 0) != "all" and not number(c.get("sacrifice", 0), 0, 5):
            out.append(f"{name}: sacrifice={c['sacrifice']!r}, serve un numero o 'all'")
        if c.get("mill_cost") and not re.fullmatch(r"(\{[0-9WUBRG]+\})+", c["mill_cost"]):
            out.append(f"{name}: mill_cost={c['mill_cost']!r} non valido")
        if not isinstance(c.get("sac", False), bool):
            out.append(f"{name}: sac deve essere true o false")
        out += [f"{name}: replay: gruppo sconosciuto '{g}'" for g in c.get("replay") or [] if g not in groups]
        if c.get("mana") and "ramp" not in tags:
            out.append(f"{name}: ha mana ma non il tag ramp")
        if (c.get("cards") or c.get("cards_turn")) and "draw" not in tags:
            out.append(f"{name}: ha cards/cards_turn ma non il tag draw")
        if not c.get("why"):
            out.append(f"{name}: manca 'why'")
    return out


def is_land(card):
    return "Land" in card.get("type_line", "").split("//")[0]


def members(cards, data):
    """{norm(nome): gruppi}. I gruppi dichiarati sono risolti da Scryfall, non dal modello."""
    out = {}
    for k, c in cards.items():
        front = c.get("type_line", "").split("//")[0].lower()
        out[k] = {t for t in TYPES if t in front} | {"any"} | (set() if "land" in front else {"nonland"})
    for group, query in data["groups"].items():
        for name in deckmod.matching(query, cards):
            out[norm(name)].add(group)
    return out


def untagged(cards, data):
    """Carte non terra senza voce. Le terre sono facoltative."""
    done = {norm(n) for n in data["cards"]}
    return [c for k, c in cards.items() if norm(c["name"]) not in done and k == norm(c["name"])
            and not is_land(c)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("cmd", choices=["todo", "merge", "validate"])
    ap.add_argument("first")
    ap.add_argument("second")
    ap.add_argument("--also", action="append", default=[], help="candidata non in lista, ripetibile")
    ap.add_argument("--commander", action="append")
    a = ap.parse_args()
    if a.cmd == "merge":
        data, part = read(a.first), read(a.second)
        if not part["cards"]:
            raise ValueError(f"nessuna carta in {a.second}")
        data["plan_tags"].update(part["plan_tags"])
        data["groups"].update(part["groups"])
        keys = {norm(n): n for n in data["cards"]}
        for n, c in part["cards"].items():
            data["cards"].pop(keys.get(norm(n)), None)
            data["cards"][n] = c
        errors = problems(data)
        if not errors:
            Path(a.first).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n",
                                     encoding="utf-8")
        print(json.dumps({"merged": 0 if errors else len(part["cards"]), "errors": errors},
                         ensure_ascii=False, indent=1))
        return 1 if errors else 0

    commanders, main_ = load(a.first, a.commander)
    data = read(a.second)
    cards, missing = scryfall.collection([*commanders, *main_, *a.also])
    if missing:
        raise ValueError(f"carte non trovate su Scryfall: {', '.join(missing)}")
    left = untagged(cards, data)
    if a.cmd == "todo":
        keep = ("name", "mana_cost", "type", "text")
        print(json.dumps({"plan_tags": data["plan_tags"], "groups": data["groups"], "remaining": len(left),
                          "cards": [{k: scryfall.compact(c)[k] for k in keep} for c in left]},
                         ensure_ascii=False, indent=1))
        return 0
    errors = problems(data) + [f"non taggata: {c['name']}" for c in left]
    mine = {norm(n): c.get("tags") or {} for n, c in data["cards"].items()}
    disagree = []
    for role, names in deckmod.roles(cards).items():
        tag = SCRYFALL_ROLES.get(role, role)
        theirs = {norm(n) for n in names}
        for k, c in cards.items():
            if k in mine and not is_land(c) and (tag in mine[k]) != (k in theirs):
                who = "solo Scryfall" if k in theirs else "solo tagger"
                disagree.append(f"{c['name']}: {tag}, {who}")
    groups = {}
    if not errors:
        for k, gs in members(cards, data).items():
            for g in gs & set(data["groups"]):
                groups.setdefault(g, set()).add(cards[k]["name"])
    print(json.dumps({"result": "FAIL" if errors else "PASS", "errors": errors,
                      "tagged": len(data["cards"]),
                      "groups": {g: sorted(groups.get(g, ())) for g in data["groups"]},
                      "disagreements_with_scryfall": disagree},
                     ensure_ascii=False, indent=1))
    return 1 if errors else 0


if __name__ == "__main__":
    run(main)
