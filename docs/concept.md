# La Tribune des Absents — documentation du concept

> Projet de fan non officiel, non affilié au Paris Saint-Germain, créé par Venoth RAJASEKARAN.
> Aucun logo officiel n'est utilisé ; aucune confusion avec le club n'est recherchée.

## 1. L'origine : une tribune qui est un salon

Venoth RAJASEKARAN, 22 ans, est un très grand fan du Paris Saint-Germain. Il n'a jamais eu les moyens d'aller au stade : sa tribune, c'est la télévision, chez lui et chez son grand-père.

Il a d'abord raconté cette histoire sur son site de supporter, **Paris Est Magique** (https://venoth-paris-est-magique.lovable.app/) : un chant en cinq strophes — présentation ; souvenir fondateur (finale 2015 gagnée 4–0, à 10–11 ans) ; coup de foudre (14 février 2017, PSG–Barcelone 4–0) ; déception (nuit de Lisbonne, août 2020, à la veille de ses 16 ans) ; sacre de champion d'Europe — avec une carte de supporter cliquable et retournable.

La Tribune des Absents naît de ce constat : cette histoire n'est pas unique. Elle est celle de millions de supporters.

## 2. Le problème des supporters absents

- **Invisibilité** : la majorité des supporters d'un grand club ne verra jamais son stade de l'intérieur. Ils n'ont ni place, ni voix collective, ni lieu de mémoire.
- **Distance** : argent, géographie, santé, âge, famille. Les raisons de l'absence sont nombreuses et respectables.
- **Vulnérabilité** : les supporters lointains sont les cibles privilégiées des faux sites de billetterie, fausses boutiques et e-mails piégés.
- **Risque IA** : les agents IA d'assistance (service supporters, billetterie, boutique) lisent des contenus non fiables ; un contenu piégé peut détourner leur objectif si leurs droits sont trop larges.

## 3. La solution

### 3.1 Ta place dans la tribune
Chaque supporter absent crée sa carte (prénom, ville, supporter depuis quand, souvenir fondateur) et prend une place numérotée dans une tribune virtuelle rouge et bleu qui se remplit siège par siège. La place n°1 est celle de Venoth : « La télé, chez grand-père ».

### 3.2 Le chant synchronisé
Les soirs de match, un bouton lance « Paris est magique » : une vague de lumière traverse les sièges occupés. L'objectif n'est pas le bruit, c'est la simultanéité : chanter au même moment que des milliers d'absents, comme dans un virage.

### 3.3 La capsule de souvenirs
Chaque supporter dépose son souvenir fondateur. La tribune devient un album collectif : les dates, les scores, les salons, les grands-pères, les nuits blanches de joie.

## 4. La sécurité dès la conception

Le créateur est technicien systèmes, réseaux et cybersécurité (BTS SIO SISR 2025), avec une expérience IAM chez Finastra (Keycloak, Docker, OIDC). La sécurité n'est pas un ajout : c'est l'architecture.

- **IAM Keycloak/OIDC** : authentification, rôles (supporter, modérateur, administrateur), jetons courts, révocation, journalisation des actions sensibles.
- **Anti-faux profils** : vérification progressive, limites anti-abus, modération humaine, traçabilité.
- **Anti-arnaques billetterie/boutique** : règles de détection de phishing dans l'esprit du projet YARA Phishing Rules de Venoth ; page « vérifie avant d'acheter » pour les supporters.
- **Agents IA encadrés par le Protocole VENOTH** (https://github.com/RVenoth91/venoth-protocol) : une IA ne possède jamais l'identité d'un humain ; une donnée non fiable ne devient jamais une instruction ; toute action sensible est prouvée, simulée, journalisée et révocable. Capsule d'intention signée, capacités éphémères limitées à une tâche, provenance et quarantaine des données contaminées, reçus signés chaînés, kill switch.

## 5. Ce que contient la première version

- Tribune virtuelle rouge et bleu, sièges numérotés, remplissage progressif.
- Place n°1 de Venoth RAJASEKARAN.
- Prise de place par les visiteurs : prénom, ville, depuis quand, souvenir ; places et souvenirs sauvegardés.
- Carte de supporter générée pour chaque place.
- Chant synchronisé « Paris est magique » avec vague de lumière sur les sièges.
- Capsule de souvenirs visible dans la tribune.
- Mention claire : projet de fan non officiel, non affilié au Paris Saint-Germain.

Limites assumées : prototype, pas de comptes utilisateurs réels dans la v1, pas de temps réel multi-utilisateurs garanti, aucune donnée personnelle sensible collectée.

## 6. Feuille de route

1. **v1 (faite)** : tribune interactive, places, cartes, chant, souvenirs, dossier PDF, dépôt GitHub public.
2. **v2** : comptes Keycloak/OIDC, rôles, modération, anti-abus.
3. **v3** : détecteur anti-faux billets/fausses boutiques pour supporters.
4. **v4** : démo VENOTH sur un agent IA d'assistance supporters, avec scénario d'attaque bloquée.
5. **v5** : soirs de match en direct, chant synchronisé temps réel, multilingue.

## 7. La recherche d'alternance de Venoth

- **Objectif** : alternance Bachelor Cybersécurité (Bac+3) à partir de **septembre 2027**, Île-de-France.
- **Disponibilité immédiate** : PMSMP (immersion), CDD ou CDI jusqu'à la rentrée 2027.
- **Profil** : BTS SIO SISR 2025 ; IAM Finastra (Keycloak, Docker, OIDC) ; créateur du Protocole VENOTH ; médaille de bronze WorldSkills Île-de-France 2025 (Cloud) ; Top 30 Meilleur Étudiant en Informatique de France 2026 ; auteur du roman « Les Échos de Ghalÿ ».
- **Portfolio** : https://portfoliovenothrajasekaran.lovable.app/
- **GitHub** : https://github.com/RVenoth91

Aucune promesse n'est faite : ni célébrité, ni alternance garantie. Ce dépôt est une preuve de travail, ouverte et vérifiable.
