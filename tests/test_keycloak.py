"""Tests du module Keycloak/OIDC contre un faux serveur HTTP local.

Aucun vrai Keycloak n'est lancé (Docker indisponible dans
l'environnement de construction) : un serveur HTTP de la bibliothèque
standard simule les réponses de découverte OIDC et d'introspection.
"""

import base64
import json
import threading
import time
import unittest
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from tribune.keycloak import (
    AuthorizationError,
    KeycloakClient,
    KeycloakConfig,
    KeycloakError,
    ModerationGuard,
    decode_jwt_payload_unverified,
    has_role,
    require_role,
    roles_from_claims,
    validate_claims,
)

RACINE = Path(__file__).resolve().parent.parent


class _FauxKeycloak(BaseHTTPRequestHandler):
    """Simule découverte OIDC + introspection d'un realm Keycloak."""

    dernier_formulaire = {}

    def log_message(self, *args):  # silence pendant les tests
        pass

    @property
    def _issuer(self):
        return f"http://127.0.0.1:{self.server.server_port}/realms/tribune-des-absents"

    def _json(self, code, objet):
        corps = json.dumps(objet).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def do_GET(self):
        if self.path.endswith("/.well-known/openid-configuration"):
            self._json(200, {
                "issuer": self._issuer,
                "authorization_endpoint":
                    f"{self._issuer}/protocol/openid-connect/auth",
                "token_endpoint":
                    f"{self._issuer}/protocol/openid-connect/token",
                "introspection_endpoint":
                    f"{self._issuer}/protocol/openid-connect/token/introspect",
                "jwks_uri":
                    f"{self._issuer}/protocol/openid-connect/certs",
            })
        else:
            self._json(404, {"error": "not_found"})

    def do_POST(self):
        longueur = int(self.headers.get("Content-Length", 0))
        formulaire = urllib.parse.parse_qs(
            self.rfile.read(longueur).decode("utf-8"))
        type(self).dernier_formulaire = {
            k: v[0] for k, v in formulaire.items()}
        jeton = formulaire.get("token", [""])[0]
        base = {"active": True, "iss": self._issuer,
                "exp": int(time.time()) + 300, "aud": "tribune-api"}
        if jeton == "jeton-moderateur":
            self._json(200, {**base,
                             "preferred_username": "moderateur.demo",
                             "realm_access": {"roles": ["moderateur",
                                                         "supporter"]}})
        elif jeton == "jeton-supporter":
            self._json(200, {**base,
                             "preferred_username": "supporter.demo",
                             "realm_access": {"roles": ["supporter"]}})
        elif jeton == "jeton-admin-seul":
            # Seul le rôle le plus élevé est présent dans le jeton.
            self._json(200, {**base,
                             "preferred_username": "admin.demo",
                             "realm_access": {"roles": ["admin"]}})
        else:
            self._json(200, {"active": False})


class TestKeycloakClient(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.serveur = ThreadingHTTPServer(("127.0.0.1", 0), _FauxKeycloak)
        cls.port = cls.serveur.server_port
        cls.fil = threading.Thread(target=cls.serveur.serve_forever,
                                   daemon=True)
        cls.fil.start()

    @classmethod
    def tearDownClass(cls):
        cls.serveur.shutdown()
        cls.serveur.server_close()

    def client(self):
        return KeycloakClient(KeycloakConfig(
            base_url=f"http://127.0.0.1:{self.port}",
            realm="tribune-des-absents",
            client_id="tribune-api",
            client_secret="CHANGE-ME-test",
        ))

    def test_decouverte_oidc(self):
        document = self.client().discovery()
        self.assertTrue(document["issuer"].endswith(
            "/realms/tribune-des-absents"))
        self.assertIn("introspection_endpoint", document)

    def test_introspection_jeton_actif_et_roles(self):
        claims = self.client().introspect_token("jeton-moderateur")
        self.assertEqual(claims["preferred_username"], "moderateur.demo")
        self.assertEqual(roles_from_claims(claims),
                         {"moderateur", "supporter"})
        # Le client confidentiel s'est bien authentifié auprès du serveur.
        self.assertEqual(_FauxKeycloak.dernier_formulaire["client_id"],
                         "tribune-api")
        self.assertEqual(_FauxKeycloak.dernier_formulaire["client_secret"],
                         "CHANGE-ME-test")

    def test_introspection_jeton_inactif_refuse(self):
        with self.assertRaises(AuthorizationError):
            self.client().introspect_token("jeton-revoque-ou-expire")

    def test_jeton_absent_refuse_sans_appel(self):
        with self.assertRaises(AuthorizationError):
            self.client().introspect_token("")

    def test_hierarchie_admin_inclut_moderateur(self):
        claims = self.client().introspect_token("jeton-admin-seul")
        self.assertTrue(has_role(claims, "moderateur"))
        self.assertTrue(has_role(claims, "supporter"))

    def test_garde_moderation(self):
        garde = ModerationGuard()
        moderateur = self.client().introspect_token("jeton-moderateur")
        supporter = self.client().introspect_token("jeton-supporter")
        decision = garde.authorize(moderateur, "retirer_souvenir")
        self.assertTrue(decision["autorise"])
        with self.assertRaises(AuthorizationError):
            garde.authorize(supporter, "retirer_souvenir")
        with self.assertRaises(AuthorizationError):
            garde.authorize(moderateur, "gerer_roles")  # admin seulement
        with self.assertRaises(ValueError):
            garde.authorize(moderateur, "action_inconnue")

    def test_require_role(self):
        claims = {"preferred_username": "supporter.demo",
                  "realm_access": {"roles": ["supporter"]}}
        require_role(claims, "supporter")  # ne lève pas
        with self.assertRaises(AuthorizationError):
            require_role(claims, "admin")

    def test_roles_client_resource_access(self):
        claims = {"realm_access": {"roles": []},
                  "resource_access": {
                      "tribune-api": {"roles": ["moderateur"]},
                      "autre-client": {"roles": ["admin"]}}}
        self.assertIn("moderateur",
                      roles_from_claims(claims, client_id="tribune-api"))
        self.assertNotIn("admin",
                         roles_from_claims(claims, client_id="tribune-api"))

    def test_validate_claims(self):
        issuer = f"http://127.0.0.1:{self.port}/realms/tribune-des-absents"
        claims = self.client().introspect_token("jeton-supporter")
        validate_claims(claims, expected_issuer=issuer,
                        audience="tribune-api")  # ne lève pas
        with self.assertRaises(AuthorizationError):
            validate_claims(claims, expected_issuer="https://faux.example")
        expire = {**claims, "exp": int(time.time()) - 10}
        with self.assertRaises(AuthorizationError):
            validate_claims(expire, expected_issuer=issuer)

    def test_serveur_injoignable(self):
        client = KeycloakClient(KeycloakConfig(
            base_url="http://127.0.0.1:1", timeout=1.0))
        with self.assertRaises(KeycloakError):
            client.discovery()

    def test_decode_jwt_non_verifie(self):
        payload = base64.urlsafe_b64encode(json.dumps(
            {"preferred_username": "supporter.demo"}).encode()
        ).decode().rstrip("=")
        jeton = f"en-tete.{payload}.signature-non-verifiee"
        self.assertEqual(
            decode_jwt_payload_unverified(jeton)["preferred_username"],
            "supporter.demo")
        with self.assertRaises(ValueError):
            decode_jwt_payload_unverified("pas-un-jwt")


class TestConfigurationRealm(unittest.TestCase):
    """Vérifie la structure du realm JSON et du docker-compose fournis."""

    @classmethod
    def setUpClass(cls):
        cls.realm = json.loads(
            (RACINE / "deploy/keycloak/tribune-des-absents-realm.json")
            .read_text(encoding="utf-8"))
        cls.compose = (RACINE / "deploy/keycloak/docker-compose.yml") \
            .read_text(encoding="utf-8")

    def test_realm_et_roles(self):
        self.assertEqual(self.realm["realm"], "tribune-des-absents")
        roles = {r["name"] for r in self.realm["roles"]["realm"]}
        self.assertEqual(roles, {"supporter", "moderateur", "admin"})
        self.assertEqual(self.realm["defaultRoles"], ["supporter"])

    def test_client_web_public_pkce(self):
        client = next(c for c in self.realm["clients"]
                      if c["clientId"] == "tribune-web")
        self.assertTrue(client["publicClient"])
        self.assertTrue(client["standardFlowEnabled"])
        self.assertFalse(client["implicitFlowEnabled"])
        self.assertFalse(client["directAccessGrantsEnabled"])
        self.assertEqual(
            client["attributes"]["pkce.code.challenge.method"], "S256")
        self.assertNotIn("secret", client)

    def test_client_api_confidentiel_secret_change_me(self):
        client = next(c for c in self.realm["clients"]
                      if c["clientId"] == "tribune-api")
        self.assertFalse(client["publicClient"])
        self.assertTrue(client["serviceAccountsEnabled"])
        self.assertTrue(client["secret"].startswith("CHANGE-ME"))

    def test_utilisateurs_demo_sans_vrais_secrets(self):
        for utilisateur in self.realm["users"]:
            for identifiant in utilisateur["credentials"]:
                self.assertTrue(
                    identifiant["value"].startswith("CHANGE-ME"))
                self.assertTrue(identifiant["temporary"])
            self.assertTrue(
                utilisateur["email"].endswith("@example.invalid"))

    def test_compose_importe_le_realm(self):
        self.assertIn("--import-realm", self.compose)
        self.assertIn("tribune-des-absents-realm.json", self.compose)
        self.assertIn("CHANGE-ME", self.compose)
        self.assertIn("start-dev", self.compose)


if __name__ == "__main__":
    unittest.main()
