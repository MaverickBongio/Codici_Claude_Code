"""Simulatore Monte Carlo: calcola le percentuali dei tag dalla lista e i tempi del piano.

  python3 mtg/sim.py run     lista.txt tag.json --goal poison:3,proliferate:2
  python3 mtg/sim.py compare lista.txt tag.json --goal poison:3 --add 'X' --cut 'Y'
  python3 mtg/sim.py compare lista.txt tag.json --goal poison:3 --with nuova.txt   (anche di dimensioni diverse)

  python3 mtg/sim.py rank    lista.txt tag.json --goal kill:1 --blank 'Darkness' [--add 'X' ...] [--turn 8]
      valore di OGNI carta non terra della lista e di ogni --add rispetto a una carta che nel modello non fa
      nulla (--blank), nello stesso posto e con le stesse partite

Goal: quante carte di ogni tag devono essere state usate nella stessa partita.
In ogni partita una carta svolge un compito solo se le sue condizioni (tags.py) sono vere per ciò che è
stato davvero pescato e giocato: la percentuale è una conseguenza del resto della lista.
Modello: si gioca da soli, si pesca anche al turno 1, primo mulligan gratis poi London, una terra a
turno, si lancia tutto ciò che mana e colori permettono (prima ramp, comandante, pescate, piano).
Con 'replay' in gioco si rilanciano ogni turno permanenti dal cimitero; ogni nuovo uso conta per il goal.
Istantanei e stregonerie aspettano in mano finché le condizioni non sono vere.
NON modella: permanenti distrutti, terre extra per turno, scelta dei bersagli, costi ridotti o alternativi,
X (vale 0), mana usa e getta, copie, carte e creature degli avversari. Chi sacrifica usa prima pedine e carte già sfruttate. Il mana del ramp arriva dal turno dopo.
Danno: 3 avversari da 40 vite. Il drain colpisce tutti; una creatura attacca dal turno dopo e passa con
ATTACK (EVASIVE se volante o simile) della sua forza. I dork restano a casa. 'kill' = 120 danni totali,
'big' = prima creatura con forza 6+ (comandante escluso); 'threat' = primo turno con almeno 20 danni inflitti in un solo turno. Non ci sono bloccanti né rimozioni.
Gli avversari entrano solo tramite 'opp'.
Veleno (solo se il mazzo ha infect, toxic o i campi del veleno in tags.py): contatore separato per ognuno dei
3 avversari, 10 = eliminato; 'kill' = tutti a 10, oppure 120 danni. Le creature infect attaccano l'avversario
vivo con meno veleno e passano con probabilità ATTACK/EVASIVE. 'ping' (Ingris): ogni attaccante fa danno a
OGNI avversario anche se bloccato, e se ha infect è veleno. Le magie si lanciano prima dell'attacco, quindi
la proliferazione da magia non vede il veleno dello stesso turno (stima prudente). Il veleno che prendi TU,
e le creature perse per i tuoi stessi sweeper, non sono modellati.
Goal speciale: kill:1 = tavolo eliminato. --attrition P = probabilità che un attaccante piccolo bloccato muoia.
--no-commander = il comandante non viene mai lanciato.
"""
import argparse
import json
import math
import os
import random
import re
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import scryfall
import tags as tagmod
from _net import run
from decklist import load, norm

BIT = {c: 1 << i for i, c in enumerate("WUBRGC")}
ATTACK, EVASIVE = 0.4, 0.8
POISON_NUMBERS = ("ping", "ping_x", "amp", "mult", "lord", "grant", "haste_one", "evade_one", "extra_combat",
                  "extra_combat_turn", "crew", "copies", "ignite", "mult_combat", "amp_combat", "evade_small", "pain", "selfburn")
POISON_HITS = {"poison", "poison_one", "proliferate", "strike", "sneak", "rush"}
REACTIVE = {"removal", "sweeper", "counterspell", "protection"}


def mask(colors):
    return sum(BIT[c] for c in set(colors) if c in BIT)


def parse_cost(text):
    """'{2}{W/U}{G}' -> (generico, [maschere]); il mana phyrexiano si paga in vita."""
    generic, pips = 0, []
    for s in re.findall(r"\{([^}]+)\}", text.split(" // ")[0]):
        if s.isdigit():
            generic += int(s)
        elif "P" in s.split("/"):
            continue
        elif mask(s.split("/")):
            pips.append(mask(s.split("/")))
    return generic, pips


def pay(sources, generic, pips):
    """Sorgenti rimaste dopo il pagamento, oppure None."""
    if len(sources) < generic + len(pips):
        return None

    def match(left, todo):
        if not todo:
            return left
        tried = set()
        for i, s in enumerate(left):  # sorgenti ordinate dalla meno flessibile
            if s & todo[0] and s not in tried:
                tried.add(s)
                rest = match(left[:i] + left[i + 1:], todo[1:])
                if rest is not None:
                    return rest
        return None

    left = match(sorted(sources, key=int.bit_count), pips)
    return None if left is None else left[generic:]


def enters_tapped(text):
    return any(re.search(r"enters (the battlefield )?tapped", s, re.I)
               and not re.search(r"unless|you may|\bif\b", s, re.I)
               and re.match(r"\s*(this land|[^.]*?) enters", s, re.I)
               for s in re.split(r"[.\n]", text))


def compile_tag(tag):
    alts = [[(*k.partition(":")[::2], n) for k, n in alt.items()] for alt in tagmod.alternatives(tag)]
    return alts, tag.get("when", "any"), tag.get("opp", 100) / 100


def power(card):
    p = (card.get("power") or (card.get("card_faces") or [{}])[0].get("power") or "0")
    return int(p) if p.isdigit() else 0


def toughness(card):
    t = (card.get("toughness") or (card.get("card_faces") or [{}])[0].get("toughness") or "0")
    return int(t) if t.isdigit() else 0


def poisonous(c):
    """La carta usa il modello del veleno?"""
    return bool(c.get("infectious") or c.get("toxic") or c.get("haste_all") or c.get("act")
                or any(c.get(k) for k in POISON_NUMBERS)
                or any(set(h) & POISON_HITS or h["on"] == "connect" for h in c["hits"]))


def build(card, entry, groups, identity, goal, commander=False):
    entry = entry or {}
    text = scryfall.text(card, "oracle_text")
    if entry.get("as_land"):  # carta doppia giocata come terra: conta solo il retro
        entry, groups, text = {}, {"land", "any"}, text.split(" // ")[-1]
        card = {**card, "type_line": "Land"}
    produced = mask(card.get("produced_mana") or []) & (identity | BIT["C"])
    tags = {t: compile_tag(v) for t, v in entry.get("tags", {}).items()}
    groups = groups | {"commander"} if commander else groups
    out = {"name": card["name"], "tags": tags, "land": tagmod.is_land(card), "groups": groups,
           "makes": entry.get("makes") or {}, "mill": entry.get("mill", 0),
           "mill_turn": entry.get("mill_turn", 0), "sac": entry.get("sac", False),
           "replay": entry.get("replay") or [], "hits": entry.get("hits") or [],
           "reanimate": entry.get("reanimate", 0), "bury": entry.get("bury", 0),
           "overrun": entry.get("overrun", 0), "discard": entry.get("discard", 0),
           **{k: bool(entry.get(k)) for k in ("palantir", "fling", "haste", "cumulative", "locked", "infect", "double", "x_drain", "overrun_attack")},
           "grave_power": entry.get("grave_power", False), "sacrifice": entry.get("sacrifice", 0),
           "mill_cost": parse_cost(entry["mill_cost"]) if entry.get("mill_cost") else None,
           "loot": entry.get("loot", 0), "outlet": entry.get("outlet", 0),
           "power": entry.get("power", power(card)) if "creature" in groups else 0,
           "rate": EVASIVE if re.search(r"\b(flying|can't be blocked|trample|menace)\b",
                                        text.split(" // ")[0].lower()) else ATTACK,
           "mana": entry.get("mana", 0), "cards": entry.get("cards", 0),
           "cards_turn": entry.get("cards_turn", 0), "generic": 0, "pips": [], "mv": 0, "prio": 9,
           "stays": not groups & {"instant", "sorcery"}, "tapped": False}
    flat = lambda h: 3 * h.get("drain", 0) if not isinstance(h.get("drain", 0), str) else 12
    out["threat"] = out["power"] + sum(flat(h) + h.get("tokens", 0) * h.get("count", 1) for h in out["hits"])
    if out["grave_power"]:
        out["threat"] = 12 if out["grave_power"] is True else out["power"] + 4
    low = text.lower()
    toxic = re.search(r"\btoxic (\d+)", low)
    is_creature = "creature" in groups
    out.update({k: entry.get(k, 0) for k in POISON_NUMBERS})
    out.update(infectious=bool(entry.get("infectious", is_creature and "Infect" in (card.get("keywords") or []))),
               toxic=int(toxic[1]) if toxic and is_creature and "Toxic" in (card.get("keywords") or []) else 0,
               haste_all=bool(entry.get("haste_all")), late=bool(entry.get("late")), act=entry.get("act"), tough=toughness(card))
    if out["act"]:
        out["act"] = {"limit": 1, **out["act"], "pay": parse_cost(out["act"]["cost"])}
    if out["crew"]:
        out["power"] = entry.get("power", power(card))
    out["dork"] = "creature" in groups and bool(produced and out["mana"])
    if out["land"]:
        fetch = not produced and "search your library" in text.lower()
        out["src"] = identity if fetch else produced
        out["tapped"] = enters_tapped(text.split(" // ")[0])
        return out
    generic, pips = parse_cost(entry.get("cost") or scryfall.text(card, "mana_cost"))
    out.update(generic=generic, pips=pips, mv=generic + len(pips), src=produced or identity or BIT["C"])
    out["prio"] = (0 if out["mana"] else 2 if out["cards"] or out["cards_turn"] else
                   3 if set(tags) & set(goal) else 5 if tags and set(tags) <= REACTIVE else 4)
    if out["reanimate"]:  # aspetta un bersaglio che valga la pena
        out["prio"] = 2
    elif out["discard"] or out["loot"] or out["outlet"]:  # prima si scarta, poi si rianima
        out["prio"] = 1
    return out


def opening(order, deck, rng, mulligan):
    for n in range(4 if mulligan else 1):
        if n:
            order = order[:]
            rng.shuffle(order)
        hand = order[:7]
        lands = sum(deck[i]["land"] for i in hand)
        if not mulligan or 2 <= lands <= 5 or n == 3:
            break
    lib = order[7:]
    for _ in range(max(0, n - 1)):  # il primo mulligan è gratis
        lands = [i for i in hand if deck[i]["land"]]
        spells = [i for i in hand if not deck[i]["land"]]
        out = lands[0] if lands and (len(lands) > 4 or not spells) else max(
            spells, key=lambda i: deck[i]["mv"])
        hand.remove(out)
        lib.append(out)
    return hand, lib[::-1], n  # si pesca con pop()


class Game:
    def __init__(self, seed, deck, commanders, goal, opp_scale, mulligan, attrition=0.0):
        self.attrition, self.toxic = attrition, any(map(poisonous, deck + commanders))
        self.tox, self.rush, self.extra, self.grants, self.strikes = [0, 0, 0], False, 0, 0, []
        self.clones, self.temp, self.since = [], [], {}
        self.rng = random.Random(seed)
        self.cards, self.size = deck + commanders, len(deck)
        order = list(range(self.size))
        self.rng.shuffle(order)
        # un solo tiro per carta: decide se in questa partita gli avversari la lasciano funzionare
        self.luck = [self.rng.random() for _ in self.cards]
        self.goal, self.opp_scale, self.turn, self.mana = goal, opp_scale, 0, 0
        self.hand, self.lib, self.mulls = opening(order, deck, self.rng, mulligan)
        # il comandante è sempre disponibile, con indici dopo quelli del mazzo
        self.command = list(range(self.size, len(self.cards)))
        self.zones = {z: Counter() for z in ("play", "hand", "graveyard", "library", "exile", "fill", "left", "milled")}
        self.where, self.grave, self.slots, self.base = {}, [], Counter(), {}
        self.replayers, self.mill_rate = [], 0.0
        # danno: creature in gioco {indice: turno}, pedine [(forza, turno)], limiti per turno
        self.board, self.tokens, self.fired, self.kinds = {}, [], Counter(), Counter()
        self.poison, self.infect, self.influence = 0.0, False, Counter()
        self.damage, self.boost, self.listeners = 0.0, 0, []
        for i in range(self.size):
            self.move(i, "library")
        for i in self.hand:
            self.move(i, "hand")
        self.seen, self.able = set(self.hand), {}
        self.lands, self.rocks, self.new_rocks, self.per_turn = [], [], [], 0.0
        self.age = Counter()
        self.givers, self.casts, self.batch = set(), 0, None  # batch: uscite simultanee dal cimitero
        self.pending, self.used_by, self.first, self.count = [], {}, {}, Counter()

    def move(self, i, zone):
        old, groups = self.where.get(i), self.cards[i]["groups"]
        if old:
            self.zones[old].subtract(groups)
        self.zones[zone].update(groups)
        if old == "graveyard":
            self.grave.remove(i)
            self.zones["left"].update(groups)
            if self.batch is None:
                self.event("left", [i])
            else:
                self.batch.append(i)
        if zone == "graveyard":
            self.grave.append(i)
            self.zones["fill"].update(groups)
        self.where[i] = zone

    def mill(self, x):
        k = int(x) + (self.rng.random() < x % 1)
        self.bin([self.lib.pop() for _ in range(min(k, len(self.lib)))])

    def bin(self, batch, milled=True):
        """Carte messe insieme nel cimitero; milled = vengono dal grimorio."""
        for i in batch:
            self.move(i, "graveyard")
            if milled:
                self.zones["milled"].update(self.cards[i]["groups"])
        self.event("fill", batch)
        if milled:
            self.event("milled", batch)

    def spare(self, creature=True):
        """La cosa meno utile da sacrificare: pedina, poi carta di poco valore. None se non c'è."""
        if self.tokens:
            return "token"
        pool = [i for i, z in self.where.items() if z == "play" and i < self.size and not self.cards[i]["land"]
                and ("creature" in self.cards[i]["groups"] if creature else not self.cards[i]["mana"]
                     and not self.cards[i]["cards_turn"] and not self.cards[i]["hits"]
                     and not self.cards[i]["replay"] and not self.cards[i]["mill_turn"])
                and self.cards[i]["threat"] < 5]
        return min(pool, key=lambda i: (self.cards[i]["threat"], self.cards[i]["mv"]), default=None)

    def sacrifice(self, what):
        if what == "token":
            self.tokens.remove(min(self.tokens))
            self.zones["play"].subtract(("creature", "any", "nonland"))
            self.trigger("dies:creature")
        elif what is not None:
            self.leave(what)

    def sacrifice_all(self):
        """Tutte le tue creature; chi ha inneschi per ultimo, così vede morire le altre."""
        while self.tokens:
            self.sacrifice("token")
        for i in sorted((i for i, z in self.where.items() if z == "play" and "creature" in self.cards[i]["groups"]),
                        key=lambda i: bool(self.cards[i]["hits"])):
            if self.where[i] == "play":
                self.leave(i)

    def event(self, zone, batch):
        """Carte entrate/uscite insieme dal cimitero: innesca i danni di chi è in gioco."""
        for src, n, h in self.listeners:
            z, _, what = h["on"].partition(":")
            if z == zone:
                k = sum(what in self.cards[i]["groups"] for i in batch if i != src)
                for _ in range(k if h.get("each") else min(k, 1)):
                    self.hit(src, n, h)

    def trigger(self, name, but=None):
        """Eventi senza una carta: pedine che muoiono, terre che entrano."""
        for src, n, h in self.listeners[:]:
            if h["on"] == name and src != but:
                self.hit(src, n, h)

    def hit(self, src, n, h):
        if self.fired[src, n] >= h.get("limit", 99):
            return
        if h.get("if") and not self.holds(src, [[(*k.partition(":")[::2], v) for k, v in h["if"].items()]]):
            return
        if h.get("sacrifice"):  # facoltativo: senza qualcosa di sacrificabile non succede nulla
            what = self.spare(creature=False)
            if what is None or what == src:
                return
            self.sacrifice(what)
        if h.get("exile"):
            pool = [j for j in self.grave if h["exile"] in self.cards[j]["groups"]]
            if not pool:
                return
            self.move(min(pool, key=lambda j: self.cards[j]["threat"]), "exile")
        self.fired[src, n] += 1
        d = h.get("drain", 0)
        if d == "tokens":
            d = len(self.tokens) + len(self.board)
        elif d == "graveyard":
            d = self.zones["graveyard"]["creature"]
        elif d == "devotion:black":
            d = sum(bool(p & BIT["B"]) for j, z in self.where.items() if z == "play"
                    for p in self.cards[j]["pips"])
        elif isinstance(d, str):
            d = self.kinds[d.partition(":")[2]]
        self.damage += 3 * d
        if self.toxic:
            self.venom(src, h)
        self.reanimate(h.get("reanimate", 0))
        self.draw(h.get("draw", 0))
        if h.get("mill"):
            self.mill(h["mill"])
        for _ in range(h.get("land", 0)):  # entra tappata: dà mana dal turno dopo
            back = [j for j in self.grave if self.cards[j]["land"]]
            if back:
                j = max(back, key=lambda j: self.cards[j]["src"].bit_count())
                self.resolve(j)
                self.trigger("landfall")
                if self.cards[j]["src"]:
                    self.lands.append(self.cards[j]["src"])
        if h.get("tokens"):
            self.tokens += [(h["tokens"], self.turn)] * h.get("count", 1)
            self.kinds[h.get("kind")] += h.get("count", 1)
            for g in ("creature", "any", "nonland"):
                self.zones["play"][g] += h.get("count", 1)

    # --- veleno ---
    def on(self, i):
        """In gioco e già utilizzabile: 'late' = creatura che deve attaccare o tapparsi, dal turno dopo."""
        return self.where[i] == "play" and not (self.cards[i].get("late") and self.since.get(i, 99) >= self.turn)

    def total(self, key):
        return sum(self.cards[i].get(key) or 0 for i in self.where if self.on(i))

    def alive(self):
        return [k for k in range(3) if self.tox[k] < 10]

    def venom(self, src, h):
        """Effetti di veleno di un hit."""
        for k in range(3):
            self.tox[k] += h.get("poison", 0)
        for _ in range(h.get("poison_one", 0)):
            if self.alive():
                self.tox[min(self.alive(), key=lambda k: self.tox[k])] += 1
        for _ in range(h.get("proliferate", 0)):
            self.tox = [t + (t > 0) for t in self.tox]
        if h.get("strike"):  # terra che si anima e attacca
            self.strikes.append(src)
        self.rush = self.rush or bool(h.get("rush"))
        if h.get("sneak"):  # dalla mano in gioco con rapidità, sacrificata a fine turno
            i = max((j for j in self.hand if self.sneaky(j)), key=lambda j: self.cards[j]["power"], default=None)
            if i is not None:
                self.hand.remove(i)
                self.resolve(i)
                self.board[i] = self.turn - 1
                self.temp.append(i)

    def sneaky(self, j):
        return "creature" in self.cards[j]["groups"] and self.cards[j]["infectious"]

    def might(self, i):
        c = self.cards[i]
        return self.pw(i) + (self.total("lord") - (c["lord"] if self.where.get(i) == "play" else 0)
                             if c["infectious"] else 0)

    def noncombat(self, x):
        """Danno non da combattimento di una fonte, dopo gli amplificatori."""
        return (x + self.total("amp")) * self.product("mult")

    def product(self, key):
        return math.prod(self.cards[i][key] for i in self.where if self.cards[i][key] and self.on(i))

    def vector(self, copy=False):
        """Creatura infect più forte in gioco, bersaglio di Ignition e delle copie (mai una leggendaria)."""
        return max((i for i in self.board if self.cards[i]["infectious"]
                    and not (copy and "legendary" in self.cards[i]["groups"])), key=self.might, default=None)

    def ignite(self):
        """Ogni avversario prende danno pari alla forza della migliore infect; le altre tue creature muoiono."""
        best = self.vector()
        d = self.noncombat(self.might(best))
        self.tox = [t + d for t in self.tox]
        self.tokens and self.zones["play"].subtract({g: len(self.tokens) for g in ("creature", "any", "nonland")})
        self.tokens = []
        for i in [i for i in self.board if i != best and self.cards[i]["tough"] <= d]:
            self.leave(i)

    def activate(self, available):
        """Abilità attivate col mana avanzato, dopo le magie e prima dell'attacco. Conta il mana speso."""
        for i in [i for i, z in self.where.items() if z == "play" and self.cards[i]["act"]]:
            a = self.cards[i]["act"]
            for _ in range(a["limit"]):
                h = a["hit"]
                if a.get("wait") and self.since.get(i, 99) >= self.turn:
                    break
                if h.get("proliferate") and not any(self.tox) or h.get("sneak") and not any(map(self.sneaky, self.hand)):
                    break
                if a.get("discard") and not self.hand:
                    break
                left = pay(available, *a["pay"])
                if left is None:
                    break
                available = left
                if a.get("discard"):
                    self.discard(1)
                self.hit(i, "act", {"on": "act", **h})
        return available

    def assault(self):
        """Uno o più combattimenti: prima gli inneschi d'attacco, poi i danni."""
        more = self.total("extra_combat_turn")
        more = int(more) + (more % 1 > 0 and self.rng.random() < more % 1)
        for _ in range(1 + self.extra + more):
            fast, all_fast = self.total("haste_one"), self.rush or any(
                z == "play" and self.cards[i]["haste_all"] for i, z in self.where.items())
            squad, home = [], []
            for i, since in sorted(self.board.items(), key=lambda x: -self.cards[x[0]]["infectious"]):
                c = self.cards[i]
                if c["crew"]:
                    continue
                late = since >= self.turn and not all_fast
                if c["dork"] or late and fast <= 0:
                    home.append(i)
                    continue
                fast -= late
                squad.append([self.might(i), c["infectious"], c["rate"], i])
            for i, since in self.board.items():  # i veicoli usano solo chi non porta veleno
                c = self.cards[i]
                if c["crew"] and (since < self.turn or all_fast):
                    crew = home + [x[3] for x in squad if not x[1]]
                    got, tapped = 0, []
                    for j in crew:
                        if got < c["crew"]:
                            got += self.pw(j)
                            tapped.append(j)
                    if got >= c["crew"]:
                        home = [j for j in home if j not in tapped]
                        squad = [x for x in squad if x[3] not in tapped] + [[self.pw(i), False, c["rate"], i]]
            squad += [[p, False, ATTACK, None] for p, since in self.tokens if since < self.turn or all_fast]
            squad += [[self.might(i), True, self.cards[i]["rate"], -1] for i in self.clones]
            squad += [[1 + self.total("lord"), True, EVASIVE, -1] for _ in self.strikes]
            grants = 99 if self.infect else self.grants + self.total("grant")
            for x in sorted((x for x in squad if not x[1]), key=lambda x: -x[0])[:grants]:
                x[1] = True
            for x in sorted(squad, key=lambda x: (-x[1], -x[0]))[:self.total("evade_one")]:
                x[2] = 1.0
            for x in sorted((x for x in squad if x[0] <= 2 and x[2] < 1), key=lambda x: (-x[1], -x[0])
                            )[:self.total("evade_small")]:
                x[2] = 1.0
            ping = self.total("ping")
            if ping:
                d = self.noncombat(ping) * max([1] + [self.cards[i]["ping_x"] for i in self.where if self.on(i)])
                for _, venom, _, _ in squad:
                    if venom:
                        self.tox = [t + d for t in self.tox]
                    else:
                        self.damage += 3 * d
            for _, _, _, i in squad:
                if i is not None and i >= 0:
                    for n, h in enumerate(self.cards[i]["hits"]):
                        if h["on"] == "attack":
                            self.hit(i, n, h)
            power_up = self.product("mult_combat")
            for p, venom, rate, i in squad:
                p = (p + self.boost + self.total("amp_combat")) * power_up
                rate = max(rate, EVASIVE) if self.boost else rate
                toxic = self.cards[i]["toxic"] if i is not None and i >= 0 else 0
                on_hit = [(n, h) for n, h in enumerate(self.cards[i]["hits"]) if h["on"] == "connect"] \
                    if i is not None and i >= 0 else []
                if not (venom or toxic or on_hit):
                    self.damage += p * rate
                    continue
                if self.rng.random() < rate:
                    if self.alive():
                        k = min(self.alive(), key=lambda k: self.tox[k])
                        self.tox[k] += (p if venom else 0) + toxic
                    self.damage += 0 if venom else p
                    for n, h in on_hit:
                        self.hit(i, n, h)
                elif (self.attrition and i is not None and 0 <= i < self.size and self.cards[i]["tough"] <= 3
                      and self.where.get(i) == "play" and self.rng.random() < self.attrition):
                    self.leave(i)
        for i in self.temp:
            if self.where.get(i) == "play":
                self.leave(i)
        self.rush, self.extra, self.grants = False, 0, 0
        self.strikes, self.clones, self.temp = [], [], []

    def enter(self, i):
        c = self.cards[i]
        for n, h in enumerate(c["hits"]):
            if h["on"] == "cast":
                self.hit(i, n, h)
        if self.toxic:
            self.since[i] = self.turn
            self.extra += c["extra_combat"]
            if not c["stays"]:
                self.grants += c["grant"]
            if c["ignite"]:
                self.ignite()
            if c["selfburn"] and self.total("pain") and self.vector() is not None:
                self.tox = [t + self.noncombat(c["selfburn"]) for t in self.tox]
        if c["power"] or c["grave_power"] or c.get("infectious") and "creature" in c["groups"]:
            self.board[i] = self.turn - c["haste"]
        self.boost += (len(self.board) + len(self.tokens) if c["overrun"] == "creatures" else
                       self.top_power() if c["overrun"] == "power" else c["overrun"])
        self.infect = self.infect or c["infect"]
        if c["bury"]:
            batch = sorted((j for j in self.lib if "creature" in self.cards[j]["groups"]),
                           key=lambda j: -self.cards[j]["threat"])[:c["bury"]]
            for j in batch:
                self.lib.remove(j)
            self.bin(batch)
        self.reanimate(c["reanimate"], c["locked"], c["sacrifice"])

    def pw(self, i):
        """Forza attuale: le carte 'grave_power' contano solo il TUO cimitero (stima prudente)."""
        c = self.cards[i]
        if c["grave_power"] == "creature":
            return c["power"] + self.zones["graveyard"]["creature"]
        return len(self.grave) if c["grave_power"] else c["power"]

    def fling(self, available):
        """Jarad: {1}{B}{G}, sacrifica una creatura con forza 8+: ogni avversario perde altrettanto."""
        while any(c["fling"] and self.where.get(i) == "play" for i, c in enumerate(self.cards)):
            left = pay(available, 1, [BIT["B"], BIT["G"]])
            pool = [i for i in self.board if i < self.size and not self.cards[i]["fling"] and self.pw(i) >= 8]
            if left is None or not pool:
                break
            i = max(pool, key=self.pw)
            self.damage += 3 * self.pw(i)
            self.leave(i)
            available = left
        return available

    def palantir(self, i):
        """A fine turno un avversario sceglie (metà e metà): peschi, oppure macini N e perde i loro costi."""
        self.influence[i] += 1
        if self.rng.random() < 0.5:
            self.draw(1)
        else:
            batch = [self.lib.pop() for _ in range(min(self.influence[i], len(self.lib)))]
            self.damage += sum(self.cards[j]["mv"] for j in batch)
            self.bin(batch)

    def top_power(self):
        return max([self.pw(i) for i in self.board] + [p for p, _ in self.tokens], default=0)

    def cumulative(self, available):
        """Mantenimento cumulativo {1}: si paga 1, poi 2, poi si lascia andare la carta."""
        for i in [i for i, z in self.where.items() if z == "play" and self.cards[i]["cumulative"]]:
            self.age[i] += 1
            left = pay(available, self.age[i], []) if self.age[i] <= 2 else None
            if left is None:
                self.leave(i)
            else:
                available = left
        return available

    def upkeep(self):
        for i in [i for i, z in self.where.items() if z == "play"]:
            for n, h in enumerate(self.cards[i]["hits"]):
                if h["on"] == "upkeep":
                    self.hit(i, n, h)

    def reanimate(self, n, locked=False, sacrifice=0):
        """Sceglie i bersagli, paga i sacrifici, poi le creature lasciano il cimitero tutte insieme."""
        if not n:
            return
        back = sorted((j for j in self.grave if "creature" in self.cards[j]["groups"]),
                      key=lambda j: -self.cards[j]["threat"])[:n]
        if sacrifice == "all":
            self.sacrifice_all()
        else:
            for _ in range(sacrifice):
                what = self.spare()
                if what is None:
                    return
                self.sacrifice(what)
        outer, self.batch = self.batch, []
        for j in back:
            self.move(j, "play")
        batch, self.batch = self.batch, outer
        self.event("left", batch)
        for j in back:
            if self.where[j] == "play":
                self.resolve(j)
                if locked:
                    self.board.pop(j, None)

    def discard(self, n, forced=True):
        """Scarta prima le minacce non ancora lanciabili, poi (se obbligato) terre in più e carte care."""
        for _ in range(n):
            big = [i for i in self.hand if "creature" in self.cards[i]["groups"]
                   and self.cards[i]["threat"] >= 5 and self.cards[i]["mv"] > self.mana + 1]
            if big:
                i = max(big, key=lambda i: self.cards[i]["threat"])
            elif forced and self.hand:
                lands = [i for i in self.hand if self.cards[i]["land"]]
                i = lands[0] if len(lands) > 2 or len(lands) == len(self.hand) else max(
                    (i for i in self.hand if not self.cards[i]["land"]), key=lambda i: self.cards[i]["mv"])
            else:
                return
            self.hand.remove(i)
            self.bin([i], milled=False)

    def outlets(self):
        """Scarti d'inizio turno di chi è già in gioco."""
        for i in [i for i, z in self.where.items() if z == "play"]:
            c = self.cards[i]
            if c["loot"] or c["outlet"]:
                self.discard(c["loot"])
                self.discard(c["outlet"], forced=False)

    def combat(self):
        """Attacco a fine turno: solo chi era già in gioco; i dork (mana) non attaccano."""
        before = self.damage
        old = {} if self.toxic else self.board
        self.boost += sum(self.top_power() for i, s in self.board.items()
                          if s < self.turn and self.cards[i]["overrun_attack"])
        if self.toxic:
            self.assault()
        for i, since in list(old.items()):
            c = self.cards[i]
            if since < self.turn and not c["dork"]:
                self.damage += (self.pw(i) + self.boost) * (EVASIVE if self.boost else c["rate"])
                for n, h in enumerate(c["hits"]):
                    if h["on"] == "attack":
                        self.hit(i, n, h)
        for p, since in [] if self.toxic else self.tokens:
            if since < self.turn:
                self.damage += (p + self.boost) * (EVASIVE if self.boost else ATTACK)
        if self.infect and not self.toxic:
            self.poison += self.damage - before
            self.damage = max(before, 120 if self.poison >= 30 else 0)
        for i in list(self.where):
            if self.where[i] == "play":
                for n, h in enumerate(self.cards[i]["hits"]):
                    if h["on"] == "turn":
                        self.hit(i, n, h)
        for i in [i for i, z in self.where.items() if z == "play" and self.cards[i]["palantir"]]:
            self.palantir(i)
        for _ in range(sum(c["double"] and self.where.get(i) == "play" for i, c in enumerate(self.cards))):
            self.damage += self.damage - self.start
        self.boost, self.infect = 0, False
        self.fired.clear()

    def slot(self, i):
        """Gruppo con cui la carta è rigiocabile dal cimitero in questo turno."""
        return next((g for g, n in self.slots.items() if n > 0 and g in self.cards[i]["groups"]), None)

    def draw(self, x):
        k = int(x) + (self.rng.random() < x % 1)
        for _ in range(min(k, len(self.lib))):
            i = self.lib.pop()
            self.hand.append(i)
            self.seen.add(i)
            self.move(i, "hand")

    def holds(self, i, alts):
        """Le condizioni contano solo le ALTRE carte."""
        c = self.cards[i]
        for alt in alts:
            for zone, what, n in alt:
                if zone == "mana":
                    have = self.mana
                elif zone == "poison":
                    have = max(self.tox)
                elif zone == "used":
                    have = self.count[what] - ((i, what) in self.used_by)
                elif zone in ("fill", "left", "milled"):
                    have = self.zones[zone][what] - self.base.get(i, {}).get((zone, what), 0)
                else:
                    have = self.zones[zone][what] - (self.where.get(i) == zone and what in c["groups"])
                if have < n:
                    break
            else:
                return True
        return False

    def ready(self, i):
        """Un istantaneo/stregoneria si lancia solo se serve almeno a un compito."""
        c = self.cards[i]
        if c["reanimate"]:
            best = max((self.cards[j]["threat"] for j in self.grave if "creature" in self.cards[j]["groups"]),
                       default=0)
            if c["sacrifice"] == "all":  # conviene solo se torna più di quanto si perde
                mine = sum(self.cards[j]["threat"] for j in self.board) + sum(p for p, _ in self.tokens)
                if sum(self.cards[j]["threat"] for j in self.grave if "creature" in self.cards[j]["groups"]) <= mine:
                    return False
            elif c["sacrifice"] and self.spare() is None:
                return False
            if c["reanimate"] < 99 and self.zones["graveyard"]["creature"] < c["reanimate"]:
                return False  # "scegli due bersagli": ne servono due
            return best >= 5 or self.turn >= 8 and best > 0
        if c.get("selfburn") and any(self.cards[j]["pain"] for j in self.hand):
            return False  # tiene la carta per il colpo con Pain for All
        if c.get("copies"):
            return self.vector(copy=True) is not None
        if c.get("ignite"):  # aspetta una forza che valga la carta, o il colpo finale
            best = self.vector()
            d = self.noncombat(self.might(best)) if best is not None else 0
            return d >= 4 or d > 0 and all(t + d >= 10 for t in self.tox)
        if c["overrun"]:  # la chiusura aspetta attaccanti pronti
            return sum(s < self.turn for _, s in self.tokens) + sum(
                s < self.turn for s in self.board.values()) >= 4 or self.turn >= 12
        return c["stays"] or not c["tags"] or any(self.holds(i, alts) for alts, _, _ in c["tags"].values())

    def use(self, i, tag):
        c = self.cards[i]
        self.used_by.setdefault((i, tag), self.turn)
        self.count[tag] += 1
        self.first.setdefault(tag, self.turn)
        if tag == "ramp":
            self.new_rocks += [c["src"]] * round(c["mana"])
        elif tag == "draw":
            self.draw(c["cards"])
            if c["cards_turn"] and i not in self.givers:
                self.givers.add(i)
                self.per_turn += c["cards_turn"]

    def resolve(self, i):
        c = self.cards[i]
        self.move(i, "play" if c["stays"] else "graveyard")
        self.base[i] = {(z, w): self.zones[z][w] for alts, _, _ in c["tags"].values() for alt in alts
                        for z, w, _ in alt if z in ("fill", "left", "milled")}
        if c["stays"]:  # già in gioco quando macina entrando
            self.listeners += [(i, n, h) for n, h in enumerate(c["hits"]) if ":" in h["on"] or h["on"] == "landfall"]
        tags = list(c["tags"].items())
        ok = {t for t, (alts, when, _) in tags if when != "next_turn" and self.holds(i, alts)}
        for t, (alts, when, opp) in tags:
            if self.luck[i] >= min(1, opp * self.opp_scale) and opp < 1:
                continue
            if t in ok:
                self.use(i, t)
            elif c["stays"] and when != "cast":
                self.pending.append((i, t, alts, self.turn + (when == "next_turn")))
        self.zones["play"].update(c["makes"])
        self.mill(c["mill"])
        self.discard(c["discard"])
        self.discard(c["outlet"], forced=False)
        self.enter(i)
        if c["replay"] and i not in self.replayers:
            self.replayers.append(i)
            self.slots.update(c["replay"])
        self.mill_rate += c["mill_turn"]
        if c["sac"] and any(t in ok for t in c["tags"]) and self.where[i] == "play":
            self.leave(i)

    def leave(self, i):
        self.board.pop(i, None)
        self.influence.pop(i, None)
        self.listeners = [x for x in self.listeners if x[0] != i]
        self.age.pop(i, None)
        if i >= self.size:  # il comandante torna nella zona di comando
            self.where[i] = None  # fuori da ogni zona, finché non viene rilanciato
            self.zones["play"].subtract(self.cards[i]["groups"])
            self.command.append(i)
            self.event("fill", [i])
        else:
            self.bin([i], milled=False)
        if i in self.givers:
            self.givers.remove(i)
            self.per_turn -= self.cards[i]["cards_turn"]
        if "creature" in self.cards[i]["groups"]:
            self.trigger("dies:creature")
        if self.cards[i]["dork"]:
            for _ in range(round(self.cards[i]["mana"])):
                for r in (self.new_rocks, self.rocks):
                    if self.cards[i]["src"] in r:
                        r.remove(self.cards[i]["src"])
                        break
        self.pending = [p for p in self.pending if p[0] != i]
        self.mill_rate -= self.cards[i]["mill_turn"]
        if i in self.replayers:
            self.replayers.remove(i)

    def check_pending(self):
        again = True
        while again:
            again = False
            for p in self.pending[:]:
                i, tag, alts, since = p
                if p in self.pending and self.turn >= since and self.holds(i, alts):
                    self.pending.remove(p)
                    self.use(i, tag)
                    if self.cards[i]["sac"]:  # prima svolge anche gli altri compiti già attivi
                        for q in [q for q in self.pending if q[0] == i]:
                            if self.turn >= q[3] and self.holds(i, q[2]):
                                self.use(i, q[1])
                        self.leave(i)
                    again = True

    def take(self, i):
        """Toglie la carta da dove viene giocata."""
        if i >= self.size and i in self.command:
            self.command.remove(i)
            self.casts += 1
        elif i in self.hand:
            self.hand.remove(i)
        else:
            self.slots[self.slot(i)] -= 1

    def play_land(self, colors):
        opts = [i for i in self.hand if self.cards[i]["land"]] or [
            i for i in self.grave if self.cards[i]["land"] and self.slot(i)]
        if not opts:
            return None
        i = max(opts, key=lambda i: (2 * (self.cards[i]["src"] & ~colors).bit_count()
                                     + (not self.cards[i]["tapped"])))
        self.able.setdefault(i, self.turn)
        self.take(i)
        self.resolve(i)
        self.trigger("landfall")
        return self.cards[i]


def game(seed, deck, commanders, goal, turns, opp_scale=1.0, mulligan=True, attrition=0.0):
    g = Game(seed, deck, commanders, goal, opp_scale, mulligan, attrition)
    cards, colors, used, done, cmd_turn = g.cards, 0, [], None, None
    dealt, kill, threat, big, venom, first_out = [], None, None, None, [], None
    stats = {"lands": [], "mana": [], "spent": [], "screw": []}
    for t in range(1, turns + 1):
        g.turn, g.new_rocks = t, []
        available, played, spent = g.lands + g.rocks, False, 0
        g.mana = len(available)
        g.slots = Counter(x for i in g.replayers for x in cards[i]["replay"])
        available = g.cumulative(available)
        g.mana = len(available)
        g.mill(g.mill_rate)
        g.draw(1 + g.per_turn)
        g.outlets()
        g.start = g.damage
        g.upkeep()
        g.check_pending()
        available = g.fling(available)
        g.mana = len(available)
        while True:
            if not played:
                c = g.play_land(colors)
                played = c is not None
                if c and c["src"]:
                    colors |= c["src"]
                    g.lands.append(c["src"])
                    if not c["tapped"]:
                        available = available + [c["src"]]
                        g.mana += 1
                if played:
                    g.check_pending()  # landfall e soglie di mana
            again = [i for i in g.grave if cards[i]["stays"] and cards[i]["tags"] and g.slot(i)]
            pool = sorted((i for i in g.hand + g.command + again if not cards[i]["land"]),
                          key=lambda i: (1 if i >= g.size else
                                         4 if cards[i]["prio"] == 0 and t > 5 else cards[i]["prio"],
                                         -cards[i]["mv"]))
            cast, screw = None, False
            for i in pool:
                c = cards[i]
                left = pay(available, c["generic"] + (2 * g.casts if i >= g.size else 0), c["pips"])
                if left is None:
                    screw = screw or len(available) >= c["mv"]
                    continue
                g.able.setdefault(i, t)
                if c["x_drain"] and len(left) < 6 or c.get("copies") and len(left) < 2 * c["copies"]:
                    continue
                if g.ready(i):
                    cast = i
                    break
            if cast is None:
                break
            spent += len(available) - len(left)
            available = left
            if cards[cast]["x_drain"]:
                g.damage += 3 * len(left)
                spent, available = spent + len(left), []
            if cards[cast].get("copies"):  # X copie con rapidità della migliore infect, solo questo turno
                x = len(left) // cards[cast]["copies"]
                g.clones += [g.vector(copy=True)] * x
                spent += x * cards[cast]["copies"]
                available = left[x * cards[cast]["copies"]:]
            if cast >= g.size and cmd_turn is None:
                cmd_turn = t
            g.take(cast)
            if g.toxic:
                for what in cards[cast]["groups"]:
                    g.trigger("cast:" + what)
            g.resolve(cast)
            g.check_pending()
        for c in [c for i, c in enumerate(cards) if c["mill_cost"] and g.where.get(i) == "play"]:
            while len(g.lib) > 10 and (left := pay(available, *c["mill_cost"])) is not None:
                spent, available = spent + len(available) - len(left), left
                g.mill(1)
                g.check_pending()
        if g.toxic:
            spent += len(available)
            available = g.activate(available)
            spent -= len(available)
        if big is None and any(cards[i]["power"] >= 6 and i < g.size for i in g.board):
            big = t
        g.combat()
        now = g.damage - (dealt[-1] if dealt else 0)
        dealt.append(g.damage)
        threat = threat or (t if now >= 20 else None)
        kill = kill or (t if g.damage >= 120 or min(g.tox) >= 10 else None)
        venom.append(sum(min(x, 10) for x in g.tox) / 3)
        first_out = first_out or (t if max(g.tox) >= 10 else None)
        g.count["kill"] = int(kill is not None)
        g.rocks += g.new_rocks
        used.append(dict(g.count))
        stats["lands"].append(len(g.lands))
        stats["mana"].append(len(g.lands) + len(g.rocks) - len(g.new_rocks))
        stats["spent"].append(spent)
        stats["screw"].append(screw)
        if done is None and goal and all(g.count[k] >= n for k, n in goal.items()):
            done = t
    return {"first": g.first, "used": used, "used_by": g.used_by, "able": g.able, "done": done, "commander": cmd_turn,
            "dealt": dealt, "kill": kill, "threat": threat, "big": big, "venom": venom, "first_out": first_out,
            "seen": g.seen, "mulls": g.mulls, "stuck": len(g.hand), **stats}


def _chunk(args):
    seeds, rest = args
    return [game(s, *rest) for s in seeds]


def play(deck, commanders, goal, games, turns, opp_scale=1.0, mulligan=True, attrition=0.0):
    """I semi sono fissi: due mazzi con le stesse posizioni vedono le stesse mescolate."""
    n = os.cpu_count() or 1
    step = max(1, math.ceil(games / n))
    jobs = [(range(i, min(i + step, games)), (deck, commanders, goal, turns, opp_scale, mulligan, attrition))
            for i in range(0, games, step)]
    with ProcessPoolExecutor(n) as ex:
        return [g for part in ex.map(_chunk, jobs) for g in part]


def pct(x):
    return round(100 * x, 1)


def goal_curve(res, turns):
    return [pct(sum(g["done"] is not None and g["done"] <= t for g in res) / len(res))
            for t in range(1, turns + 1)]


def reach(curve, level):
    return next((t for t, p in enumerate(curve, 1) if p >= level), None)


def summary(res, turns, goal):
    n, T = len(res), range(1, turns + 1)
    tags = sorted({t for g in res for t in g["first"]})
    out = {"games": n, "tags": {}}
    for tag in tags:
        curve = [pct(sum(g["first"].get(tag, 99) <= t for g in res) / n) for t in T]
        out["tags"][tag] = {
            "used_at_least_once_by_turn_pct": curve,
            "avg_uses_by_turn": [round(sum(g["used"][t - 1].get(tag, 0) for g in res) / n, 2) for t in T],
            "turn_50pct": reach(curve, 50), "turn_80pct": reach(curve, 80)}
    avg = lambda k: [round(sum(g[k][t - 1] for g in res) / n, 2) for t in T]
    curve = [pct(sum((g["commander"] or 99) <= t for g in res) / n) for t in T]
    out["commander_cast_by_turn_pct"] = curve
    if any(g["venom"][-1] for g in res):
        out["poison"] = {
            "avg_poison_per_opponent_by_turn": [round(sum(g["venom"][t - 1] for g in res) / n, 2) for t in T],
            "first_opponent_out_by_turn_pct": [pct(sum((g["first_out"] or 99) <= t for g in res) / n) for t in T],
            "table_out_by_turn_pct": [pct(sum((g["kill"] or 99) <= t for g in res) / n) for t in T]}
    if any(g["dealt"][-1] for g in res):
        out["danger"] = {
            "avg_total_damage_by_turn": [round(sum(g["dealt"][t - 1] for g in res) / n, 1) for t in T],
            "big_creature_by_turn_pct": [pct(sum((g["big"] or 99) <= t for g in res) / n) for t in T],
            "threat_by_turn_pct": [pct(sum((g["threat"] or 99) <= t for g in res) / n) for t in T],
            "kill_by_turn_pct": [pct(sum((g["kill"] or 99) <= t for g in res) / n) for t in T]}
    out["mana"] = {"avg_lands": avg("lands"), "avg_mana": avg("mana"), "avg_spent": avg("spent"),
                   "missed_land_drop_by_turn_pct": [
                       pct(sum(g["lands"][t - 1] < t for g in res) / n) for t in T],
                   "color_screw_pct": [pct(sum(g["screw"][t - 1] for g in res) / n) for t in T],
                   "mulligan_pct": pct(sum(g["mulls"] > 0 for g in res) / n),
                   "avg_cards_stuck_in_hand_end": round(sum(g["stuck"] for g in res) / n, 2)}
    if goal:
        curve = goal_curve(res, turns)
        out["goal"] = {"need": goal, "complete_by_turn_pct": curve,
                       "margin_95_pct": pct(1.96 * math.sqrt(0.25 / n)),
                       "turn_50pct": reach(curve, 50), "turn_80pct": reach(curve, 80)}
    return out


def percentages(res, cards):
    """{(carta, tag): righe}. works_pct = quando il mana basta per lanciarla, quante volte serve
    davvero al compito (escluse le carte lanciabili solo all'ultimo turno, che non hanno avuto tempo); when_drawn_pct = lo stesso su tutte le partite in cui è stata pescata."""
    out, index = {}, {}
    for i, c in enumerate(cards):
        index.setdefault(c["name"], []).append(i)
    for name, ids in index.items():
        for tag, (alts, _, opp) in cards[ids[0]]["tags"].items():
            used = worked = able = seen = 0
            for g in res:
                for i in ids:
                    hit = (i, tag) in g["used_by"]
                    used += hit
                    if i in g["able"]:
                        in_time = g["able"][i] < len(g["used"])
                        able += in_time
                        worked += hit and in_time
                    seen += hit or i in g["seen"] or "commander" in cards[i]["groups"]
            out[name, tag] = {"works_pct": pct(worked / able) if able else None,
                              "when_drawn_pct": pct(used / seen) if seen else None,
                              "opp": round(100 * opp), "conditional": alts != [[]]}
    return out


def impact(res, deck, curve):
    """Quanto cambia P(goal) quando la carta è stata vista: è una correlazione, non una prova."""
    turn = min(range(1, len(curve) + 1), key=lambda t: abs(curve[t - 1] - 50))
    ok = [g["done"] is not None and g["done"] <= turn for g in res]
    rows = []
    for i, c in enumerate(deck):
        if c["land"]:
            continue
        a = [o for g, o in zip(res, ok) if i in g["seen"]]
        b = [o for g, o in zip(res, ok) if i not in g["seen"]]
        if a and b:
            pa, pb = sum(a) / len(a), sum(b) / len(b)
            se = math.sqrt(pa * (1 - pa) / len(a) + pb * (1 - pb) / len(b))
            rows.append({"card": c["name"], "delta_points": pct(pa - pb), "margin_95": pct(1.96 * se)})
    rows.sort(key=lambda r: -r["delta_points"])
    return {"goal_by_turn": turn, "best": rows[:10], "worst": rows[-15:][::-1]}


def parse_goal(text):
    out = {}
    for part in filter(None, (text or "").split(",")):
        tag, _, n = part.strip().partition(":")
        if n and not n.isdigit() or n == "0":
            raise ValueError(f"goal non valido: {part}")
        out[tag] = int(n or 1)
    return out


def slots(main_, adds=(), cuts=()):
    """Una posizione per copia; ogni aggiunta prende il posto del taglio corrispondente."""
    names = [n for n, q in main_.items() for _ in range(q)]
    if len(adds) != len(cuts):
        raise ValueError("servono tanti --add quanti --cut")
    for a, c in zip(adds, cuts):
        i = next((i for i, n in enumerate(names) if norm(n) == norm(c)), None)
        if i is None:
            raise ValueError(f"taglio non presente nella lista: {c}")
        names[i] = a
    return names


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("cmd", choices=["run", "compare", "rank"])
    ap.add_argument("deck")
    ap.add_argument("tags")
    ap.add_argument("--goal", required=True)
    ap.add_argument("--commander", action="append")
    ap.add_argument("--add", action="append", default=[])
    ap.add_argument("--cut", action="append", default=[])
    ap.add_argument("--with", dest="other", help="lista alternativa da confrontare")
    ap.add_argument("--games", type=int, default=10000)
    ap.add_argument("--turns", type=int, default=10)
    ap.add_argument("--blank", help="rank: carta senza effetto nel modello, già in lista")
    ap.add_argument("--turn", type=int, default=8, help="rank: turno a cui si legge il goal")
    ap.add_argument("--attrition", type=float, default=0.0)
    ap.add_argument("--no-commander", action="store_true")
    a = ap.parse_args()
    goal = parse_goal(a.goal)
    commanders, main_ = load(a.deck, a.commander)
    if not commanders:
        raise ValueError("comandante non indicato (usa --commander)")
    data = tagmod.read(a.tags)
    other = load(a.other, a.commander)[1] if a.other else {}
    cards, missing = scryfall.collection([*commanders, *main_, *a.add, *other])
    errors = [f"non trovata: {m}" for m in missing] + tagmod.problems(data)
    errors += [f"non taggata: {c['name']}" for c in tagmod.untagged(cards, data)]
    known = {t for c in data["cards"].values() for t in c.get("tags") or {}}
    errors += [f"goal: nessuna carta ha il tag '{t}'" for t in goal if t not in known | {"kill"}]
    if errors:
        raise ValueError("; ".join(errors))
    entries = {norm(n): c for n, c in data["cards"].items()}
    identity = mask(x for c in commanders for x in cards[norm(c)].get("color_identity", []))
    groups = tagmod.members(cards, data)
    make = lambda names, cmd=False: [
        build(cards[norm(n)], entries.get(norm(n)), groups[norm(n)], identity, goal, cmd) for n in names]
    cmd = [] if a.no_commander else make(commanders, True)
    base = make(slots(main_))
    res = play(base, cmd, goal, a.games, a.turns, attrition=a.attrition)
    if a.cmd == "rank":
        names = slots(main_)
        if norm(a.blank or "") not in {norm(n) for n in names}:
            raise ValueError("rank richiede --blank con una carta della lista")
        hits = lambda out: [(g["done"] or 99) <= a.turn for g in out]
        zero, rows = hits(res), []
        for n in [*dict.fromkeys(names), *a.add]:
            mine = n not in a.add
            if mine and (tagmod.is_land(cards[norm(n)]) or norm(n) == norm(a.blank)):
                continue
            alt = make(slots(main_, [a.blank], [n]) if mine else slots(main_, [n], [a.blank]))
            other = hits(play(alt, cmd, goal, a.games, a.turns, attrition=a.attrition))
            diff = [(int(x) - int(y)) * (1 if mine else -1) for x, y in zip(zero, other)]
            m = sum(diff) / len(diff)
            se = math.sqrt(sum((v - m) ** 2 for v in diff)) / len(diff)
            rows.append((pct(m), pct(1.96 * se), "lista" if mine else "candidata", n))
        print(f"goal {goal} entro il turno {a.turn}: base {pct(sum(zero) / len(zero))}% ({a.games} partite)")
        for m, e, kind, n in sorted(rows, reverse=True):
            print(f"{m:+5.1f} ±{e:<4} {kind:<9} {n}")
        return 0
    perc = percentages(res, base + cmd)
    if a.cmd == "run":
        out = summary(res, a.turns, goal)
        curve = out["goal"]["complete_by_turn_pct"]
        out["goal"]["if_opp_estimates_are_off"] = {
            f"x{s}": goal_curve(play(base, cmd, goal, a.games // 2, a.turns, s, attrition=a.attrition), a.turns)
            for s in (0.8, 1.2)}
        out["card_impact"] = impact(res, base, curve)
        out["percentages"] = [
            f"{n} | {t} | works {r['works_pct']}% | when drawn {r['when_drawn_pct']}% | opp {r['opp']}%"
            + ("" if r["conditional"] else " | no conditions") for (n, t), r in sorted(perc.items())]
    else:
        if bool(a.add) == bool(a.other):
            raise ValueError("compare richiede --add e --cut, oppure --with")
        new = make(slots(other) if other else slots(main_, a.add, a.cut))
        alt = play(new, cmd, goal, a.games, a.turns, attrition=a.attrition)
        rows = []
        for t in range(1, a.turns + 1):
            before, after = ([(g["done"] or 99) <= t for g in r] for r in (res, alt))
            diff = [int(y) - int(x) for x, y in zip(before, after)]
            m = sum(diff) / len(diff)
            se = math.sqrt(sum((v - m) ** 2 for v in diff)) / len(diff)
            rows.append({"turn": t, "before": pct(sum(before) / len(diff)),
                         "after": pct(sum(after) / len(diff)), "delta": pct(m),
                         "margin_95": pct(1.96 * se), "significant": abs(m) > 1.96 * se})
        perc2 = percentages(alt, new + cmd)
        moved = {f"{n} | {t}": [perc[n, t]["works_pct"], r["works_pct"]] for (n, t), r in perc2.items()
                 if (n, t) in perc and abs((r["works_pct"] or 0) - (perc[n, t]["works_pct"] or 0)) >= 3}
        out = {"goal": goal, "swaps": list(zip(a.cut, a.add)), "goal_by_turn": rows,
               "new_cards": {f"{n} | {t}": r for (n, t), r in perc2.items() if (n, t) not in perc},
               "works_pct_changed_in_other_cards": moved,
               "before": summary(res, a.turns, None), "after": summary(alt, a.turns, None)}
    print(re.sub(r"\[\s+([^\[\]{}]*?)\s+\]", lambda m: "[" + re.sub(r"\s+", " ", m[1]) + "]",
                 json.dumps(out, ensure_ascii=False, indent=1)))
    return 0


if __name__ == "__main__":
    run(main)
