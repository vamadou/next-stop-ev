#!/usr/bin/env python3
"""Construit occupancy.json à partir de la base nationale IRVE dynamique.

Usage : build_occupancy.py DOSSIER (doit contenir pdc_map.json)
Sortie : occupancy.json = {"ts": horodatage ISO, "o": {id_site: [libres, occupés, inconnus, hors service]}}
"""
import json, os, sys, time
from datetime import datetime, timezone, timedelta
from collections import defaultdict
from common import *

out_dir = sys.argv[1] if len(sys.argv) > 1 else "pub"
mp = os.path.join(out_dir, "pdc_map.json")
if not os.path.exists(mp):
    log("pdc_map.json absent : lancez d'abord la mise à jour de la base des bornes"); sys.exit(1)
pdc_map = json.load(open(mp))

tmp = os.path.join(out_dir, "_irve_dynamique.csv")
download(os.environ.get("IRVE_DYNAMIC_URL", IRVE_DYNAMIC), tmp)
f, rd = open_csv(tmp)
cols = rd.fieldnames or []
log(f"IRVE dynamique : colonnes : {', '.join(cols)}")
if "id_pdc_itinerance" not in cols or "occupation_pdc" not in cols:
    log("ERREUR : colonnes attendues absentes ; occupancy.json n'est pas mis à jour"); f.close(); os.remove(tmp); sys.exit(1)

def parse_ts(v):
    try:
        d = datetime.fromisoformat(str(v).strip().replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except ValueError:
        return None

now = datetime.now(timezone.utc); limit = now - timedelta(hours=3)
latest = {}; rows = 0
for row in rd:
    rows += 1
    pdc = (row.get("id_pdc_itinerance") or "").strip()
    if pdc not in pdc_map: continue
    ts = parse_ts(row.get("horodatage"))
    if pdc in latest and ts and latest[pdc][0] and ts < latest[pdc][0]: continue
    latest[pdc] = (ts, (row.get("etat_pdc") or "").strip().lower(), (row.get("occupation_pdc") or "").strip().lower())
f.close(); os.remove(tmp)

occ = defaultdict(lambda: [0, 0, 0, 0]); stale = 0
for pdc, (ts, etat, o) in latest.items():
    c = occ[pdc_map[pdc]]
    if ts is None or ts < limit: c[2] += 1; stale += 1
    elif etat == "hors_service": c[3] += 1
    elif o == "libre": c[0] += 1
    elif o in ("occupe", "occupé", "reserve", "réservé"): c[1] += 1
    else: c[2] += 1
log(f"IRVE dynamique : {rows} lignes, {len(latest)} points de charge suivis sur {len(pdc_map)}, {len(occ)} sites, {stale} relevés de plus de 3 h")
json.dump({"ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "o": occ},
          open(os.path.join(out_dir, "occupancy.json"), "w"), separators=(",", ":"))
open(os.path.join(out_dir, "occupancy-log.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
