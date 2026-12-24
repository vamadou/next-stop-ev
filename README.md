# Next Stop EV

Page web autonome qui affiche les bornes de recharge rapide (Superchargeurs Tesla et CCS ≥ 150 kW) le long d'un trajet, en liste et sur une carte, triées par distance depuis la position GPS.

- Un seul fichier : `index.html`, sans serveur ni compilation.
- Le départ, l'arrivée, la clé d'API TomTom facultative et les données relevées restent dans le stockage local du navigateur de chaque utilisateur.
- `stations.json` : bornes rapides d'Europe extraites de l'export public [Open Charge Map](https://github.com/openchargemap/ocm-export) du 22 avril 2026 (Superchargeurs Tesla et CCS ≥ 150 kW). Données Open Charge Map et de ses fournisseurs, sous leurs licences respectives.
- Autres sources : OSRM (itinéraire, détours), OpenStreetMap via Overpass (complément de bornes), Nominatim (lieux), TomTom (occupation, facultatif).
