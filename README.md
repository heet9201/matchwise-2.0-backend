# MatchWise 2.0 Backend

Enterprise-ready FastAPI backend for universal AI-powered document comparison platform with Groq AI integration.

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- PostgreSQL 16+ (optional, Docker included)
- Redis 7+ (optional, Docker included)

### Installation

1. **Clone the repository**

```bash
git clone <repository-url>
cd matchwise-2.0-backend
```

2. **Copy environment variables**

```bash
cp .env.example .env
# Edit .env with your actual credentials
```

3. **Start with Docker (Recommended)**

```bash
docker-compose up -d
```

4. **Run database migrations**

```bash
docker-compose exec backend alembic upgrade head
```

5. **Access the API**

- API Documentation: http://localhost:8000/docs
- ReDoc Documentation: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

### Manual Installation (Without Docker)

1. **Create virtual environment**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # For development
```

3. **Setup PostgreSQL and Redis**
   Ensure PostgreSQL and Redis are running locally.

4. **Run migrations**

```bash
alembic upgrade head
```

5. **Start the server**

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 🏗️ Architecture

```
app/
├── api/v1/              # API endpoints
├── core/                # Core business logic
│   ├── ai_engine/       # Groq AI integration
│   ├── document_processing/  # Document parsers
│   ├── domain_logic/    # Domain comparators
│   └── security/        # Security utilities
├── models/              # Database models
├── schemas/             # Pydantic schemas
├── services/            # Business services
├── database/            # DB connections
├── utils/               # Utilities
└── middleware/          # Custom middleware
```

## 📚 API Endpoints

### Authentication

- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `POST /api/v1/auth/refresh` - Refresh token
- `GET /api/v1/auth/me` - Get current user

### Upload

- `POST /api/v1/upload/document` - Upload document
- `POST /api/v1/upload/text` - Submit text
- `DELETE /api/v1/upload/{document_id}` - Delete document

### Detection

- `POST /api/v1/detection/analyze` - Analyze document
- `POST /api/v1/detection/suggest` - Get suggestions
- `PUT /api/v1/detection/correct` - Correct fields

### Comparison

- `POST /api/v1/comparison/create` - Create comparison
- `POST /api/v1/comparison/{session_id}/add-items` - Add items
- `POST /api/v1/comparison/{session_id}/analyze` - Start analysis
- `GET /api/v1/comparison/{session_id}/status` - Get status
- `GET /api/v1/comparison/{session_id}/results` - Get results
- `POST /api/v1/comparison/{session_id}/swipe` - Record swipe

### Results

- `GET /api/v1/results/shortlist` - Get shortlist
- `GET /api/v1/results/history` - Get history
- `GET /api/v1/results/{result_id}` - Get result details
- `POST /api/v1/results/{result_id}/export` - Export PDF

## 🧪 Testing

Run tests:

```bash
pytest
```

With coverage:

```bash
pytest --cov=app --cov-report=html
```

## 🔐 Security

- JWT-based authentication
- Bcrypt password hashing
- Rate limiting (60 req/min per IP)
- CORS protection
- SQL injection prevention
- File upload validation
- S3 presigned URLs

## 📊 Monitoring

- Health check: `/health`
- Sentry error tracking
- Structured JSON logging
- Request ID tracing

## 📖 Documentation

- See `Backend_Complete_Guide.md` for detailed architecture
- See `Backend_LLM_Prompts_Complete.md` for LLM prompts and Postman collection
- API docs at `/docs` when server is running

## 🤝 Contributing

1. Create feature branch
2. Make changes
3. Run tests
4. Submit pull request

## 📄 License

See LICENSE file for details.
