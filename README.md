# ReportGuard - AI-Powered Project Report Analyzer

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/flask-3.0+-green.svg)](https://flask.palletsprojects.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

AI-powered project report analyzer with Anna University compliance checking, grammar analysis, and formatting validation.

## 🚀 Features

- **AI-Powered Analysis** - Gemini AI integration for intelligent report evaluation
- **Anna University Compliance** - Automated checking against university guidelines
- **Grammar & Formatting** - Comprehensive language and style validation
- **Async Processing** - Background task processing with real-time progress tracking
- **Secure Authentication** - JWT-based auth with account lockout protection
- **RESTful API** - Clean, documented API with OpenAPI specification
- **Production-Ready** - Structured logging, health checks, and monitoring

## 📋 Table of Contents

- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Local Setup](#local-setup)
- [Running Tests](#running-tests)
- [Production Deployment](#production-deployment)
- [API Documentation](#api-documentation)
- [Security Features](#security-features)
- [Known Limitations](#known-limitations)

## 🏗️ Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   Frontend  │─────▶│   Flask API  │─────▶│  PostgreSQL │
│  (Vanilla)  │      │   (Backend)  │      │  (Database) │
└─────────────┘      └──────────────┘      └─────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │  Gemini AI   │
                     │  (Analysis)  │
                     └──────────────┘
```

### Async Workflow

1. **Upload** → File validated (MIME, size, virus scan interface)
2. **Queue** → Background task created (threading)
3. **Process** → File extracted, analyzed by Gemini AI
4. **Store** → Results saved to database
5. **Notify** → Frontend polls status endpoint

## 🛠️ Tech Stack

**Backend:**
- Python 3.9+
- Flask 3.0
- PostgreSQL 14+
- SQLAlchemy ORM
- Flask-JWT-Extended
- Gemini AI API
- python-magic (MIME validation)

**Frontend:**
- Vanilla JavaScript (ES6+)
- CSS3 with CSS Variables
- No frameworks (production-optimized)

**Testing:**
- pytest
- pytest-cov
- unittest.mock

**Production:**
- Gunicorn WSGI server
- Structured JSON logging
- Health/readiness endpoints

## 📦 Local Setup

### Prerequisites

- Python 3.9 or higher
- PostgreSQL 14 or higher
- Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/reportguard.git
cd reportguard

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env with your configuration
# Required: DATABASE_URL, JWT_SECRET_KEY, GEMINI_API_KEY
```

### Database Setup

```bash
# Create database
createdb reportguard_dev

# Run migrations
flask db upgrade
```

### Run Development Server

```bash
# Start Flask development server
python backend/app.py

# Server runs on http://localhost:5000
```

### Access Application

Open `frontend/index.html` in your browser or serve via:

```bash
# Using Python's HTTP server
cd frontend
python -m http.server 8000

# Access at http://localhost:8000
```

## 🧪 Running Tests

### Install Test Dependencies

```bash
pip install pytest pytest-cov pytest-mock
```

### Run All Tests

```bash
# Run all tests with coverage
pytest

# Run specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v

# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration
```

### Coverage Report

```bash
# Generate coverage report
pytest --cov=backend --cov-report=html

# Open htmlcov/index.html in browser
```

### Expected Coverage

- **Auth Module:** >90%
- **Validators:** >85%
- **API Routes:** >80%
- **Overall:** >75%

## 🚀 Production Deployment

### Environment Variables

Create `.env` file with:

```bash
# Flask
FLASK_ENV=production
SECRET_KEY=your-super-secret-key-change-this

# Database
DATABASE_URL=postgresql://user:password@host:5432/reportguard_prod

# JWT
JWT_SECRET_KEY=your-jwt-secret-key-change-this
JWT_ACCESS_TOKEN_EXPIRES=3600
JWT_REFRESH_TOKEN_EXPIRES=2592000

# Gemini AI
GEMINI_API_KEY=your-gemini-api-key

# File Upload
MAX_CONTENT_LENGTH=10485760  # 10MB
UPLOAD_FOLDER=./uploads

# Logging
LOG_LEVEL=INFO
LOG_DIR=./logs

# Application
APP_VERSION=1.0.0
BUILD_NUMBER=001
```

### Using Gunicorn

```bash
# Install Gunicorn
pip install gunicorn

# Create logs directory
mkdir -p logs

# Run migrations
flask db upgrade

# Start Gunicorn
gunicorn -c gunicorn.conf.py "backend.app:create_app()"

# Or use the startup script
chmod +x start_production.sh
./start_production.sh
```

### Gunicorn Configuration

See `gunicorn.conf.py` for:
- Worker processes (CPU * 2 + 1)
- Timeout settings (120s)
- Logging configuration
- Graceful restarts

### Nginx Reverse Proxy (Recommended)

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Serve static files directly
    location /static {
        alias /path/to/reportguard/frontend;
        expires 30d;
    }

    # File upload size limit
    client_max_body_size 10M;
}
```

### Security Headers

Add to Nginx config:

```nginx
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
```

### HTTPS Setup (Let's Encrypt)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d yourdomain.com

# Auto-renewal is configured automatically
```

## ☁️ Render Deployment

### Step-by-Step

1. **Create Render Account** at [render.com](https://render.com)

2. **Create PostgreSQL Database**
   - Dashboard → New → PostgreSQL
   - Name: `reportguard-db`
   - Plan: Free or Starter
   - Copy **Internal Database URL**

3. **Create Web Service**
   - Dashboard → New → Web Service
   - Connect your GitHub repository
   - Settings:
     - **Name:** `reportguard-api`
     - **Environment:** Python 3
     - **Build Command:** `pip install -r requirements.txt`
     - **Start Command:** `gunicorn -c gunicorn.conf.py "backend.app:create_app()"`

4. **Environment Variables**
   - Add all variables from `.env`
   - Use Internal Database URL for `DATABASE_URL`

5. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment (3-5 minutes)

6. **Run Migrations**
   - Shell tab → `flask db upgrade`

### Render Configuration File

Create `render.yaml`:

```yaml
services:
  - type: web
    name: reportguard-api
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn -c gunicorn.conf.py "backend.app:create_app()"
    envVars:
      - key: FLASK_ENV
        value: production
      - key: DATABASE_URL
        fromDatabase:
          name: reportguard-db
          property: connectionString
      - key: JWT_SECRET_KEY
        generateValue: true
      - key: SECRET_KEY
        generateValue: true

databases:
  - name: reportguard-db
    plan: free
```

## 🚂 Railway Deployment

### Step-by-Step

1. **Create Railway Account** at [railway.app](https://railway.app)

2. **New Project**
   - Dashboard → New Project
   - Deploy from GitHub repo

3. **Add PostgreSQL**
   - Add service → Database → PostgreSQL
   - Copy connection string

4. **Configure Service**
   - Settings → Environment Variables
   - Add all variables from `.env`
   - Set `DATABASE_URL` to PostgreSQL connection string

5. **Configure Build**
   - Settings → Build
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn -c gunicorn.conf.py "backend.app:create_app()"`

6. **Deploy**
   - Push to GitHub → Auto-deploys
   - Or click "Deploy" in Railway dashboard

7. **Run Migrations**
   - Service → Shell → `flask db upgrade`

### Railway Configuration File

Create `railway.json`:

```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "gunicorn -c gunicorn.conf.py 'backend.app:create_app()'",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

## 📚 API Documentation

### OpenAPI Specification

See `openapi.yaml` for complete API documentation.

### Quick Reference

**Authentication:**
```bash
# Register
POST /api/auth/register
{
  "email": "user@example.com",
  "full_name": "John Doe",
  "password": "SecurePass123"
}

# Login
POST /api/auth/login
{
  "email": "user@example.com",
  "password": "SecurePass123"
}
```

**Reports:**
```bash
# Upload
POST /api/reports/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data
file: <PDF/DOCX file>

# Get Status
GET /api/reports/{id}/status
Authorization: Bearer <token>

# Get Details
GET /api/reports/{id}
Authorization: Bearer <token>

# Retry Failed
POST /api/reports/{id}/retry
Authorization: Bearer <token>
```

**Health Checks:**
```bash
# Liveness
GET /api/health

# Readiness
GET /api/readiness

# Version
GET /api/version
```

## 🔒 Security Features

### Authentication
- JWT-based authentication
- HTTPOnly cookie support (configurable)
- Refresh token rotation
- Account lockout (5 failed attempts, 15-minute lock)
- Password hashing (bcrypt)

### File Security
- MIME type validation (python-magic)
- File size limits (10MB default)
- Virus scan interface (placeholder for integration)
- Secure file storage with UUID naming

### API Security
- Rate limiting on sensitive endpoints
- CORS configuration
- Input validation and sanitization
- SQL injection protection (SQLAlchemy ORM)
- XSS protection

### Logging & Monitoring
- Structured JSON logging
- Security event audit trail
- Request timing middleware
- Health and readiness endpoints

## 📊 Logging System

### Log Files

- `logs/application.log` - General application logs
- `logs/security.log` - Authentication and security events
- `logs/audit.log` - User actions and data changes

### Log Format

```json
{
  "timestamp": "2024-02-15T21:30:00Z",
  "level": "INFO",
  "logger": "app",
  "message": "Request completed",
  "route": "/api/reports/upload",
  "method": "POST",
  "status": 201,
  "duration_ms": 1234,
  "user_id": 42,
  "ip": "192.168.1.1"
}
```

### Log Rotation

- Max size: 10MB per file
- Backup count: 10 files
- Automatic rotation

## ⚠️ Known Limitations

1. **Background Processing**
   - Uses threading (not production-grade for scale)
   - Recommend Celery + Redis for production at scale

2. **File Storage**
   - Local filesystem storage
   - Recommend S3/Cloud Storage for production

3. **Virus Scanning**
   - Interface implemented, actual scanner not integrated
   - Recommend ClamAV or cloud service integration

4. **Gemini API**
   - Using deprecated package (needs upgrade to `google.genai`)
   - Rate limits apply based on API tier

5. **Dark Mode**
   - Not implemented in Phase 4
   - Planned for future release

## 🔮 Future Improvements

- **Background Jobs:** Migrate to Celery + Redis
- **Caching Layer:** Add Redis for session and API caching
- **Dark Mode:** Frontend theme toggle
- **Real-time Updates:** WebSocket support for live progress
- **Batch Processing:** Multi-file upload and analysis
- **Export Formats:** Excel, CSV report exports
- **Admin Dashboard:** User management and analytics
- **Email Notifications:** Report completion alerts

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please read CONTRIBUTING.md first.

## 📧 Support

For issues and questions:
- GitHub Issues: [github.com/yourusername/reportguard/issues](https://github.com/yourusername/reportguard/issues)
- Email: support@reportguard.com

---

**Built with ❤️ using Flask, PostgreSQL, and Gemini AI**
