# 🔴🔵 La Tribune des Absents

> **La première tribune virtuelle pour les supporters qui ne peuvent pas aller au stade.**
> Par **Venoth RAJASEKARAN**, supporter depuis toujours, dont la tribune a toujours été la télévision, chez lui et chez son grand-père.

> ⚠️ **Projet de fan non officiel, non affilié au Paris Saint-Germain.** Ce projet est une création personnelle d'un supporter. Il n'utilise aucun logo officiel et ne prétend représenter ni le club, ni ses joueurs, ni ses partenaires.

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

## Feuille de route

- [x] Site de supporter [Paris Est Magique](https://venoth-paris-est-magique.lovable.app/) : chant en cinq strophes, carte supporter.
- [x] Première version interactive de la Tribune des Absents : tribune siège par siège, place n°1, carte supporter, chant synchronisé avec vague de lumière, capsule de souvenirs.
- [x] Dossier PDF détaillé du concept et de ma recherche d'alternance (dans ce dépôt).
- [ ] Comptes supporters avec Keycloak/OIDC, rôles et modération.
- [ ] Détecteur anti-faux billets / fausses boutiques pour supporters.
- [ ] Démo VENOTH appliquée à un agent IA d'assistance supporters.
- [ ] Soirs de match en direct : chant synchronisé en temps réel, tribune qui s'illumine.
- [ ] Version multilingue pour les supporters du monde entier.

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

📄 Le dossier complet est dans ce dépôt : **[La Tribune des Absents — dossier PDF](docs/tribune-des-absents-dossier.pdf)** et **[documentation du concept](docs/concept.md)**.

## Honnêteté

Ce projet est un prototype de fan, construit avec l'assistance d'une IA et assumé comme tel. Il ne promet ni célébrité, ni alternance garantie. Il prouve une chose : un supporter invisible peut construire, pour tous les autres supporters invisibles, la tribune qu'on ne leur a jamais donnée — et la protéger.

*Paris est magique. Et désormais, les absents ont leur tribune.* 🔴🔵
