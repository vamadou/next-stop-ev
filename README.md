# Next Stop EV

Page web autonome qui affiche les bornes de recharge rapide (Superchargeurs Tesla et CCS ≥ 150 kW) le long d'un trajet, en liste et sur une carte, triées par distance depuis la position GPS.

- Un seul fichier : `index.html`, sans serveur ni compilation.
- Le départ, l'arrivée, la clé d'API TomTom facultative et les données relevées restent dans le stockage local du navigateur de chaque utilisateur.
- Sources : OSRM (itinéraire, détours), OpenStreetMap via Overpass (bornes), Nominatim (lieux), TomTom (occupation, facultatif).
