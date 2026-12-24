"""Détecteur anti-faux billets / fausses boutiques pour supporters.

Projet de fan non officiel, non affilié au Paris Saint-Germain.
Principe : « vérifie avant d'acheter ».

Moteur de règles heuristique (bibliothèque standard uniquement) qui
analyse une URL — et, si fourni, le texte qui l'accompagne (e-mail,
message, page) — et produit un score de risque de 0 à 100, un verdict
et les raisons détaillées, pour que le supporter comprenne *pourquoi*.

Domaines officiels de référence :
    psg.fr, billetterie.psg.fr, boutique.psg.fr
(et tout sous-domaine de psg.fr).

Signaux examinés :
- domaine officiel ou non, typosquatting (distance d'édition, marque
  « psg » / « paris saint germain » dans un domaine étranger,
  homoglyphes type p5g / psq, officiel en sous-domaine d'un autre
  domaine : psg.fr.exemple-arnaque.com) ;
- TLD risqués (.xyz, .top, .click, .tk…), adresse IP, raccourcisseur
  d'URL, HTTP sans TLS, arobase trompeuse, sous-domaines en cascade ;
- signaux textuels d'arnaque en français et en anglais (urgence,
  remboursement, coordonnées bancaires, mot de passe, prix cassés,
  places « garanties », virement/crypto…).

⚠️ Heuristique, pas une garantie : un score faible ne prouve pas qu'un
site est honnête, un score élevé ne prouve pas juridiquement une
arnaque. En cas de doute, passer par les adresses officielles tapées
à la main, jamais par un lien reçu.

Usage CLI :
    python3 -m tribune.detecteur https://billetterie.psg.fr
    python3 -m tribune.detecteur https://psg-billets-pas-cher.xyz \
        --texte "Places garanties -70%, payez par virement !"
    python3 -m tribune.detecteur <url> --json
Code de sortie : 0 si risque faible, 1 si suspect ou pire.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urlparse

__all__ = [
    "ResultatAnalyse",
    "analyser_url",
    "DOMAINES_OFFICIELS",
]

DOMAINES_OFFICIELS = ("psg.fr", "billetterie.psg.fr", "boutique.psg.fr")

# Marques dont la présence dans un domaine non officiel est suspecte.
_MARQUES = ("psg", "parissaintgermain", "paris-saint-germain",
            "saintgermain", "billetteriepsg", "boutiquepsg")

# TLD fréquemment utilisés par des sites éphémères d'arnaque.
_TLD_RISQUES = {
    "xyz", "top", "click", "online", "site", "live", "buzz", "icu",
    "monster", "zip", "mov", "tk", "ml", "ga", "cf", "gq", "work",
    "support", "shop", "store", "sale", "tickets", "fans",
}

_RACCOURCISSEURS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd",
    "buff.ly", "rebrand.ly", "cutt.ly", "shorturl.at",
}

# Signaux textuels : (motif regex, points, raison affichée).
# FR + EN, insensible à la casse et aux accents (texte normalisé).
_SIGNAUX_TEXTE = [
    (r"coordonnees bancaires|numero de carte|code secret|cvv|iban",
     25, "demande de coordonnées bancaires / IBAN"),
    (r"mot de passe|password|identifiants de connexion|login credentials",
     25, "demande de mot de passe / identifiants"),
    (r"remboursement|refund|remboursez|reimburse",
     15, "mention de remboursement (prétexte d'arnaque fréquent)"),
    (r"virement|wire transfer|western union|moneygram",
     20, "paiement par virement / transfert d'argent"),
    (r"bitcoin|crypto|usdt|ethereum",
     20, "paiement en cryptomonnaie"),
    (r"compte (sera )?(suspendu|bloque|ferme)|account (will be )?(suspended|blocked|closed)",
     20, "menace de suspension de compte"),
    (r"verifiez votre compte|verify your account|confirmez vos informations|confirm your details",
     15, "demande de « vérification » de compte (hameçonnage)"),
    (r"cliquez ici|click here|cliquez immediatement|click now",
     10, "appel au clic pressant"),
    (r"urgent|immediatement|act now|expires? (today|soon)|plus que \d+ (places|minutes|heures)|only \d+ (tickets|left)",
     12, "pression temporelle / urgence artificielle"),
    (r"places? garanties?|guaranteed tickets?|billets? garantis?",
     18, "places « garanties » (aucun revendeur ne peut le promettre)"),
    (r"-\s?\d{2}\s?%|prix casse|pas cher|cheap tickets?|discount tickets?|offre exclusive|exclusive offer",
     12, "prix cassés / offre trop belle"),
    (r"gratuit|free tickets?|gagnez|you (have )?won|felicitations|congratulations",
     12, "cadeau / gain gratuit promis"),
    (r"sans frais|no fees|frais de dossier offerts",
     6, "frais « offerts » mis en avant"),
    (r"officiel|official",
     0, None),  # traité séparément : « officiel » hors domaine officiel
]


@dataclass
class ResultatAnalyse:
    """Résultat d'une analyse : score 0-100, verdict, raisons."""

    url: str
    domaine: str
    officiel: bool
    score: int
    verdict: str
    raisons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "url": self.url,
            "domaine": self.domaine,
            "officiel": self.officiel,
            "score": self.score,
            "verdict": self.verdict,
            "raisons": list(self.raisons),
        }


def _sans_accents(texte: str) -> str:
    decompose = unicodedata.normalize("NFKD", texte.lower())
    return "".join(c for c in decompose if not unicodedata.combining(c))


def _distance(a: str, b: str) -> int:
    """Distance d'édition de Levenshtein (implémentation simple)."""
    if a == b:
        return 0
    precedente = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        courante = [i]
        for j, cb in enumerate(b, 1):
            courante.append(min(
                precedente[j] + 1,          # suppression
                courante[j - 1] + 1,        # insertion
                precedente[j - 1] + (ca != cb),  # substitution
            ))
        precedente = courante
    return precedente[-1]


def _normaliser_homoglyphes(domaine: str) -> str:
    """Rapproche les substitutions visuelles classiques (p5g -> psg)."""
    remplacements = {"0": "o", "1": "l", "3": "e", "5": "s", "8": "b",
                     "rn": "m", "vv": "w", "q": "g"}
    resultat = domaine
    for source, cible in remplacements.items():
        resultat = resultat.replace(source, cible)
    return resultat


def _extraire_domaine(url: str) -> tuple[str, "object"]:
    """Retourne (domaine normalisé, résultat urlparse)."""
    candidate = url.strip()
    if "://" not in candidate:
        candidate = "https://" + candidate
    parse = urlparse(candidate)
    domaine = (parse.hostname or "").lower().rstrip(".")
    if domaine.startswith("www."):
        domaine = domaine[4:]
    # Décoder le punycode pour afficher/analyser le vrai nom (xn--...).
    try:
        domaine = domaine.encode("ascii").decode("idna")
    except (UnicodeError, UnicodeDecodeError):
        pass
    return domaine, parse


def _est_officiel(domaine: str) -> bool:
    return domaine == "psg.fr" or domaine.endswith(".psg.fr")


def _verdict(score: int, officiel: bool) -> str:
    if officiel and score < 20:
        return "domaine officiel"
    if score < 20:
        return "risque faible"
    if score < 50:
        return "suspect — prudence"
    if score < 75:
        return "risque élevé"
    return "arnaque probable"


def analyser_url(url: str, texte: Optional[str] = None) -> ResultatAnalyse:
    """Analyse une URL (et un texte associé optionnel)."""
    domaine, parse = _extraire_domaine(url)
    officiel = _est_officiel(domaine)
    score = 0
    raisons: list[str] = []

    def ajouter(points: int, raison: str) -> None:
        nonlocal score
        if points > 0:
            score += points
            raisons.append(f"+{points} : {raison}")

    if not domaine:
        return ResultatAnalyse(url, domaine, False, 60,
                               _verdict(60, False),
                               ["+60 : URL illisible, aucun domaine identifiable"])

    if officiel:
        raisons.append("domaine officiel (psg.fr ou sous-domaine)")
    else:
        # --- Signaux de domaine (uniquement hors domaine officiel) ---
        compact = domaine.replace("-", "").replace(".", "")
        normalise = _normaliser_homoglyphes(compact)

        # Officiel en sous-domaine d'un autre domaine : psg.fr.arnaque.com
        if domaine.startswith("psg.fr.") or ".psg.fr." in domaine \
                or "billetterie.psg.fr." in domaine \
                or "boutique.psg.fr." in domaine:
            ajouter(50, "l'adresse officielle est placée en sous-domaine "
                        "d'un autre domaine (trompe-l'œil classique)")

        # Marque présente dans un domaine étranger.
        if any(marque.replace("-", "") in normalise for marque in _MARQUES):
            ajouter(35, "la marque du club apparaît dans un domaine "
                        "qui n'est pas le domaine officiel")
        elif "paris" in normalise and ("billet" in normalise
                                       or "ticket" in normalise
                                       or "boutique" in normalise):
            ajouter(20, "domaine évoquant billets/boutique à Paris "
                        "sans être le domaine officiel")

        # Typosquatting : proche d'un domaine officiel sans l'être.
        for reference in DOMAINES_OFFICIELS:
            distance = _distance(domaine, reference)
            distance_normalisee = _distance(
                _normaliser_homoglyphes(domaine), reference)
            if min(distance, distance_normalisee) <= 2:
                ajouter(40, f"domaine très proche de « {reference} » "
                            f"(typosquatting, distance "
                            f"{min(distance, distance_normalisee)})")
                break

        # Homoglyphes / chiffres dans le nom.
        if any(c.isdigit() for c in domaine.split(".")[0]):
            ajouter(8, "chiffres dans le nom de domaine (substitution "
                       "visuelle possible, ex. p5g)")

        # TLD risqué.
        tld = domaine.rsplit(".", 1)[-1]
        if tld in _TLD_RISQUES:
            ajouter(15, f"extension « .{tld} » souvent utilisée par "
                        "des sites éphémères d'arnaque")

        # Adresse IP brute.
        try:
            ipaddress.ip_address(domaine)
            ajouter(30, "adresse IP brute au lieu d'un nom de domaine")
        except ValueError:
            pass

        # Raccourcisseur : destination réelle masquée.
        if domaine in _RACCOURCISSEURS:
            ajouter(20, "lien raccourci : la destination réelle est masquée")

        # Sous-domaines en cascade.
        if domaine.count(".") >= 3:
            ajouter(10, "nombreux sous-domaines (structure trompeuse)")

        # Longueur et tirets.
        if len(domaine) > 30:
            ajouter(8, "nom de domaine anormalement long")
        if domaine.count("-") >= 3:
            ajouter(8, "nombreux tirets dans le domaine")

    # --- Signaux d'URL (même pour un domaine officiel, à titre d'info) ---
    if parse.scheme == "http":
        ajouter(10, "connexion HTTP sans chiffrement (pas de TLS)")
    if "@" in (parse.netloc or ""):
        ajouter(25, "arobase dans l'URL : le vrai domaine est après le @")
    if parse.port and parse.port not in (80, 443):
        ajouter(10, f"port inhabituel ({parse.port})")

    # --- Signaux textuels ---
    if texte:
        texte_norm = _sans_accents(texte)
        for motif, points, raison in _SIGNAUX_TEXTE:
            if raison is None:
                continue
            if re.search(motif, texte_norm):
                ajouter(points, raison)
        # « Site officiel » revendiqué hors domaine officiel.
        if not officiel and re.search(r"\bofficiel\b|\bofficial\b", texte_norm):
            ajouter(15, "se prétend « officiel » alors que le domaine "
                        "ne l'est pas")

    if officiel:
        # Un domaine officiel reste de confiance ; les signaux textuels
        # ne peuvent pas le transformer en arnaque à eux seuls, mais on
        # les signale (score plafonné, raisons conservées).
        score = min(score, 10)

    score = max(0, min(100, score))
    if not raisons:
        raisons.append("aucun signal d'arnaque détecté par les règles "
                       "(ce n'est pas une garantie)")
    return ResultatAnalyse(url=url, domaine=domaine, officiel=officiel,
                           score=score, verdict=_verdict(score, officiel),
                           raisons=raisons)


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="detecteur",
        description="Vérifie un lien de billetterie/boutique avant "
                    "d'acheter (projet de fan non officiel).")
    parser.add_argument("url", help="URL à analyser")
    parser.add_argument("--texte", default=None,
                        help="texte associé (e-mail, message, page)")
    parser.add_argument("--json", action="store_true",
                        help="sortie JSON")
    args = parser.parse_args(argv)

    resultat = analyser_url(args.url, args.texte)
    if args.json:
        print(json.dumps(resultat.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"URL      : {resultat.url}")
        print(f"Domaine  : {resultat.domaine}"
              f"{' (officiel)' if resultat.officiel else ''}")
        print(f"Score    : {resultat.score}/100 — {resultat.verdict}")
        print("Raisons  :")
        for raison in resultat.raisons:
            print(f"  - {raison}")
        if resultat.score >= 20:
            print("\nConseil : ne payez pas depuis ce lien. Tapez vous-même "
                  "l'adresse officielle (psg.fr, billetterie.psg.fr, "
                  "boutique.psg.fr) dans votre navigateur.")
    return 0 if resultat.score < 20 else 1


if __name__ == "__main__":
    sys.exit(main())
