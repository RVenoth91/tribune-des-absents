"""La Tribune des Absents — modules code v2.

Projet de fan non officiel, non affilié au Paris Saint-Germain,
créé par Venoth RAJASEKARAN.

Modules :
- ``tribune.keycloak`` : intégration Keycloak/OIDC (découverte,
  introspection, rôles, garde de modération) ;
- ``tribune.detecteur`` : détecteur anti-faux billets / fausses
  boutiques pour supporters ;
- ``tribune.demo_venoth_supporters`` : démo du Protocole VENOTH sur
  un agent IA d'assistance aux supporters.
"""

__all__ = ["keycloak", "detecteur", "demo_venoth_supporters"]
__version__ = "2.0.0-lab"
