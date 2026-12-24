# Keycloak / OIDC — La Tribune des Absents (v2, laboratoire)

> Projet de fan non officiel, non affilié au Paris Saint-Germain.
> Ce document décrit l'intégration IAM du prototype. **Aucun Keycloak
> réel n'a été exécuté dans l'environnement de construction** (Docker
> indisponible) : la configuration est fournie prête à lancer, et le
> code Python est testé contre un faux serveur HTTP local qui simule
> les réponses OIDC de Keycloak (voir `tests/test_keycloak.py`).

## 1. Vue d'ensemble

```
Navigateur (supporter)          Application web            API tribune
        │                      (client public PKCE)     (client confidentiel)
        │  Authorization Code + PKCE (S256)                    │
        ├──────────────────────► Keycloak ◄────────────────────┤
        │                      realm tribune-des-absents       │ introspection
        │                      rôles supporter/moderateur/admin│ du jeton
```

- **Realm** : `tribune-des-absents`
- **Clients** :
  - `tribune-web` — public, Authorization Code + **PKCE S256**, aucun
    secret (c'est le client du navigateur) ;
  - `tribune-api` — confidentiel, compte de service, utilisé côté
    serveur pour **l'introspection** des jetons (validation +
    révocation immédiate). Son secret est un `CHANGE-ME` à remplacer.
- **Rôles de realm** (composites) : `supporter` ⊂ `moderateur` ⊂
  `admin`. Tout nouvel inscrit reçoit `supporter` par défaut.
- **Jetons** : accès court (300 s), session SSO bornée, protection
  anti-force-brute activée.
- **Utilisateurs de démo** : `supporter.demo`, `moderateur.demo`,
  `admin.demo` — mots de passe `CHANGE-ME-…`, temporaires (à changer
  à la première connexion). Aucun vrai secret dans le dépôt.

## 2. Lancer le laboratoire (machine avec Docker)

```bash
cd deploy/keycloak
docker compose up
```

- Console d'administration : http://localhost:8080
  (identifiants `admin` / `CHANGE-ME-admin-keycloak`, à changer).
- Le realm est importé automatiquement depuis
  `tribune-des-absents-realm.json` (`--import-realm`).
  L'import ne s'applique qu'à un realm absent : après modification du
  JSON, supprimer le conteneur/volume puis relancer pour réimporter.
- Découverte OIDC du realm :
  `http://localhost:8080/realms/tribune-des-absents/.well-known/openid-configuration`

⚠️ `start-dev` est un mode de **développement** : pas de TLS, base de
données éphémère, hostname non strict. Une production exigerait
`start` avec TLS, base PostgreSQL, secrets gérés hors dépôt et
sauvegardes — hors périmètre de ce prototype de fan.

## 3. Code Python (`tribune/keycloak.py`, bibliothèque standard)

```python
from tribune.keycloak import (
    KeycloakConfig, KeycloakClient, ModerationGuard, roles_from_claims,
)

config = KeycloakConfig(
    base_url="http://localhost:8080",
    realm="tribune-des-absents",
    client_id="tribune-api",
    client_secret="CHANGE-ME-...",   # via variable d'environnement en réel
)
client = KeycloakClient(config)

document = client.discovery()        # .well-known/openid-configuration
claims = client.introspect_token(jeton)   # lève si inactif/révoqué
roles = roles_from_claims(claims)    # {'supporter', 'moderateur', ...}

# Garde de modération : supporter refusé, moderateur/admin autorisés
decision = ModerationGuard().authorize(claims, "retirer_souvenir")
```

Points de conception :

- **Introspection plutôt que JWT local** : le serveur demande à
  Keycloak si le jeton est actif ; un jeton révoqué est refusé
  immédiatement. C'est le choix « jetons courts et révocables ».
- `decode_jwt_payload_unverified()` existe pour l'affichage/débogage
  uniquement et est nommé pour ne pas être confondu avec une
  vérification : **aucune décision d'autorisation** ne doit reposer
  dessus (pas de vérification de signature/JWKS dans ce module).
- La hiérarchie des rôles est aussi appliquée côté code, au cas où un
  jeton ne contiendrait que le rôle le plus élevé.
- Actions de modération connues : `valider_place`, `retirer_place`,
  `valider_souvenir`, `retirer_souvenir`, `traiter_signalement`
  (modérateur+) ; `gerer_roles`, `configurer_tribune` (admin).

## 4. Tests

```bash
python3 -m unittest tests.test_keycloak -v
```

Les tests démarrent un **faux serveur HTTP local** (bibliothèque
standard) qui répond comme Keycloak sur la découverte OIDC et
l'introspection, puis vérifient : découverte et issuer, jeton actif
avec rôles, jeton inactif refusé, garde de modération par rôle,
hiérarchie des rôles, claims expirés, JWT non vérifié.

Limite honnête : ces tests prouvent le comportement du **client**,
pas qu'un vrai Keycloak accepte le realm JSON tel quel. La première
exécution réelle sur une machine avec Docker reste à faire et peut
révéler des ajustements d'import (format de realm selon la version).
