# 📋 PLAN D'IMPLÉMENTATION DÉTAILLÉ

**Timeline**: 12 semaines  
**Sprint Duration**: 2 semaines  
**Deliverables**: Working features à chaque sprint

---

## 🎯 Overview

```
SEMAINE  SPRINT          FOCUS
────────────────────────────────────────
1-2      PHASE 0         Database Foundation
3-4      PHASE 1         API Core
5-6      PHASE 1.5       GIS + Analytics
7-8      PHASE 2         Advanced Features
9-10     PHASE 3         Security & Optimization
11-12    PHASE 4         Production Ready
```

---

# PHASE 0: FOUNDATION (Weeks 1-2)

## Sprint 0.1 - Database & Infrastructure Setup

### Objectives
- ✅ PostgreSQL 15 + PostGIS 3 running
- ✅ Redis running
- ✅ Docker Compose configured
- ✅ Initial DB schema created

### Tasks

#### Task 0.1.1: Setup PostgreSQL Docker Container
```bash
# docker-compose.yml excerpt
version: '3.9'
services:
  postgres:
    image: postgis/postgis:15-3.3
    environment:
      POSTGRES_DB: agrogeo
      POSTGRES_USER: agrogeo_user
      POSTGRES_PASSWORD: secure_password_here
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./sql/schema.sql:/docker-entrypoint-initdb.d/01-schema.sql
    ports:
      - "5432:5432"
```

**Deliverable**: Container running, database created
**Validation**: `psql -h localhost -U agrogeo_user -d agrogeo -c "SELECT version();"`

---

#### Task 0.1.2: Run Initial Schema
Files to create:
- `sql/schema.sql` - All CREATE TABLE statements
- `sql/indices.sql` - All CREATE INDEX
- `sql/functions.sql` - Database functions (GIS helpers)

**Schema Tables** (from ARCHITECTURE_COMPLETE.md):
```
1. users
2. parcels (with PostGIS geography)
3. crops
4. forages
5. analyses
6. imports
7. audit_logs
8. sessions (for Redis sync)
```

**Deliverable**: All tables created with indices
**Validation**: `\dt` in psql shows all tables

---

#### Task 0.1.3: Setup Redis Container
```yaml
redis:
  image: redis:7-alpine
  volumes:
    - redis_data:/data
  ports:
    - "6379:6379"
  command: redis-server --appendonly yes
```

**Deliverable**: Redis container running
**Validation**: `redis-cli ping` returns PONG

---

#### Task 0.1.4: Environment Configuration
Create `.env.local` (development):
```
DATABASE_URL=postgresql://agrogeo_user:password@localhost:5432/agrogeo
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-here-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=30
```

**Deliverable**: .env files configured
**Validation**: App can read environment variables

---

### Testing Checklist
- [ ] `docker-compose up` brings up all services
- [ ] PostgreSQL is accessible from host
- [ ] Redis is accessible from host
- [ ] Database schema is created
- [ ] Can insert/query data
- [ ] Indices are created

---

## Sprint 0.2 - FastAPI Skeleton & User Auth

### Objectives
- ✅ FastAPI project structure created
- ✅ User model & database integration
- ✅ Password hashing (Argon2)
- ✅ JWT token generation
- ✅ Login/Register endpoints

### Tasks

#### Task 0.2.1: Create FastAPI Project Structure
```
backend/
├── main.py                 # FastAPI app entry
├── requirements.txt        # Dependencies
├── .env.local             # Environment (gitignored)
├── pyproject.toml         # Project config
│
├── app/
│   ├── __init__.py
│   ├── core/
│   │   ├── config.py      # Settings, env vars
│   │   ├── security.py    # Password hashing, JWT
│   │   └── database.py    # SQLAlchemy setup
│   │
│   ├── models/
│   │   ├── user.py        # User DB model
│   │   ├── parcel.py      # Parcel DB model
│   │   └── crop.py        # Crop DB model
│   │
│   ├── schemas/
│   │   ├── user.py        # Pydantic schemas
│   │   ├── parcel.py
│   │   └── responses.py   # Standard response models
│   │
│   ├── api/
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py    # /auth endpoints
│   │   │   ├── parcels.py # /parcels endpoints
│   │   │   ├── crops.py   # /crops endpoints
│   │   │   └── router.py  # Combine all routes
│   │   └── deps.py        # Dependency injection
│   │
│   ├── services/
│   │   ├── auth.py        # Authentication logic
│   │   ├── parcel.py      # Business logic
│   │   ├── user.py
│   │   └── gis.py         # GIS operations
│   │
│   ├── db/
│   │   ├── session.py     # Database session
│   │   └── init_db.py     # Database initialization
│   │
│   └── middleware/
│       ├── auth.py        # JWT verification
│       └── logging.py     # Request logging
│
└── tests/
    ├── test_auth.py
    ├── test_parcels.py
    └── conftest.py        # Pytest fixtures
```

**Deliverable**: Project structure with empty files
**Validation**: `python -m pytest --collect-only` shows all test files

---

#### Task 0.2.2: FastAPI App Initialization
File: `app/main.py`

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.router import api_router
from app.core.config import settings

app = FastAPI(
    title="AgroGeo API",
    version="2.0.0",
    description="Agricultural GIS Platform",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(api_router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    return {"status": "ok", "version": "2.0.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**Requirements.txt**:
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
redis==5.0.1
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
argon2-cffi==23.1.0
pydantic==2.5.0
pydantic-settings==2.1.0
python-multipart==0.0.6
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.1
```

**Deliverable**: FastAPI app runnable
**Validation**: `python app/main.py` starts server on localhost:8000

---

#### Task 0.2.3: Security - Password Hashing & JWT
File: `app/core/security.py`

```python
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from jose import JWTError, jwt
from datetime import datetime, timedelta
from app.core.config import settings

pwd_context = PasswordHasher()

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        pwd_context.verify(hashed_password, plain_password)
        return True
    except VerifyMismatchError:
        return False

def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    return encoded_jwt

def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None
```

**Deliverable**: Password hashing & JWT working
**Validation**: Unit tests pass

---

#### Task 0.2.4: Database Models
File: `app/models/user.py`

```python
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from app.db.session import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255))
    role = Column(String(50), default="farmer")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

**Deliverable**: Models defined and mapped to DB
**Validation**: `SQLAlchemy` can create tables

---

#### Task 0.2.5: Pydantic Schemas
File: `app/schemas/user.py`

```python
from pydantic import BaseModel, EmailStr
from uuid import UUID
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: UUID
    email: str
    full_name: str
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
```

**Deliverable**: Schemas defined
**Validation**: Pydantic validation working

---

#### Task 0.2.6: Auth Endpoints
File: `app/api/v1/auth.py`

```python
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from app.schemas.user import UserCreate, UserLogin, TokenResponse, UserResponse
from app.models.user import User
from app.core.security import hash_password, verify_password, create_access_token
from app.api.deps import get_db
from datetime import timedelta

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserResponse)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Hash password and create user
    hashed_password = hash_password(user.password)
    new_user = User(
        email=user.email,
        password_hash=hashed_password,
        full_name=user.full_name,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user

@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email).first()
    
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    access_token_expires = timedelta(minutes=15)
    access_token = create_access_token(
        data={"sub": str(user.id), "email": user.email, "role": user.role},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "refresh_token": "placeholder_refresh_token",  # TODO: implement
        "token_type": "bearer",
        "expires_in": 900
    }
```

**Deliverable**: Auth endpoints working
**Validation**: 
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@agro.com","password":"Test123!","full_name":"Test User"}'
```

---

### Testing Checklist
- [ ] `POST /auth/register` creates user
- [ ] `POST /auth/login` returns token
- [ ] Token can be used in subsequent requests
- [ ] Invalid password rejected
- [ ] Duplicate email rejected
- [ ] Database records created

---

# PHASE 1: API CORE (Weeks 3-4)

## Sprint 1.1 - Parcel Management

### Objectives
- ✅ Parcel CRUD operations
- ✅ Pagination & filtering
- ✅ Basic validation

### Key Tasks
1. Create `ParcelModel` (SQLAlchemy)
2. Create `ParcelSchema` (Pydantic)
3. Create `ParcelService` (business logic)
4. Implement `/api/v1/parcels` endpoints
5. Add JWT authentication middleware

**Deliverable**: Full CRUD for parcels
**Validation**: All HTTP methods working

---

## Sprint 1.2 - Crop Management & CSV Import

### Objectives
- ✅ Crop CRUD under parcel
- ✅ CSV import validation
- ✅ Background job for processing

### Key Tasks
1. Create `CropModel` (SQLAlchemy)
2. CSV parser with validation
3. Celery task for async import
4. Error reporting

**Deliverable**: Crops manageable, CSV importable
**Validation**: Large CSV (10k+ rows) processed successfully

---

# PHASE 1.5: GIS & ANALYTICS (Weeks 5-6)

## Sprint 1.5.1 - PostGIS Integration

### Objectives
- ✅ Spatial queries working
- ✅ Map rendering ready
- ✅ Distance calculations

### Key Tasks
1. Enable PostGIS in PostgreSQL
2. Implement GISService
3. Distance/buffer queries
4. Spatial API endpoints

**Endpoints**:
```
GET /api/v1/parcels/within/{lat}/{lng}/{radius_km}
GET /api/v1/forages/nearest/{lat}/{lng}
POST /api/v1/parcels/search-area (GeoJSON polygon)
```

**Deliverable**: Spatial queries working
**Validation**: Frontend map displays parcels

---

## Sprint 1.5.2 - AI Predictions

### Objectives
- ✅ Crop recommendation
- ✅ Yield prediction
- ✅ Water optimization

### Key Tasks
1. Create ML models (scikit-learn)
2. Model training pipeline
3. Prediction API
4. Confidence scores

**Endpoints**:
```
POST /api/v1/analysis/recommend-crop
POST /api/v1/analysis/predict-yield
POST /api/v1/analysis/water-optimization
```

**Deliverable**: AI predictions working
**Validation**: Predictions match expected ranges

---

# PHASE 2: ADVANCED FEATURES (Weeks 7-8)

## Sprint 2.1 - Reporting & Export

### Objectives
- ✅ PDF generation
- ✅ Excel export
- ✅ Report templates

### Key Tasks
1. ReportService with templates
2. PDF generation (ReportLab)
3. Excel export (openpyxl)
4. Email integration

**Endpoints**:
```
POST /api/v1/reports/generate
GET  /api/v1/reports/{id}/download
```

---

## Sprint 2.2 - Mobile App Sync

### Objectives
- ✅ Mobile app (Expo)
- ✅ Offline mode
- ✅ Data sync

### Key Tasks
1. Offline-first architecture
2. Sync API
3. Conflict resolution
4. Background sync

**Endpoints**:
```
POST /api/v1/sync/pull
POST /api/v1/sync/push
```

---

# PHASE 3: PRODUCTION READY (Weeks 9-12)

## Sprint 3.1 - Security Hardening

### Objectives
- ✅ Rate limiting
- ✅ Input validation
- ✅ RBAC implementation
- ✅ Data encryption

### Key Tasks
1. Add rate limiting middleware
2. Pydantic validation on all inputs
3. Role-based access control
4. Encryption at rest
5. Secrets management

---

## Sprint 3.2 - Monitoring & Logging

### Objectives
- ✅ Structured logging
- ✅ Monitoring dashboards
- ✅ Error tracking
- ✅ Performance metrics

### Key Tasks
1. ELK Stack setup
2. Prometheus metrics
3. Grafana dashboards
4. Sentry error tracking
5. APM (Application Performance Monitoring)

---

## Sprint 3.3 - Testing & QA

### Objectives
- ✅ Unit tests (>80% coverage)
- ✅ Integration tests
- ✅ Load testing
- ✅ Security testing

### Key Tasks
1. Unit test suite (pytest)
2. Integration tests
3. Load test (locust)
4. OWASP security scan
5. Database backup/recovery tests

---

## Sprint 3.4 - DevOps & Deployment

### Objectives
- ✅ CI/CD pipeline
- ✅ Docker production images
- ✅ Kubernetes ready
- ✅ Documentation

### Key Tasks
1. GitHub Actions workflow
2. Docker multi-stage builds
3. Kubernetes manifests
4. Helm charts (optional)
5. Deployment documentation

---

# 🔄 Weekly Workflow Template

## Monday - Sprint Planning
- [ ] Review previous sprint results
- [ ] Estimate tasks
- [ ] Assign tasks to team members
- [ ] Define done criteria

## Tuesday-Thursday - Development
- [ ] Daily standup (15 min)
- [ ] Code development
- [ ] Code review
- [ ] Testing

## Friday - Sprint Review & Retrospective
- [ ] Demo completed features
- [ ] Gather feedback
- [ ] Retrospective discussion
- [ ] Plan next sprint

---

# 📊 Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| **API Response Time** | < 200ms (p95) | NewRelic/Datadog |
| **Database Query Time** | < 100ms (p95) | PostgreSQL logs |
| **Test Coverage** | > 80% | pytest --cov |
| **Error Rate** | < 0.1% | Sentry |
| **Uptime** | > 99.9% | Status page |
| **Deploy Frequency** | 2-3x/week | GitHub Actions |
| **MTTR** | < 15 min | Incident logs |

---

# 🚨 Risk Mitigation

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|-----------|
| DB scaling | Medium | High | Use read replicas early |
| Security breach | Low | Critical | Security audit, penetration test |
| Data loss | Low | Critical | Backup strategy, disaster recovery |
| Team sickness | Medium | Medium | Documentation, knowledge sharing |
| Scope creep | High | High | Strict sprint boundaries |

---

**Last Updated**: 2026-06-15  
**Next Review**: Start of Phase 0  
**Owner**: Tech Lead
