# 📐 VISUAL ARCHITECTURE DIAGRAMS

**Reference**: Use these diagrams to understand the system structure

---

## 1. System Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                                                                   │
│                    🌐 FRONTEND (Unchanged)                        │
│            React 19 | Vite | Tailwind | Zustand | Leaflet        │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Web (http://localhost:3000)                             │   │
│  │  Desktop (Electron)                                      │   │
│  │  Mobile (Expo - React Native)                            │   │
│  └──────────────────────────────────────────────────────────┘   │
│                           ↓ HTTP(S)                               │
└──────────────────────────────────────────────────────────────────┘
                           ↓↑
┌──────────────────────────────────────────────────────────────────┐
│                                                                   │
│                    🔗 API GATEWAY                                  │
│                   Nginx Reverse Proxy                             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ • SSL/TLS (HTTPS)                                        │   │
│  │ • Rate limiting                                          │   │
│  │ • CORS configuration                                     │   │
│  │ • Load balancing                                         │   │
│  │ • Request routing to /api/v1/*                          │   │
│  └──────────────────────────────────────────────────────────┘   │
│                           ↓                                       │
└──────────────────────────────────────────────────────────────────┘
                           ↓↑
┌──────────────────────────────────────────────────────────────────┐
│                                                                   │
│              🚀 BACKEND API (FastAPI) - NEW                       │
│                    Python 3.11                                    │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                    FastAPI Application                   │   │
│  ├──────────────────────────────────────────────────────────┤   │
│  │  Middleware Layer                                        │   │
│  │  ├─ Authentication (JWT verification)                    │   │
│  │  ├─ Authorization (RBAC)                                 │   │
│  │  ├─ Rate Limiting                                        │   │
│  │  ├─ Logging                                              │   │
│  │  └─ Error Handling                                       │   │
│  ├──────────────────────────────────────────────────────────┤   │
│  │  API Routes (/api/v1/)                                   │   │
│  │  ├─ /auth         - Register, Login, Token              │   │
│  │  ├─ /parcels      - CRUD operations [Phase 1]          │   │
│  │  ├─ /crops        - Plant & harvest [Phase 1]          │   │
│  │  ├─ /analysis     - AI predictions [Phase 1.5]         │   │
│  │  └─ /imports      - CSV upload [Phase 1]               │   │
│  ├──────────────────────────────────────────────────────────┤   │
│  │  Service Layer                                           │   │
│  │  ├─ AuthService    - JWT, hashing, tokens              │   │
│  │  ├─ ParcelService  - Business logic                     │   │
│  │  ├─ GISService     - PostGIS queries                    │   │
│  │  ├─ AIService      - ML predictions                     │   │
│  │  └─ ImportService  - CSV/file processing                │   │
│  ├──────────────────────────────────────────────────────────┤   │
│  │  Data Access Layer                                       │   │
│  │  └─ SQLAlchemy ORM                                       │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
           ↓                                    ↓                ↓
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │              │  │              │  │              │
    │ PostgreSQL   │  │    Redis     │  │    MinIO     │
    │   Database   │  │    Cache     │  │    Storage   │
    │              │  │              │  │              │
    │ • Tables     │  │ • Sessions   │  │ • Imports    │
    │ • Indices    │  │ • Cache      │  │ • Exports    │
    │ • Relations  │  │ • Tokens     │  │ • Files      │
    │              │  │              │  │              │
    └──────────────┘  └──────────────┘  └──────────────┘
         Port 5432         Port 6379         Port 9000
```

---

## 2. Database Schema (Simplified)

```
┌─────────────────────────────────────────────────────────────────┐
│                     POSTGRESQL DATABASE                          │
│                     (agrogeo_database)                           │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────┐         ┌──────────────────┐
│     USERS        │◄────────│   AUDIT_LOGS     │
├──────────────────┤         ├──────────────────┤
│ id (UUID) ◄──┐   │         │ id (UUID)        │
│ email        │   │         │ user_id (FK)     │
│ password_hash│   │         │ action           │
│ full_name    │   │         │ entity_type      │
│ role         │   │         │ created_at       │
│ is_active    │   │         └──────────────────┘
│ created_at   │   │
└──────────────────┘
       ▲ │
       │ │ (1:N)
       │ └─────────────┬──────────────────────────┐
       │               │                          │
    (FK)          (FK)│                      (FK)│
       │               ▼                          ▼
  ┌─────────────────────────────┐  ┌──────────────────────────┐
  │      PARCELS                │  │       FORAGES            │
  ├─────────────────────────────┤  ├──────────────────────────┤
  │ id (UUID)                   │  │ id (UUID)                │
  │ user_id (FK)                │  │ user_id (FK)             │
  │ name                        │  │ name                     │
  │ area_ha                     │  │ depth_m                  │
  │ geom (PostGIS Geography)◄───┼──┤ geom (PostGIS Geography) │
  │ soil_type                   │  │ salinity_ds              │
  │ ph_level                    │  │ yield_m3_h               │
  │ salinity_ds                 │  │ aquifer_type             │
  │ created_at                  │  │ created_at               │
  └─────────────────────────────┘  └──────────────────────────┘
       ▲ │
       │ │ (1:N)
    (FK)│ 
       │ │
       │ └──────────────┐
       │                ▼
       │    ┌──────────────────────────┐
       │    │      CROPS               │
       │    ├──────────────────────────┤
       │    │ id (UUID)                │
       │    │ parcel_id (FK)           │
       │    │ crop_name                │
       │    │ crop_type                │
       │    │ planting_date            │
       │    │ expected_harvest         │
       │    │ water_need_mm            │
       │    │ created_at               │
       │    └──────────────────────────┘
       │
       └─────────────────────────────────┐
                                          │
                    ┌─────────────────────┴────────────┐
                    ▼                                  ▼
         ┌──────────────────────────┐  ┌──────────────────────────┐
         │    ANALYSES              │  │     IMPORTS              │
         ├──────────────────────────┤  ├──────────────────────────┤
         │ id (UUID)                │  │ id (UUID)                │
         │ parcel_id (FK)           │  │ user_id (FK)             │
         │ forage_id (FK)           │  │ import_type              │
         │ user_id (FK)             │  │ file_name                │
         │ analysis_type            │  │ status (pending/done)    │
         │ results (JSONB)          │  │ total_records            │
         │ ai_predictions (JSONB)   │  │ successful_records       │
         │ created_at               │  │ created_at               │
         └──────────────────────────┘  └──────────────────────────┘

         ┌──────────────────────────┐
         │    SESSIONS              │
         ├──────────────────────────┤
         │ id (UUID)                │
         │ user_id (FK)             │
         │ token                    │
         │ ip_address               │
         │ user_agent               │
         │ expires_at               │
         │ created_at               │
         └──────────────────────────┘

📍 PostGIS Geography Columns:
   • parcels.geom → Polygon (field boundary)
   • parcels.centroid → Point (center)
   • forages.geom → Point (well location)
```

---

## 3. API Request/Response Flow

```
┌────────────────────────────────────┐
│     CLIENT REQUEST                  │
│  POST /api/v1/auth/login            │
│  {email, password}                  │
└────────────────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│   NGINX (API Gateway)               │
│   • Validate CORS                   │
│   • Enforce rate limiting           │
│   • Route to backend                │
└────────────────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│   FastAPI Application               │
│   1. Match route: POST /auth/login  │
│   2. Parse request body (JSON)      │
│   3. Validate with Pydantic schema  │
└────────────────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│   Middleware Chain                  │
│   • CORS headers                    │
│   • Request logging                 │
│   • Error handling                  │
└────────────────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│   API Route Handler                 │
│   @app.post("/auth/login")          │
│   1. Find user in DB                │
│   2. Verify password (Argon2)       │
│   3. Generate JWT token             │
│   4. Return tokens                  │
└────────────────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│   Database Layer (SQLAlchemy)       │
│   • Query PostgreSQL                │
│   • Return user object              │
└────────────────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│   Response Handler                  │
│   • Serialize response (Pydantic)   │
│   • Set status code (200)           │
│   • Add headers                     │
└────────────────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│   CLIENT RESPONSE                   │
│   HTTP 200                          │
│   {                                 │
│     "access_token": "jwt...",       │
│     "refresh_token": "jwt...",      │
│     "expires_in": 900               │
│   }                                 │
└────────────────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│   CLIENT (Browser/App)              │
│   • Save tokens (localStorage)      │
│   • Send token in Authorization     │
│   • Call authenticated endpoints    │
└────────────────────────────────────┘
```

---

## 4. Authentication Flow

```
┌─ USER ─────────────────────────────────────────────────────┐
│                                                              │
│  1. REGISTRATION                                            │
│     ┌──────────────────────────────────────────────────┐    │
│     │ POST /auth/register                              │    │
│     │ {email, password, full_name}                     │    │
│     └──────────────────────────────────────────────────┘    │
│                    │                                         │
│                    ▼                                         │
│     ┌──────────────────────────────────────────────────┐    │
│     │ ✓ Validate email format                          │    │
│     │ ✓ Check email not already registered             │    │
│     │ ✓ Hash password with Argon2id                    │    │
│     │ ✓ Store user in PostgreSQL                       │    │
│     │ ✓ Return user object                             │    │
│     └──────────────────────────────────────────────────┘    │
│                                                              │
│  2. LOGIN                                                   │
│     ┌──────────────────────────────────────────────────┐    │
│     │ POST /auth/login                                 │    │
│     │ {email, password}                                │    │
│     └──────────────────────────────────────────────────┘    │
│                    │                                         │
│                    ▼                                         │
│     ┌──────────────────────────────────────────────────┐    │
│     │ ✓ Find user by email in PostgreSQL               │    │
│     │ ✓ Verify password against hash (Argon2)          │    │
│     │ ✓ Generate access token (15 min, HS256)          │    │
│     │ ✓ Generate refresh token (30 days, HS256)        │    │
│     │ ✓ Store refresh token in Redis                   │    │
│     │ ✓ Return both tokens                             │    │
│     └──────────────────────────────────────────────────┘    │
│                                                              │
│  3. AUTHENTICATED REQUEST                                   │
│     ┌──────────────────────────────────────────────────┐    │
│     │ GET /api/v1/auth/me                              │    │
│     │ Authorization: Bearer {access_token}             │    │
│     └──────────────────────────────────────────────────┘    │
│                    │                                         │
│                    ▼                                         │
│     ┌──────────────────────────────────────────────────┐    │
│     │ ✓ Extract token from Authorization header        │    │
│     │ ✓ Decode JWT using SECRET_KEY                    │    │
│     │ ✓ Validate expiration time                       │    │
│     │ ✓ Look up user in PostgreSQL                     │    │
│     │ ✓ Check user is active                           │    │
│     │ ✓ Return user data                               │    │
│     └──────────────────────────────────────────────────┘    │
│                                                              │
│  4. TOKEN REFRESH                                           │
│     ┌──────────────────────────────────────────────────┐    │
│     │ POST /auth/refresh                               │    │
│     │ {refresh_token}                                  │    │
│     └──────────────────────────────────────────────────┘    │
│                    │                                         │
│                    ▼                                         │
│     ┌──────────────────────────────────────────────────┐    │
│     │ ✓ Decode refresh token                           │    │
│     │ ✓ Validate not expired                           │    │
│     │ ✓ Rotate refresh token (security)                │    │
│     │ ✓ Generate new access token                      │    │
│     │ ✓ Return new tokens                              │    │
│     └──────────────────────────────────────────────────┘    │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## 5. Docker Container Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                     DOCKER COMPOSE                              │
│                  (docker-compose up -d)                         │
└────────────────────────────────────────────────────────────────┘

┌────────────────────┐  ┌────────────────────┐  ┌────────────────┐
│   POSTGRES         │  │     REDIS          │  │   BACKEND      │
├────────────────────┤  ├────────────────────┤  ├────────────────┤
│ Image:             │  │ Image:             │  │ Image: python  │
│ postgis/postgis    │  │ redis:7-alpine     │  │ :3.11-slim     │
│ :15-3.3            │  ├────────────────────┤  ├────────────────┤
├────────────────────┤  │ Port: 6379         │  │ Port: 8000     │
│ Port: 5432         │  │                    │  │                │
│                    │  │ Health check:      │  │ Health check:  │
│ Volume:            │  │ PING → PONG        │  │ /health        │
│ postgres_data:/    │  ├────────────────────┤  ├────────────────┤
│ var/lib/...        │  │ Depends on: none   │  │ Depends on:    │
│                    │  │                    │  │ • postgres     │
│ Health check:      │  │ Services:          │  │ • redis        │
│ pg_isready         │  │ • Cache            │  └────────────────┘
│                    │  │ • Sessions         │
│ Depends on: none   │  │ • Tokens           │
│                    │  │                    │
├────────────────────┤  └────────────────────┘
│ Environment:       │
│ POSTGRES_DB=...    │  ┌────────────────────┐
│ POSTGRES_USER=...  │  │    NGINX           │
│                    │  ├────────────────────┤
│ Services:          │  │ Image:             │
│ • User storage     │  │ nginx:alpine       │
│ • Parcels          │  ├────────────────────┤
│ • Sessions         │  │ Port: 80, 443      │
│ • Audit logs       │  │                    │
│                    │  │ Health check:      │
└────────────────────┘  │ curl localhost     │
                        │                    │
                        │ Depends on:        │
                        │ • backend          │
                        └────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│                    NETWORK: agrogeo_network                     │
│ All containers communicate via service names (DNS resolution)  │
│ • postgres:5432 (internal)                                      │
│ • redis:6379 (internal)                                         │
│ • backend:8000 (internal)                                       │
└────────────────────────────────────────────────────────────────┘
```

---

## 6. Development vs Production Deployment

```
┌─────────────────────────────────────────────────────────────┐
│                 DEVELOPMENT (Local)                          │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  docker-compose up -d                                        │
│  │                                                            │
│  ├─ PostgreSQL (localhost:5432)                             │
│  ├─ Redis (localhost:6379)                                  │
│  └─ FastAPI (http://localhost:8000)                         │
│                                                              │
│  ✓ Fast iteration                                            │
│  ✓ Easy debugging                                            │
│  ✗ Single instance                                           │
│  ✗ No high availability                                      │
│                                                              │
└─────────────────────────────────────────────────────────────┘
                           ↓↑ (after testing)
┌─────────────────────────────────────────────────────────────┐
│              PRODUCTION (Cloud/Kubernetes)                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  kubectl apply -f k8s/                                       │
│  │                                                            │
│  ├─ PostgreSQL Cluster                                       │
│  │  ├─ Primary (write)                                       │
│  │  └─ Replicas (read-only)                                 │
│  │                                                            │
│  ├─ Redis Cluster                                            │
│  │  ├─ Multiple nodes                                        │
│  │  └─ Replication                                           │
│  │                                                            │
│  ├─ FastAPI Pods                                             │
│  │  ├─ Pod 1                                                 │
│  │  ├─ Pod 2                                                 │
│  │  └─ Pod 3 (auto-scaling)                                 │
│  │                                                            │
│  ├─ Load Balancer (Nginx/HAProxy)                            │
│  │                                                            │
│  └─ Monitoring (Prometheus/Grafana)                          │
│                                                              │
│  ✓ Highly available                                          │
│  ✓ Auto-scaling                                              │
│  ✓ Load balancing                                            │
│  ✓ Monitoring & logging                                      │
│  ✓ Backup & recovery                                         │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 7. Data Flow Example: User Registration

```
┌─────────────┐
│   Browser   │
└──────┬──────┘
       │ 1. User fills registration form
       │    email: test@agro.com
       │    password: Test123!Pass
       │    name: John Farmer
       │
       ▼
┌────────────────────────────────────────────────────────────┐
│ 2. POST /api/v1/auth/register                              │
│    Body: {email, password, full_name}                      │
│    Headers: Content-Type: application/json                 │
└────────────────────────────────────────────────────────────┘
       │
       ▼
┌────────────────────────────────────────────────────────────┐
│ 3. Nginx (API Gateway)                                     │
│    • Validate CORS origin                                  │
│    • Forward to FastAPI backend:8000                       │
└────────────────────────────────────────────────────────────┘
       │
       ▼
┌────────────────────────────────────────────────────────────┐
│ 4. FastAPI: POST /auth/register                            │
│    • Receive request                                       │
│    • Pydantic validates schema                             │
│    • Extract: email, password, full_name                   │
└────────────────────────────────────────────────────────────┘
       │
       ▼
┌────────────────────────────────────────────────────────────┐
│ 5. AuthService.register()                                  │
│    • Check if email already exists (query DB)              │
│    • If yes: raise HTTPException 400 "Email registered"    │
│    • Hash password: password → Argon2id hash               │
│    • Create User object                                    │
└────────────────────────────────────────────────────────────┘
       │
       ▼
┌────────────────────────────────────────────────────────────┐
│ 6. Database: SQLAlchemy ORM                                │
│    INSERT INTO users (id, email, password_hash, ...)       │
│    VALUES (uuid(), 'test@agro.com', '$argon2id$...')       │
└────────────────────────────────────────────────────────────┘
       │
       ▼
┌────────────────────────────────────────────────────────────┐
│ 7. PostgreSQL                                              │
│    ✓ User created                                          │
│    ✓ Password hashed securely                              │
│    ✓ Timestamp recorded                                    │
└────────────────────────────────────────────────────────────┘
       │
       ▼
┌────────────────────────────────────────────────────────────┐
│ 8. Response: UserResponse                                  │
│    {                                                       │
│      "id": "550e8400-e29b-41d4...",                        │
│      "email": "test@agro.com",                             │
│      "full_name": "John Farmer",                           │
│      "role": "farmer",                                     │
│      "created_at": "2026-06-15T10:30:00"                   │
│    }                                                       │
└────────────────────────────────────────────────────────────┘
       │
       ▼
┌────────────────────────────────────────────────────────────┐
│ 9. HTTP Response                                           │
│    Status: 201 Created                                     │
│    Body: UserResponse JSON                                 │
│    Headers: Content-Type: application/json                 │
└────────────────────────────────────────────────────────────┘
       │
       ▼
┌─────────────┐
│   Browser   │
│ ✓ User      │
│   registered│
│   successfully
└─────────────┘
```

---

## 8. Security Layers

```
┌────────────────────────────────────────────────────────────────┐
│                    SECURITY LAYERS                              │
└────────────────────────────────────────────────────────────────┘

LAYER 1: Network
┌─────────────────────────────────────────────────────────────┐
│ • HTTPS/TLS (SSL certificates)                              │
│ • CORS whitelist (allowed origins)                           │
│ • Rate limiting (IP-based, user-based)                       │
│ • Firewall rules                                             │
│ • VPN/VPC (private network)                                  │
└─────────────────────────────────────────────────────────────┘
                          ▼

LAYER 2: Application
┌─────────────────────────────────────────────────────────────┐
│ • Input validation (Pydantic schemas)                        │
│ • SQL injection prevention (ORM)                             │
│ • CSRF token validation                                      │
│ • Security headers (X-Frame-Options, CSP)                    │
│ • CORS headers                                               │
└─────────────────────────────────────────────────────────────┘
                          ▼

LAYER 3: Authentication
┌─────────────────────────────────────────────────────────────┐
│ • Password hashing (Argon2id)                                │
│ • JWT token signing (HS256/RS256)                            │
│ • Token expiration (15 min access, 30 day refresh)           │
│ • Token refresh rotation                                     │
│ • MFA support (future)                                       │
└─────────────────────────────────────────────────────────────┘
                          ▼

LAYER 4: Authorization
┌─────────────────────────────────────────────────────────────┐
│ • Role-based access (RBAC)                                   │
│ • Resource ownership validation                              │
│ • Permission checks (farmer, agronomist, admin, gov)         │
│ • Attribute-based access (ABAC, future)                      │
└─────────────────────────────────────────────────────────────┘
                          ▼

LAYER 5: Data Protection
┌─────────────────────────────────────────────────────────────┐
│ • Encryption at rest (AES-256, optional)                     │
│ • Audit logs (immutable)                                     │
│ • User activity tracking                                     │
│ • Backup encryption                                          │
│ • Sensitive field masking (PII)                              │
└─────────────────────────────────────────────────────────────┘
                          ▼

LAYER 6: Monitoring
┌─────────────────────────────────────────────────────────────┐
│ • Failed login attempts                                      │
│ • Permission violations                                      │
│ • Suspicious activity alerts                                 │
│ • Security events logging                                    │
│ • Intrusion detection                                        │
└─────────────────────────────────────────────────────────────┘
```

---

**All diagrams created for architecture reference**

Last updated: 2026-06-15
