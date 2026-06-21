# 🏗️ ARCHITECTURE COMPLÈTE - AgroGeo Plateforme Professionnelle

**Date**: 2026-06-15  
**Version**: 2.0.0  
**Status**: Design Validated

---

## 📋 Table des matières

1. [Vision Globale](#vision-globale)
2. [Stack Technique](#stack-technique)
3. [Architecture en Couches](#architecture-en-couches)
4. [Base de Données](#base-de-données)
5. [API Design](#api-design)
6. [Sécurité](#sécurité)
7. [Déploiement](#déploiement)

---

## 🎯 Vision Globale

### De ce qu'on a actuellement
```
http.server monolithique
   ↓
dictionnaires Python en mémoire
   ↓
données perdues au redémarrage
```

### À ce qu'on vise
```
FastAPI microservices
   ↓
PostgreSQL + PostGIS (persistance)
   ↓
Redis (cache)
   ↓
Architecture scalable, sécurisée, maintenable
```

---

## 🔧 Stack Technique

### Backend
| Composant | Technologie | Raison |
|-----------|-------------|--------|
| **Framework** | FastAPI | Async, rapide, validation auto, docs Swagger |
| **ORM** | SQLAlchemy | Flexible, multi-DB, relationships |
| **DB** | PostgreSQL 15 | Stable, PostGIS, JSON support |
| **GIS** | PostGIS 3 | Spatial queries, indices géographiques |
| **Auth** | JWT + OAuth2 | Sécurisé, stateless, scalable |
| **Password** | Argon2 | Résistant à brute force |
| **Cache** | Redis 7 | In-memory, fast, sessions |
| **Upload** | MinIO | S3-compatible, self-hosted |
| **Task Queue** | Celery + RabbitMQ | Background jobs (imports, exports) |

### Frontend
| Composant | Technologie | Raison |
|-----------|-------------|--------|
| **Framework** | React 19 | ✅ Déjà en place |
| **Maps** | Leaflet + MapboxGL | GIS rendering |
| **State** | Zustand + RTK Query | ✅ Déjà en place |
| **Charts** | Recharts | ✅ Déjà en place |
| **Styling** | Tailwind CSS | ✅ Déjà en place |

### Infrastructure
| Composant | Technologie | Raison |
|-----------|-------------|--------|
| **Container** | Docker | Reproduction identique |
| **Orchestration** | Docker Compose (local), K8s (prod) | Gestion services |
| **Reverse Proxy** | Nginx | Load balancing, SSL, compression |
| **CI/CD** | GitHub Actions | Tests, build, deploy automatiques |
| **Monitoring** | Prometheus + Grafana | Observabilité |
| **Logging** | ELK Stack | Logs centralisés |

---

## 🏛️ Architecture en Couches

```
┌─────────────────────────────────────────┐
│         FRONTEND (React)                 │
│    - Web UI (Vite)                       │
│    - Desktop (Electron)                  │
│    - Mobile (Expo)                       │
└──────────┬──────────────────────────────┘
           │
┌──────────┴──────────────────────────────┐
│    API Gateway (Nginx + Rate Limit)      │
│    - SSL/TLS                             │
│    - CORS                                │
│    - JWT validation                      │
└──────────┬──────────────────────────────┘
           │
┌──────────┴──────────────────────────────┐
│      BACKEND (FastAPI)                   │
├──────────────────────────────────────────┤
│  Routers:                                │
│  ├── /api/v1/auth                        │
│  ├── /api/v1/parcels                     │
│  ├── /api/v1/forages                     │
│  ├── /api/v1/soil                        │
│  ├── /api/v1/crops                       │
│  ├── /api/v1/analysis                    │
│  └── /api/v1/imports                     │
├──────────────────────────────────────────┤
│  Services:                               │
│  ├── AuthService                         │
│  ├── ParcelService                       │
│  ├── GISService                          │
│  ├── AnalysisService                     │
│  └── AIService                           │
├──────────────────────────────────────────┤
│  Middlewares:                            │
│  ├── Authentication                      │
│  ├── Authorization (RBAC)                │
│  ├── Rate Limiting                       │
│  ├── Logging                             │
│  └── Error Handling                      │
└──────────┬──────────────────────────────┘
           │
┌──────────┴──────────────────────────────┐
│      DATA LAYER                          │
├──────────────────────────────────────────┤
│  Primary:                                │
│  ├── PostgreSQL (transactional data)     │
│  └── PostGIS (spatial data)              │
│                                          │
│  Cache:                                  │
│  └── Redis (sessions, cache)             │
│                                          │
│  Storage:                                │
│  └── MinIO (fichiers, imports, exports)  │
└──────────────────────────────────────────┘
           │
┌──────────┴──────────────────────────────┐
│      BACKGROUND JOBS (Celery)            │
│  - CSV imports                           │
│  - Report generation                     │
│  - Data synchronization                  │
└──────────────────────────────────────────┘
```

---

## 🗄️ Base de Données

### Tables Principales

#### 1. **users** (Authentification)
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(50) DEFAULT 'farmer',  -- farmer, agronomist, admin, government
    organization VARCHAR(255),
    phone VARCHAR(20),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
```

#### 2. **parcels** (Parcelles agricoles)
```sql
CREATE TABLE parcels (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    area_ha NUMERIC(10,2),
    
    -- Spatial data (PostGIS)
    geom GEOGRAPHY(Polygon, 4326),
    centroid GEOGRAPHY(Point, 4326),
    
    -- Soil properties
    soil_type VARCHAR(100),
    ph_level NUMERIC(3,1),
    salinity_ds NUMERIC(5,2),
    humidity_pct NUMERIC(5,1),
    organic_matter_pct NUMERIC(5,2),
    
    -- Status
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_parcels_user_id ON parcels(user_id);
CREATE INDEX idx_parcels_geom ON parcels USING GIST(geom);
CREATE INDEX idx_parcels_status ON parcels(status);
```

#### 3. **crops** (Cultures plantées)
```sql
CREATE TABLE crops (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    parcel_id UUID REFERENCES parcels(id) ON DELETE CASCADE,
    crop_name VARCHAR(255),
    crop_type VARCHAR(100),  -- cereals, vegetables, fruits, forage
    planting_date DATE,
    expected_harvest DATE,
    area_ha NUMERIC(10,2),
    estimated_yield_tons NUMERIC(10,2),
    
    -- Environmental conditions
    irrigation_type VARCHAR(100),
    water_need_mm INT,
    temp_min_c NUMERIC(5,1),
    temp_max_c NUMERIC(5,1),
    salinity_tolerance_ec NUMERIC(5,2),
    
    status VARCHAR(50) DEFAULT 'growing',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_crops_parcel_id ON crops(parcel_id);
CREATE INDEX idx_crops_status ON crops(status);
```

#### 4. **forages** (Forages d'eau)
```sql
CREATE TABLE forages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255),
    borehole_type VARCHAR(100),  -- shallow, deep, artesian
    depth_m NUMERIC(8,2),
    
    -- Location
    geom GEOGRAPHY(Point, 4326),
    
    -- Water properties
    salinity_ds NUMERIC(5,2),
    yield_m3_h NUMERIC(8,2),
    static_level_m NUMERIC(8,2),
    dynamic_level_m NUMERIC(8,2),
    
    -- Geology
    aquifer_type VARCHAR(100),
    geology_description TEXT,
    
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_forages_user_id ON forages(user_id);
CREATE INDEX idx_forages_geom ON forages USING GIST(geom);
```

#### 5. **analyses** (Analyses réalisées)
```sql
CREATE TABLE analyses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    parcel_id UUID REFERENCES parcels(id),
    forage_id UUID REFERENCES forages(id),
    user_id UUID REFERENCES users(id),
    
    analysis_type VARCHAR(100),  -- soil, water, crop, geological
    methodology TEXT,
    results JSONB,  -- flexible structure
    
    -- AI predictions
    ai_predictions JSONB,
    confidence_score NUMERIC(3,2),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_analyses_parcel_id ON analyses(parcel_id);
CREATE INDEX idx_analyses_forage_id ON analyses(forage_id);
```

#### 6. **imports** (Historique imports)
```sql
CREATE TABLE imports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    import_type VARCHAR(50),  -- csv, shapefile, geojson
    file_name VARCHAR(255),
    status VARCHAR(50) DEFAULT 'pending',  -- pending, processing, completed, failed
    
    total_records INT DEFAULT 0,
    successful_records INT DEFAULT 0,
    failed_records INT DEFAULT 0,
    error_log TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

CREATE INDEX idx_imports_user_id ON imports(user_id);
CREATE INDEX idx_imports_status ON imports(status);
```

#### 7. **audit_logs** (Traçabilité)
```sql
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    entity_type VARCHAR(100),
    entity_id UUID,
    action VARCHAR(50),  -- CREATE, UPDATE, DELETE, EXPORT
    old_values JSONB,
    new_values JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);
```

---

## 📡 API Design

### Versioning
```
/api/v1/...    -- Version 1 (actuelle)
/api/v2/...    -- Version future
```

### Endpoints Standards

#### Authentication
```
POST   /api/v1/auth/register          -- Créer compte
POST   /api/v1/auth/login             -- Connexion
POST   /api/v1/auth/refresh           -- Refresh token
POST   /api/v1/auth/logout            -- Déconnexion
POST   /api/v1/auth/forgot-password   -- Réinitialisation
```

#### Parcels (CRUD)
```
GET    /api/v1/parcels                -- Liste (paginée)
POST   /api/v1/parcels                -- Créer
GET    /api/v1/parcels/{id}           -- Détail
PATCH  /api/v1/parcels/{id}           -- Modifier
DELETE /api/v1/parcels/{id}           -- Supprimer

-- Geospatial queries
GET    /api/v1/parcels/within/{radius} -- Parcels dans rayon
GET    /api/v1/parcels/intersects/{polygon} -- Parcels qui intersectent
```

#### Crops
```
GET    /api/v1/parcels/{id}/crops     -- Cultures dans parcelle
POST   /api/v1/parcels/{id}/crops     -- Planter culture
GET    /api/v1/crops/{id}             -- Détail culture
PATCH  /api/v1/crops/{id}             -- Modifier
DELETE /api/v1/crops/{id}             -- Récolter/Supprimer
```

#### Analysis & AI
```
POST   /api/v1/analysis/soil          -- Analyser sol
POST   /api/v1/analysis/water         -- Analyser eau
POST   /api/v1/analysis/yield         -- Prédire rendement
POST   /api/v1/analysis/recommendations -- Recommandations
```

### Request/Response Format

#### Request
```json
{
  "pagination": {
    "page": 1,
    "limit": 20
  },
  "filters": {
    "status": "active",
    "soil_type": "clay"
  },
  "sort": {
    "field": "created_at",
    "order": "desc"
  }
}
```

#### Response Success (200)
```json
{
  "success": true,
  "data": {...},
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 150
  },
  "timestamp": "2026-06-15T10:30:00Z"
}
```

#### Response Error (4xx/5xx)
```json
{
  "success": false,
  "error": {
    "code": "INVALID_INPUT",
    "message": "Email already exists",
    "details": {...}
  },
  "timestamp": "2026-06-15T10:30:00Z"
}
```

---

## 🔐 Sécurité

### Authentication Flow
```
1. User → /auth/register (email, password, name)
                ↓
2. Backend → hash password (Argon2) → store in DB
                ↓
3. User → /auth/login (email, password)
                ↓
4. Backend → verify password → generate tokens
                ↓
5. Return: {access_token, refresh_token, expires_in}
                ↓
6. Frontend → store refresh_token (secure, httpOnly cookie)
7. Frontend → store access_token (RAM only)
                ↓
8. Every request → Authorization: Bearer {access_token}
                ↓
9. On expiry → /auth/refresh → new access_token
```

### Token Structure
```
Access Token:
- Expires: 15 minutes
- Contains: user_id, email, role, permissions
- Signing: HS256 (or RS256 for microservices)

Refresh Token:
- Expires: 30 days
- Stored: In Redis + Database
- Rotating: New refresh token on each refresh
```

### Middleware Security
```python
# 1. CORS - Strict
CORS_ORIGINS = ["https://app.agrogeo.tn", "https://app-dev.agrogeo.tn"]

# 2. Rate Limiting
/auth/login: 5 requests/15 minutes per IP
/api/*: 100 requests/minute per user

# 3. HTTPS Only
FORCE_HTTPS = True
HSTS_MAX_AGE = 31536000  # 1 year

# 4. Headers
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Content-Security-Policy: [strict]
```

### Data Protection
```
- Passwords: Argon2id (salted, iterated)
- Sensitive fields: AES-256 encryption at rest
- Uploads: Virus scan (ClamAV)
- GDPR compliant: Data retention policies
- Audit logs: Immutable (write-only)
```

---

## 🚀 Déploiement

### Docker Stack
```yaml
Services:
1. backend (FastAPI)
2. postgres (PostgreSQL 15 + PostGIS)
3. redis (Cache + Sessions)
4. nginx (Reverse proxy)
5. minio (File storage)
6. celery-worker (Background jobs)
7. mailhog (Email testing, dev only)
```

### Production Deployment
```
┌─ Internet ─┐
     ↓
  Nginx (SSL)
     ↓
  Load Balancer
     ↓
  ├── Backend Pod 1
  ├── Backend Pod 2
  └── Backend Pod 3
     ↓
  ├── PostgreSQL (Primary)
  ├── PostgreSQL (Replica)
  └── Redis Cluster
     ↓
  S3 / MinIO (Backup)
```

### Scaling
- **Horizontal**: Multiple backend instances
- **Vertical**: Increased CPU/RAM for PostgreSQL
- **Read replicas**: For reporting
- **Caching**: Redis for frequently accessed data

---

## 📊 CI/CD Pipeline

```yaml
GitHub Actions:
  1. On push → Run tests (pytest)
  2. On push → Lint (pylint, flake8)
  3. On push → Type check (mypy)
  4. On merge to main → Build Docker image
  5. On tag → Push to registry
  6. On tag → Deploy to staging
  7. On approval → Deploy to production
```

---

## 🎯 Phases de Migration

### Phase 0 (Semaine 1-2): Foundation
- [ ] PostgreSQL + PostGIS setup
- [ ] Redis setup
- [ ] FastAPI skeleton
- [ ] Database schema
- [ ] User authentication
- [ ] JWT implementation

### Phase 1 (Semaine 3-4): Core Features
- [ ] Parcel CRUD
- [ ] Crop management
- [ ] Basic analysis
- [ ] CSV import
- [ ] Frontend API integration

### Phase 2 (Semaine 5-8): Advanced Features
- [ ] GIS/Spatial queries
- [ ] AI predictions
- [ ] Reporting
- [ ] Mobile app
- [ ] Performance optimization

### Phase 3 (Semaine 9-12): Production Ready
- [ ] Security hardening
- [ ] Monitoring/Logging
- [ ] Load testing
- [ ] Documentation
- [ ] DevOps automation

---

## 📈 Success Metrics

- API response time: < 200ms (p95)
- Database query time: < 100ms (p95)
- Uptime: > 99.9%
- Tests coverage: > 80%
- Error rate: < 0.1%

---

**Version**: 2.0.0  
**Last Updated**: 2026-06-15  
**Status**: Approved for Implementation
