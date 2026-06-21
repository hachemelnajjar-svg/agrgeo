# /// script
# requires-python = "==3.11.*"
# dependencies = []
# [tool.env-checker]
# env_vars = [
#   "PORT=8000",
#   "LOGLEVEL=INFO",
# ]
# ///

"""AgroGeo Backend — plain Python HTML + backend without external web frameworks."""
import hashlib
import http.server
import json
import os
import secrets
import socketserver
import sqlite3
import sys
import uuid
import webbrowser
import io
import re
import csv
from datetime import datetime, timezone
from urllib.parse import parse_qs, urlparse

if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("PORT", "8000"))
LOGLEVEL = os.environ.get("LOGLEVEL", "INFO").upper()

USERS = {}
PARCELLES = {}
FORAGES = {}
SESSIONS = {}
VITE_DIST = os.path.join(BASE_DIR, "agrogeo-v2", "frontend", "dist")
SQLITE_DB = os.path.join(BASE_DIR, "agrogeo.db")


def now_iso():
    """Get current UTC time as ISO 8601 string."""
    return datetime.now(timezone.utc).isoformat()


def _init_db():
    """Initialize SQLite database with users and sessions tables."""
    conn = sqlite3.connect(SQLITE_DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY,
            id TEXT NOT NULL,
            name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            approved INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT PRIMARY KEY,
            email TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def _load_users():
    """Load all users from SQLite into USERS dict."""
    conn = sqlite3.connect(SQLITE_DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM users").fetchall()
    for row in rows:
        d = dict(row)
        d["approved"] = bool(d["approved"])
        USERS[d["email"]] = d
    conn.close()


def _import_users_json():
    """Import users from data/users.json into SQLite if DB is empty."""
    conn = sqlite3.connect(SQLITE_DB)
    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count > 0:
        conn.close()
        return
    json_path = os.path.join(BASE_DIR, "data", "users.json")
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            users = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        conn.close()
        return
    for email, data in users.items():
        conn.execute("""
            INSERT OR REPLACE INTO users (email, id, name, password_hash, role, approved, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (email, data.get("id", ""), data.get("name", ""), data.get("password_hash", ""),
              data.get("role", "user"), 1 if data.get("approved") else 0,
              data.get("created_at", now_iso())))
    conn.commit()
    conn.close()


def _save_session(token, email):
    """Persist a session token to SQLite."""
    conn = sqlite3.connect(SQLITE_DB)
    conn.execute("INSERT OR REPLACE INTO sessions (session_id, email, created_at) VALUES (?, ?, ?)",
                 (token, email, now_iso()))
    conn.commit()
    conn.close()


def _load_sessions():
    """Load all persistent sessions from SQLite into SESSIONS dict."""
    conn = sqlite3.connect(SQLITE_DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM sessions").fetchall()
    for row in rows:
        SESSIONS[row["session_id"]] = row["email"]
    conn.close()


def _save_user(email, data):
    """Save or update a user row in SQLite."""
    conn = sqlite3.connect(SQLITE_DB)
    conn.execute("""
        INSERT OR REPLACE INTO users (email, id, name, password_hash, role, approved, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (email, data["id"], data["name"], data["password_hash"],
          data.get("role", "user"), 1 if data.get("approved") else 0,
          data.get("created_at", now_iso())))
    conn.commit()
    conn.close()


_init_db()
_import_users_json()
_load_users()
_load_sessions()


def _load_data_file(name):
    """Load a JSON data file from the local data directory."""
    try:
        data_path = os.path.join(BASE_DIR, "data", name)
        with open(data_path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []

DEFAULT_PARTNERS = _load_data_file("default_partners.json")

DEFAULT_PLANTS = _load_data_file("default_plants.json")

CROPS_CATALOG = _load_data_file("crops_catalog.json")

IMPORT_HISTORY = {}
REPORTS = {}
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)

IMPORT_SCHEMAS = {
    "parcelles": {"fields": ["name","location","superficieHa","soilType","humidityPct","salinityDs","waterDepthM","latitude","longitude"], "required": ["name","superficieHa"]},
    "crops": {"fields": ["parcelId","name","plantedAt","season","yield"], "required": ["parcelId","name"]},
    "forages": {"fields": ["parcelId","latitude","longitude","depth","diameter","debit","staticLevel","dynamicLevel"], "required": ["parcelId"]},
    "soil": {"fields": ["parcelId","texture","organicMatterPct","salinityEc","pH","CEC","N","P","K"], "required": ["parcelId"]},
}


def generate_csv_template(fields):
    """Generate CSV header from a list of field names."""
    output = io.StringIO()
    output.write(",".join(fields) + "\n")
    return output.getvalue()


def parse_multipart(handler):
    """Parse multipart form data from HTTP request handler."""
    content_type = handler.headers.get("Content-Type", "")
    boundary = content_type.split("boundary=")[-1].strip().encode()
    body = handler.rfile.read(int(handler.headers.get("Content-Length", 0)))
    parts = body.split(b"--" + boundary)
    result = {}
    for part in parts:
        if b"Content-Disposition" not in part:
            continue
        header_section, _, data = part.partition(b"\r\n\r\n")
        data = data.rstrip(b"\r\n--").rstrip(b"\r\n")
        headers_str = header_section.decode("utf-8", errors="ignore")
        name_match = re.search(r'name="([^"]+)"', headers_str)
        if name_match:
            field_name = name_match.group(1)
            filename_match = re.search(r'filename="([^"]*)"', headers_str)
            if filename_match and filename_match.group(1):
                result[field_name] = {"filename": filename_match.group(1), "data": data}
            else:
                result[field_name] = data.decode("utf-8", errors="ignore")
    return result


def parse_csv_data(csv_content):
    """Parse CSV content into a list of dictionaries."""
    reader = csv.DictReader(io.StringIO(csv_content))
    return list(reader)


def to_number(value, default=0.0):
    """Convert a value to float safely, falling back to default on error."""
    try:
        if value is None:
            return default
        # If it's already a number, return as float
        if isinstance(value, (int, float)):
            return float(value)
        # Remove common non-numeric characters (commas, spaces)
        if isinstance(value, str):
            v = value.strip().replace(',', '.')
            if v == "":
                return default
            return float(v)
    except Exception:
        return default
    return default


def hash_password(password: str) -> str:
    """Hash a password using SHA256."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash."""
    return hash_password(password) == hashed


def create_token(email: str) -> str:
    """Create and store a session token for an email."""
    token = secrets.token_urlsafe(32)
    SESSIONS[token] = email
    _save_session(token, email)
    return token


def get_current_user(headers):
    """Extract and validate user from Authorization header."""
    auth = headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    token = auth.split(" ", 1)[1]
    email = SESSIONS.get(token)
    if not email:
        return None
    return USERS.get(email)


def build_sample_analysis(parcelle):
    """Build a sample geological/hydrogeological analysis for a parcelle."""
    salinity = to_number(parcelle.get("salinityDs") or parcelle.get("salinity_ds", 0))
    water_depth = to_number(parcelle.get("waterDepthM") or parcelle.get("water_depth_m", 0))
    return {
        "geological_layers": [
            {"depth_range": "0–8 m", "description": "Sol agricole / argiles superficielles", "color_hex": "#EAF3DE", "text_hex": "#3B6D11"},
            {"depth_range": "8–25 m", "description": "Marnes et calcaires compacts", "color_hex": "#D3D1C7", "text_hex": "#444441"},
            {"depth_range": "25–42 m", "description": "Sables fins — aquifère principal", "color_hex": "#E6F1FB", "text_hex": "#185FA5"},
            {"depth_range": "42 m+", "description": "Grès consolidés (substratum)", "color_hex": "#FAEEDA", "text_hex": "#854F0B"},
        ],
        "hydrogeology": {
            "forage_type": "Rotary + tubage acier",
            "depth_recommended": f"{max(40, int(water_depth + 10))}-{max(50, int(water_depth + 20))} m",
            "flow_rate": "4.5 L/s",
            "potability": "Irrigation seule" if salinity >= 2 else "Potable",
            "conductivity": f"{int(400 + salinity * 600)} uS/cm",
            "extension": "4.2 km2 · nappe captive",
        },
        "plants": DEFAULT_PLANTS,
        "water_quality": {
            "pH": "7.6",
            "nitrates": "18 mg/L",
            "chlorures": "310 mg/L",
            "sulfates": "120 mg/L",
            "durete": "Moyenne",
            "usage": "Irrigation uniquement" if salinity >= 2 else "Potable",
        },
        "recommendations": [
            "Planifier un forage à 55-65 m",
            "Préférer cultures tolérantes à la salinité",
            "Renforcer le drainage pour l'amandier",
            "Surveiller les niveaux d'eau trimestriellement",
        ],
    }


def _security_headers(handler):
    """Add security headers to every response."""
    handler.send_header("X-Content-Type-Options", "nosniff")
    handler.send_header("X-Frame-Options", "DENY")
    handler.send_header("X-XSS-Protection", "1; mode=block")
    handler.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
    handler.send_header("Permissions-Policy", "geolocation=(self), camera=(self), microphone=()")
    handler.send_header("Cache-Control", "no-store, max-age=0")

def json_response(handler, payload, status=200):
    """Send a JSON response with given status code."""
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Access-Control-Allow-Origin", handler.headers.get("Origin", "") or "")
    handler.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
    handler.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
    handler.send_header("Access-Control-Allow-Credentials", "true")
    handler.send_header("Vary", "Origin")
    _security_headers(handler)
    handler.end_headers()
    handler.wfile.write(body)


class AgroGeoHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP request handler for AgroGeo backend API."""
    def log_message(self, msg_format, *args):
        if LOGLEVEL == "DEBUG":
            super().log_message(msg_format, *args)

    def parse_json_body(self):
        """Parse JSON from request body with size limit."""
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        if length > 10 * 1024 * 1024:
            return {"_error": "Payload too large"}
        data = self.rfile.read(length).decode("utf-8")
        try:
            return json.loads(data)
        except (json.JSONDecodeError, ValueError):
            return {}

    def current_user(self):
        """Get authenticated user from request headers."""
        return get_current_user(self.headers)

    def do_GET(self):
        """Handle HTTP GET requests."""
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/":
            if os.path.exists(VITE_DIST):
                return self.serve_vite()
            return self.serve_html("full")

        if path == "/status":
            return json_response(self, {"message": "AgroGeo API v2.0.0 - running"})

        if path == "/dashboard":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            user_parcelles = [p for p in PARCELLES.values() if p.get("userId") == user["id"]]
            latest = max(user_parcelles, key=lambda x: x.get("createdAt", "")) if user_parcelles else None
            analysis = build_sample_analysis(latest or {})
            if latest and latest.get("analysis"):
                analysis = latest["analysis"]
            metrics = [
                {"label": "Surface totale", "value": f"{sum(to_number(p.get('superficieHa', 0)) for p in user_parcelles):.1f}", "detail": "Hectares exploités", "unit": "ha"},
                {"label": "Nombre de parcelles", "value": str(len(user_parcelles)), "detail": "Parcelles actives", "unit": ""},
                {"label": "Consommation d'eau", "value": "—", "detail": "L/jour estimé", "unit": "L"},
                {"label": "Rendement moyen", "value": "—", "detail": "Non disponible", "unit": ""},
            ]
            return json_response(self, {
                "totalParcelles": len(user_parcelles),
                "totalSuperficie": sum(to_number(p.get("superficieHa", 0)) for p in user_parcelles),
                "metrics": metrics,
                "geological_layers": analysis["geological_layers"],
                "hydrogeology": analysis["hydrogeology"],
                "plants": analysis["plants"],
                "partners": DEFAULT_PARTNERS,
                "updatedAt": now_iso(),
            })

        if path == "/forages":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcel_id = query.get("parcelId", [None])[0]
            results = [f for f in FORAGES.values() if f["user_id"] == user["id"] and (not parcel_id or f["parcelId"] == parcel_id)]
            return json_response(self, results)

        if path == "/crops-catalog":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            return json_response(self, CROPS_CATALOG)

        if path.startswith("/crops-catalog/category/"):
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            category = path.split("/")[-1]
            results = [c for c in CROPS_CATALOG if c.get("category") == category]
            return json_response(self, results)

        if path.startswith("/soil-data/"):
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parcel_id = path.split("/")[-1]
            parcel = PARCELLES.get(parcel_id)
            if not parcel:
                return json_response(self, {"error": "Parcelle introuvable"}, status=404)
            soil = {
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
            }
            return json_response(self, soil)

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

        if path == "/partners":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            return json_response(self, DEFAULT_PARTNERS)

        if path == "/search":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            term = query.get("query", [""])[0].lower()
            matches = []
            for p in PARCELLES.values():
                if p.get("userId") != user["id"]:
                    continue
                if term in p["name"].lower() or term in p["location"].lower() or term in p.get("soilType", "").lower():
                    matches.append({"type": "parcelle", "id": p["id"], "name": p["name"], "location": p["location"]})
            for plant in DEFAULT_PLANTS:
                if term in plant["name"].lower() or term in plant["notes"].lower():
                    matches.append({"type": "plant", "name": plant["name"], "notes": plant["notes"]})
            for partner in DEFAULT_PARTNERS:
                if term in partner["name"].lower() or term in partner["specialty"].lower():
                    matches.append({"type": "partner", "name": partner["name"], "specialty": partner["specialty"]})
            return json_response(self, {"query": term, "results": matches})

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
            return json_response(self, {"error": "Not found"}, status=404)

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
                predictions.append({
                    "year": year,
                    "predicted": predicted,
                    "min": pred_min,
                    "max": pred_max,
                })
            return json_response(self, {
                "predictions": predictions,
                "trend": "haussière" if predictions[-1]["predicted"] > predictions[0]["predicted"] else "baissière",
                "uncertaintyPct": 20,
                "parcelId": parcel_id,
            })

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

        if path == "/admin/pending-users":
            user = self.current_user()
            if not user or user.get("role") != "admin":
                return json_response(self, {"error": "Forbidden"}, status=403)
            pending = [
                {
                    "id": u["id"],
                    "email": email,
                    "name": u["name"],
                    "created_at": u.get("created_at", ""),
                }
                for email, u in USERS.items()
                if not u.get("approved")
            ]
            return json_response(self, pending)

        if path == "/import/history":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            results = [v for v in IMPORT_HISTORY.values() if v.get("userId") == user["id"]]
            results.sort(key=lambda x: x.get("createdAt", ""), reverse=True)
            return json_response(self, results)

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

        serve_path = os.path.join(VITE_DIST, path.lstrip("/"))
        if os.path.exists(VITE_DIST) and os.path.exists(serve_path) and not os.path.isdir(serve_path):
            ext_map = {
                ".js": "application/javascript", ".css": "text/css", ".html": "text/html",
                ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg",
                ".ico": "image/x-icon", ".json": "application/json", ".woff2": "font/woff2",
                ".woff": "font/woff", ".ttf": "font/ttf",
            }
            _, ext = os.path.splitext(serve_path)
            ctype = ext_map.get(ext.lower(), "application/octet-stream")
            with open(serve_path, "rb") as fh:
                body = fh.read()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "public, max-age=31536000, immutable")
            self.send_header("Content-Length", str(len(body)))
            _security_headers(self)
            self.end_headers()
            self.wfile.write(body)
            return

        if os.path.exists(VITE_DIST):
            return self.serve_vite()

        return super().do_GET()

    def do_POST(self):
        """Handle HTTP POST requests."""
        path = urlparse(self.path).path
        body = self.parse_json_body()

        if path == "/auth/register":
            email = body.get("email")
            password = body.get("password")
            name = body.get("name")
            if not email or not password or not name:
                return json_response(self, {"error": "Missing register fields"}, status=400)
            if email in USERS:
                return json_response(self, {"error": "Email deja utilise"}, status=400)
            user_id = str(uuid.uuid4())
            is_admin = email == "75.hachemnajjar@gmail.com"
            user_data = {
                "id": user_id,
                "email": email,
                "name": name,
                "password_hash": hash_password(password),
                "role": "admin" if is_admin else "user",
                "approved": is_admin,
                "created_at": now_iso(),
            }
            USERS[email] = user_data
            _save_user(email, user_data)
            token = create_token(email)
            return json_response(self, {
                "token": token,
                "user": {"id": user_id, "email": email, "name": name, "role": user_data["role"], "approved": user_data["approved"]},
            })

        if path == "/auth/login":
            email = body.get("email")
            password = body.get("password")
            user = USERS.get(email)
            if not user or not verify_password(password or "", user["password_hash"]):
                return json_response(self, {"error": "Email ou mot de passe incorrect"}, status=401)
            if not user.get("approved"):
                return json_response(self, {"error": "Compte en attente d'approbation administrateur"}, status=403)
            token = create_token(email)
            return json_response(self, {
                "token": token,
                "user": {"id": user["id"], "email": email, "name": user["name"], "role": user.get("role", "user"), "approved": user.get("approved", False)},
            })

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
            errors = []
            for i, row in enumerate(rows):
                missing = [f for f in schema["required"] if f not in row or not row[f]]
                if missing:
                    errors.append({"row": i+2, "error": f"Champs requis manquants: {missing}"})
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
                "errors": errors,
                "createdAt": now_iso(),
            }
            return json_response(self, IMPORT_HISTORY[import_id])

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
            errors = []
            for i, row in enumerate(data_rows):
                missing = [f for f in schema["required"] if f not in row or not row[f]]
                if missing:
                    errors.append({"row": i+1, "error": f"Champs requis manquants: {missing}"})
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
                "errors": errors,
                "createdAt": now_iso(),
            }
            return json_response(self, IMPORT_HISTORY[import_id])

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

        if path == "/upload/image":
            user = self.current_user()
            if not user:
                return json_response(self, {"error": "Unauthorized"}, status=401)
            parts_data = parse_multipart(self)
            file_info = parts_data.get("image", {})
            if not file_info:
                return json_response(self, {"error": "Image manquante"}, status=400)
            raw_filename = file_info.get("filename", f"{uuid.uuid4()}.jpg")
            # Sanitize: remove path separators, keep only safe chars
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
                "filename": safe_name,
                "size": len(file_info["data"]),
                "createdAt": now_iso(),
            })

        if path.startswith("/admin/approve/"):
            user = self.current_user()
            if not user or user.get("role") != "admin":
                return json_response(self, {"error": "Forbidden"}, status=403)
            target_email = path.split("/")[-1]
            target = USERS.get(target_email)
            if not target:
                return json_response(self, {"error": "Utilisateur introuvable"}, status=404)
            target["approved"] = True
            USERS[target_email] = target
            _save_user(target_email, target)
            return json_response(self, {"message": "Utilisateur approuvé", "email": target_email})

        return json_response(self, {"error": "Not found"}, status=404)

    def do_OPTIONS(self):
        """Handle CORS preflight requests."""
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

    def do_DELETE(self):
        """Handle HTTP DELETE requests."""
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
            return json_response(self, {"message": "Parcelle supprimee"})
        return json_response(self, {"error": "Not found"}, status=404)

    def serve_html(self, template_type):
        """Serve fallback HTML template when Vite dist is not available."""
        html_content = """<!DOCTYPE html>
<html>
<head><title>AgroGeo</title></head>
<body><h1>AgroGeo API</h1><p>Frontend not built. Run npm run build.</p></body>
</html>"""
        body = html_content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        _security_headers(self)
        self.end_headers()
        self.wfile.write(body)

    def serve_vite(self):
        """Serve Vite-built frontend index.html."""
        vite_index = os.path.join(VITE_DIST, "index.html")
        if not os.path.exists(vite_index):
            return json_response(self, {"error": "Vite dist not found"}, status=404)
        with open(vite_index, "rb") as html:
            body = html.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        _security_headers(self)
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    url = f"http://127.0.0.1:{PORT}/"
    print(f"Starting AgroGeo desktop app on {url}")
    try:
        webbrowser.open(url)
    except Exception:
        pass

    with socketserver.ThreadingTCPServer(("0.0.0.0", PORT), AgroGeoHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("Shutting down AgroGeo server...")
            httpd.shutdown()
