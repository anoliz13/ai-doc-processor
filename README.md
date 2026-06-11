# AI Document Processor

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![Vue.js](https://img.shields.io/badge/Vue.js-3.4-4FC08D?logo=vue.js)](https://vuejs.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql)](https://postgresql.org)
[![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker)](https://docker.com)
[![Celery](https://img.shields.io/badge/Celery-5.4-37814A?logo=celery)](https://celeryproject.org)

AI-powered document processing pipeline. Upload PDF/DOCX/TXT files, extract text, process with Claude or OpenAI, search results, and export data.

Built for AI Engineer portfolio — demonstrates proficiency in Python async, AI/LLM integration, background task processing, and full-stack development.

## Features

### Document Upload & Extraction
- Upload PDF, DOCX, and TXT files (drag & drop or file picker)
- Automatic text extraction using PyMuPDF (PDF), python-docx (DOCX)
- Batch upload up to 20 files at once
- 25MB per file limit with type validation

### AI Processing
- Send extracted text to **Claude** (Anthropic) or **OpenAI** API
- Customizable prompts: summarize, extract data, classify, translate, etc.
- Configurable model and provider per request
- Streaming-ready async architecture

### History & Search
- Full-text search across filenames, extracted text, and AI results
- Filter by date range and processing status
- PostgreSQL storage with vector-ready schema (pgvector installed)

### Batch Processing
- Upload multiple files, queue batch AI processing via **Celery**
- Real-time progress via **WebSocket** connection
- Background worker with Redis broker

### Export
- Export results to **CSV** or **JSON**
- Filter by date range, document IDs, or status
- Download as file attachment

### REST API
- Fully documented with **FastAPI auto-docs** (Swagger + ReDoc)
- API key authentication
- Rate limiting (60 req/min)
- Structured JSON responses

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.11, FastAPI, SQLAlchemy 2.0 (async) |
| AI | OpenAI API, Anthropic/Claude API |
| Database | PostgreSQL 16 + pgvector |
| Queue | Celery 5 + Redis 7 |
| Frontend | Vue.js 3, Vite, Tailwind CSS |
| Container | Docker Compose |
| Docs | Swagger UI / ReDoc (auto) |

## Quick Start

### Prerequisites
- Docker & Docker Compose v2
- Git

### Installation

```bash
git clone https://github.com/yourusername/ai-doc-processor.git
cd ai-doc-processor

# Configure environment
cp .env.example .env
# Edit .env and add your API keys:
#   ANTHROPIC_API_KEY=sk-ant-...
#   or OPENAI_API_KEY=sk-...

# Build and start all services
make build

# Install dependencies and initialize
make install
```

### Access

| Service | URL |
|---------|-----|
| Web App | http://localhost |
| API Docs | http://localhost/docs |
| ReDoc | http://localhost/redoc |
| Health | http://localhost/health |

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | - | OpenAI API key (required if using OpenAI) |
| `ANTHROPIC_API_KEY` | - | Anthropic API key (required if using Claude) |
| `AI_PROVIDER` | `anthropic` | Default AI provider |
| `AI_MODEL` | `claude-3-opus-20240229` | Default AI model |
| `DATABASE_URL` | (auto) | PostgreSQL connection string |
| `CELERY_BROKER_URL` | (auto) | Redis connection string |
| `RATE_LIMIT_PER_MINUTE` | `60` | API rate limit |
| `MAX_UPLOAD_SIZE_MB` | `25` | Max file upload size |

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/keys` | Create API key |
| GET | `/api/v1/auth/keys` | List API keys |
| DELETE | `/api/v1/auth/keys/{id}` | Delete API key |

### Documents
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/documents/upload` | Upload single file |
| POST | `/api/v1/documents/upload/batch` | Upload multiple files |
| POST | `/api/v1/documents/{id}/extract` | Extract text from document |
| GET | `/api/v1/documents` | List documents (paginated) |
| GET | `/api/v1/documents/{id}` | Get document details |
| DELETE | `/api/v1/documents/{id}` | Delete document |

### Processing
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/processing/process` | Process single document with AI |
| POST | `/api/v1/processing/batch` | Batch process documents (via Celery) |
| GET | `/api/v1/processing/results/{doc_id}` | Get processing results |
| GET | `/api/v1/processing/task/{task_id}` | Get Celery task status |

### Search & Export
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/search` | Search documents |
| POST | `/api/v1/export` | Export results (CSV/JSON) |

### WebSocket
| Endpoint | Description |
|----------|-------------|
| `ws://host/ws/{task_id}` | Real-time batch processing status |

## Makefile Commands

| Command | Description |
|---------|-------------|
| `make up` | Start containers |
| `make down` | Stop containers |
| `make build` | Build and start |
| `make install` | Full setup |
| `make test` | Run tests |
| `make logs` | Tail logs |
| `make shell` | API container shell |
| `make migrate` | Run DB migrations |
| `make frontend` | Build frontend |

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/   # API route handlers
│   │   ├── core/               # Config, security, database
│   │   ├── models/             # SQLAlchemy models
│   │   ├── schemas/            # Pydantic schemas
│   │   ├── services/           # Business logic
│   │   ├── tasks/              # Celery tasks
│   │   └── websocket/          # WebSocket manager
│   ├── alembic/                # DB migrations
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── views/              # Page components
│   │   ├── store/              # Pinia store
│   │   ├── router/             # Vue Router
│   │   └── assets/             # CSS
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml
├── nginx/default.conf
├── Makefile
├── .env.example
└── README.md
```

## Deployment

### VPS Deployment (Ubuntu 22.04+)

```bash
# Install Docker
curl -fsSL https://get.docker.com | sh

# Clone and deploy
git clone https://github.com/yourusername/ai-doc-processor.git
cd ai-doc-processor
cp .env.example .env
nano .env  # Set production values

# Build and run
docker compose up -d --build

# Initialize
docker compose exec api alembic upgrade head
cd frontend && npm install && npm run build
```

### Production Considerations
- Set `APP_ENV=production` and `DEBUG=false`
- Use strong `APP_SECRET_KEY`
- Configure proper PostgreSQL credentials
- Set up SSL termination (Nginx + Certbot)
- Use managed Redis/PostgreSQL for scaling

## License

MIT License. See `LICENSE` file for details.
