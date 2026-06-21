import hashlib
import http.server
import json
import mimetypes
import os
import re
import secrets
import smtplib
import socketserver
import sys
import traceback
import uuid
import webbrowser
import io
import csv
from datetime import datetime, timezone
from email.message import EmailMessage
from urllib.parse import parse_qs, urlparse

# ─── Détection PyInstaller ──────────────────────────────────────────
_BUNDLED = getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS')
if _BUNDLED:
    _base = os.path.dirname(sys.executable)
    # Frontend : d'abord à côté de l'exe, puis dans le bundle PyInstaller
    _candidate = os.path.join(_base, "dist")
    if os.path.isdir(_candidate):
        FRONTEND_DIST = _candidate
    else:
        FRONTEND_DIST = os.path.join(sys._MEIPASS, "agrogeo-v2", "frontend", "dist")
else:
    _base = os.path.dirname(os.path.abspath(__file__))
    FRONTEND_DIST = os.path.join(_base, "agrogeo-v2", "frontend", "dist")

DATA_DIR = os.path.join(_base, "data")
UPLOADS_DIR = os.path.join(_base, "uploads")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
BASE_DIR = _base
ADMIN_EMAIL = "75.hachemnajjar@gmail.com"
PORT = 8000

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(UPLOADS_DIR, exist_ok=True)

# ─── SMTP Config ─────────────────────────────────────────────────
SMTP_SERVER = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASS = os.environ.get("SMTP_PASS", "")
RESET_TOKENS_FILE = os.path.join(DATA_DIR, "reset_tokens.json")

# ─── Persistance JSON ────────────────────────────────────────────
def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)

def save_reset_tokens(tokens):
    with open(RESET_TOKENS_FILE, "w", encoding="utf-8") as f:
        json.dump(tokens, f, indent=2, ensure_ascii=False)

def send_email(to, subject, body):
    if not SMTP_PASS:
        print(f"--- EMAIL (SMTP not configured) ---")
        print(f"To: {to}")
        print(f"Subject: {subject}")
        print(f"Body: {body}")
        print(f"-----------------------------------")
        return
    msg = EmailMessage()
    msg.set_content(body)
    msg["Subject"] = subject
    msg["From"] = SMTP_USER
    msg["To"] = to
    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as s:
            s.starttls()
            s.login(SMTP_USER, SMTP_PASS)
            s.send_message(msg)
    except Exception as e:
        print(f"SMTP error: {e}")

USERS = load_users()
RESET_TOKENS = {}
if os.path.exists(RESET_TOKENS_FILE):
    try:
        with open(RESET_TOKENS_FILE, "r", encoding="utf-8") as f:
            RESET_TOKENS = json.load(f)
    except (json.JSONDecodeError, OSError):
        RESET_TOKENS = {}
PARCELLES = {}
FORAGES = {}
SESSIONS = {}
IMPORT_HISTORY = {}
REPORTS = {}

# ─── Helpers ──────────────────────────────────────────────────────
def now_iso():
    return datetime.now(timezone.utc).isoformat()

def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def to_number(val, default=0):
    if val is None:
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default

def create_token():
    return secrets.token_urlsafe(32)

def json_response(handler, data, status=200):
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("X-Content-Type-Options", "nosniff")
    handler.send_header("X-Frame-Options", "DENY")
    handler.send_header("X-XSS-Protection", "1; mode=block")
    handler.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
    handler.end_headers()
    handler.wfile.write(body)


# ─── Données par défaut ──────────────────────────────────────────
DEFAULT_PLANTS = [
    {"id": 1, "name": "Blé dur", "category": "céréalière", "compatibilityPct": 85,
     "waterNeedMmYear": 450, "cycleDays": 150, "yieldMeanTPerHa": 6.5,
     "salinityToleranceEc": 4.0, "soilPreference": "Argilo-limoneux",
     "irrigationType": "Goutte-à-goutte", "notes": "Résistant à la sécheresse, bon rendement en zones arides"},
    {"id": 2, "name": "Orge", "category": "céréalière", "compatibilityPct": 80,
     "waterNeedMmYear": 400, "cycleDays": 130, "yieldMeanTPerHa": 5.0,
     "salinityToleranceEc": 6.0, "soilPreference": "Léger à argileux",
     "irrigationType": "Goutte-à-goutte", "notes": "Très tolérant au sel, idéal pour sols dégradés"},
    {"id": 3, "name": "Tomate", "category": "maraîchère", "compatibilityPct": 75,
     "waterNeedMmYear": 600, "cycleDays": 120, "yieldMeanTPerHa": 40.0,
     "salinityToleranceEc": 2.5, "soilPreference": "Sablo-limoneux",
     "irrigationType": "Goutte-à-goutte", "notes": "Culture à forte valeur ajoutée, sensible au sel"},
    {"id": 13, "name": "Luzerne", "category": "fourragère", "compatibilityPct": 70,
     "waterNeedMmYear": 800, "cycleDays": 365, "yieldMeanTPerHa": 15.0,
     "salinityToleranceEc": 3.0, "soilPreference": "Profond, argilo-calcaire",
     "irrigationType": "Aspersion", "notes": "Fixatrice d'azote, excellente rotation"},
    {"id": 11, "name": "Piment", "category": "maraîchère", "compatibilityPct": 70,
     "waterNeedMmYear": 500, "cycleDays": 120, "yieldMeanTPerHa": 20.0,
     "salinityToleranceEc": 1.5, "soilPreference": "Sablo-limoneux, drainé",
     "irrigationType": "Goutte-à-goutte", "notes": "Exigeant en chaleur, paillage recommandé"},
    {"id": 14, "name": "Pastèque", "category": "maraîchère", "compatibilityPct": 65,
     "waterNeedMmYear": 400, "cycleDays": 90, "yieldMeanTPerHa": 35.0,
     "salinityToleranceEc": 2.0, "soilPreference": "Sableux, bien drainé",
     "irrigationType": "Goutte-à-goutte", "notes": "Culture d'été, tolérance modérée au sel"},
]

DEFAULT_PARTNERS = [
    {"id": 1, "name": "GéoService Algérie", "specialty": "Études géologiques",
     "location": "Alger", "rating": 4.8, "contact": "contact@geoservice.dz",
     "website": "https://geoservice.dz", "description": "Études géologiques, géophysiques et hydrogéologiques"},
    {"id": 2, "name": "AquaDrill", "specialty": "Forage d'eau",
     "location": "Oran", "rating": 4.6, "contact": "info@aquadrill.dz",
     "website": "https://aquadrill.dz", "description": "Forage d'eau potable et d'irrigation"},
]

IMPORT_SCHEMAS = {
    "parcelles": {
        "required": ["name", "location", "superficieHa"],
        "fields": ["name", "location", "superficieHa", "soilType", "humidityPct", "salinityDs", "latitude", "longitude", "notes"],
    },
    "forages": {
        "required": ["name", "latitude", "longitude"],
        "fields": ["name", "latitude", "longitude", "depth", "debit", "staticLevel", "dynamicLevel", "parcelId"],
    },
}


def generate_csv_template(fields):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(fields)
    writer.writerow([f"exemple_{f}" for f in fields])
    return output.getvalue()


def parse_csv_data(content):
    reader = csv.DictReader(io.StringIO(content))
    return list(reader)


def build_sample_analysis(parcel):
    salinity = to_number(parcel.get("salinityDs", 2))
    humidity = to_number(parcel.get("humidityPct", 40))
    return {
        "ph": round(7.2 - salinity * 0.2, 1),
        "conductivity": round(1.5 + salinity * 0.4, 1),
        "salinity": salinity,
        "humidity": humidity,
        "organicMatter": round(2.5 - salinity * 0.2, 1),
        "nitrogen": round(0.15 - salinity * 0.01, 2),
        "phosphorus": round(0.03 - salinity * 0.002, 2),
        "potassium": round(0.25 - salinity * 0.01, 2),
        "texture": "Argilo-limoneux",
        "drainage": "Moyen",
        "irrigationAdvice": "Irrigation goutte-à-goutte recommandée" if salinity > 2 else "Irrigation standard",
        "score": min(100, max(0, int(75 - salinity * 8 + humidity * 0.2))),
    }


def parse_multipart(handler):
    content_type = handler.headers.get("Content-Type", "")
    if "boundary=" not in content_type:
        return {}
    boundary = content_type.split("boundary=")[1].split(";")[0].strip()
    if boundary.startswith('"') and boundary.endswith('"'):
        boundary = boundary[1:-1]
    content_length = int(handler.headers.get("Content-Length", 0))
    raw = handler.rfile.read(content_length)
    result = {}
    for part in raw.split(b"--" + boundary.encode()):
        if not part or part.strip() == b"--" or part.strip() == b"--\r\n":
            continue
        header_end = part.find(b"\r\n\r\n")
        if header_end == -1:
            continue
        headers_raw = part[:header_end].decode("utf-8", errors="ignore")
        body_data = part[header_end + 4:]
        if body_data.endswith(b"\r\n"):
            body_data = body_data[:-2]
        disposition_match = re.search(r'name="([^"]*)"', headers_raw)
        if not disposition_match:
            continue
        field_name = disposition_match.group(1)
        filename_match = re.search(r'filename="([^"]*)"', headers_raw)
        if filename_match:
            result[field_name] = {
                "filename": filename_match.group(1),
                "data": body_data,
            }
        else:
            result[field_name] = body_data.decode("utf-8", errors="ignore").strip()
    return result


# ─── Handler HTTP ─────────────────────────────────────────────────
class AgroGeoHandler(http.server.SimpleHTTPRequestHandler):

    def log_message(self, format, *args):
        pass

    def parse_json_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            return {}
        try:
            return json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return {}

    def get_token(self):
        auth = self.headers.get("Authorization", "")
        if auth.startswith("Bearer "):
            return auth[7:]
        return None

    def current_user(self):
        token = self.get_token()
        if not token:
            return None
        for user in USERS.values():
            if user.get("token") == token:
                return user
        return None

    # ─── GET ─────────────────────────────────────────────────────
    def do_GET(self):
        path = urlparse(self.path).path
        query = parse_qs(urlparse(self.path).query)

        # ── Status ───────────────────────────────────────────────
        if path == "/api/health" or path == "/status":
            return json_response(self, {"status": "ok", "app": "AgroGeo", "version": "2.0.0"})

        # ── Dashboard ────────────────────────────────────────────
        if path == "/dashboard":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            user_parcelles = [p for p in PARCELLES.values() if p.get("userId") == user["id"]]
            return json_response(self, {
                "totalParcelles": len(user_parcelles),
                "totalSuperficie": sum(to_number(p.get("superficieHa", 0)) for p in user_parcelles),
                "parcelles": user_parcelles,
                "plants": DEFAULT_PLANTS,
                "partners": DEFAULT_PARTNERS,
                "geological_layers": [
                    {"name": "Calcaire", "depth": "0-15m", "thickness": "15m", "description": "Calcaire fracturé avec karst"},
                    {"name": "Marnes", "depth": "15-40m", "thickness": "25m", "description": "Marnes grises imperméables"},
                    {"name": "Grès", "depth": "40-70m", "thickness": "30m", "description": "Grès argileux aquifère"},
                    {"name": "Argiles", "depth": "70-100m", "thickness": "30m", "description": "Argiles compactes"},
                ],
            })

        # ── Search ───────────────────────────────────────────────
        if path == "/search":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            term = query.get("query", [""])[0].lower()
            matches = []
            for p in PARCELLES.values():
                if p.get("userId") != user["id"]:
                    continue
                if term in p["name"].lower() or term in p.get("location", "").lower() or term in p.get("soilType", "").lower():
                    matches.append({"type": "parcelle", "id": p["id"], "name": p["name"], "location": p.get("location", "")})
            for plant in DEFAULT_PLANTS:
                if term in plant["name"].lower() or term in plant.get("notes", "").lower():
                    matches.append({"type": "plant", "name": plant["name"], "notes": plant.get("notes", "")})
            for partner in DEFAULT_PARTNERS:
                if term in partner["name"].lower() or term in partner.get("specialty", "").lower():
                    matches.append({"type": "partner", "name": partner["name"], "specialty": partner.get("specialty", "")})
            return json_response(self, {"query": term, "results": matches})

        # ── Parcelles ────────────────────────────────────────────
        if path == "/parcelles":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            results = [p for p in PARCELLES.values() if p.get("userId") == user["id"]]
            results.sort(key=lambda x: x.get("createdAt", ""), reverse=True)
            return json_response(self, results)

        if path.startswith("/parcelles/"):
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parts = path.strip("/").split("/")
            parcelle_id = parts[1] if len(parts) >= 2 else None
            parcel = PARCELLES.get(parcelle_id)
            if not parcel or parcel.get("userId") != user["id"]:
                return json_response(self, {"error": "Parcelle introuvable"}, status=404)
            if len(parts) == 2:
                return json_response(self, parcel)
            if len(parts) == 3 and parts[2] == "analysis":
                analysis = parcel.get("analysis") or build_sample_analysis(parcel)
                return json_response(self, analysis)
        if path == "/auth/reset-password":
            token = query.get("token", [None])[0]
            if token and token in RESET_TOKENS:
                html = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="UTF-8"><title>Réinitialisation mot de passe</title>
<style>
body {{ font-family: Arial; display:flex; align-items:center; justify-content:center; min-height:100vh; background:#EAF3DE; margin:0; }}
.card {{ background:#fff; border-radius:16px; padding:40px; width:380px; box-shadow:0 20px 60px rgba(0,0,0,0.1); }}
h1 {{ color:#1D9E75; font-size:24px; text-align:center; }}
input {{ width:100%; padding:10px 14px; border:1px solid #E5E7EB; border-radius:8px; font-size:14px; box-sizing:border-box; margin-bottom:12px; }}
button {{ width:100%; padding:10px; background:#2e7d32; color:#fff; border:none; border-radius:8px; font-size:15px; font-weight:600; cursor:pointer; }}
.msg {{ padding:8px 12px; border-radius:8px; font-size:13px; margin-bottom:12px; }}
</style></head>
<body><div class="card">
<h1>AgroGeo</h1>
<p style="text-align:center;color:#6B7280">Nouveau mot de passe</p>
<div id="msg"></div>
<input type="password" id="pw1" placeholder="Nouveau mot de passe (6+ caractères)" minlength="6" />
<input type="password" id="pw2" placeholder="Confirmer le mot de passe" />
<button onclick="resetPw()">Réinitialiser</button>
<script>
function resetPw() {{ var p1=document.getElementById('pw1').value,p2=document.getElementById('pw2').value,msg=document.getElementById('msg');
if(p1.length<6){{msg.innerHTML='<div class=msg style=background:#FEE2E2;color:#DC2626>Minimum 6 caractères</div>';return}}
if(p1!==p2){{msg.innerHTML='<div class=msg style=background:#FEE2E2;color:#DC2626>Les mots de passe ne correspondent pas</div>';return}}
fetch('/auth/reset-password',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{token:'{token}',password:p1}})}})
.then(r=>r.json()).then(d=>{{msg.innerHTML='<div class=msg style=background:#D1FAE5;color:#065F46>'+d.message+'</div>';setTimeout(function(){{window.location.href='/login'}},2000)}})
.catch(function(){{msg.innerHTML='<div class=msg style=background:#FEE2E2;color:#DC2626>Erreur serveur</div>'}});
}}
</script></div></body></html>"""
                body = html.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(body)
                return
            return json_response(self, {"error": "Lien invalide ou expiré"}, status=404)

        # ── Forages ──────────────────────────────────────────────
        if path == "/forages":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            pid = query.get("parcelId", [None])[0]
            results = [f for f in FORAGES.values() if f.get("user_id") == user["id"]]
            if pid:
                results = [f for f in results if f.get("parcelId") == pid]
            return json_response(self, results)

        # ── Water quality ────────────────────────────────────────
        if path == "/water-quality":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcel_id = query.get("parcelId", [None])[0]
            parcel = PARCELLES.get(parcel_id) if parcel_id else None
            salinity = to_number(parcel.get("salinityDs", 2) if parcel else 2)
            pH_val = 7.2 - salinity * 0.3
            chlorures = int(150 + salinity * 80)
            sulfates = int(100 + salinity * 40)
            nitrates = int(18 + salinity * 2)
            tds = chlorures * 2 + sulfates * 1.5 + nitrates * 3
            sar = round(4.0 + salinity * 0.25, 1)
            ce = round(1.2 + salinity * 0.4, 1)
            durete = "Dure" if tds > 800 else "Moyenne" if tds > 400 else "Douce"
            potable = pH_val >= 6.5 and pH_val <= 8.5 and chlorures <= 350 and sulfates <= 400 and nitrates <= 50
            return json_response(self, {
                "ph": round(pH_val, 1),
                "ce": ce,
                "tds": tds,
                "sar": sar,
                "chlorures": chlorures,
                "sulfates": sulfates,
                "nitrates": nitrates,
                "durete": durete,
                "potable": potable,
                "usage_recommendations": {
                    "irrigation_goutte": True,
                    "irrigation_aspersion": ce < 2.5,
                    "abreuvement_animal": potable,
                    "consommation_humaine": potable,
                },
                "parcelId": parcel_id,
                "updatedAt": now_iso(),
            })

        # ── Partners ─────────────────────────────────────────────
        if path == "/partners":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            return json_response(self, DEFAULT_PARTNERS)

        # ── Soil data ────────────────────────────────────────────
        if path.startswith("/soil-data/") and len(path.strip("/").split("/")) == 2:
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcel_id = path.split("/")[-1]
            parcel = PARCELLES.get(parcel_id)
            if not parcel:
                return json_response(self, {"error": "Parcelle introuvable"}, status=404)
            return json_response(self, {
                "parcelId": parcel_id,
                "texture": parcel.get("soilType", "Argilo-limoneux"),
                "organicMatterPct": 2.5,
                "salinityEc": parcel.get("salinityDs", 0),
                "pH": 7.6,
                "waterRetentionCapacity": 35,
                "hydraulicConductivity": 0.5,
                "CEC": 25,
                "carbonates": 12,
                "gypse": 0.5,
                "NPK": {"N": 0.15, "P": 0.03, "K": 0.25},
                "depth": 120,
                "drainage": "moyen",
            })

        # ── Economic data ────────────────────────────────────────
        if path.startswith("/economic-data/") and len(path.strip("/").split("/")) == 2:
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcel_id = path.split("/")[-1]
            parcel = PARCELLES.get(parcel_id)
            superficie = to_number(parcel.get("superficieHa", 10)) if parcel else 10
            return json_response(self, {
                "parcelId": parcel_id,
                "investissementInitial": round(superficie * 150000, 2),
                "coutOperationnelAnnuel": round(superficie * 45000, 2),
                "revenuEstime": round(superficie * 120000, 2),
                "roi": 25.5,
                "seuilRentabiliteAnnees": 4,
                "updatedAt": now_iso(),
            })

        # ── Satellite ────────────────────────────────────────────
        if path == "/satellite":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcel_id = query.get("parcelId", [None])[0]
            parcel = PARCELLES.get(parcel_id) if parcel_id else None
            humidity = to_number(parcel.get("humidityPct", 40) if parcel else 40)
            salinity = to_number(parcel.get("salinityDs", 2) if parcel else 2)
            base_ndvi = max(0.15, min(0.75, 0.25 + humidity * 0.006 - salinity * 0.03))
            months = ["2024-01","2024-02","2024-03","2024-04","2024-05","2024-06",
                      "2024-07","2024-08","2024-09","2024-10","2024-11","2024-12"]
            seasonal = [0.7, 0.75, 0.9, 1.0, 0.95, 0.85, 0.75, 0.8, 0.9, 0.95, 0.85, 0.7]
            indices = []
            for i, m in enumerate(months):
                factor = seasonal[i]
                ndvi = round(base_ndvi * factor, 2)
                savi = round(ndvi * 0.87, 2)
                ndwi = round(-0.3 + ndvi * 0.6 + (100 - humidity) * 0.001, 2)
                evi = round(ndvi * 0.82 + 0.1, 2)
                indices.append({"date": m, "NDVI": ndvi, "SAVI": savi, "NDWI": ndwi, "EVI": evi})
            land_cover = [
                {"type": "Végétation dense", "pct": int(20 + base_ndvi * 20), "color": "#1D9E75"},
                {"type": "Végétation clairsemée", "pct": int(20 + (1 - base_ndvi) * 10), "color": "#85BB65"},
                {"type": "Sol nu", "pct": int(25 - base_ndvi * 15), "color": "#D4A574"},
                {"type": "Plans d'eau", "pct": 5, "color": "#3B82F6"},
                {"type": "Zones urbaines", "pct": 8, "color": "#6B7280"},
                {"type": "Autre", "pct": 7, "color": "#E5E7EB"},
            ]
            return json_response(self, {
                "indices": indices,
                "landCover": land_cover,
                "current": indices[-1] if indices else None,
                "parcelId": parcel_id,
            })

        # ── Satellite data ───────────────────────────────────────
        if path.startswith("/satellite-data/"):
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcel_id = path.split("/")[-1]
            parcel = PARCELLES.get(parcel_id)
            humidity = to_number(parcel.get("humidityPct", 40)) if parcel else 40
            base_ndvi = max(0.15, min(0.75, 0.25 + humidity * 0.006))
            months = ["2024-01","2024-02","2024-03","2024-04","2024-05","2024-06",
                      "2024-07","2024-08","2024-09","2024-10","2024-11","2024-12"]
            seasonal = [0.7, 0.75, 0.9, 1.0, 0.95, 0.85, 0.75, 0.8, 0.9, 0.95, 0.85, 0.7]
            indices = []
            for i, m in enumerate(months):
                ndvi = round(base_ndvi * seasonal[i], 2)
                indices.append({"date": m, "NDVI": ndvi, "SAVI": round(ndvi * 0.87, 2),
                                "NDWI": round(-0.3 + ndvi * 0.6, 2), "EVI": round(ndvi * 0.82 + 0.1, 2)})
            bands = {"B2": "Blue", "B3": "Green", "B4": "Red", "B5": "Red Edge", "B8": "NIR"}
            return json_response(self, {"parcelId": parcel_id, "indices": indices, "bands": bands})

        # ── AI ───────────────────────────────────────────────────
        if path == "/ai/drilling":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcel_id = query.get("parcelId", [None])[0]
            parcel = PARCELLES.get(parcel_id) if parcel_id else None
            salinity = to_number(parcel.get("salinityDs", 2) if parcel else 2)
            humidity = to_number(parcel.get("humidityPct", 40) if parcel else 40)
            depth = salinity * 15 + 50 + (50 - humidity) * 0.3
            debit = max(2, 15 - salinity * 2 + humidity * 0.1)
            prob = max(50, min(98, 85 - salinity * 5 + humidity * 0.3))
            litho = "Calcaire fracturé" if salinity < 2 else "Marnes et grès" if salinity < 4 else "Argiles profondes"
            nappe = "Superficielle (<30m)" if depth < 50 else "Moyenne (30-60m)" if depth < 75 else "Profonde (>60m)"
            return json_response(self, {
                "recommendedDepth": round(depth, 1),
                "successProbability": round(prob, 1),
                "estimatedFlow": round(debit, 1),
                "details": {
                    "Lithologie": litho,
                    "Nappe": nappe,
                    "Débit estimé": f"{debit:.1f} L/s",
                    "Rabattement": f"{round(8 + salinity * 1.5, 1)} m",
                    "Salinité": f"{salinity} dS/m",
                },
                "parcelId": parcel_id,
            })

        if path == "/ai/crop-recommend":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcel_id = query.get("parcelId", [None])[0]
            parcel = PARCELLES.get(parcel_id) if parcel_id else None
            salinity = to_number(parcel.get("salinityDs", 2) if parcel else 2)
            soil_type = parcel.get("soilType", "Argilo-limoneux") if parcel else "Argilo-limoneux"
            humidity = to_number(parcel.get("humidityPct", 40) if parcel else 40)
            recommendations = []
            for plant in DEFAULT_PLANTS:
                score = plant.get("compatibilityPct", 50)
                salinity_tol = plant.get("salinityToleranceEc", 3)
                if salinity <= salinity_tol:
                    score = min(98, score + 5)
                else:
                    score = max(10, score - 15)
                if humidity > 60:
                    score = min(98, score + 3)
                if soil_type.lower() in ["argileux", "argilo-limoneux"] and plant.get("category") in ["céréalière", "méditerranéenne"]:
                    score = min(98, score + 5)
                reason = (
                    "Excellente adaptation au sol et au climat"
                    if score >= 85 else
                    "Bonne compatibilité avec irrigation"
                    if score >= 65 else
                    "Nécessite des amendements"
                )
                recommendations.append({
                    "name": plant["name"],
                    "score": round(score),
                    "reason": reason,
                    "waterNeedMmYear": plant.get("waterNeedMmYear", 500),
                    "cycleDays": plant.get("cycleDays", 180),
                    "yieldMeanTPerHa": plant.get("yieldMeanTPerHa", 5),
                })
            recommendations.sort(key=lambda x: x["score"], reverse=True)
            return json_response(self, {
                "recommendations": recommendations,
                "soilType": soil_type,
                "salinity": salinity,
                "parcelId": parcel_id,
            })

        if path == "/ai/yield-predict":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcel_id = query.get("parcelId", [None])[0]
            parcel = PARCELLES.get(parcel_id) if parcel_id else None
            salinity = to_number(parcel.get("salinityDs", 2) if parcel else 2)
            humidity = to_number(parcel.get("humidityPct", 40) if parcel else 40)
            base = 5.0
            base += (50 - humidity) * 0.02
            base -= salinity * 0.3
            base = max(2, base)
            predictions = []
            for offset in range(6):
                year = 2026 + offset
                trend = 1 + offset * 0.05
                variability = 0.1 + offset * 0.02
                predicted = round(base * trend, 1)
                pred_min = round(predicted * (1 - variability), 1)
                pred_max = round(predicted * (1 + variability), 1)
                predictions.append({"year": year, "predicted": predicted, "min": pred_min, "max": pred_max})
            return json_response(self, {
                "predictions": predictions,
                "trend": "haussière" if predictions[-1]["predicted"] > predictions[0]["predicted"] else "baissière",
                "uncertaintyPct": 20,
                "parcelId": parcel_id,
            })

        # ── Crops catalog ────────────────────────────────────────
        if path == "/crops-catalog":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            return json_response(self, DEFAULT_PLANTS)

        if path.startswith("/crops-catalog/category/"):
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            category = path.split("/")[-1]
            filtered = [p for p in DEFAULT_PLANTS if p.get("category") == category]
            return json_response(self, filtered)

        if path.startswith("/crops-catalog/") and len(path.strip("/").split("/")) == 2:
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            plant_id = int(path.split("/")[-1])
            plant = next((p for p in DEFAULT_PLANTS if p["id"] == plant_id), None)
            if not plant:
                return json_response(self, {"error": "Plante introuvable"}, status=404)
            return json_response(self, plant)

        # ── Reports ──────────────────────────────────────────────
        if path == "/reports":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            pid = query.get("parcelId", [None])[0]
            report_type = query.get("type", [None])[0]
            results = [v for v in REPORTS.values() if v.get("userId") == user["id"]]
            if pid:
                results = [r for r in results if r.get("parcelId") == pid]
            if report_type:
                results = [r for r in results if r.get("type") == report_type]
            results.sort(key=lambda x: x.get("createdAt", ""), reverse=True)
            return json_response(self, results)

        # ── Admin ────────────────────────────────────────────────
        if path == "/admin/pending-users":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            if user.get("role") != "admin":
                return json_response(self, {"error": "Forbidden"}, status=403)
            pending = [
                {"id": u["id"], "email": email, "name": u["name"], "created_at": u.get("created_at", "")}
                for email, u in USERS.items()
                if not u.get("approved")
            ]
            return json_response(self, pending)

        # ── Import history ───────────────────────────────────────
        if path == "/import/history":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            results = [v for v in IMPORT_HISTORY.values() if v.get("userId") == user["id"]]
            results.sort(key=lambda x: x.get("createdAt", ""), reverse=True)
            return json_response(self, results)

        # ── Import templates ─────────────────────────────────────
        if path.startswith("/import/templates/"):
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            import_type = path.split("/")[-1]
            schema = IMPORT_SCHEMAS.get(import_type)
            if not schema:
                return json_response(self, {"error": "Type inconnu"}, status=404)
            csv_content = generate_csv_template(schema["fields"])
            body = csv_content.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", f'attachment; filename="{import_type}_template.csv"')
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        # ── Downloads ────────────────────────────────────────────
        if path == "/downloads/desktop":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            edition = query.get("edition", ["community"])[0]
            platform = query.get("platform", ["win"])[0]
            builds = {
                "win": {"name": f"AgroGeo-{edition}-2.0.0-win-x64.exe", "size": "180 MB", "url": f"/downloads/desktop/file?edition={edition}&platform=win"},
                "linux": {"name": f"AgroGeo-{edition}-2.0.0-linux-x86_64.AppImage", "size": "165 MB", "url": f"/downloads/desktop/file?edition={edition}&platform=linux"},
                "mac": {"name": f"AgroGeo-{edition}-2.0.0-mac-universal.dmg", "size": "185 MB", "url": f"/downloads/desktop/file?edition={edition}&platform=mac"},
                "android": {"name": f"AgroGeo-{edition}-2.0.0-android-arm64.apk", "size": "45 MB", "url": f"/downloads/desktop/file?edition={edition}&platform=android"},
                "ios": {"name": f"AgroGeo-{edition}-2.0.0-ios-universal.ipa", "size": "50 MB", "url": f"/downloads/desktop/file?edition={edition}&platform=ios"},
            }
            build = builds.get(platform, builds["win"])
            return json_response(self, {"version": "2.0.0", "edition": edition, "platforms": builds, "current": build})

        if path.startswith("/downloads/desktop/file"):
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            edition = query.get("edition", ["community"])[0]
            platform = query.get("platform", ["win"])[0]
            pkg = f"AgroGeo-{edition}-2.0.0-{platform}"
            desktop_dir = os.path.join(BASE_DIR, "agrogeo-v2", "desktop")
            candidates = []
            for f in os.listdir(desktop_dir):
                if f.startswith(pkg):
                    candidates.append(os.path.join(desktop_dir, f))
            if candidates:
                filepath = max(candidates, key=os.path.getmtime)
                body = open(filepath, "rb").read()
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Disposition", f'attachment; filename="{os.path.basename(filepath)}"')
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            placeholder = f"Build {edition}/{platform} — téléchargez depuis le repository GitHub".encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(placeholder)))
            self.end_headers()
            self.wfile.write(placeholder)
            return

        # ── Admin boundaries ─────────────────────────────────────
        if path == "/admin-boundaries":
            return json_response(self, [
                {"code": "DZ-01", "name": "Adrar", "level": "wilaya"},
                {"code": "DZ-02", "name": "Chlef", "level": "wilaya"},
                {"code": "DZ-03", "name": "Laghouat", "level": "wilaya"},
                {"code": "DZ-16", "name": "Alger", "level": "wilaya"},
            ])

        # ── Geological faults ────────────────────────────────────
        if path == "/geological-faults":
            return json_response(self, [
                {"id": 1, "name": "Faille sud-atlasique", "region": "Atlas saharien", "type": "inverse", "activity": "faible"},
                {"id": 2, "name": "Faille de l'Ouarsenis", "region": "Tell", "type": "décrochante", "activity": "modérée"},
            ])

        # ── AI datasets ──────────────────────────────────────────
        if path.startswith("/ai-datasets/output/"):
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcel_id = path.split("/")[-1]
            parcel = PARCELLES.get(parcel_id)
            salinity = to_number(parcel.get("salinityDs", 2)) if parcel else 2
            return json_response(self, {
                "parcelId": parcel_id,
                "features": {"salinity": salinity, "ndvi_mean": 0.45, "clay_pct": 32, "sand_pct": 28, "silt_pct": 40},
                "prediction": {"crop_yield": round(5.5 - salinity * 0.3, 1), "confidence": 0.82},
                "dataset_records": [
                    {"date": "2024-01-15", "ndvi": 0.32, "soil_moisture": 22.5, "temperature": 18.3},
                    {"date": "2024-06-20", "ndvi": 0.68, "soil_moisture": 15.2, "temperature": 35.1},
                ],
            })

        # ── Uploaded files ───────────────────────────────────────
        if path.startswith("/uploads/"):
            safe_path = os.path.normpath(os.path.join(UPLOADS_DIR, os.path.basename(path)))
            if not safe_path.startswith(os.path.normpath(UPLOADS_DIR)):
                return json_response(self, {"error": "Forbidden"}, status=403)
            if os.path.exists(safe_path):
                mime, _ = mimetypes.guess_type(safe_path)
                with open(safe_path, "rb") as f:
                    body = f.read()
                self.send_response(200)
                self.send_header("Content-Type", mime or "application/octet-stream")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            return json_response(self, {"error": "File not found"}, status=404)

        # ── Debug: tester l'accès fichier ─────────────────────────
        if path == "/_debug/static-test":
            import os as _os
            info = {
                "FRONTEND_DIST": FRONTEND_DIST,
                "exists": os.path.exists(FRONTEND_DIST),
                "is_dir": os.path.isdir(FRONTEND_DIST),
                "index_exists": os.path.exists(os.path.join(FRONTEND_DIST, "index.html")),
                "files": [],
                "cwd": os.getcwd(),
                "meipass": getattr(sys, '_MEIPASS', None),
            }
            if os.path.exists(FRONTEND_DIST):
                try:
                    info["files"] = os.listdir(FRONTEND_DIST)
                except Exception as e:
                    info["list_error"] = str(e)
            return json_response(self, info)

        # ── Debug: vérifier l'utilisateur admin ────────────────────
        if path == "/_debug/admin-check":
            from hashlib import sha256
            admin = USERS.get("75.hachemnajjar@gmail.com")
            if admin:
                return json_response(self, {
                    "exists": True,
                    "stored_hash": admin.get("password_hash"),
                    "computed_hash": sha256(b"admin").hexdigest(),
                    "match": admin.get("password_hash") == sha256(b"admin").hexdigest(),
                    "approved": admin.get("approved"),
                    "role": admin.get("role"),
                })
            else:
                return json_response(self, {"exists": False})

        # ── Frontend statique (SPA) ─────────────────────────────
        try:
            serve_path = os.path.join(FRONTEND_DIST, path.lstrip("/"))
            if os.path.exists(FRONTEND_DIST) and os.path.exists(serve_path) and not os.path.isdir(serve_path):
                with open(serve_path, "rb") as f:
                    body = f.read()
                self.send_response(200)
                self.send_header("Content-Type", mimetypes.guess_type(serve_path)[0] or "application/octet-stream")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "public, max-age=31536000, immutable")
                self.end_headers()
                self.wfile.write(body)
                return

            if os.path.exists(FRONTEND_DIST):
                index = os.path.join(FRONTEND_DIST, "index.html")
                if os.path.exists(index):
                    with open(index, "rb") as f:
                        body = f.read()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
        except Exception as e:
            print(f"[ERROR] Static file: {e}")
            traceback.print_exc()
            try:
                import sys as _sys
                _sys.stdout.flush()
                _sys.stderr.flush()
            except Exception:
                pass
            return json_response(self, {"error": f"Static file error: {e}"}, status=500)

        return json_response(self, {"error": "Not found"}, status=404)

    # ─── POST ────────────────────────────────────────────────────
    def do_POST(self):
        path = urlparse(self.path).path
        body = self.parse_json_body()

        # ── Register ─────────────────────────────────────────────
        if path == "/auth/register":
            email = body.get("email", "").strip().lower()
            name = body.get("name", "").strip()
            pw = body.get("password", "")
            if not email or not name or not pw:
                return json_response(self, {"error": "Champs manquants"}, status=400)
            if len(email) > 254 or not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
                return json_response(self, {"error": "Email invalide"}, status=400)
            if len(pw) < 6:
                return json_response(self, {"error": "Le mot de passe doit contenir au moins 6 caractères"}, status=400)
            if email in USERS:
                return json_response(self, {"error": "Email déjà utilisé"}, status=400)
            is_admin = (email == ADMIN_EMAIL.lower())
            user_data = {
                "id": str(uuid.uuid4()),
                "email": email,
                "name": name,
                "password_hash": hash_password(pw),
                "role": "admin" if is_admin else "user",
                "approved": is_admin,
                "token": None,
                "created_at": now_iso(),
            }
            USERS[email] = user_data
            save_users(USERS)
            return json_response(self, {
                "message": "Compte admin créé. Vous pouvez vous connecter." if is_admin
                           else "Compte créé. En attente d'approbation admin."
            })

        # ── Login ────────────────────────────────────────────────
        if path == "/auth/login":
            email = body.get("email", "").strip().lower()
            pw = body.get("password", "")
            if not email or not pw:
                return json_response(self, {"error": "Champs manquants"}, status=400)
            user = USERS.get(email)
            if not user or user["password_hash"] != hash_password(pw):
                return json_response(self, {"error": "Email ou mot de passe incorrect"}, status=401)
            if not user.get("approved"):
                return json_response(self, {"error": "Compte en attente d'approbation admin"}, status=403)
            token = create_token()
            USERS[email]["token"] = token
            save_users(USERS)
            return json_response(self, {
                "token": token,
                "user": {"id": user["id"], "name": user["name"], "email": email, "role": user["role"], "approved": True},
            })

        # ── Approve ──────────────────────────────────────────────
        if path.startswith("/admin/approve/"):
            admin = self.current_user()
            if not admin or admin.get("role") != "admin":
                return json_response(self, {"error": "Forbidden"}, status=403)
            target_email = path.split("/")[-1]
            if target_email not in USERS:
                return json_response(self, {"error": "Utilisateur introuvable"}, status=404)
            USERS[target_email]["approved"] = True
            save_users(USERS)
            send_email(target_email, "Compte AgroGeo approuvé",
                       f"Bonjour {USERS[target_email]['name']},\n\nVotre compte AgroGeo a été approuvé. Vous pouvez maintenant vous connecter.\n\nhttp://localhost:{PORT}/login")
            return json_response(self, {"message": f"{target_email} approuvé"})

        # ── Forgot password ─────────────────────────────────────────
        if path == "/auth/forgot-password":
            email = body.get("email", "").strip().lower()
            if not email:
                return json_response(self, {"error": "Email requis"}, status=400)
            if email in USERS:
                reset_token = str(uuid.uuid4())
                RESET_TOKENS[reset_token] = email
                save_reset_tokens(RESET_TOKENS)
                reset_link = f"http://localhost:{PORT}/auth/reset-password?token={reset_token}"
                send_email(email, "Réinitialisation mot de passe AgroGeo",
                           f"Bonjour {USERS[email]['name']},\n\nCliquez sur ce lien pour réinitialiser votre mot de passe :\n\n{reset_link}\n\nCe lien expire après utilisation.")
            return json_response(self, {"message": "Si cet email existe, un lien de réinitialisation a été envoyé."})

        # ── Reset password ───────────────────────────────────────────
        if path == "/auth/reset-password":
            reset_token = body.get("token", "")
            pw = body.get("password", "")
            if not reset_token or not pw:
                return json_response(self, {"error": "Token et mot de passe requis"}, status=400)
            if len(pw) < 6:
                return json_response(self, {"error": "Le mot de passe doit contenir au moins 6 caractères"}, status=400)
            email = RESET_TOKENS.get(reset_token)
            if not email or email not in USERS:
                return json_response(self, {"error": "Lien invalide ou expiré"}, status=400)
            USERS[email]["password_hash"] = hash_password(pw)
            save_users(USERS)
            del RESET_TOKENS[reset_token]
            save_reset_tokens(RESET_TOKENS)
            return json_response(self, {"message": "Mot de passe réinitialisé. Vous pouvez vous connecter."})

        # ── Logout ───────────────────────────────────────────────────
        if path == "/auth/logout":
            user = self.current_user()
            if user and user.get("email"):
                USERS[user["email"]]["token"] = None
                save_users(USERS)
            return json_response(self, {"message": "Déconnecté"})

        # ── Forages ──────────────────────────────────────────────
        if path == "/forages":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            forage_id = str(uuid.uuid4())
            forage = {
                "id": forage_id,
                "user_id": user["id"],
                "parcelId": body.get("parcelId", ""),
                "latitude": body.get("latitude", 0),
                "longitude": body.get("longitude", 0),
                "depth": body.get("depth", 0),
                "diameter": body.get("diameter", 0),
                "debit": body.get("debit", 0),
                "staticLevel": body.get("staticLevel", 0),
                "dynamicLevel": body.get("dynamicLevel", 0),
                "pumpingHistory": body.get("pumpingHistory", []),
                "created_at": now_iso(),
            }
            FORAGES[forage_id] = forage
            return json_response(self, forage)

        # ── Parcelles ────────────────────────────────────────────
        if path == "/parcelles":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcelle_id = str(uuid.uuid4())
            now = now_iso()
            parcelle = {
                "id": parcelle_id,
                "userId": user["id"],
                "name": body.get("name", "Nouvelle parcelle"),
                "location": body.get("location", "Unknown"),
                "superficieHa": to_number(body.get("superficieHa")),
                "soilType": body.get("soilType", "Argilo-limoneux"),
                "humidityPct": body.get("humidityPct", 0),
                "salinityDs": body.get("salinityDs", 0),
                "waterDepthM": body.get("waterDepthM", 0),
                "latitude": body.get("latitude", 0),
                "longitude": body.get("longitude", 0),
                "notes": body.get("notes"),
                "analysis": None,
                "createdAt": now,
                "updatedAt": now,
            }
            PARCELLES[parcelle_id] = parcelle
            return json_response(self, parcelle)

        # ── Parcelle analyze ─────────────────────────────────────
        if path.endswith("/analyze") and path.startswith("/parcelles/"):
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcelle_id = path.split("/")[2]
            parcel = PARCELLES.get(parcelle_id)
            if not parcel or parcel.get("userId") != user["id"]:
                return json_response(self, {"error": "Parcelle introuvable"}, status=404)
            parcel["analysis"] = build_sample_analysis(parcel)
            parcel["updatedAt"] = now_iso()
            return json_response(self, parcel)

        # ── Soil data ────────────────────────────────────────────
        if path == "/soil-data":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcel_id = body.get("parcelId", "")
            return json_response(self, {
                "id": str(uuid.uuid4()),
                "parcelId": parcel_id,
                "texture": body.get("texture", "Argilo-limoneux"),
                "organicMatterPct": to_number(body.get("organicMatterPct", 2.5)),
                "pH": to_number(body.get("pH", 7.6)),
                "createdAt": now_iso(),
            })

        # ── Economic data ────────────────────────────────────────
        if path == "/economic-data":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcel_id = body.get("parcelId", "")
            superficie = to_number(body.get("superficieHa", 10))
            return json_response(self, {
                "id": str(uuid.uuid4()),
                "parcelId": parcel_id,
                "investissementInitial": round(superficie * 150000, 2),
                "coutOperationnelAnnuel": round(superficie * 45000, 2),
                "revenuEstime": round(superficie * 120000, 2),
                "roi": 25.5,
                "seuilRentabiliteAnnees": 4,
                "createdAt": now_iso(),
            })

        # ── AI datasets ──────────────────────────────────────────
        if path == "/ai-datasets/input":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            return json_response(self, {
                "id": str(uuid.uuid4()),
                "message": "Données reçues",
                "parcelId": body.get("parcelId", ""),
                "createdAt": now_iso(),
            })

        # ── Import CSV ───────────────────────────────────────────
        if path == "/import/csv":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parts_data = parse_multipart(self)
            entity_type = parts_data.get("entity_type", "")
            schema = IMPORT_SCHEMAS.get(entity_type)
            if not schema:
                return json_response(self, {"error": "Type inconnu"}, status=400)
            file_info = parts_data.get("file", {})
            if not file_info:
                return json_response(self, {"error": "Fichier manquant"}, status=400)
            try:
                csv_content = file_info["data"].decode("utf-8", errors="ignore")
                rows = parse_csv_data(csv_content)
            except Exception as e:
                return json_response(self, {"error": f"Erreur parsing CSV: {str(e)}"}, status=400)
            imported = 0
            errors_list = []
            for i, row in enumerate(rows):
                missing = [f for f in schema["required"] if f not in row or not row[f]]
                if missing:
                    errors_list.append({"row": i+2, "error": f"Champs requis manquants: {missing}"})
                    continue
                row["id"] = str(uuid.uuid4())
                row["userId"] = user["id"]
                row["createdAt"] = now_iso()
                row["updatedAt"] = now_iso()
                if entity_type == "parcelles":
                    PARCELLES[row["id"]] = row
                elif entity_type == "forages":
                    FORAGES[row["id"]] = row
                imported += 1
            import_id = str(uuid.uuid4())
            IMPORT_HISTORY[import_id] = {
                "id": import_id,
                "userId": user["id"],
                "type": entity_type,
                "filename": file_info.get("filename", "unknown.csv"),
                "rowsImported": imported,
                "totalRows": len(rows),
                "errors": errors_list,
                "createdAt": now_iso(),
            }
            return json_response(self, IMPORT_HISTORY[import_id])

        # ── Import manual ────────────────────────────────────────
        if path == "/import/manual":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            entity_type = body.get("type", "")
            data_rows = body.get("data", [])
            schema = IMPORT_SCHEMAS.get(entity_type)
            if not schema:
                return json_response(self, {"error": "Type inconnu"}, status=400)
            imported = 0
            errors_list = []
            for i, row in enumerate(data_rows):
                missing = [f for f in schema["required"] if f not in row or not row[f]]
                if missing:
                    errors_list.append({"row": i+1, "error": f"Champs requis manquants: {missing}"})
                    continue
                row["id"] = str(uuid.uuid4())
                row["userId"] = user["id"]
                row["createdAt"] = now_iso()
                row["updatedAt"] = now_iso()
                if entity_type == "parcelles":
                    PARCELLES[row["id"]] = row
                elif entity_type == "forages":
                    FORAGES[row["id"]] = row
                imported += 1
            import_id = str(uuid.uuid4())
            IMPORT_HISTORY[import_id] = {
                "id": import_id,
                "userId": user["id"],
                "type": entity_type,
                "filename": "saisie_manuelle",
                "rowsImported": imported,
                "totalRows": len(data_rows),
                "errors": errors_list,
                "createdAt": now_iso(),
            }
            return json_response(self, IMPORT_HISTORY[import_id])

        # ── Upload image ─────────────────────────────────────────
        if path == "/upload/image":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parts_data = parse_multipart(self)
            file_info = parts_data.get("image", {})
            if not file_info:
                return json_response(self, {"error": "Image manquante"}, status=400)
            raw_filename = file_info.get("filename", f"{uuid.uuid4()}.jpg")
            safe_basename = re.sub(r'[^\w\.\-]', '_', os.path.basename(raw_filename))
            safe_name = f"{uuid.uuid4()}_{safe_basename}"
            filepath = os.path.normpath(os.path.join(UPLOADS_DIR, safe_name))
            if not filepath.startswith(os.path.normpath(UPLOADS_DIR)):
                return json_response(self, {"error": "Invalid file path"}, status=400)
            allowed_ext = ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg', '.bmp', '.tiff')
            if not safe_basename.lower().endswith(allowed_ext):
                return json_response(self, {"error": "Format d'image non supporté"}, status=400)
            if len(file_info["data"]) > 20 * 1024 * 1024:
                return json_response(self, {"error": "Image trop volumineuse (max 20 MB)"}, status=400)
            with open(filepath, "wb") as f:
                f.write(file_info["data"])
            return json_response(self, {
                "id": str(uuid.uuid4()),
                "url": f"/uploads/{safe_name}",
                "filename": raw_filename,
                "size": len(file_info["data"]),
                "createdAt": now_iso(),
            })

        # ── Reports generate ─────────────────────────────────────
        if path == "/reports/generate":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            report_type = body.get("type", "hydro")
            format_type = body.get("format", "pdf")
            pid = body.get("parcelId", "")
            parcel = PARCELLES.get(pid) if pid else None
            report_id = str(uuid.uuid4())
            now = now_iso()
            report = {
                "id": report_id,
                "userId": user["id"],
                "parcelId": pid,
                "type": report_type,
                "format": format_type,
                "status": "completed",
                "name": f"Rapport_{report_type}_{pid[:8] if pid else 'general'}",
                "size": f"{round(len(json.dumps(body)) * 0.001, 1)} MB",
                "createdAt": now,
            }
            REPORTS[report_id] = report
            return json_response(self, report)

        return json_response(self, {"error": "Not found"}, status=404)

    # ─── OPTIONS ─────────────────────────────────────────────────
    def do_OPTIONS(self):
        self.send_response(204)
        origin = self.headers.get("Origin", "")
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Allow-Credentials", "true")
        self.send_header("Access-Control-Max-Age", "86400")
        self.send_header("Vary", "Origin")
        self.end_headers()

    # ─── DELETE ──────────────────────────────────────────────────
    def do_DELETE(self):
        path = urlparse(self.path).path
        parts = path.strip("/").split("/")
        if path.startswith("/parcelles/") and len(parts) == 2:
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcelle_id = parts[1]
            parcel = PARCELLES.get(parcelle_id)
            if not parcel or parcel.get("userId") != user["id"]:
                return json_response(self, {"error": "Parcelle introuvable"}, status=404)
            del PARCELLES[parcelle_id]
            return json_response(self, {"message": "Parcelle supprimée"})
        return json_response(self, {"error": "Not found"}, status=404)


# ─── Lancement ───────────────────────────────────────────────────
if __name__ == "__main__":
    url = f"http://localhost:{PORT}/"
    print(f"AgroGeo demarre sur {url}")
    print(f"   Admin : {ADMIN_EMAIL}")
    print(f"   Frontend : {FRONTEND_DIST}")
    print(f"   Utilisateurs : {len(USERS)} enregistrés")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    with socketserver.ThreadingTCPServer(("0.0.0.0", PORT), AgroGeoHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nArrêt du serveur.")
