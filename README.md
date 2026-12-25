<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-venoth-white.png">
    <img src="assets/logo-venoth.png" alt="Logo personnel de Venoth RAJASEKARAN" width="160">
  </picture>
</p>

# 🔴🔵 La Tribune des Absents

<p align="center">
  <a href="https://github.com/RVenoth91/tribune-des-absents/actions/workflows/tests.yml"><img src="https://github.com/RVenoth91/tribune-des-absents/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
</p>

> **La première tribune virtuelle pour les supporters qui ne peuvent pas aller au stade.**
> Par **Venoth RAJASEKARAN**, supporter depuis toujours, dont la tribune a toujours été la télévision, chez lui et chez son grand-père.
>
> **Version 3** — Paris Est Protégé (bouclier anti-arnaques), statistiques de la tribune, logo personnel, intégration continue et dossier PDF en français **et** en anglais. Détail : [`docs/V3.md`](docs/V3.md).

> ⚠️ **Projet de fan non officiel, non affilié au Paris Saint-Germain.** Ce projet est une création personnelle d'un supporter. Il n'utilise aucun logo officiel du club — le logo ci-dessus est le logo personnel de Venoth — et ne prétend représenter ni le club, ni ses joueurs, ni ses partenaires.

---

## L'histoire derrière le projet

Je m'appelle **Venoth RAJASEKARAN**, j'ai 22 ans. Je suis un très grand fan du Paris Saint-Germain, mais je n'ai jamais eu les moyens d'aller au stade. Ma tribune, c'est la télé, chez moi et chez mon grand-père.

J'ai raconté cette histoire sur mon site de supporter, **[Paris Est Magique](https://venoth-paris-est-magique.lovable.app/)** : un chant en cinq strophes — la présentation, le souvenir fondateur de la finale 2015 gagnée 4–0 quand j'avais 10–11 ans, le coup de foudre du 14 février 2017 contre Barcelone (4–0), la nuit de Lisbonne à la veille de mes 16 ans, puis le sacre de champion d'Europe — avec ma carte de supporter retournable.

En écrivant ce site, je me suis rendu compte d'une évidence : **je ne suis pas seul**. Des millions de supporters vivent leur club de loin : pas d'argent pour les billets, trop loin de Paris, malades, âgés, en famille devant un écran. Aucun club ne leur a donné de tribune. Alors je la construis.

## Le problème

- La plupart des supporters d'un grand club ne mettront jamais les pieds dans son stade.
- Ils sont invisibles : pas de place, pas de voix collective, pas de mémoire partagée.
- Ils sont aussi les plus exposés aux arnaques : faux sites de billetterie, fausses boutiques, e-mails piégés qui volent comptes et billets.
- Les agents IA d'assistance aux supporters peuvent être détournés par des contenus piégés (e-mails, pages, tickets), avec des droits trop larges.

## La solution : La Tribune des Absents

1. **Ta place dans la tribune** — Chaque supporter absent crée sa carte de supporter et choisit sa place virtuelle dans une tribune rouge et bleu qui se remplit siège par siège : prénom, ville, supporter depuis quand. Ma place est la **n°1**, celle du supporter devant la télé chez son grand-père.
2. **Le chant synchronisé** — Les soirs de match, la tribune s'illumine et les supporters lancent ensemble « Paris est magique » : une vague de lumière traverse les sièges. Ceux qui sont loin chantent au même moment, comme côte à côte.
3. **La capsule de souvenirs** — Chacun dépose son souvenir fondateur, comme mes cinq strophes. La tribune devient la mémoire vivante des supporters invisibles.

## La sécurité, dès la conception

C'est mon métier, et c'est le cœur du projet :

- **Identité et accès (IAM)** : authentification et autorisation avec **Keycloak / OIDC**, rôles supporter/modérateur, jetons courts et révocables — dans la lignée de mon expérience IAM chez **Finastra** (Keycloak, Docker, OIDC, sécurisation et révocation de jetons).
- **Anti-faux profils** : vérification progressive, limitation des abus, modération, journalisation.
- **Anti-arnaques supporters** : détection des faux sites de billetterie et fausses boutiques, dans l'esprit de mon projet [YARA Phishing Rules](https://github.com/RVenoth91/yara-phishing-rules) : « vérifie avant d'acheter ».
- **Agents IA encadrés** : si un agent IA assiste les supporters, il ne doit jamais posséder l'identité d'un humain ni transformer une donnée non fiable en instruction. C'est le rôle de mon **[Protocole VENOTH](https://github.com/RVenoth91/venoth-protocol)** (Verified Execution for Non-human Operators with Taint-tracking and Human intent) : intention humaine signée, capacités éphémères limitées, provenance des données, simulation avant action sensible, reçus signés et révocation.

## Nouveautés v3

Détail complet dans [`docs/V3.md`](docs/V3.md).

- 🛡️ **Paris Est Protégé** — « Paris est magique » est le chant, Paris Est Protégé est le bouclier : le parcours anti-arnaques de la tribune, qui regroupe le détecteur « vérifie avant d'acheter » (faux billets, fausses boutiques), les comptes Keycloak/OIDC à rôles et la démo du Protocole VENOTH pour l'agent IA d'assistance supporters.
- 📊 **Statistiques de la tribune** — les chiffres des absents en un coup d'œil dans l'espace web : sièges occupés sur 240, villes et pays déclarés, langues de l'interface (FR/EN/ES/PT/AR/tamoul), souvenirs déposés. Rendre visibles les invisibles, sans collecter de donnée personnelle sensible.
- 🎨 **Logo personnel** — mon logo rejoint le dépôt ([`assets/logo-venoth.png`](assets/logo-venoth.png) pour fonds clairs, [`assets/logo-venoth-white.png`](assets/logo-venoth-white.png) pour fonds sombres, fond transparent) et s'affiche en haut de ce README selon votre thème clair/sombre. C'est mon logo, pas celui du club.
- ✅ **Intégration continue** — les 45 tests unittest tournent automatiquement à chaque push et pull request sur `main` via GitHub Actions ([`.github/workflows/tests.yml`](.github/workflows/tests.yml)) ; le badge en haut de cette page affiche leur état réel.
- 📄 **Dossier PDF v3, FR + EN** — le dossier complet mis à jour en version 3 en français, et désormais aussi en anglais pour les recruteurs et supporters non francophones (liens plus bas).

## Feuille de route

- [x] Site de supporter [Paris Est Magique](https://venoth-paris-est-magique.lovable.app/) : chant en cinq strophes, carte supporter.
- [x] Première version interactive de la Tribune des Absents : tribune siège par siège, place n°1, carte supporter, chant synchronisé avec vague de lumière, capsule de souvenirs.
- [x] Dossier PDF détaillé du concept et de ma recherche d'alternance (dans ce dépôt).
- [x] Comptes supporters avec Keycloak/OIDC, rôles et modération *(modules v2 de laboratoire, voir ci-dessous)*.
- [x] Détecteur anti-faux billets / fausses boutiques pour supporters *(module v2, voir ci-dessous)*.
- [x] Démo VENOTH appliquée à un agent IA d'assistance supporters *(module v2, voir ci-dessous)*.
- [x] Soirs de match : mode match, chant synchronisé, tribune qui s'illumine *(v2, quasi temps réel — voir limites)*.
- [x] Version multilingue pour les supporters du monde entier *(v2 : FR/EN/ES/PT/AR/tamoul, textes principaux)*.
- [x] **v3** : Paris Est Protégé, statistiques de la tribune, logo personnel, CI GitHub Actions (45 tests à chaque push/PR), dossier PDF v3 FR + EN.
- [ ] Vrai Keycloak exécuté et testé sur une machine avec Docker, puis hébergement réel de la tribune.

## Modules v2 (code, laboratoire)

Trois modules en Python (bibliothèque standard uniquement, aucune dépendance), avec leurs tests. Honnêteté d'abord : ce sont des **prototypes de laboratoire**, pas un système en production. En particulier, **aucun vrai Keycloak n'a été exécuté** dans l'environnement de construction (Docker indisponible) : la configuration est prête à lancer et le client OIDC est testé contre un faux serveur HTTP local.

| Module | Contenu |
|---|---|
| **Keycloak / OIDC** | `deploy/keycloak/docker-compose.yml` + realm `tribune-des-absents` importable (clients `tribune-web` public PKCE S256 et `tribune-api` confidentiel, rôles `supporter`/`moderateur`/`admin`, utilisateurs de démo `CHANGE-ME`), client Python `tribune/keycloak.py` (découverte OIDC, introspection de jetons, rôles depuis les claims, garde de modération), documentation [`docs/KEYCLOAK.md`](docs/KEYCLOAK.md) |
| **Détecteur anti-arnaques** | `tribune/detecteur.py` : moteur de règles « vérifie avant d'acheter » — typosquatting et homoglyphes face à `psg.fr` / `billetterie.psg.fr` / `boutique.psg.fr`, officiel en sous-domaine trompeur, TLD risqués, signaux textuels d'arnaque FR/EN ; score 0–100, verdict et raisons détaillées. Heuristique, pas une garantie |
| **Démo VENOTH supporters** | `tribune/demo_venoth_supporters.py` : agent IA d'assistance encadré par les lois VENOTH (identité non humaine, intention humaine signée, donnée contaminée ≠ instruction, capacités minimales, approbation humaine pour le sensible, journal chaîné, kill switch). Scénario : un e-mail piégé ordonnant un remboursement frauduleux et l'exfiltration des e-mails des supporters est **bloqué** ; la tâche légitime est autorisée |

```bash
# Détecteur : vérifier un lien avant d'acheter
python3 -m tribune.detecteur https://billetterie.psg.fr
python3 -m tribune.detecteur https://psg.fr.billets-arnaque.com \
    --texte "URGENT places garanties -70%, payez par virement !"

# Démo VENOTH (agent IA d'assistance supporters)
python3 -m tribune.demo_venoth_supporters

# Keycloak de laboratoire (sur une machine avec Docker)
cd deploy/keycloak && docker compose up

# Tests (45 tests, bibliothèque standard — aussi lancés par la CI
# GitHub Actions à chaque push/PR sur main, voir le badge en haut)
python3 -m unittest discover -s tests -v
```

Limites assumées des modules v2 : Keycloak en mode `start-dev` (pas de TLS, base éphémère) à lancer pour la première fois sur une machine avec Docker ; le client Python valide les jetons par introspection et ne vérifie pas de signature JWT en local ; le détecteur est un moteur de règles qui peut se tromper dans les deux sens ; la démo VENOTH est une réimplémentation minimale et autonome du protocole, sans vrai système métier derrière (aucun remboursement réel n'y est implémenté).

## Qui je suis, et ce que je cherche

**Venoth RAJASEKARAN** — technicien systèmes, réseaux et cybersécurité.

- 🎓 **BTS SIO option SISR (2025)**
- 🔐 Expérience **IAM chez Finastra** : Keycloak, Docker, OIDC
- 🛡️ Créateur du **[Protocole VENOTH](https://github.com/RVenoth91/venoth-protocol)**, prototype open source de sécurité des agents IA
- 🥉 **Médaille de bronze WorldSkills Île-de-France 2025** (Cloud)
- 🏅 Top 30 finaliste du concours Meilleur Étudiant en Informatique de France 2026
- ✍️ Auteur du roman « Les Échos de Ghalÿ »
- 🌐 Portfolio : [portfoliovenothrajasekaran.lovable.app](https://portfoliovenothrajasekaran.lovable.app/)

### 🎯 Ma recherche

Je cherche une **alternance en Bachelor Cybersécurité (Bac+3) à partir de septembre 2027**, en Île-de-France, en cybersécurité, IAM, SOC, systèmes et réseaux, ou tout poste informatique correspondant à mon profil.

Je suis **disponible dès maintenant** pour une **PMSMP** (immersion), un **CDD** ou un **CDI** jusqu'à la rentrée 2027.

Ce projet est ma preuve de travail : le cœur d'un supporter, plus la rigueur d'un technicien cybersécurité. Si vous êtes recruteur, RH, ou responsable digital/sécurité d'un club ou d'une entreprise, je serais honoré d'échanger.

📄 Le dossier complet est dans ce dépôt, en **version 3** : **🇫🇷 [dossier PDF en français](docs/tribune-des-absents-dossier.pdf)** · **🇬🇧 [dossier PDF en anglais](docs/tribune-des-absents-dossier-en.pdf)** · [documentation du concept](docs/concept.md) · [nouveautés v3](docs/V3.md) · [nouveautés v2](docs/V2.md).

## Honnêteté

Ce projet est un prototype de fan, construit avec l'assistance d'une IA et assumé comme tel. Il ne promet ni célébrité, ni alternance garantie. Ses limites, dites clairement :

- **Non officiel** : aucune affiliation avec le Paris Saint-Germain, aucun logo officiel du club, aucun contact avec le club au sujet de ce projet.
- **Keycloak de laboratoire** : aucun vrai Keycloak n'a été exécuté dans l'environnement de construction (Docker indisponible) ; configuration `start-dev` prête à lancer, client OIDC testé contre un faux serveur HTTP local.
- **Détecteur heuristique** : Paris Est Protégé repose sur des règles ; il peut se tromper dans les deux sens et ne remplace pas la vigilance.
- **Démo VENOTH simulée** : aucun système métier réel derrière (aucun remboursement réel n'y est implémenté).
- **Chant quasi synchronisé** : pas de temps réel garanti entre supporters ; traductions des textes principaux seulement.
- **Statistiques du prototype** : elles portent sur les places déclarées dans la tribune virtuelle, pas sur une audience réelle mesurée.

Il prouve une chose : un supporter invisible peut construire, pour tous les autres supporters invisibles, la tribune qu'on ne leur a jamais donnée — et la protéger.

*Paris est magique. Paris est protégé. Et désormais, les absents ont leur tribune.* 🔴🔵
