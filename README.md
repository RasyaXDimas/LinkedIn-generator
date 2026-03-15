# LinkedIn Description Auto-Generator

AI-powered LinkedIn content generator menggunakan model **Kimi 2.5** dari **OpenCode Go API**.

## Features

- ✅ Generate LinkedIn posts dari aktivitas/achievement
- ✅ Multiple tone styles (Professional, Casual, Storytelling, Inspirational)
- ✅ Dual language support (Bahasa Indonesia & English)
- ✅ Auto-generate hashtags & attention hooks
- ✅ XSS-safe input sanitization
- ✅ Rate limiting & security headers
- ✅ Structured JSON logging
- ✅ Clean Architecture dengan proper separation of concerns

## Quick Start

### Prerequisites

- Python 3.10+
- OpenCode Go API Key ([Get here](https://opencode.ai/go))

### Option 1: Using Virtual Environment (venv) - RECOMMENDED ⭐

Virtual environment (venv) adalah cara standar Python untuk mengisolasi dependencies project. Ini direkomendasikan untuk development dan production.

#### Windows (PowerShell)

```powershell
# 1. Clone repository
git clone <repository-url>
cd linkedin-generator

# 2. Setup virtual environment dan install dependencies
.\scripts\setup-venv.ps1

# 3. Activate venv (jika belum aktif)
.\venv-activate.ps1

# 4. Setup environment
copy .env.example .env
# Edit .env dan tambahkan OPENCODE_API_KEY

# 5. Run application
python -m uvicorn linkedin_generator.main:app --reload
```

#### Linux/Mac

```bash
# 1. Clone repository
git clone <repository-url>
cd linkedin-generator

# 2. Setup virtual environment dan install dependencies
bash scripts/setup-venv.sh

# 3. Activate venv (jika belum aktif)
source venv-activate.sh

# 4. Setup environment
cp .env.example .env
# Edit .env dan tambahkan OPENCODE_API_KEY

# 5. Run application
python -m uvicorn linkedin_generator.main:app --reload
```

**API akan tersedia di `http://localhost:8000`**

### Option 2: Using Poetry

Poetry adalah alternative dependency manager yang lebih modern.

```bash
# Install Poetry (jika belum ada)
# Windows: (Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
# Linux/Mac: curl -sSL https://install.python-poetry.org | python3 -

# Clone dan setup
git clone <repository-url>
cd linkedin-generator
poetry install

# Setup environment
cp .env.example .env
# Edit .env dan masukkan OPENCODE_API_KEY

# Run application
poetry run uvicorn linkedin_generator.main:app --reload
```

### Option 3: Manual Setup dengan venv

Jika Anda ingin setup manual:

```bash
# Create venv
python -m venv .venv

# Activate venv
# Windows: .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate

# Install dependencies
pip install -r requirements-dev.txt

# Setup environment
cp .env.example .env
# Edit .env dan tambahkan OPENCODE_API_KEY

# Run tests
python -m pytest tests/ -v

# Run application
python -m uvicorn linkedin_generator.main:app --reload
```

## API Documentation

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Usage

### Generate LinkedIn Post

```bash
# Dengan venv aktif:
curl -X POST "http://localhost:8000/api/v1/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "activity": "Baru saja menyelesaikan sertifikasi AWS Solutions Architect Professional",
    "achievement": "Lulus dengan score 95% dalam waktu persiapan 2 bulan",
    "tone": "professional",
    "language": "id",
    "include_hashtags": true,
    "include_hook": true
  }'
```

### Response

```json
{
  "content": "🎯 Milestone Achieved: AWS Solutions Architect Professional\n\nSetelah 2 bulan persiapan intensif...",
  "hook": "🎯 Milestone Achieved: AWS Solutions Architect Professional",
  "body": "Setelah 2 bulan persiapan intensif...",
  "hashtags": ["#AWS", "#CloudArchitecture", "#Certification"],
  "estimated_engagement": "high",
  "character_count": 487,
  "metadata": {
    "model": "kimi-k2.5",
    "tone_applied": "professional"
  }
}
```

## Virtual Environment Management

### Mengapa menggunakan venv?

- **Isolation**: Dependencies project terpisah dari system Python
- **Reproducibility**: Environment yang konsisten di semua machine
- **No conflicts**: Tidak ada konflik dengan package lain
- **Easy deployment**: Mudah deploy ke production

### Commands untuk venv

```bash
# Activate venv
# Windows PowerShell:
.\venv-activate.ps1
# atau
.venv\Scripts\activate

# Linux/Mac:
source venv-activate.sh
# atau
source .venv/bin/activate

# Deactivate venv
deactivate

# Check apakah venv aktif
# Jika aktif, akan ada prefix (.venv) di prompt

# Remove venv (jika perlu reinstall)
# Windows: rmdir /s .venv
# Linux/Mac: rm -rf .venv
```

### Using Makefile dengan venv

```bash
# Lihat semua commands
make help

# Setup venv dan install dependencies
make venv

# Activate venv
make venv-activate

# Run tests
make test

# Run application
make run

# Format code
make format

# Run security checks
make security-check

# Clean cache files
make clean

# Remove venv
make venv-clean
```

## Testing

### Run Tests (dengan venv)

```bash
# Pastikan venv aktif dulu
# Windows: .\venv-activate.ps1
# Linux/Mac: source venv-activate.sh

# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ -v --cov=linkedin_generator

# Run specific test file
python -m pytest tests/unit/test_domain.py -v

# Run integration tests
python -m pytest tests/integration/ -v

# Run tests dengan detail output
python -m pytest tests/ -vv --tb=long
```

### Test Coverage Report

```bash
# Generate HTML coverage report
python -m pytest tests/ --cov=linkedin_generator --cov-report=html

# Buka report
# Windows: start htmlcov\index.html
# Linux: xdg-open htmlcov/index.html
# Mac: open htmlcov/index.html
```

## Development

### Virtual Environment Structure

```
linkedin-generator/
├── .venv/                  # Virtual environment directory
│   ├── Scripts/            # Windows executables
│   ├── bin/                # Linux/Mac executables
│   └── Lib/                # Python packages
├── src/                    # Source code
├── tests/                  # Test files
├── requirements.txt        # Dependencies
├── requirements-dev.txt    # Dev dependencies
├── venv-activate.ps1       # Windows activation script
├── venv-activate.sh        # Linux/Mac activation script
└── ...
```

### Code Quality (dengan venv)

```bash
# Pastikan venv aktif

# Format code
python -m black src tests
python -m isort src tests

# Lint
python -m flake8 src tests
python -m mypy src

# Security scan
python -m bandit -r src
pip install safety && safety check

# Pre-commit hooks (opsional)
pre-commit install
pre-commit run --all-files
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENCODE_API_KEY` | **Required** API key dari OpenCode Go | - |
| `OPENCODE_BASE_URL` | OpenCode Go API endpoint | `https://opencode.ai/zen/go/v1` |
| `OPENCODE_MODEL` | Model name | `kimi-k2.5` |
| `DEBUG` | Enable debug mode | `false` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `RATE_LIMIT_REQUESTS` | Rate limit (requests) | `10` |
| `RATE_LIMIT_PERIOD` | Rate limit (seconds) | `60` |

## Deployment

### Docker (Recommended untuk Production)

```bash
# Build image
docker build -t linkedin-generator .

# Run container
docker run -p 8000:8000 --env-file .env linkedin-generator

# Dengan Docker Compose
docker-compose up -d
```

### VPS/Cloud Deployment

1. **Setup server dengan Python 3.10+**
2. **Clone repository**
3. **Setup venv**: `python3 -m venv .venv`
4. **Activate venv**: `source .venv/bin/activate`
5. **Install dependencies**: `pip install -r requirements.txt`
6. **Setup environment variables**
7. **Run dengan Gunicorn**: `gunicorn linkedin_generator.main:app -w 4 -k uvicorn.workers.UvicornWorker`

## Troubleshooting

### Venv tidak aktif

```bash
# Windows
.\venv-activate.ps1

# Linux/Mac
source venv-activate.sh
```

### Permission denied saat activate (Linux/Mac)

```bash
chmod +x venv-activate.sh
source venv-activate.sh
```

### Import error setelah install

```bash
# Pastikan venv aktif dan install dalam mode editable
pip install -e .
```

### Tests failed karena missing API key

```bash
# Setup environment variable
export OPENCODE_API_KEY="your-key"
# atau
set OPENCODE_API_KEY=your-key  # Windows CMD
# atau
$env:OPENCODE_API_KEY="your-key"  # Windows PowerShell
```

## Architecture

Project mengikuti **Clean Architecture** dengan 4 layers:

```
linkedin-generator/
├── src/linkedin_generator/     # Main source code
│   ├── api/                    # API Layer (FastAPI)
│   ├── application/            # Application Layer
│   ├── domain/                 # Domain Layer
│   ├── infrastructure/         # Infrastructure Layer
│   └── main.py                 # FastAPI entry point
├── tests/                      # Test files
├── docs/                       # Documentation
├── docker/                     # Docker configs
├── scripts/                    # Utility scripts
├── requirements.txt            # Dependencies
├── requirements-dev.txt        # Dev dependencies
├── pyproject.toml              # Project config
├── Makefile                    # Common tasks
└── README.md                   # This file
```

## Contributing

Lihat [CONTRIBUTING.md](CONTRIBUTING.md) untuk guidelines.

## License

MIT License - see [LICENSE](LICENSE) file

## Support

For questions or issues, please open a GitHub issue.
