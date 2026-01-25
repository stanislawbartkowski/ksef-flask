# W przygotowaniu
# KSeF Flask API

A RESTful API for integrating with the Polish National e-Invoice System (KSeF - Krajowy System e-Faktur).

## Features

- 🔐 **JWT Authentication** - Secure user authentication with access and refresh tokens
- 📄 **Invoice Management** - Create, read, update, and delete invoices
- 🔗 **KSeF Integration** - Send invoices to KSeF and check their status
- ✅ **NIP Validation** - Polish NIP number validation with checksum verification
- 📊 **Pagination** - Efficient listing with configurable page sizes
- 🔄 **Caching** - Built-in caching for frequently accessed data

## Project Structure

```
ksef-flask/
├── app/
│   ├── __init__.py          # Application factory
│   ├── config.py             # Configuration management
│   ├── extensions.py         # Flask extensions
│   ├── blueprints/           # API blueprints
│   │   ├── auth.py           # Authentication endpoints
│   │   ├── health.py         # Health check endpoints
│   │   └── invoices.py       # Invoice management
│   ├── errors/               # Error handling
│   │   ├── __init__.py       # Custom error classes
│   │   └── handlers.py       # Global error handlers
│   ├── models/               # Database models
│   │   ├── user.py
│   │   └── invoice.py
│   ├── schemas/              # Marshmallow schemas
│   │   ├── auth.py
│   │   └── invoice.py
│   └── utils/                # Utility functions
│       ├── auth.py           # Password hashing
│       └── ksef_client.py    # KSeF API client
├── tests/                    # Test suite
│   ├── conftest.py           # Pytest fixtures
│   ├── test_auth.py
│   ├── test_health.py
│   └── test_invoices.py
├── run.py                    # Development entry point
├── wsgi.py                   # Production WSGI entry point
├── requirements.txt          # Python dependencies
└── README.md
```

## Installation

### Prerequisites

- Python 3.10+
- pip

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd ksef-flask
```

2. Create and activate virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Run the development server:
```bash
python run.py
```

## Configuration

Set environment variables in `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Environment (development/testing/production) | development |
| `SECRET_KEY` | Flask secret key | dev-secret-key |
| `JWT_SECRET_KEY` | JWT signing key | jwt-secret-key |
| `DATABASE_URL` | Database connection string | sqlite:///ksef.db |
| `KSEF_API_URL` | KSeF API base URL | https://ksef-test.mf.gov.pl/api |
| `LOG_LEVEL` | Logging level | INFO |

## API Endpoints

### Health Check

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health/` | Health check |
| GET | `/api/health/ready` | Readiness check |

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login and get tokens |
| POST | `/api/auth/refresh` | Refresh access token |
| GET | `/api/auth/profile` | Get current user profile |

### Invoices

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/invoices/` | List invoices (paginated) |
| POST | `/api/invoices/` | Create new invoice |
| GET | `/api/invoices/<id>` | Get invoice details |
| PUT | `/api/invoices/<id>` | Update invoice |
| DELETE | `/api/invoices/<id>` | Delete invoice |
| POST | `/api/invoices/<id>/send` | Send invoice to KSeF |
| GET | `/api/invoices/<id>/status` | Check KSeF status |

## Usage Examples

### Register a new user

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword",
    "name": "John Doe"
  }'
```

### Login

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword"
  }'
```

### Create an invoice

```bash
curl -X POST http://localhost:5000/api/invoices/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{
    "invoice_number": "FV/2026/001",
    "seller_nip": "5260250995",
    "buyer_nip": "1234567890",
    "issue_date": "2026-01-10",
    "net_amount": "1000.00",
    "vat_amount": "230.00",
    "gross_amount": "1230.00"
  }'
```

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py -v
```

## Production Deployment

### Using Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:8000 wsgi:app
```

### Docker (optional)

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "wsgi:app"]
```

## License

MIT License
