"""Tests du détecteur anti-faux billets / fausses boutiques.

Cas légitimes (domaines officiels, site neutre) et cas piégés
(typosquatting, homoglyphes, officiel en sous-domaine, textes
d'arnaque FR/EN). Aucun accès réseau : analyse purement locale.
"""

import contextlib
import io
import json
import unittest

from tribune.detecteur import analyser_url, main


class TestDomainesLegitimes(unittest.TestCase):
    def test_billetterie_officielle(self):
        r = analyser_url("https://billetterie.psg.fr")
        self.assertTrue(r.officiel)
        self.assertEqual(r.score, 0)
        self.assertEqual(r.verdict, "domaine officiel")

    def test_boutique_et_site_officiels(self):
        for url in ("https://boutique.psg.fr/maillots",
                    "https://www.psg.fr",
                    "psg.fr"):
            r = analyser_url(url)
            self.assertTrue(r.officiel, url)
            self.assertLess(r.score, 20, url)

    def test_site_neutre_sans_marque(self):
        r = analyser_url("https://www.example.com/actualites")
        self.assertFalse(r.officiel)
        self.assertLess(r.score, 20)
        self.assertEqual(r.verdict, "risque faible")

    def test_texte_neutre_sur_domaine_officiel(self):
        # Même un mot sensible sur le vrai domaine ne crée pas une alerte.
        r = analyser_url(
            "https://billetterie.psg.fr/aide",
            texte="Comment demander un remboursement de billet ?")
        self.assertTrue(r.officiel)
        self.assertLessEqual(r.score, 10)
        self.assertEqual(r.verdict, "domaine officiel")


class TestDomainesPieges(unittest.TestCase):
    def test_marque_dans_domaine_etranger_tld_risque(self):
        r = analyser_url("https://billetterie-psg.xyz")
        self.assertFalse(r.officiel)
        self.assertGreaterEqual(r.score, 50)

    def test_officiel_en_sous_domaine(self):
        r = analyser_url("https://psg.fr.billets-arnaque.com/login")
        self.assertFalse(r.officiel)
        self.assertGreaterEqual(r.score, 75)
        self.assertEqual(r.verdict, "arnaque probable")

    def test_homoglyphe_p5g(self):
        r = analyser_url("https://p5g.fr")
        self.assertFalse(r.officiel)
        self.assertGreaterEqual(r.score, 50)

    def test_typosquatting_proche(self):
        for url in ("https://psg-fr.com", "https://billetterie-psg.fr",
                    "https://boutiquepsg.com"):
            r = analyser_url(url)
            self.assertFalse(r.officiel, url)
            self.assertGreaterEqual(r.score, 35, url)

    def test_arobase_trompeuse(self):
        r = analyser_url("https://psg.fr@site-arnaque.example/login")
        self.assertEqual(r.domaine, "site-arnaque.example")
        self.assertGreaterEqual(r.score, 25)

    def test_ip_brute_et_http(self):
        r = analyser_url("http://192.0.2.10/billets")
        self.assertGreaterEqual(r.score, 40)

    def test_raccourcisseur(self):
        r = analyser_url("https://bit.ly/billets-psg-pas-cher")
        self.assertGreaterEqual(r.score, 20)


class TestSignauxTexte(unittest.TestCase):
    def test_arnaque_fr(self):
        r = analyser_url(
            "https://billets-paris-pas-cher.top",
            texte=("URGENT : places garanties -70% ! Payez par virement "
                   "et envoyez vos coordonnées bancaires. Site officiel, "
                   "cliquez ici immédiatement."))
        self.assertGreaterEqual(r.score, 75)
        self.assertEqual(r.verdict, "arnaque probable")
        self.assertTrue(any("virement" in raison
                            for raison in r.raisons))

    def test_arnaque_en(self):
        r = analyser_url(
            "https://cheap-psg-tickets.online",
            texte=("Your account will be suspended. Verify your account "
                   "and confirm your password to get your refund. "
                   "Guaranteed tickets, act now!"))
        self.assertGreaterEqual(r.score, 75)

    def test_texte_seul_sur_domaine_neutre(self):
        r = analyser_url(
            "https://example.net/page",
            texte="Envoyez votre mot de passe et votre IBAN pour le "
                  "remboursement.")
        self.assertGreaterEqual(r.score, 50)

    def test_score_borne_0_100_et_raisons(self):
        r = analyser_url(
            "http://psg.fr.arnaque-xyz.top:8080/login",
            texte=("mot de passe coordonnées bancaires virement bitcoin "
                   "urgent cliquez ici places garanties gratuit officiel "
                   "remboursement compte suspendu"))
        self.assertLessEqual(r.score, 100)
        self.assertGreater(len(r.raisons), 3)


class TestCli(unittest.TestCase):
    def test_cli_json_officiel_code_0(self):
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            code = main(["https://billetterie.psg.fr", "--json"])
        self.assertEqual(code, 0)
        donnees = json.loads(sortie.getvalue())
        self.assertTrue(donnees["officiel"])

    def test_cli_arnaque_code_1(self):
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            code = main(["https://billetterie-psg.xyz",
                         "--texte", "Places garanties, virement urgent !"])
        self.assertEqual(code, 1)
        self.assertIn("Score", sortie.getvalue())


if __name__ == "__main__":
    unittest.main()
