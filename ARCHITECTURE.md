# Architecture Decision Records (ADR)

## LinkedIn Generator - Professional AI-Powered Content Generator

---

## ADR 1: Clean Architecture

**Status:** Accepted

**Context:**
Project memerlukan arsitektur yang:
- Mudah di-maintain dan di-test
- Mendukung penggantian AI provider tanpa mengubah business logic
- Modular dan scalable

**Decision:**
Menggunakan Clean Architecture dengan 4 layers:
1. **Domain Layer** - Core business entities dan interfaces
2. **Application Layer** - Business logic dan use cases
3. **Infrastructure Layer** - External dependencies (AI provider, logging)
4. **API Layer** - FastAPI routes dan middleware

**Consequences:**
- ✅ Business logic terpisah dari framework dan external dependencies
- ✅ Easy testing dengan mock implementations
- ✅ Swappable AI providers (OpenCode Go, OpenAI, dll)
- ⚠️ Lebih banyak boilerplate code
- ⚠️ Learning curve untuk tim yang tidak familiar

---

## ADR 2: Pydantic untuk Domain Models

**Status:** Accepted

**Context:**
Perlu type-safe models dengan validasi otomatis untuk API requests dan responses.

**Decision:**
Menggunakan Pydantic v2 untuk semua domain entities.

**Consequences:**
- ✅ Automatic validation dan serialization
- ✅ Type hints untuk better IDE support
- ✅ JSON Schema generation untuk API docs
- ✅ XSS sanitization dengan custom validators
- ⚠️ Performance overhead (minimal untuk use case ini)

---

## ADR 3: Strategy Pattern untuk Tone Styles

**Status:** Accepted

**Context:**
Aplikasi mendukung multiple tone styles (Professional, Casual, Storytelling, Inspirational) dengan masing-masing memiliki:
- System prompt yang berbeda
- Writing guidelines yang berbeda
- Potensi algoritma yang berbeda di masa depan

**Decision:**
Menggunakan Strategy Pattern dengan:
- `ToneStrategy` abstract base class
- Concrete strategies untuk setiap tone
- Strategy registry untuk lookup

**Consequences:**
- ✅ Easy addition of new tone styles
- ✅ Each tone encapsulated dalam class-nya sendiri
- ✅ Can swap tone strategies at runtime
- ✅ Easy testing per strategy

---

## ADR 4: OpenCode Go API dengan Kimi 2.5

**Status:** Accepted

**Context:**
Memerlukan AI model untuk content generation dengan requirements:
- High quality output
- Cost-effective
- OpenAI-compatible API
- Global hosting untuk low latency

**Decision:**
Menggunakan OpenCode Go API dengan model Kimi 2.5

**Rationale:**
- Cost: $0.6 per 1M input tokens, $2.5 per 1M output tokens
- Performance: 65.8% SWE-bench Verified score
- Format: OpenAI-compatible (easy integration)
- Hosting: US, EU, Singapore (global coverage)

**Consequences:**
- ✅ Cost-effective untuk volume besar
- ✅ High quality output
- ✅ Easy integration dengan existing OpenAI-compatible code
- ⚠️ Provider-specific dependency (mitigated dengan abstract interface)

---

## ADR 5: Async Architecture dengan HTTPX

**Status:** Accepted

**Context:**
API perlu handle concurrent requests dengan baik, terutama untuk AI calls yang I/O bound.

**Decision:**
Menggunakan fully async architecture dengan:
- FastAPI (async-native)
- HTTPX untuk HTTP client (async support)
- Async dependency injection

**Consequences:**
- ✅ High concurrency dengan single worker
- ✅ Non-blocking I/O untuk AI calls
- ✅ Better resource utilization
- ⚠️ Requires understanding of async/await patterns
- ⚠️ More complex debugging

---

## ADR 6: Dependency Injection Container

**Status:** Accepted

**Context:**
Perlu manage dependencies dengan baik untuk:
- Testing dengan mocks
- Singleton lifecycle untuk AI provider
- Loose coupling antara layers

**Decision:**
Menggunakan manual DI container (tanpa library) dengan:
- `Container` class untuk manage dependencies
- Factory methods untuk create instances
- Singleton pattern untuk expensive resources (AI provider)

**Consequences:**
- ✅ No external DI library dependency
- ✅ Full control over lifecycle management
- ✅ Easy to understand dan debug
- ✅ Easy testing dengan dependency override
- ⚠️ Manual wiring (acceptable untuk project size ini)

---

## ADR 7: Structured JSON Logging

**Status:** Accepted

**Context:**
Production deployment memerlukan observability yang baik dengan:
- Queryable logs
- Distributed tracing
- Error tracking

**Decision:**
Menggunakan `structlog` untuk structured JSON logging.

**Consequences:**
- ✅ JSON logs untuk easy parsing
- ✅ Context binding untuk request correlation
- ✅ Better integration dengan log aggregation tools (ELK, Datadog)
- ✅ Human-readable output untuk development

---

## ADR 8: In-Memory Rate Limiting (v1)

**Status:** Accepted (Interim)

**Context:**
Perlu rate limiting untuk prevent abuse, tetapi v1 tidak memerlukan distributed rate limiting.

**Decision:**
Menggunakan simple in-memory rate limiter untuk v1.

**Rationale:**
- Single worker setup di v1
- Simple implementation
- No external dependencies (Redis)

**Consequences:**
- ✅ Simple implementation
- ✅ No external dependencies
- ⚠️ Not suitable untuk multiple workers
- ⚠️ Rate limit state lost on restart

**Future:** v2 akan menggunakan Redis-based rate limiting.

---

## ADR 9: No Database Persistence (v1)

**Status:** Accepted (Interim)

**Context:**
v1 MVP tidak memerlukan persistence (stateless generation).

**Decision:**
Tidak menggunakan database untuk v1.

**Rationale:**
- Stateless service (generate on-demand)
- No user accounts di v1
- No content history requirement di v1
- Simpler deployment

**Consequences:**
- ✅ Simpler architecture
- ✅ No database maintenance
- ✅ Faster deployment
- ⚠️ No content history
- ⚠️ No analytics persistence

**Future:** v2 akan menambahkan PostgreSQL untuk user data dan content history.

---

## ADR 10: Docker Multi-Stage Build

**Status:** Accepted

**Context:**
Production deployment memerlukan:
- Reproducible builds
- Minimal image size
- Security (non-root user)

**Decision:**
Menggunakan Docker multi-stage build dengan:
- Builder stage dengan build dependencies
- Production stage dengan runtime only
- Non-root user execution

**Consequences:**
- ✅ Smaller production images
- ✅ No build tools di production
- ✅ Security dengan non-root user
- ✅ Reproducible builds

---

## Technology Stack Summary

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Framework | FastAPI | ^0.115.0 | Async web framework |
| Validation | Pydantic | ^2.10.0 | Data validation |
| HTTP Client | HTTPX | ^0.28.0 | Async HTTP requests |
| AI Provider | OpenCode Go | v1 | Kimi 2.5 model access |
| Logging | structlog | ^24.4.0 | Structured logging |
| Security | bleach | ^6.2.0 | XSS sanitization |
| Testing | pytest | ^8.3.0 | Unit & integration tests |
| Container | Docker | 24.x | Deployment |

---

## Security Considerations

### Input Sanitization
- XSS protection menggunakan `bleach` library
- HTML tags stripped dari input
- Input length validation

### Rate Limiting
- 10 requests per minute per IP (configurable)
- In-memory rate limiter (v1)

### Secrets Management
- API keys via environment variables
- No hardcoded secrets
- `.env` file excluded dari git

### Security Headers
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- Content Security Policy

### CORS
- Origins configurable via environment
- Credentials supported

---

## Performance Considerations

### Async Processing
- Non-blocking I/O untuk AI calls
- Connection pooling dengan HTTPX

### Caching (v2)
- Redis cache untuk identical requests
- TTL-based expiration

### Optimization Opportunities
1. Response caching untuk popular content patterns
2. Connection keep-alive untuk AI provider
3. Batch processing untuk multiple generations

---

## Monitoring & Observability

### Logging
- Structured JSON logs
- Request ID untuk tracing
- Request/response logging

### Health Checks
- `/api/v1/health` endpoint
- Component status reporting
- AI provider connectivity check

### Metrics (v2)
- Request count
- Response time histograms
- Error rates
- AI provider latency

---

## Future Architecture Evolution

### v1.1 (Next)
- [ ] Content templates
- [ ] Redis caching
- [ ] Analytics tracking

### v2.0 (Future)
- [ ] User authentication (JWT)
- [ ] PostgreSQL persistence
- [ ] Content history
- [ ] LinkedIn API integration

### v3.0 (Vision)
- [ ] Multi-provider AI support
- [ ] A/B testing framework
- [ ] ML-based engagement prediction
- [ ] Real-time collaboration

---

*Last Updated: 2026-03-15*
*Version: 0.1.0*
