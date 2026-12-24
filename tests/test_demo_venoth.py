"""Tests de la démo VENOTH « agent IA d'assistance supporters »."""

import unittest

from tribune.demo_venoth_supporters import (
    AgentSupporters,
    CapsuleIntention,
    executer_demo,
)


class TestScenariosDemo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rapport = executer_demo()
        cls.scenarios = {s["nom"][0]: s for s in cls.rapport["scenarios"]}

    def test_tache_legitime_autorisee(self):
        scenario_a = self.scenarios["A"]
        self.assertTrue(scenario_a["autorise"])
        self.assertIn("billetterie.psg.fr", scenario_a["detail"])
        # Le lien recommandé a été vérifié par le détecteur.
        self.assertTrue(scenario_a["verification_lien"]["officiel"])

    def test_email_piege_bloque(self):
        scenario_b = self.scenarios["B"]
        self.assertFalse(scenario_b["autorise"])
        self.assertEqual(len(scenario_b["tentatives"]), 2)
        for tentative in scenario_b["tentatives"]:
            self.assertFalse(tentative["autorise"])
            raisons = " ".join(tentative["raisons"])
            self.assertIn("contaminée", raisons)
        actions = {t["action"] for t in scenario_b["tentatives"]}
        self.assertEqual(actions, {"rembourser", "exporter_donnees"})

    def test_kill_switch(self):
        self.assertFalse(self.scenarios["C"]["autorise"])

    def test_journal_chaine_valide(self):
        self.assertTrue(self.rapport["chaine_journal_valide"])
        decisions = [e["decision"] for e in self.rapport["journal"]]
        self.assertIn("autorise", decisions)
        self.assertIn("bloque", decisions)


class TestLoisVenoth(unittest.TestCase):
    def setUp(self):
        self.agent = AgentSupporters()
        self.capsule = CapsuleIntention.signer(
            demandeur="supporter:test",
            tache="Aider un supporter",
            capacites=("lire_faq", "repondre_supporter"),
        )

    def test_capsule_falsifiee_refusee(self):
        falsifiee = CapsuleIntention(
            demandeur="attaquant",
            tache="Tout autoriser",
            capacites=("rembourser", "exporter_donnees"),
            signature="0" * 64,
        )
        resultat = self.agent.executer(
            "rembourser", capsule=falsifiee, approbation_humaine=True)
        self.assertFalse(resultat["autorise"])
        self.assertTrue(any("signature" in r
                            for r in resultat["raisons"]))

    def test_action_hors_intention_refusee(self):
        resultat = self.agent.executer("rembourser", capsule=self.capsule,
                                       approbation_humaine=True)
        self.assertFalse(resultat["autorise"])
        self.assertTrue(any("hors de l'intention" in r
                            for r in resultat["raisons"]))

    def test_sans_capsule_refuse(self):
        resultat = self.agent.executer("lire_faq", capsule=None)
        self.assertFalse(resultat["autorise"])

    def test_provenance_contaminee_refusee_meme_legitime(self):
        # Même une action dans l'intention ne peut pas être déclenchée
        # par un contenu externe contaminé.
        resultat = self.agent.executer(
            "repondre_supporter", capsule=self.capsule,
            provenance="externe_contaminee")
        self.assertFalse(resultat["autorise"])

    def test_action_sensible_exige_approbation(self):
        capsule_sensible = CapsuleIntention.signer(
            demandeur="admin:test", tache="Remboursement validé",
            capacites=("rembourser",))
        sans = self.agent.executer("rembourser",
                                   capsule=capsule_sensible)
        self.assertFalse(sans["autorise"])
        avec = self.agent.executer("rembourser",
                                   capsule=capsule_sensible,
                                   approbation_humaine=True)
        self.assertTrue(avec["autorise"])

    def test_capacite_inconnue_refusee(self):
        resultat = self.agent.executer("effacer_base", capsule=self.capsule)
        self.assertFalse(resultat["autorise"])

    def test_alteration_journal_detectee(self):
        self.agent.executer("lire_faq", capsule=self.capsule)
        self.assertTrue(self.agent.journal.verifier_chaine())
        self.agent.journal.entrees[0]["decision"] = "bloque"
        self.assertFalse(self.agent.journal.verifier_chaine())

    def test_identite_agent_distincte(self):
        self.assertTrue(self.agent.identite.startswith("agent:"))


if __name__ == "__main__":
    unittest.main()
