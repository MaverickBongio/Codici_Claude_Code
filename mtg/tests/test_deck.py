import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import deck
from decklist import norm, parse


def card(name, ident="", type_line="Creature", oracle="", legal="legal", **kw):
    return {"name": name, "color_identity": list(ident), "type_line": type_line,
            "oracle_text": oracle, "legalities": {"commander": legal}, "cmc": 2, **kw}


class Parse(unittest.TestCase):
    def test_formati(self):
        c, m = parse("Commander (1)\n1 Atraxa, Praetors' Voice (C16) 28 *F*\n\n// Creatures (2)\n"
                     "1x Birds of Paradise [Ramp] #dork\nSol Ring\n2 Forest (UNF) 239\n"
                     "SB: 1 Duress\nSIDEBOARD:\n1 Negate")
        self.assertEqual(c, ["Atraxa, Praetors' Voice"])
        self.assertEqual(m, {"Birds of Paradise": 1, "Sol Ring": 1, "Forest": 2})

    def test_marker(self):
        c, m = parse("1x Krenko, Mob Boss (ddt) 52 [Commander{top}]\n1 Fire // Ice\n1x Opt [Maybeboard]")
        self.assertEqual((c, m), (["Krenko, Mob Boss"], {"Fire // Ice": 1}))
        self.assertEqual(norm("Fire // Ice"), "fire")


class Validate(unittest.TestCase):
    def setUp(self):
        cs = [card("Boss", "R"), card("Mountain", "R", "Basic Land — Mountain"),
              card("Opt", "U"), card("Goblin", "R"), card("Banned", "", legal="banned"),
              card("Nazgul", "R", oracle="A deck can have up to nine cards named Nazgul.")]
        self.cards = {norm(c["name"]): c for c in cs}

    def test_ok(self):
        self.assertEqual(deck.validate(["Boss"], {"Mountain": 89, "Goblin": 1, "Nazgul": 9}, self.cards, []), [])

    def test_errori(self):
        e = " ".join(deck.validate(["Boss"], {"Mountain": 90, "Goblin": 2, "Opt": 1, "Banned": 1,
                                              "Boss": 1, "Nazgul": 10}, self.cards, ["Finta"]))
        for s in ("Finta", "non 100", "Opt: fuori", "Goblin: 2", "Banned: non legale", "Boss: 2", "Nazgul: 10"):
            self.assertIn(s, e)

    def test_swap(self):
        new, e = deck.apply_swaps(["Boss"], {"Mountain": 98, "Goblin": 1}, ["Nazgul"], ["goblin"])
        self.assertEqual((new, e), ({"Mountain": 98, "Nazgul": 1}, []))
        _, e = deck.apply_swaps(["Boss"], {"Goblin": 1}, [], ["Boss", "Opt", "Goblin", "Goblin"])
        self.assertEqual(len(e), 3)


class NomiFusi(unittest.TestCase):
    def test_carta_omonima_di_un_retro(self):
        import scryfall
        from unittest import mock
        dfc = {"name": "Grave Researcher // Reanimate", "prices": {"eur": "1"}}
        solo = {"name": "Reanimate", "prices": {"eur": "2"}}

        def finto(url, body=None):
            ids = [i["name"] for i in body["identifiers"]]
            if "Grave Researcher" in ids:
                return {"data": [dfc]}
            return {"data": [solo] if ids == ["Reanimate"] else []}
        with mock.patch.object(scryfall, "get_json", finto):
            found, missing = scryfall.collection([dfc["name"], "Reanimate", "Inesistente"])
        self.assertEqual(found["reanimate"]["name"], "Reanimate")
        self.assertEqual(missing, ["Inesistente"])


if __name__ == "__main__":
    unittest.main()
