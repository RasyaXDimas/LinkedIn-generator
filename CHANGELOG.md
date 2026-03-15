# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-03-15

### Added

#### Core Features
- AI-powered LinkedIn content generation menggunakan Kimi 2.5
- 4 tone styles: Professional, Casual, Storytelling, Inspirational
- Dual language support: Bahasa Indonesia dan English
- Auto-generate hashtags dan attention hooks
- Input validation dengan XSS sanitization

#### API
- FastAPI-based REST API
- 4 endpoints: `/generate`, `/health`, `/tones`, `/templates`
- Automatic OpenAPI/Swagger documentation
- Rate limiting (10 requests/min per IP)
- Request ID tracking untuk observability

#### Architecture
- Clean Architecture dengan 4 layers (Domain, Application, Infrastructure, API)
- Strategy Pattern untuk tone styles
- Dependency Injection Container
- Async architecture dengan HTTPX

#### Infrastructure
- OpenCode Go AI Provider dengan retry logic
- Structured JSON logging dengan structlog
- Security headers (CSP, XSS Protection, etc.)
- CORS configuration

#### Testing
- 70+ test cases (unit & integration)
- Pytest dengan asyncio support
- Mock AI provider untuk testing
- Code coverage reporting

#### Deployment
- Docker multi-stage build
- Docker Compose configuration
- Environment-based configuration

#### Documentation
- Comprehensive README
- Architecture Decision Records (ADRs)
- Contributing guidelines
- API documentation (OpenAPI)

#### Code Quality
- Pre-commit hooks (black, isort, flake8, mypy, bandit, safety)
- Makefile untuk common tasks
- Type checking dengan mypy
- Security scanning

### Security
- Input sanitization menggunakan bleach
- Rate limiting untuk prevent abuse
- Security headers pada semua responses
- No hardcoded secrets (environment variables only)
- Non-root user di Docker container

### Technical Details
- Python 3.11+
- FastAPI 0.115.0
- Pydantic v2
- HTTPX untuk async HTTP
- Poetry untuk dependency management

## [Unreleased]

### Planned
- Content templates system
- Redis caching layer
- Analytics tracking
- User authentication (JWT)
- PostgreSQL persistence
- Content history
- LinkedIn API integration

---

## Release Notes Format

Each release should include:

1. **Added** - New features
2. **Changed** - Changes in existing functionality
3. **Deprecated** - Soon-to-be removed features
4. **Removed** - Removed features
5. **Fixed** - Bug fixes
6. **Security** - Security improvements

Example:

```markdown
## [1.0.0] - 2026-06-01

### Added
- Feature X untuk melakukan Y
- Support untuk Z

### Changed
- Improved performance by 50%

### Fixed
- Bug where content generation would timeout

### Security
- Fixed XSS vulnerability in input handling
```
