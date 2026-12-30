import sys
import unittest
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sim
import tags

W, U, G = sim.BIT["W"], sim.BIT["U"], sim.BIT["G"]


def tag(opp=100, when="any", **needs):
    return sim.compile_tag({"needs": {k.replace("_", ":", 1): n for k, n in needs.items()},
                            "opp": opp, "when": when})


def spell(name="x", mv=0, tags_=None, groups=("creature",), **kw):
    return {"name": name, "tags": tags_ or {}, "land": False, "generic": mv, "pips": [], "mv": mv,
            "mana": 0, "cards": 0, "cards_turn": 0, "src": G, "prio": 4, "groups": set(groups) | {"any"},
            "makes": {}, "mill": 0, "mill_turn": 0, "sac": False, "replay": [], "hits": [], "reanimate": 0, "bury": 0,
            "overrun": 0, "discard": 0, "infect": False, "palantir": False, "fling": False, "grave_power": False, "haste": False, "cumulative": False, "sacrifice": 0, "mill_cost": None, "dork": False, "locked": False, "double": False,
            "x_drain": False, "overrun_attack": False, "loot": 0, "outlet": 0, "power": 0, "threat": 0, "rate": 0.4, "stays": "sorcery" not in groups, "tapped": False, **kw}


def land(src=G, tapped=False):
    return {**spell("land", groups=("land",)), "land": True, "src": src, "tapped": tapped}


def at_least_one(k, seen, n=99):
    return 100 * (1 - comb(n - k, seen) / comb(n, seen))


class Mana(unittest.TestCase):
    def test_costi(self):
        self.assertEqual(sim.parse_cost("{2}{W/U}{G}"), (2, [W | U, G]))
        self.assertEqual(sim.parse_cost("{X}{G/P}{G} // {5}"), (0, [G]))

    def test_pagamento_colori(self):
        self.assertIsNone(sim.pay([G, G], 0, [W]))
        self.assertEqual(sim.pay([W | U, W], 0, [W, U]), [])  # la terra doppia deve fare U
        self.assertEqual(len(sim.pay([G, G, G], 1, [G])), 1)

    def test_terre_tappate(self):
        for text, want in [("This land enters tapped.\n{T}: Add {G}.", True),
                           ("Temple Garden enters tapped unless you control a Plains.", False),
                           ("As this land enters, you may pay 2 life. If you don't, it enters tapped.", False),
                           ("{T}: Add {G}.", False)]:
            self.assertEqual(sim.enters_tapped(text), want, text)


class Formule(unittest.TestCase):
    """Il simulatore deve ritrovare i valori esatti dell'ipergeometrica."""

    def curva(self, deck, goal=None, scale=1.0):
        res = sim.play(deck, [], goal or {"a": 1}, 8000, 5, scale, mulligan=False)
        return sim.goal_curve(res, 5)

    def test_gratis(self):
        c = self.curva([spell(tags_={"a": tag()}) for _ in range(10)] + [land()] * 89)
        for t in (1, 3, 5):
            self.assertAlmostEqual(c[t - 1], at_least_one(10, 7 + t), delta=2)

    def test_percentuale(self):
        deck = [spell(tags_={"a": tag(50)})] + [land()] * 98
        self.assertAlmostEqual(self.curva(deck)[4], 0.5 * at_least_one(1, 12), delta=1.2)

    def test_mana_e_colore(self):
        costa3 = [spell(mv=3, tags_={"a": tag()}) for _ in range(20)] + [land()] * 79
        c = self.curva(costa3)
        self.assertEqual(c[1], 0)
        self.assertGreater(c[2], 80)
        blu = [spell(mv=1, generic=0, pips=[U], tags_={"a": tag()}) for _ in range(20)] + [land()] * 79
        self.assertEqual(self.curva(blu)[4], 0)

    def test_ramp_accelera(self):
        alto = [spell(mv=4, tags_={"a": tag()}) for _ in range(30)]
        senza = alto + [spell(mv=2) for _ in range(20)] + [land()] * 49
        con = alto + [spell(mv=2, tags_={"ramp": tag()}, mana=1, prio=0) for _ in range(20)] + [land()] * 49
        self.assertGreater(self.curva(con)[2], self.curva(senza)[2] + 20)


class Condizioni(unittest.TestCase):
    """La percentuale di una carta deve dipendere dal resto della lista."""

    def works(self, card, others, turns=5):
        deck = [card] + others + [land()] * (98 - len(others))
        res = sim.play(deck, [], {"a": 1}, 6000, turns, mulligan=False)
        return sim.percentages(res, deck)[card["name"], "a"]["works_pct"]

    def test_cresce_con_i_supporti(self):
        c = spell("c", tags_={"a": tag(play_creature=1)}, groups=("sorcery",))
        v = [self.works(c, [spell("y") for _ in range(k)]) for k in (0, 5, 20, 40)]
        self.assertEqual(v[0], 0)
        self.assertTrue(v[0] < v[1] < v[2] < v[3], v)
        # valore esatto: almeno 1 delle 5 creature tra le altre 11 carte viste (la carta è già pescata)
        self.assertAlmostEqual(v[1], at_least_one(5, 11, 98), delta=5)

    def test_non_conta_se_stessa(self):
        self.assertEqual(self.works(spell("c", tags_={"a": tag(play_creature=1)}), []), 0)

    def test_etb_e_pedine(self):
        # con 'cast' serve la creatura già in gioco; 'any' può aspettarla
        others = [spell("y", mv=3) for _ in range(20)]
        etb = self.works(spell("c", tags_={"a": tag(when="cast", play_creature=1)}), others)
        wait = self.works(spell("c", tags_={"a": tag(play_creature=1)}), others)
        self.assertLess(etb, wait)
        makers = [spell("m", groups=("enchantment",), makes={"creature": 1}) for _ in range(30)]
        self.assertGreater(self.works(spell("c", tags_={"a": tag(play_creature=1)}), makers), 90)

    def test_cimitero_e_mana(self):
        c = spell("c", tags_={"a": tag(graveyard_any=3)}, groups=("sorcery",))
        self.assertEqual(self.works(c, []), 0)
        self.assertGreater(self.works(c, [spell("m", mill=3) for _ in range(30)]), 90)
        self.assertEqual(self.works(spell("c", tags_={"a": tag(mana=6)}), []), 0)
        self.assertGreater(self.works(spell("c", tags_={"a": tag(mana=5)}), []), 90)

    def test_turno_dopo(self):
        deck = [spell(tags_={"a": tag(when="next_turn")})] * 99
        self.assertEqual(sim.goal_curve(sim.play(deck, [], {"a": 1}, 50, 2, mulligan=False), 2), [0, 100])


class Cimitero(unittest.TestCase):
    def media(self, deck, turns=5, tag_="a"):
        res = sim.play(deck, [], {"a": 1}, 1500, turns, mulligan=False)
        return sum(g["used"][-1].get(tag_, 0) for g in res) / len(res)

    def test_replay(self):
        """Con il motore in gioco una carta che si sacrifica si riusa ogni turno."""
        frog = [spell("frog", tags_={"a": tag()}, sac=True)] * 40
        motore = spell("m", groups=("enchantment",), replay=["creature"], prio=0)
        senza = self.media(frog + [land()] * 59)
        con = self.media(frog + [motore] * 20 + [land()] * 39)
        self.assertGreater(con, senza + 2)
        solo_mano = [spell("frog", tags_={"a": tag()})] * 40
        self.assertAlmostEqual(self.media(solo_mano + [motore] * 20 + [land()] * 39), senza, delta=.3)

    def test_sacrificio_con_due_compiti(self):
        due = spell("n", tags_={t: tag(when="next_turn") for t in "ab"}, sac=True)
        deck = [due] * 40 + [land()] * 59
        self.assertAlmostEqual(self.media(deck, tag_="a"), self.media(deck, tag_="b"))

    def test_ultimo_turno_escluso(self):
        dork = spell("d", tags_={"a": tag(when="next_turn")})
        deck = [dork] + [land()] * 98
        res = sim.play(deck, [], {"a": 1}, 3000, 5, mulligan=False)
        self.assertEqual(sim.percentages(res, deck)["d", "a"]["works_pct"], 100)

    def test_eventi_solo_dopo(self):
        """fill/left contano solo ciò che accade dopo l'ingresso."""
        pay = lambda z: spell("p", groups=("enchantment",), tags_={"a": tag(**{z: 1})})
        self.assertEqual(self.media([pay("fill_any")] * 40 + [land()] * 59), 0)
        self.assertEqual(self.media([pay("left_any")] * 40 + [spell("m", mill=2)] * 20 + [land()] * 39), 0)
        self.assertGreater(self.media([pay("fill_any")] * 40 + [spell("m", mill_turn=1)] * 30 + [land()] * 29), 2)


class Danno(unittest.TestCase):
    def danni(self, deck, turns=3):
        res = sim.play(deck, [], {"a": 1}, 300, turns, mulligan=False)
        return [sum(g["dealt"][t] for g in res) / len(res) for t in range(turns)]

    def test_attacco_dal_turno_dopo(self):
        d = self.danni([spell("x", mv=1, power=10)] * 50 + [land()] * 49)
        self.assertEqual(d[0], 0)
        self.assertGreater(d[1], 3)
        self.assertLessEqual(d[1], 4.0001)

    def test_drain(self):
        c = spell("g", mv=1, groups=("creature",), hits=[{"on": "cast", "drain": 2}])
        d = self.danni([c] * 60 + [land()] * 39, 1)
        self.assertAlmostEqual(d[0], 6, delta=.3)

    def test_eventi_per_gruppo_o_per_carta(self):
        def con(each):
            p = spell("p", groups=("enchantment",), hits=[{"on": "fill:creature", "drain": 1, "each": each}], prio=0)
            m = spell("m", mv=1, groups=("sorcery",), mill=3)
            return self.danni([p] * 1 + [m] * 40 + [spell("c", mv=9)] * 38 + [land()] * 20)[-1]
        self.assertGreater(con(True), con(False) * 1.2)

    def test_rianimare(self):
        big = spell("big", mv=9, power=10, threat=10)
        r = spell("r", mv=1, groups=("sorcery",), reanimate=1)
        b = spell("b", mv=1, groups=("sorcery",), bury=1, prio=0)
        resto = [big] * 5 + [land()] * 44
        self.assertGreater(self.danni([r] * 25 + [b] * 25 + resto)[2], self.danni([r] * 50 + resto)[2] + 1)
        self.assertEqual(self.danni([r] * 50 + resto)[2], 0)


    def test_scarto_abilita_la_rianimazione(self):
        big = spell("big", mv=9, power=10, threat=10)
        r = spell("r", mv=1, groups=("sorcery",), reanimate=1, prio=2)
        resto = [big] * 15 + [r] * 20 + [land()] * 39
        nulla = self.danni([spell("n", mv=1)] * 25 + resto)[2]
        self.assertEqual(nulla, 0)
        for extra in ({"outlet": 9}, {"discard": 2}, {"loot": 1}):
            d = self.danni([spell("o", mv=1, prio=1, **extra)] * 25 + resto, 4)
            self.assertGreater(d[3], 1, extra)

    def test_lo_scarto_libero_tiene_le_carte_lanciabili(self):
        res = sim.play([spell("o", mv=1, prio=1, outlet=9)] * 40 + [land()] * 59, [], {"a": 1}, 50, 3,
                       mulligan=False)
        base = sim.play([spell("o", mv=1, prio=1)] * 40 + [land()] * 59, [], {"a": 1}, 50, 3, mulligan=False)
        self.assertEqual([g["stuck"] for g in res], [g["stuck"] for g in base])


    def test_rianimata_tappata_non_attacca(self):
        big = spell("big", mv=9, power=10, threat=10)
        b = spell("b", mv=1, groups=("sorcery",), bury=1, prio=0)
        def con(locked):
            r = spell("r", mv=1, groups=("enchantment",), reanimate=1, locked=locked)
            return self.danni([r] * 25 + [b] * 25 + [big] * 5 + [land()] * 44)[2]
        self.assertGreater(con(False), 1)
        self.assertEqual(con(True), 0)

    def test_lancio_di_jarad(self):
        def con(fling):
            j = spell("j", mv=1, fling=fling, prio=0)
            big = spell("big", mv=1, power=10, threat=10, rate=0)
            r = sim.play([j] * 25 + [big] * 25 + [land(src=sim.mask("BG"))] * 49, [], {"a": 1}, 300, 5, mulligan=False)
            return sum(g["dealt"][-1] for g in r) / 300
        self.assertGreater(con(True), con(False) + 20)

    def test_palantir(self):
        p = spell("p", mv=1, groups=("artifact",), palantir=True)
        d = self.danni([p] + [p] * 40 + [spell("x", mv=6)] * 29 + [land()] * 29, 4)
        self.assertGreater(d[3], 2)

    def test_chiusure(self):
        def con(turns=4, **kw):
            c = spell("x", mv=1, groups=("enchantment",), **kw)
            return self.danni([c] + [spell("t", mv=1, groups=("artifact",), hits=[
                {"on": "cast", "tokens": 2, "kind": "zombie"}])] * 60 + [land()] * 38, turns)[-1]
        base = con()
        self.assertGreater(con(double=True), base)
        self.assertGreater(con(overrun="power", overrun_attack=False), base)
        self.assertGreater(con(hits=[{"on": "upkeep", "drain": "kind:zombie"}]), base)

    def test_mantenimento_dal_turno_dopo(self):
        c = spell("u", mv=1, hits=[{"on": "upkeep", "drain": 1}])
        d = self.danni([c] * 60 + [land()] * 39, 2)
        self.assertEqual(d[0], 0)
        self.assertGreater(d[1], 2)

    def test_x_usa_tutto_il_mana(self):
        c = spell("x", mv=2, groups=("sorcery",), x_drain=True)
        d = self.danni([c] * 40 + [land()] * 59, 8)
        self.assertEqual(d[6], 0)
        self.assertGreater(d[7], 10)


class Tag(unittest.TestCase):
    def test_errori(self):
        T = {}
        bad = {"plan_tags": {"poison": ""}, "groups": {"toxic": "kw:toxic"}, "cards": {
            "A": {"tags": {"poison": {"needs": [{"play:toxic": 1}, {"used:poison": 1, "mana": 4}]}}, "why": "x"},
            "B": {"tags": {"boh": T}, "why": "x"}, "C": {"tags": {"ramp": 80}, "why": "x"},
            "D": {"tags": {}, "mana": 1, "why": "x"}, "E": {"tags": T},
            "F": {"tags": {"draw": {"needs": {"play:goblin": 1}}}, "why": "x"}}}
        e = " ".join(tags.problems(bad))
        self.assertNotIn("A:", e)
        for s in ("B: tag", "C: ramp", "D: ha mana", "E: manca", "F: draw: condizione sconosciuta"):
            self.assertIn(s, e)

    def test_scambi_stessa_posizione(self):
        self.assertEqual(sim.slots({"A": 1, "B": 2}, ["C"], ["b"]), ["A", "C", "B"])


class Eventi(unittest.TestCase):
    """Una partita costruita a mano: si controlla l'effetto di un singolo evento."""

    def partita(self, *cards):
        g = sim.Game(1, list(cards) + [land()] * 20, [spell("cmd", mv=6, power=6)], {}, 1.0, False)
        for i in range(len(cards)):  # tutte nel grimorio, in fondo
            if i in g.hand:
                g.hand.remove(i)
                g.lib.insert(0, i)
                g.move(i, "library")
        g.turn, g.start = 5, 0.0
        return g

    def metti(self, g, i, zona):
        g.lib.remove(i)
        g.move(i, "hand")
        if zona == "play":
            g.resolve(i)
        else:
            g.bin([i], milled=False)

    def big(self, **kw):
        return spell("big", mv=7, power=6, threat=6, **kw)

    def test_uscite_simultanee_un_solo_innesco(self):
        una = spell("una", hits=[{"on": "left:any", "tokens": 2}])
        ogni = spell("ogni", hits=[{"on": "left:creature", "drain": 1, "each": True}])
        g = self.partita(una, ogni, self.big(), self.big(), self.big())
        for i in (0, 1):
            self.metti(g, i, "play")
        for i in (2, 3, 4):
            self.metti(g, i, "graveyard")
        g.reanimate(99)
        self.assertEqual((len(g.tokens), g.damage), (1, 9))

    def test_sacrificio_obbligatorio(self):
        vict = spell("v", groups=("sorcery",), reanimate=2, sacrifice=1)
        g = self.partita(vict, self.big(), spell("agnello", mv=1, power=1, threat=1), self.big())
        self.metti(g, 1, "graveyard")
        self.metti(g, 2, "play")
        self.assertFalse(g.ready(0))  # un solo bersaglio
        self.metti(g, 3, "graveyard")
        self.assertTrue(g.ready(0))
        self.metti(g, 0, "play")
        self.assertEqual((g.where[1], g.where[2]), ("play", "graveyard"))

    def test_sacrifica_tutto(self):
        living = spell("l", groups=("sorcery",), reanimate=99, sacrifice="all")
        dork = spell("dork", mana=1, dork=True, power=1, threat=1, tags_={"ramp": tag()})
        g = self.partita(living, self.big(), dork)
        self.metti(g, 1, "graveyard")
        self.metti(g, 2, "play")
        self.assertEqual(len(g.new_rocks), 1)
        cmd = g.size
        g.take(cmd)
        g.resolve(cmd)
        self.metti(g, 0, "play")
        self.assertEqual((g.where[1], g.where[2], g.command, g.new_rocks), ("play", "graveyard", [cmd], []))
        self.assertEqual(g.casts, 1)
        g.take(cmd)
        g.resolve(cmd)  # rilanciato
        self.assertEqual((g.where[cmd], g.casts), ("play", 2))

    def test_sepolte_e_scartate_innescano(self):
        konrad = spell("k", hits=[{"on": "fill:creature", "drain": 1, "each": True}])
        sidisi = spell("s", hits=[{"on": "milled:creature", "tokens": 2}])
        g = self.partita(konrad, sidisi, spell("b", groups=("sorcery",), bury=2), self.big(), self.big(), self.big())
        for i in (0, 1, 2):
            self.metti(g, i, "play")
        self.assertEqual((g.damage, len(g.tokens)), (6, 1))
        last = next(i for i in (3, 4, 5) if i in g.lib)
        self.metti(g, last, "graveyard")  # dalla mano: Konrad sì, Sidisi no
        self.assertEqual((g.damage, len(g.tokens)), (9, 1))

    def test_macina_entrando_vede_se_stessa_in_gioco(self):
        g = self.partita(spell("s", mill=3, hits=[{"on": "milled:any", "tokens": 2}]))
        self.metti(g, 0, "play")
        self.assertEqual(len(g.tokens), 1)
        self.assertEqual(g.zones["play"]["creature"], 2)

    def test_rapidita_e_attacco(self):
        for haste, want in ((False, 0), (True, 2.4)):
            g = self.partita(self.big(haste=haste))
            self.metti(g, 0, "play")
            g.combat()
            self.assertAlmostEqual(g.damage, want)

    def test_attacco_macina_e_riporta_una_terra(self):
        g = self.partita(spell("t", power=4, hits=[{"on": "attack", "mill": 3, "land": 1}]))
        self.metti(g, 0, "play")
        g.turn += 1
        g.combat()
        self.assertEqual((len(g.lands), len(g.grave)), (1, 2))

    def test_forza_dal_cimitero(self):
        g = self.partita(spell("j", power=2, grave_power="creature"), self.big())
        self.metti(g, 0, "play")
        self.metti(g, 1, "graveyard")
        self.assertEqual(g.pw(0), 3)

    def test_esilio_e_sacrificio_facoltativi(self):
        esilia = spell("e", hits=[{"on": "cast", "exile": "creature", "drain": 1}])
        braids = spell("b", threat=9, hits=[{"on": "turn", "sacrifice": True, "drain": 1, "draw": 1}])
        g = self.partita(esilia, braids, self.big())
        self.metti(g, 0, "play")
        self.assertEqual(g.damage, 0)  # cimitero vuoto
        self.metti(g, 1, "play")
        g.combat()
        self.assertEqual(g.damage, 0)  # niente da sacrificare
        g.tokens.append((2, 5))
        hand = len(g.hand)
        g.combat()
        self.assertEqual((g.damage, len(g.tokens), len(g.hand)), (3, 0, hand + 1))

    def test_condizione_sull_innesco(self):
        g = self.partita(spell("p", hits=[{"on": "upkeep", "reanimate": 1, "if": {"graveyard:creature": 2}}]),
                         self.big(), self.big())
        self.metti(g, 0, "play")
        for i, want in ((1, "graveyard"), (2, "play")):
            self.metti(g, i, "graveyard")
            g.upkeep()
            self.assertEqual("play" if "play" in (g.where[1], g.where[2]) else "graveyard", want)

    def test_morti_e_terre(self):
        g = self.partita(spell("m", mv=9, hits=[{"on": "dies:creature", "drain": 1}]), spell("c", power=1, threat=1),
                         spell("f", hits=[{"on": "landfall", "tokens": 2, "if": {"play:land": 1}}]))
        for i in (0, 1, 2):
            self.metti(g, i, "play")
        g.leave(1)
        g.tokens.append((2, 1))
        g.sacrifice("token")
        self.assertEqual(g.damage, 6)
        g.hand = [i for i in g.lib if g.cards[i]["land"]][:1]
        g.play_land(0)
        self.assertEqual(len(g.tokens), 1)

    def test_mantenimento_cumulativo(self):
        g = self.partita(spell("r", cumulative=True, cards_turn=1, tags_={"draw": tag()}))
        self.metti(g, 0, "play")
        left = [len(g.cumulative([G] * 5)) for _ in range(3)]
        self.assertEqual((left, g.where[0], g.per_turn), ([4, 3, 5], "graveyard", 0))

    def test_macina_a_pagamento(self):
        def macinate(cost):
            m = spell("m", mill_cost=cost, tags_={"a": tag(fill_any=3)})
            return sim.goal_curve(sim.play([m] * 40 + [land()] * 59, [], {"a": 1}, 300, 5, mulligan=False), 5)[4]
        self.assertEqual(macinate(None), 0)
        self.assertGreater(macinate((1, [G])), 50)


def toxic(name="x", mv=0, **kw):
    """Carta con tutti i campi del modello del veleno."""
    base = {k: 0 for k in sim.POISON_NUMBERS}
    return spell(name, mv, **{**base, "infectious": False, "toxic": 0, "haste_all": False, "act": None,
                              "tough": 1, **kw})


class Veleno(unittest.TestCase):
    def partita(self, *cards, attrition=0.0):
        g = sim.Game(1, [*cards, *[toxic("riempitivo", mv=9)] * 30], [], {}, 1.0, False, attrition)
        g.turn = 5
        return g

    def metti(self, g, i, since=1):
        if i in g.hand:
            g.hand.remove(i)
        g.move(i, "play")
        g.since[i] = since
        if g.cards[i]["power"] or g.cards[i]["infectious"]:
            g.board[i] = since

    def attacca(self, *cards, **kw):
        g = self.partita(*cards, **kw)
        for i in range(len(cards)):
            self.metti(g, i)
        g.start = 0
        g.combat()
        return g

    infect = staticmethod(lambda **kw: toxic("i", power=1, infectious=True, rate=0, **kw))

    def test_ping_avvelena_solo_con_infect(self):
        ingris = toxic("ingris", ping=1)
        g = self.attacca(ingris, self.infect())
        self.assertEqual((g.tox, g.damage), ([1, 1, 1], 0))  # bloccata, ma tutti prendono 1
        g = self.attacca(ingris, toxic("c", power=2, rate=0))
        self.assertEqual((g.tox, g.damage), ([0, 0, 0], 3))
        self.assertEqual(self.attacca(self.infect()).tox, [0, 0, 0])

    def test_amplificatori(self):
        ingris = toxic("ingris", ping=1)
        self.assertEqual(self.attacca(ingris, self.infect(), toxic(amp=1)).tox, [2] * 3)
        self.assertEqual(self.attacca(ingris, self.infect(), toxic(amp=1), toxic(mult=2)).tox, [4] * 3)
        self.assertEqual(self.attacca(ingris, self.infect(), toxic(ping_x=2)).tox, [2] * 3)
        self.assertEqual(self.attacca(ingris, self.infect(), toxic(extra_combat_turn=1)).tox, [2] * 3)

    def test_danno_da_combattimento(self):
        g = self.attacca(toxic("i", power=3, infectious=True, rate=1.0))
        self.assertEqual((sorted(g.tox), g.damage), ([0, 0, 3], 0))
        g = self.attacca(toxic("i", power=3, infectious=True, rate=1.0), toxic(lord=1))
        self.assertEqual(max(g.tox), 4)
        g = self.attacca(toxic("t", power=2, toxic=1, rate=1.0))
        self.assertEqual((max(g.tox), g.damage), (1, 2))

    def test_rapidita(self):
        for extra, want in ((toxic(), 0), (toxic(haste_one=1), 1), (toxic(haste_all=True), 2)):
            g = self.partita(toxic(ping=1), extra, self.infect(), self.infect())
            for i, since in enumerate((1, 1, 5, 5)):
                self.metti(g, i, since)
            g.start = 0
            g.combat()
            self.assertEqual(g.tox, [want] * 3)

    def test_proliferare_richiede_veleno(self):
        g = self.partita(toxic(hits=[{"on": "cast", "proliferate": 2}]))
        g.tox = [0, 1, 3]
        g.hit(0, 0, g.cards[0]["hits"][0])
        self.assertEqual(g.tox, [0, 3, 5])
        g.hit(0, 1, {"on": "cast", "poison": 1})
        self.assertEqual(g.tox, [1, 4, 6])
        self.assertTrue(g.holds(1, [[("poison", "", 6)]]))
        self.assertFalse(g.holds(1, [[("poison", "", 7)]]))

    def test_attivate(self):
        g = self.partita(toxic(act={"cost": "{4}", "limit": 2, "pay": (4, []), "hit": {"proliferate": 1}}))
        self.metti(g, 0)
        self.assertEqual(len(g.activate([G] * 9)), 9)  # nessun veleno: non spende
        g.tox = [1, 1, 0]
        self.assertEqual(len(g.activate([G] * 9)), 1)
        self.assertEqual(g.tox, [3, 3, 0])

    def test_ignition_e_copie(self):
        g = self.partita(toxic(amp=1), toxic("i", power=4, infectious=True, tough=4), toxic("p", power=1))
        for i in range(3):
            self.metti(g, i)
        g.ignite()
        self.assertEqual((g.tox, list(g.board)), ([5] * 3, [1]))
        g = self.partita(toxic(ping=1), self.infect())
        for i in range(2):
            self.metti(g, i)
        g.clones, g.start = [1, 1, 1], 0
        g.combat()
        self.assertEqual((g.tox, g.clones), ([4] * 3, []))

    def test_veicolo_non_usa_chi_avvelena(self):
        ship = lambda: toxic("v", power=2, crew=2, rate=0, groups=("artifact",), hits=[{"on": "attack", "proliferate": 1}])
        for crew, want in ((toxic("c", power=2, rate=0), 3), (self.infect(), 2)):
            g = self.partita(ship(), crew)
            for i in range(2):
                self.metti(g, i)
            g.tox, g.start = [2] * 3, 0
            g.combat()
            self.assertEqual(g.tox, [want] * 3)

    def test_sneak_sacrifica_a_fine_turno(self):
        g = self.partita(toxic(ping=1), toxic("b", power=11, infectious=True, rate=0, tough=11))
        self.metti(g, 0)
        g.lib = [i for i in g.lib if i != 1]
        g.hand = [1]
        g.start = 0
        g.hit(0, "act", {"on": "act", "sneak": 1})
        g.combat()
        self.assertEqual((g.tox, g.where[1]), ([1] * 3, "graveyard"))

    def test_campi_dal_turno_dopo_e_copie(self):
        for since, want in ((5, 1), (1, 2)):
            g = self.partita(toxic(ping=1), self.infect(), toxic(ping_x=2, late=True))
            for i, s in enumerate((1, 1, since)):
                self.metti(g, i, s)
            g.start = 0
            g.combat()
            self.assertEqual(g.tox, [want] * 3)
        g = self.partita(self.infect(), toxic("L", power=9, infectious=True, groups=("creature", "legendary")))
        for i in range(2):
            self.metti(g, i)
        self.assertEqual((g.vector(), g.vector(copy=True)), (1, 0))

    def test_evasione_solo_piccole(self):
        for p, want in ((2, 2), (3, 0)):
            g = self.attacca(toxic("i", power=p, infectious=True, rate=0), toxic(evade_small=1))
            self.assertEqual(max(g.tox), want)

    def test_moltiplicatore_e_pain(self):
        g = self.attacca(toxic("i", power=3, infectious=True, rate=1.0), toxic(mult_combat=2))
        self.assertEqual(max(g.tox), 6)
        for pain, want in ((0, 0), (1, 13)):
            g = self.partita(toxic(pain=pain), self.infect(), toxic("act", selfburn=13))
            for i in range(2):
                self.metti(g, i)
            g.enter(2)
            self.assertEqual(g.tox, [want] * 3)

    def test_carta_doppia_come_terra(self):
        card = {"name": "A // B", "type_line": "Sorcery // Land", "produced_mana": ["B"], "card_faces": [
            {"oracle_text": "Draw a card.", "mana_cost": "{B}"}, {"oracle_text": "{T}: Add {B}.", "mana_cost": ""}]}
        c = sim.build(card, {"as_land": True, "tags": {"draw": {}}}, {"sorcery", "any"}, sim.BIT["B"], {})
        self.assertEqual((c["land"], c["src"], c["stays"], c["tags"]), (True, sim.BIT["B"], True, {}))
        self.assertFalse(sim.build(card, {}, {"sorcery", "any"}, sim.BIT["B"], {})["land"])

    def test_logoramento(self):
        self.assertEqual(self.attacca(self.infect(), attrition=1.0).where[0], "graveyard")
        self.assertEqual(self.attacca(self.infect()).where[0], "play")

    def test_eliminazione(self):
        """Ichor-like gratis: 10 carte da 1 veleno a testa eliminano il tavolo quando sono passate tutte."""
        deck = [toxic("v", hits=[{"on": "cast", "poison": 1}], tags_={"a": tag()})] * 40
        res = sim.play(deck, [], {"kill": 1}, 20, 5, mulligan=False)
        self.assertEqual([g["done"] for g in res], [3] * 20)  # 7 + 1 a turno: 10 carte al turno 3


if __name__ == "__main__":
    unittest.main()
