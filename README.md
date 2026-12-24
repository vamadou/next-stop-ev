# Next Stop EV

Page web autonome qui affiche les bornes de recharge rapide (Superchargeurs Tesla et CCS ≥ 150 kW) le long d'un trajet, en liste et sur une carte, triées par distance depuis la position GPS.

- Un seul fichier : `index.html`, sans serveur ni compilation.
- Le départ, l'arrivée, la clé d'API TomTom facultative et les données relevées restent dans le stockage local du navigateur de chaque utilisateur.
- `ocm-base.json` : bornes rapides d'Europe extraites de l'export public [Open Charge Map](https://github.com/openchargemap/ocm-export) du 22 avril 2026 (Superchargeurs Tesla et CCS ≥ 150 kW). Données Open Charge Map et de ses fournisseurs, sous leurs licences respectives.
- Autres sources : OSRM (itinéraire, détours), OpenStreetMap via Overpass (complément de bornes), Nominatim (lieux), TomTom (occupation, facultatif).

## Mise à jour automatique des données

Deux tâches GitHub Actions publient leurs résultats sur la branche `data`, que la page lit directement :

| Tâche | Fréquence | Ce qu'elle produit |
|---|---|---|
| Base des bornes | chaque nuit | `stations.json` : base nationale française IRVE (data.gouv.fr, Licence Ouverte 2.0) fusionnée avec `ocm-base.json` |
| Occupation des bornes | toutes les 20 minutes | `occupancy.json` : points de charge libres et occupés par site, d'après la base IRVE dynamique |

Lancement manuel : onglet **Actions** du dépôt, choisir la tâche, puis **Run workflow**. Les journaux `build-log.txt` et `occupancy-log.txt` de la branche `data` résument chaque exécution.
