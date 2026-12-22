import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import deck
import report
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


class Sideboard(unittest.TestCase):
    def test_non_conta_ma_resta(self):
        from decklist import parse_all
        c, m, side = parse_all("Commander\n1 A\n\nDeck\n1 B\n\nSideboard\n1 Pathbreaker Ibex\n\nTokens\n1 Zombie")
        self.assertEqual((c, m, side), (["A"], {"B": 1}, {"Pathbreaker Ibex": 1}))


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


class Report(unittest.TestCase):
    CAT = "Perché questo numero: x\nVerifica: x\nAlternative scartate: x\nConfidenza: x\n"
    LOG = "## Diario\n" + "".join(f"### {i}. {p}\nok\n" for i, p in enumerate(
        ("Input", "Regole", "Diagnosi", "Ricerca", "Scelta", "Critica", "Verifica finale"), 1))

    def rules(self, value="1", state="adattata", cards="Oko, Thief of Crowns"):
        return "## Regole\n" + "".join(f"### {i}\nValore: {value}\nStato: {state}\nMotivo: x\nCarte: {cards}\n"
                                       for i in report.rule_ids())

    def text(self, cards="6 Forest; Oko, Thief of Crowns", n=7, cat=CAT):
        return f"{self.LOG}\n{self.rules()}\n## Ragionamento per categoria\n### Tutto ({n})\nCarte: {cards}\n{cat}"

    def test_completo(self):
        self.assertEqual(report.check(self.text(), {"Forest": 6, "Oko, Thief of Crowns": 1}), [])

    def test_regole(self):
        deck_ = {"Forest": 6, "Oko, Thief of Crowns": 1}
        self.assertIn("pesca", report.rule_ids())
        self.assertEqual(report.check_rules(self.rules(), deck_), [])
        self.assertEqual(report.check_rules(self.rules("-", "sospesa", ""), deck_), [])
        for bad in (self.rules("8-9"), self.rules(state="da chiedere"), self.rules(state="boh"),
                    self.rules("2", cards="Oko, Thief of Crowns; Sol Ring"), "## Regole\n### pesca\nStato: sospesa\n"):
            self.assertTrue(report.check_rules(bad, deck_))

    def test_mancanze(self):
        deck_ = {"Forest": 6, "Oko, Thief of Crowns": 1}
        for t in (self.text("6 Forest", 6), self.text(n=8), self.text(cat="Verifica: x\n"),
                  self.text("6 Forest; Oko, Thief of Crowns; Sol Ring", 8),
                  self.text().replace("### 6. Critica\nok\n", ""), self.LOG):
            self.assertTrue(report.check(t, deck_))


class Prove(unittest.TestCase):
    def test_prova_scade_se_cambia_la_lista(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".json") as f:
            f.write("{}")
            f.flush()
            fp = " ".join(f"{k}={v}" for k, v in report.fingerprints(["A"], {"B": 1}, f.name).items())
            t = "## Prove\n" + "".join(f"### {n}\nAutore: {a}\nFile: {f.name}\nImpronta: {fp}\n"
                                       for n, (a, _) in report.PROOFS.items())
            self.assertEqual(report.check_proofs(t, ["A"], {"B": 1}), [])
            self.assertEqual(len(report.check_proofs(t, ["A"], {"C": 1})), 2)  # misura e critica
            self.assertTrue(report.check_proofs(t.replace("mtg-scryfall", "mtg-supervisor"), ["A"], {"B": 1}))
            f.write(" ")
            f.flush()
            self.assertEqual(len(report.check_proofs(t, ["A"], {"B": 1})), 2)  # tag e misura
        self.assertEqual(len(report.check_proofs("", ["A"], {"B": 1})), 3)

    def test_decide_l_utente(self):
        t = "## Scelte dell'utente\n### Tenere X\nParere contrario: mtg-math, -4 punti\nDecisione: {}\n"
        self.assertEqual(report.check_choices(t.format("resta")), [])
        self.assertTrue(report.check_choices(t.format("in attesa")))
        self.assertTrue(report.check_choices(t.format("resta").replace("mtg-math, -4 punti", "")))


if __name__ == "__main__":
    unittest.main()
