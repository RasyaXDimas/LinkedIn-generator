# Contributing to LinkedIn Generator

Terima kasih atas minat Anda untuk berkontribusi! 🎉

## Development Setup

### Prerequisites

- Python 3.11+
- Poetry (dependency management)
- Git

### Setup Steps

1. **Clone repository:**
```bash
git clone <repository-url>
cd linkedin-generator
```

2. **Install dependencies:**
```bash
make dev-install
# atau
poetry install
```

3. **Setup environment:**
```bash
cp .env.example .env
# Edit .env dan tambahkan OPENCODE_API_KEY Anda
```

4. **Run tests:**
```bash
make test
```

## Development Workflow

### 1. Create Branch

```bash
git checkout -b feature/your-feature-name
# atau
git checkout -b fix/your-bug-fix
```

### 2. Make Changes

- Follow code style guidelines
- Tulis tests untuk changes Anda
- Update documentation jika diperlukan

### 3. Run Quality Checks

```bash
# Format code
make format

# Run linters
make lint

# Run security checks
make security-check

# Run tests
make test
```

### 4. Commit Changes

```bash
git add .
git commit -m "feat: your descriptive commit message"
```

Gunakan [Conventional Commits](https://www.conventionalcommits.org/):
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `test:` Test changes
- `refactor:` Code refactoring
- `chore:` Maintenance tasks

### 5. Push dan Create PR

```bash
git push origin feature/your-feature-name
```

Create Pull Request ke `main` branch.

## Code Style Guidelines

### Python Style

- **Formatter:** Black (line length: 88)
- **Import Sorting:** isort (profile: black)
- **Linter:** flake8
- **Type Checker:** mypy

### Type Hints

Selalu gunakan type hints:

```python
def process_data(data: str, limit: int = 10) -> dict[str, Any]:
    """Process data dengan type hints."""
    return {"result": data[:limit]}
```

### Docstrings

Gunakan Google-style docstrings:

```python
def generate_content(request: ContentRequest) -> GeneratedContent:
    """
    Generate LinkedIn content.

    Args:
        request: Content generation request dengan activity dan tone.

    Returns:
        GeneratedContent dengan hasil generation.

    Raises:
        ValidationError: Jika request tidak valid.
        ContentGenerationError: Jika generation gagal.
    """
```

### Naming Conventions

- **Classes:** `PascalCase` (e.g., `ContentGenerationService`)
- **Functions/Variables:** `snake_case` (e.g., `generate_content`)
- **Constants:** `UPPER_CASE` (e.g., `MAX_LENGTH`)
- **Private:** Leading underscore (e.g., `_validate_request`)

## Testing Guidelines

### Test Structure

```python
class TestContentGenerationService:
    """Test suite untuk ContentGenerationService."""
    
    @pytest.mark.asyncio
    async def test_generate_success(self, service):
        """Test successful content generation."""
        # Arrange
        request = ContentRequest(activity="Valid activity")
        
        # Act
        result = await service.generate(request)
        
        # Assert
        assert isinstance(result, GeneratedContent)
```

### Test Categories

- **Unit Tests:** Test individual components (fast, isolated)
- **Integration Tests:** Test component interactions (dengan mocks)

### Running Tests

```bash
# All tests
make test

# With coverage
make test-cov

# Unit only
make test-unit

# Integration only
make test-integration

# Specific test
poetry run pytest tests/unit/test_services.py::TestContentGenerationService::test_generate_success -v
```

## Architecture Guidelines

### Clean Architecture

Ikuti Clean Architecture principles:

1. **Domain Layer** - Pure business logic, no external dependencies
2. **Application Layer** - Use cases, orchestration
3. **Infrastructure Layer** - External services, databases
4. **API Layer** - HTTP interface, middleware

### Dependency Rule

Dependencies must point inward:
- Domain ← Application ← Infrastructure
- Domain ← Application ← API

### Adding New Features

1. **Domain First:** Define entities dan interfaces di domain layer
2. **Application Logic:** Implement use cases di application layer
3. **Infrastructure:** Add concrete implementations
4. **API:** Expose via FastAPI routes

## Security Guidelines

### Input Handling

- Selalu sanitize user input menggunakan `bleach`
- Validate dengan Pydantic models
- Gunakan parameterized queries (jika ada DB)

### Secrets Management

- Jangan pernah hardcode secrets
- Gunakan environment variables
- Tambahkan ke `.env.example` tanpa values

### Dependencies

- Scan vulnerabilities dengan `safety`
- Scan security issues dengan `bandit`
- Keep dependencies up-to-date

## Documentation

### Code Documentation

- Docstrings untuk semua public functions/classes
- Inline comments untuk complex logic
- Type hints untuk semua signatures

### API Documentation

- FastAPI auto-generates OpenAPI docs
- Add descriptions ke route decorators
- Include response models

### Project Documentation

- Update `README.md` untuk user-facing changes
- Update `ARCHITECTURE.md` untuk architectural changes
- Add ADRs untuk significant decisions

## Pull Request Process

1. **Update Documentation:**
   - README jika ada user-facing changes
   - ARCHITECTURE jika ada design changes
   - Docstrings untuk new code

2. **Ensure Quality:**
   ```bash
   make lint
   make test
   make security-check
   ```

3. **Fill PR Template:**
   - Describe changes
   - Link related issues
   - Include test results

4. **Review Process:**
   - Minimal 1 approval
   - All CI checks must pass
   - Address review comments

## Release Process

1. Update version di `pyproject.toml`
2. Update `CHANGELOG.md`
3. Create git tag: `git tag -a v0.1.0 -m "Release v0.1.0"`
4. Push tag: `git push origin v0.1.0`
5. Create GitHub release

## Getting Help

- 📖 Documentation: `/docs` endpoint (development)
- 🐛 Issues: GitHub Issues
- 💬 Discussions: GitHub Discussions

## Code of Conduct

- Be respectful dan constructive
- Welcome newcomers
- Focus on what's best for the community

---

Thank you for contributing! 🚀
