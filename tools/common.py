"""Fonctions partagées par les scripts de mise à jour des données."""
import csv, io, math, re, sys, time, unicodedata, urllib.request

DATAGOUV = "https://www.data.gouv.fr/api/1/datasets/r/"
IRVE_STATIC = DATAGOUV + "4ca78c71-4ea4-475d-bd3a-d4aef88f7bf8"
IRVE_DYNAMIC = DATAGOUV + "89185b1f-f958-4c5b-9282-399a66ecee97"

LOG = []
def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S UTC ", time.gmtime()) + msg
    LOG.append(line); print(line, flush=True)

def download(url, dest, tries=3):
    for n in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "next-stop-ev (GitHub Actions)"})
            with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
                size = 0
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk: break
                    f.write(chunk); size += len(chunk)
            log(f"Téléchargé {url} : {size/1e6:.1f} Mo")
            return size
        except Exception as e:  # réseau instable : on réessaie
            log(f"Échec du téléchargement ({n+1}/{tries}) {url} : {e}")
            time.sleep(10 * (n + 1))
    raise SystemExit(f"Téléchargement impossible : {url}")

def open_csv(path):
    """Ouvre un CSV en détectant l'encodage et le séparateur."""
    raw = open(path, "rb").read(200000)
    enc = "utf-8-sig"
    try: raw.decode(enc)
    except UnicodeDecodeError: enc = "latin-1"
    head = raw.decode(enc, errors="replace").split("\n", 1)[0]
    delim = ";" if head.count(";") > head.count(",") else ","
    csv.field_size_limit(1 << 26)
    f = open(path, newline="", encoding=enc, errors="replace")
    return f, csv.DictReader(f, delimiter=delim)

def truthy(v):
    return str(v).strip().lower() in ("true", "1", "oui", "yes", "vrai")

def num(v):
    try: return float(str(v).replace(",", ".").strip())
    except ValueError: return 0.0

def dist_m(a, b):
    r = math.pi / 180
    dla, dlo = (b[0] - a[0]) * r, (b[1] - a[1]) * r
    h = math.sin(dla / 2) ** 2 + math.cos(a[0] * r) * math.cos(b[0] * r) * math.sin(dlo / 2) ** 2
    return 12742000 * math.asin(math.sqrt(h))

KEYS = ["tesla", "ionity", "fastned", "electra", "total", "allego", "shell", "engie", "vianeo", "powerdot", "power dot",
        "lidl", "zunder", "atlante", "izivia", "freshmile", "bp", "aral", "eni", "plenitude", "e-vadea", "evadea",
        "carrefour", "leclerc", "avia", "q8", "luminus", "enbw", "aldi", "mcdonald"]
def op_key(s):
    """Même normalisation d'opérateur que dans index.html (opKey)."""
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    for k in KEYS:
        if k in s: return re.sub(r"[^a-z0-9]", "", k)
    m = re.search(r"[a-z0-9]+", s)
    return m.group(0) if m else ""
