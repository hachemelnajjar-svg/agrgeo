# 🚀 QUICKSTART GUIDE - AgroGeo FastAPI Backend

**5 minutes to get started**

---

## Step 1: Prepare (1 min)

```bash
# Navigate to backend directory
cd c:\Users\PC\Downloads\agro\ geo\backend_new

# Copy environment template
copy .env.local.example .env.local

# Generate a secure SECRET_KEY
# Option 1 - Using Python:
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Option 2 - Using PowerShell:
$key = [Convert]::ToBase64String([System.Text.Encoding]::UTF8.GetBytes((New-Guid).ToString() + (New-Guid).ToString()))
Write-Host $key
```

**Edit `.env.local`** and add the generated key:
```
SECRET_KEY=your-generated-key-here
```

---

## Step 2: Start Docker (1 min)

```bash
# Start all services (PostgreSQL, Redis, FastAPI, Nginx)
docker-compose up -d

# Wait 10-15 seconds for services to start

# Check status
docker-compose ps
```

**Expected output:**
```
NAME                 STATUS            PORTS
agrogeo_postgres     Up (healthy)      5432
agrogeo_redis        Up (healthy)      6379
agrogeo_backend      Up                8000/tcp
agrogeo_nginx        Up                80/tcp, 443/tcp
```

---

## Step 3: Test Health (1 min)

```bash
# Check API is running
curl http://localhost:8000/health

# Expected response:
# {"status":"ok","app":"AgroGeo API","version":"2.0.0"}

# View interactive API docs
# Open browser: http://localhost:8000/docs
```

---

## Step 4: Create Account & Login (1 min)

### Register
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email":"testuser@agrogeo.com",
    "password":"SecurePassword123!",
    "full_name":"Test User",
    "organization":"Test Farm"
  }'
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "testuser@agrogeo.com",
  "full_name": "Test User",
  "role": "farmer",
  "organization": "Test Farm",
  "is_active": true,
  "created_at": "2026-06-15T10:30:00"
}
```

### Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email":"testuser@agrogeo.com",
    "password":"SecurePassword123!"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 900
}
```

### Get Current User
```bash
# Copy the access_token from login response and use it here:
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE"
```

---

## Step 5: View API Documentation (1 min)

### Interactive Swagger UI
```
http://localhost:8000/docs
```

### ReDoc Alternative
```
http://localhost:8000/redoc
```

### OpenAPI JSON
```
http://localhost:8000/openapi.json
```

---

## 📊 Common Commands

### Docker Management
```bash
# View logs
docker-compose logs -f backend

# Stop all services
docker-compose down

# Stop and remove volumes (⚠️ deletes data!)
docker-compose down -v

# Rebuild images
docker-compose build --no-cache

# Restart a service
docker-compose restart backend
```

### Database Access
```bash
# Connect to PostgreSQL
docker exec -it agrogeo_postgres psql -U agrogeo_user -d agrogeo

# Useful SQL commands:
\dt                      -- List tables
SELECT * FROM users;     -- View users
\d users                 -- Show users schema
```

### Redis Access
```bash
# Connect to Redis
docker exec -it agrogeo_redis redis-cli

# Useful commands:
PING                     -- Test connection
KEYS *                   -- List all keys
FLUSHDB                  -- Clear database
```

---

## ❌ Troubleshooting

### Issue: Port Already in Use
```
Error: Address already in use
```

**Fix:**
```bash
# Kill process on port 8000 (Windows PowerShell)
Stop-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess -Force

# Kill process on port 8000 (Linux/Mac)
lsof -ti:8000 | xargs kill -9
```

### Issue: Database Connection Failed
```
Error: could not connect to server
```

**Fix:**
```bash
# Check PostgreSQL is running
docker-compose ps

# View logs
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres
```

### Issue: JWT Token Invalid
```
Error: Invalid token
```

**Cause:** SECRET_KEY mismatch  
**Fix:**
1. Ensure all instances use same SECRET_KEY
2. Regenerate token after SECRET_KEY change
3. Verify token expiry (15 min for access token)

### Issue: CORS Error in Frontend
```
Error: Access to XMLHttpRequest has been blocked by CORS policy
```

**Fix:** Update `CORS_ORIGINS` in `.env.local`:
```
CORS_ORIGINS=http://localhost:3000,http://localhost:5173,https://your-domain.com
```

---

## 📈 Performance Checks

### Check Database Size
```bash
docker exec -it agrogeo_postgres psql -U agrogeo_user -d agrogeo -c \
  "SELECT pg_size_pretty(pg_database_size('agrogeo'));"
```

### Check Active Connections
```bash
docker exec -it agrogeo_postgres psql -U agrogeo_user -d agrogeo -c \
  "SELECT datname, count(*) FROM pg_stat_activity GROUP BY datname;"
```

### Check Redis Memory
```bash
docker exec -it agrogeo_redis redis-cli INFO memory
```

---

## 🔄 Next Phase Tasks

Once Phase 0 is working:

1. **Phase 1 (Week 3-4)**: Implement Parcel CRUD
   - Create ParcelModel in models/
   - Create ParcelSchema in schemas/
   - Add /api/v1/parcels endpoint

2. **Phase 1.5 (Week 5-6)**: Add GIS Features
   - Enable PostGIS in queries
   - Add spatial search endpoints
   - Integrate Leaflet map

3. **Phase 2 (Week 7-8)**: Advanced Features
   - CSV import/export
   - Reporting
   - Mobile sync

---

## 📚 Documentation Links

### Official Docs
- [FastAPI](https://fastapi.tiangolo.com/)
- [SQLAlchemy](https://docs.sqlalchemy.org/)
- [PostgreSQL](https://www.postgresql.org/docs/)
- [PostGIS](https://postgis.net/docs/)

### AgroGeo Docs
- [ARCHITECTURE_COMPLETE.md](./ARCHITECTURE_COMPLETE.md) - Full architecture
- [IMPLEMENTATION_PLAN.md](./IMPLEMENTATION_PLAN.md) - 12-week roadmap
- [backend_new/README.md](./backend_new/README.md) - Detailed setup

---

## ✅ Checklist - Ready to Start

- [ ] Docker installed (`docker --version`)
- [ ] Docker Compose installed (`docker-compose --version`)
- [ ] `.env.local` created and configured
- [ ] `docker-compose up -d` executed
- [ ] `curl http://localhost:8000/health` returns 200
- [ ] Can access `http://localhost:8000/docs`
- [ ] Successfully registered a user
- [ ] Successfully logged in
- [ ] Got valid access token
- [ ] Can call `/api/v1/auth/me`

---

## 🎉 You're Ready!

**Next:** Read [ARCHITECTURE_COMPLETE.md](./ARCHITECTURE_COMPLETE.md) to understand the full system.

**Questions?** Check [backend_new/README.md](./backend_new/README.md) for detailed troubleshooting.

---

**Version**: 2.0.0  
**Created**: 2026-06-15  
**Status**: ✅ READY TO USE
