# Proposal: Auditoría General y Mejoras — SIGESAT

## Intent

Lift SIGESAT from functional prototype to production-grade app. Zero tests, hardcoded secrets, no logging, no migrations, and bare error handling make it risky to deploy. This change addresses those gaps with minimal scope creep.

## Scope

### In Scope
- Testing infra (pytest, test directory, smoke tests)
- Security hardening (secrets → .env, CSP headers, rate limiting login)
- Error handling (custom 404/500 pages, structured logging)
- Data model quality (timestamps on all models)
- Migration system (Alembic setup)
- Seed data → CLI command
- Code quality (type hints, deduplicate flash rendering)
- Delivery: single PR (`exception-ok`)

### Out of Scope
- New features (no extra CRUD, reports, charts)
- CSS/UI redesign
- Docker/containerization
- Performance optimization (no bottleneck detected)
- Switching DB from SQLite

## Capabilities

### New Capabilities
- `testing-infra`: pytest + conftest + smoke tests
- `db-migrations`: Alembic init + stamp
- `security-hardening`: CSP, rate limit, .env-based secrets
- `error-handling`: custom error pages + structured logging

### Modified Capabilities
- `project-scaffold`: adds .env loading, logging setup
- `data-models`: adds created_at/updated_at to all entities
- `user-auth`: moves seed to CLI command, hardens login
- `base-layout`: deduplicates flash message blocks

## Approach

Organize work in 5 sequential batches: (1) testing infra + Alembic, (2) security + .env + logging, (3) model timestamps + seed refactor, (4) error handlers + code quality, (5) verification.

## Affected Areas

| Area | Impact | Changes |
|------|--------|---------|
| `config.py` | Modified | .env loading, SECRET_KEY from env only |
| `app/__init__.py` | Modified | Move seed to CLI, add logging init, remove hardcoded password |
| `app/models.py` | Modified | Add created_at/updated_at to all models |
| `app/routes/auth.py` | Modified | Rate limit login, use WTForms |
| `app/templates/base.html` | Modified | Deduplicate flash blocks |
| `app/templates/errors/` | New | 404.html and 500.html |
| `tests/` | New | conftest.py, test_smoke.py, test_auth.py |
| `migrations/` | New | Alembic init + env.py |
| `requirements.txt` | Modified | Add pytest, flask-limiter, alembic |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Alembic conflicts with existing SQLite DB | Low | Stamp current schema as initial migration |
| Tests break if DB path changes | Low | Use temp DB in conftest |
| CSP blocks inline Bootstrap JS | Medium | Use nonce or Bootstrap JS from CDN with SRI |
| Rate limiting locks legitimate user | Low | Configurable via env var defaults |

## Rollback Plan

Revert `openspec/changes/auditoria-general-y-mejoras/` via git. Each batch is a separate commit — revert specific commits if a batch causes issues.

## Dependencies

- `pytest` + `pytest-flask` for testing
- `flask-limiter` for rate limiting
- `alembic` + `flask-alembic` for migrations
- `python-dotenv` (already in requirements.txt)

## Success Criteria

- [ ] `pytest` passes with ≥3 smoke tests
- [ ] No hardcoded secrets in source (validated via grep)
- [ ] `flask run` boots without seed data auto-running
- [ ] `flask seed` CLI command creates seed data
- [ ] 404/500 error pages render instead of raw Flask errors
- [ ] Alembic `stamp head` runs without error
- [ ] Login endpoint returns 429 after N rapid attempts
