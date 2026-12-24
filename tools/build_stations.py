#!/usr/bin/env python3
"""Reconstruit stations.json : base nationale IRVE (France) + extrait Open Charge Map (reste de l'Europe).

Usage : build_stations.py DOSSIER_SORTIE
Sorties : stations.json, pdc_map.json, build-log.txt
"""
import json, os, re, sys, time
from collections import defaultdict
from common import *

out_dir = sys.argv[1] if len(sys.argv) > 1 else "pub"
os.makedirs(out_dir, exist_ok=True)
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN_KW = 150

def finish(code=0):
    open(os.path.join(out_dir, "build-log.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
    sys.exit(code)

ocm = json.load(open(os.path.join(root, "ocm-base.json"), encoding="utf-8"))
log(f"Extrait Open Charge Map : {len(ocm['s'])} sites ({ocm['src']})")

# ---------- 1. base nationale IRVE (statique) ----------
src = os.environ.get("IRVE_STATIC_URL", IRVE_STATIC)
tmp = os.path.join(out_dir, "_irve_statique.csv")
download(src, tmp)
f, rd = open_csv(tmp)
cols = rd.fieldnames or []
log(f"IRVE statique : {len(cols)} colonnes : {', '.join(cols)}")
need = ["id_pdc_itinerance", "puissance_nominale", "prise_type_combo_ccs"]
missing = [c for c in need if c not in cols]
if missing:
    log(f"ERREUR : colonnes absentes {missing} ; le schéma a changé, stations.json n'est pas reconstruit")
    f.close(); os.remove(tmp); finish(1)

def coords(row):
    for la, lo in (("consolidated_latitude", "consolidated_longitude"), ("latitude", "longitude")):
        if row.get(la) and row.get(lo):
            return num(row[la]), num(row[lo])
    m = re.findall(r"-?\d+(?:\.\d+)?", row.get("coordonneesXY") or "")
    if len(m) >= 2:
        return float(m[1]), float(m[0])   # le schéma donne [longitude, latitude]
    return 0.0, 0.0

def town(row):
    if row.get("consolidated_commune"): return row["consolidated_commune"].strip()
    m = re.search(r"\b\d{5}\s+(.+?)\s*$", row.get("adresse_station") or "")
    return m.group(1).strip() if m else ""

rows = 0; kept = {}
for row in rd:
    rows += 1
    pdc = (row.get("id_pdc_itinerance") or "").strip()
    if not pdc or pdc.lower().startswith("non concern"): continue
    kw = num(row.get("puissance_nominale"))
    if kw > 2000: kw /= 1000            # quelques producteurs publient des watts
    brand = " ".join(filter(None, [row.get("nom_enseigne"), row.get("nom_operateur"), row.get("nom_amenageur")]))
    tesla = "tesla" in brand.lower()
    if not (truthy(row.get("prise_type_combo_ccs")) or tesla): continue
    if kw < MIN_KW or kw > 1000: continue
    lat, lon = coords(row)
    if not (41 < lat < 52 and -6 < lon < 10): continue
    prev = kept.get(pdc)
    if prev and (row.get("date_maj") or "") < prev["maj"]: continue
    kept[pdc] = dict(pdc=pdc, lat=lat, lon=lon, kw=kw, tesla=tesla, maj=row.get("date_maj") or "",
                     op=(row.get("nom_enseigne") or row.get("nom_operateur") or row.get("nom_amenageur") or "").strip(),
                     name=(row.get("nom_station") or "").strip(), town=town(row),
                     st=(row.get("id_station_itinerance") or "").strip())
f.close(); os.remove(tmp)
log(f"IRVE statique : {rows} lignes lues, {len(kept)} points de charge CCS/Tesla ≥ {MIN_KW} kW")
if len(kept) < int(os.environ.get("MIN_PDC","2000")):
    log("ERREUR : trop peu de points de charge retenus, fichier source suspect ; stations.json n'est pas reconstruit")
    finish(1)

# ---------- 2. regroupement en sites (même opérateur à moins de 120 m) ----------
grid = defaultdict(list); sites = []
for p in sorted(kept.values(), key=lambda p: (p["st"], p["pdc"])):
    ok = "tesla" if p["tesla"] else op_key(p["op"])
    cell = (int(p["lat"] * 500), int(p["lon"] * 500))
    hit = None
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for s in grid[(cell[0] + dx, cell[1] + dy)]:
                if s["ok"] == ok and dist_m((s["lat"], s["lon"]), (p["lat"], p["lon"])) < 120: hit = s
    if hit:
        hit["pdcs"].append(p["pdc"]); hit["kw"] = max(hit["kw"], p["kw"])
    else:
        s = dict(lat=p["lat"], lon=p["lon"], ok=ok, op="Tesla Supercharger" if p["tesla"] else p["op"], name=p["name"],
                 town=p["town"], kw=p["kw"], tesla=p["tesla"], pdcs=[p["pdc"]], sid="f" + re.sub(r"[^A-Za-z0-9]", "", p["st"] or p["pdc"])[:28])
        sites.append(s); grid[cell].append(s)
seen = set()
for s in sites:                      # identifiants de site uniques
    base, n = s["sid"], 1
    while s["sid"] in seen: n += 1; s["sid"] = f"{base}_{n}"
    seen.add(s["sid"])
log(f"IRVE : {len(sites)} sites, dont {sum(s['tesla'] for s in sites)} Tesla")

# ---------- 3. fusion avec l'extrait Open Charge Map ----------
def near(lat, lon, ok):
    cell = (int(lat * 500), int(lon * 500))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for s in grid[(cell[0] + dx, cell[1] + dy)]:
                if (s["ok"] == ok or not s["ok"] or not ok) and dist_m((s["lat"], s["lon"]), (lat, lon)) < 150: return s
    return None

rows_out = [[round(s["lat"], 5), round(s["lon"], 5), s["op"][:40], s["name"][:60], s["town"][:40], int(round(s["kw"])),
             len(s["pdcs"]), 1 if s["tesla"] else 0, s["sid"]] for s in sites]
added = dup = 0
for r in ocm["s"]:
    ok = "tesla" if r[7] else op_key(r[2] or r[3])
    if near(r[0], r[1], ok): dup += 1; continue
    rows_out.append(r[:8] + [""]); added += 1
log(f"Open Charge Map : {added} sites ajoutés, {dup} doublons de la base IRVE écartés")
rows_out.sort(key=lambda r: (r[0], r[1]))

stamp = time.strftime("%d/%m/%Y", time.gmtime())
json.dump({"src": f"Base nationale IRVE (data.gouv.fr) du {stamp} + Open Charge Map (avril 2026)", "n": len(rows_out), "s": rows_out},
          open(os.path.join(out_dir, "stations.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
json.dump({p: s["sid"] for s in sites for p in s["pdcs"]},
          open(os.path.join(out_dir, "pdc_map.json"), "w", encoding="utf-8"), separators=(",", ":"))
log(f"stations.json : {len(rows_out)} sites ; pdc_map.json : {sum(len(s['pdcs']) for s in sites)} points de charge")
finish(0)
