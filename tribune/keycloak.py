"""Intégration Keycloak / OIDC pour La Tribune des Absents.

Projet de fan non officiel, non affilié au Paris Saint-Germain.

Bibliothèque standard Python uniquement (aucune dépendance externe) :

- découverte OIDC (``.well-known/openid-configuration``) ;
- introspection de jeton (RFC 7662) auprès de Keycloak — c'est la voie
  recommandée ici pour valider un jeton côté serveur, car elle permet
  aussi la révocation immédiate (jeton court + révocable) ;
- extraction des rôles depuis les *claims* (``realm_access`` et
  ``resource_access``), que ces claims viennent de l'introspection ou
  d'un JWT déjà vérifié par ailleurs ;
- garde de modération : seules les personnes ``moderateur`` ou ``admin``
  peuvent effectuer une action de modération.

Limite assumée : ce module ne vérifie PAS la signature cryptographique
d'un JWT en local (pas de JWKS). ``decode_jwt_payload_unverified`` sert
uniquement à lire des claims à des fins d'affichage/débogage ; toute
décision d'autorisation doit passer par ``introspect_token`` (ou par une
bibliothèque OIDC complète vérifiant la signature via JWKS).

Exemple :
    config = KeycloakConfig(
        base_url="http://localhost:8080",
        realm="tribune-des-absents",
        client_id="tribune-api",
        client_secret="CHANGE-ME-...",  # jamais un vrai secret dans le code
    )
    client = KeycloakClient(config)
    claims = client.introspect_token(jeton)      # lève si inactif
    ModerationGuard().authorize(claims, "retirer_souvenir")
"""

from __future__ import annotations

import base64
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Optional

__all__ = [
    "KeycloakConfig",
    "KeycloakClient",
    "KeycloakError",
    "AuthorizationError",
    "ModerationGuard",
    "roles_from_claims",
    "has_role",
    "require_role",
    "validate_claims",
    "decode_jwt_payload_unverified",
    "ROLE_SUPPORTER",
    "ROLE_MODERATEUR",
    "ROLE_ADMIN",
]

ROLE_SUPPORTER = "supporter"
ROLE_MODERATEUR = "moderateur"
ROLE_ADMIN = "admin"

# Rôles composites du realm : admin inclut moderateur, qui inclut supporter.
# Keycloak les place déjà tous dans le jeton, mais on applique aussi la
# hiérarchie côté code pour rester correct si un jeton ne contient que
# le rôle le plus élevé.
_HIERARCHIE = {
    ROLE_ADMIN: {ROLE_ADMIN, ROLE_MODERATEUR, ROLE_SUPPORTER},
    ROLE_MODERATEUR: {ROLE_MODERATEUR, ROLE_SUPPORTER},
    ROLE_SUPPORTER: {ROLE_SUPPORTER},
}


class KeycloakError(Exception):
    """Erreur de communication ou de réponse de Keycloak."""


class AuthorizationError(PermissionError):
    """L'utilisateur authentifié n'a pas le rôle requis."""


@dataclass(frozen=True)
class KeycloakConfig:
    """Configuration du client OIDC.

    ``client_secret`` ne concerne que le client confidentiel
    (``tribune-api``) ; le client public ``tribune-web`` utilise PKCE
    et n'a pas de secret. En usage réel, le secret vient d'une variable
    d'environnement ou d'un coffre, jamais du dépôt Git.
    """

    base_url: str = "http://localhost:8080"
    realm: str = "tribune-des-absents"
    client_id: str = "tribune-api"
    client_secret: Optional[str] = None
    timeout: float = 5.0

    @property
    def issuer(self) -> str:
        return f"{self.base_url.rstrip('/')}/realms/{self.realm}"

    @property
    def discovery_url(self) -> str:
        return f"{self.issuer}/.well-known/openid-configuration"


# Transport HTTP injectable : (méthode, url, corps form-encodé ou None,
# en-têtes) -> (code HTTP, corps texte). Par défaut : urllib.
Transport = Callable[[str, str, Optional[bytes], Mapping[str, str]], "tuple[int, str]"]


def _urllib_transport(timeout: float) -> Transport:
    def transport(method: str, url: str, body: Optional[bytes],
                  headers: Mapping[str, str]) -> tuple[int, str]:
        request = urllib.request.Request(url, data=body, method=method)
        for name, value in headers.items():
            request.add_header(name, value)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.status, response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read().decode("utf-8", errors="replace")
        except urllib.error.URLError as exc:
            raise KeycloakError(f"Keycloak injoignable ({url}) : {exc.reason}") from exc

    return transport


@dataclass
class KeycloakClient:
    """Client OIDC minimal : découverte + introspection de jetons."""

    config: KeycloakConfig = field(default_factory=KeycloakConfig)
    transport: Optional[Transport] = None
    _discovery: Optional[dict[str, Any]] = field(default=None, repr=False)

    def _http(self) -> Transport:
        if self.transport is None:
            self.transport = _urllib_transport(self.config.timeout)
        return self.transport

    def discovery(self, *, refresh: bool = False) -> dict[str, Any]:
        """Récupère (et met en cache) le document de découverte OIDC."""
        if self._discovery is not None and not refresh:
            return self._discovery
        status, body = self._http()(
            "GET", self.config.discovery_url, None, {"Accept": "application/json"}
        )
        if status != 200:
            raise KeycloakError(
                f"Découverte OIDC échouée : HTTP {status} sur {self.config.discovery_url}"
            )
        try:
            document = json.loads(body)
        except json.JSONDecodeError as exc:
            raise KeycloakError("Découverte OIDC : réponse non-JSON") from exc
        issuer = document.get("issuer")
        if issuer != self.config.issuer:
            raise KeycloakError(
                f"Issuer inattendu : {issuer!r} (attendu {self.config.issuer!r})"
            )
        if "introspection_endpoint" not in document:
            raise KeycloakError("Découverte OIDC : introspection_endpoint absent")
        self._discovery = document
        return document

    def introspect_token(self, token: str) -> dict[str, Any]:
        """Valide un jeton auprès de Keycloak (RFC 7662).

        Retourne les claims si le jeton est actif ; lève
        ``AuthorizationError`` s'il est inactif/expiré/révoqué et
        ``KeycloakError`` en cas de problème de communication.
        """
        if not token or not token.strip():
            raise AuthorizationError("Jeton absent")
        endpoint = self.discovery()["introspection_endpoint"]
        form = {"token": token, "client_id": self.config.client_id}
        if self.config.client_secret:
            form["client_secret"] = self.config.client_secret
        status, body = self._http()(
            "POST",
            endpoint,
            urllib.parse.urlencode(form).encode("utf-8"),
            {
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )
        if status != 200:
            raise KeycloakError(f"Introspection échouée : HTTP {status}")
        try:
            claims = json.loads(body)
        except json.JSONDecodeError as exc:
            raise KeycloakError("Introspection : réponse non-JSON") from exc
        if not claims.get("active"):
            raise AuthorizationError("Jeton inactif, expiré ou révoqué")
        return claims


def roles_from_claims(claims: Mapping[str, Any],
                      client_id: Optional[str] = None) -> set[str]:
    """Extrait les rôles d'un jeu de claims Keycloak.

    Lit ``realm_access.roles`` et, si ``client_id`` est fourni (ou pour
    tous les clients sinon), ``resource_access.<client>.roles``.
    Applique ensuite la hiérarchie admin > moderateur > supporter.
    """
    roles: set[str] = set()
    realm_access = claims.get("realm_access") or {}
    roles.update(realm_access.get("roles") or [])
    resource_access = claims.get("resource_access") or {}
    if client_id is not None:
        roles.update((resource_access.get(client_id) or {}).get("roles") or [])
    else:
        for access in resource_access.values():
            roles.update((access or {}).get("roles") or [])
    for role in list(roles):
        roles.update(_HIERARCHIE.get(role, set()))
    return roles


def has_role(claims: Mapping[str, Any], role: str,
             client_id: Optional[str] = None) -> bool:
    return role in roles_from_claims(claims, client_id)


def require_role(claims: Mapping[str, Any], role: str,
                 client_id: Optional[str] = None) -> None:
    """Lève ``AuthorizationError`` si le rôle requis est absent."""
    if not has_role(claims, role, client_id):
        username = claims.get("preferred_username", "utilisateur inconnu")
        raise AuthorizationError(
            f"Rôle {role!r} requis (absent pour {username!r})"
        )


def validate_claims(claims: Mapping[str, Any], *, expected_issuer: str,
                    audience: Optional[str] = None,
                    now: Optional[float] = None) -> None:
    """Vérifie issuer, expiration (et audience si demandée) des claims.

    Complète l'introspection ; ne remplace pas la vérification de
    signature pour un JWT reçu directement.
    """
    if claims.get("iss") != expected_issuer:
        raise AuthorizationError(
            f"Issuer invalide : {claims.get('iss')!r} (attendu {expected_issuer!r})"
        )
    exp = claims.get("exp")
    if exp is not None and float(exp) <= (time.time() if now is None else now):
        raise AuthorizationError("Jeton expiré")
    if audience is not None:
        aud = claims.get("aud")
        audiences = aud if isinstance(aud, list) else [aud]
        if audience not in audiences and claims.get("azp") != audience:
            raise AuthorizationError(f"Audience invalide : {aud!r}")


def decode_jwt_payload_unverified(token: str) -> dict[str, Any]:
    """Décode le payload d'un JWT SANS vérifier sa signature.

    ⚠️ Lecture seule (affichage, débogage). Ne jamais prendre une
    décision d'autorisation sur cette base : passer par
    ``KeycloakClient.introspect_token``.
    """
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("JWT malformé : 3 segments attendus")
    payload = parts[1]
    payload += "=" * (-len(payload) % 4)  # padding base64url
    try:
        decoded = base64.urlsafe_b64decode(payload.encode("ascii"))
        return json.loads(decoded.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        raise ValueError("JWT malformé : payload illisible") from exc


class ModerationGuard:
    """Garde d'autorisation des actions de modération de la tribune.

    - ``supporter`` : aucune action de modération ;
    - ``moderateur`` : valider/retirer places et souvenirs, traiter les
      signalements ;
    - ``admin`` : tout, y compris gérer les rôles.
    """

    ACTIONS_MODERATEUR = frozenset({
        "valider_place",
        "retirer_place",
        "valider_souvenir",
        "retirer_souvenir",
        "traiter_signalement",
    })
    ACTIONS_ADMIN = frozenset({"gerer_roles", "configurer_tribune"})

    def can_moderate(self, claims: Mapping[str, Any]) -> bool:
        return has_role(claims, ROLE_MODERATEUR)

    def can_admin(self, claims: Mapping[str, Any]) -> bool:
        return has_role(claims, ROLE_ADMIN)

    def authorize(self, claims: Mapping[str, Any], action: str) -> dict[str, Any]:
        """Autorise ou refuse une action ; retourne la décision tracée.

        Lève ``AuthorizationError`` en cas de refus (à journaliser par
        l'appelant), ``ValueError`` si l'action est inconnue.
        """
        if action in self.ACTIONS_ADMIN:
            role_requis = ROLE_ADMIN
        elif action in self.ACTIONS_MODERATEUR:
            role_requis = ROLE_MODERATEUR
        else:
            raise ValueError(f"Action de modération inconnue : {action!r}")
        require_role(claims, role_requis)
        return {
            "autorise": True,
            "action": action,
            "utilisateur": claims.get("preferred_username"),
            "roles": sorted(roles_from_claims(claims)),
        }
