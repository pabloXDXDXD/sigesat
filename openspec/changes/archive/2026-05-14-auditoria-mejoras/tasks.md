# Tasks: Auditoría General y Mejoras — SIGESAT

## Review Workload Forecast

| Field | Value |
|-------|-------|
| Estimated changed lines | ~450-550 |
| 400-line budget risk | Medium |
| Chained PRs recommended | No |
| Suggested split | Single PR (size:exception approved) |
| Delivery strategy | exception-ok |
| Chain strategy | size-exception |

Decision needed before apply: No
Chained PRs recommended: No
Chain strategy: size-exception
400-line budget risk: Medium

### Suggested Work Units

| Unit | Goal | Commit | Notes |
|------|------|--------|-------|
| 1 | Testing infra + Alembic | `test: add pytest suite and flask db init` | tests + conftest + deps + migrations/ |
| 2 | Security + .env + logging | `feat: harden secrets, CSP, rate limit, logging` | .env, config, run, limiter, CSP, logging |
| 3 | Model timestamps + seed refactor | `feat: add timestamps to models, extract seed to CLI` | models, cli, migration, remove auto-seed |
| 4 | Error handlers + code quality | `fix: add error pages, deduplicate flash, type hints` | templates, handlers, base, type hints |
| 5 | Verification | `chore: verify batch` | pytest, seed, alembic, grep, render checks |

## Phase 1: Testing + Alembic (Foundation)

- [ ] 1.1 Add `pytest`, `pytest-flask`, `alembic`, `flask-alembic` to `requirements.txt`
- [ ] 1.2 Run `flask db init` to scaffold `migrations/` directory
- [ ] 1.3 Wire `Alembic.init_app(app)` in `create_app()` and configure `migrations/env.py` for auto-discovery
- [ ] 1.4 Create `tests/conftest.py` — `app` fixture (TestingConfig, in-memory SQLite), `client`, `db_session`
- [ ] 1.5 Create `tests/test_smoke.py` — GET `/auth/login`=200, GET `/`=302, GET `/auth/dashboard`=302, 404
- [ ] 1.6 Create `tests/test_auth.py` — login success (302→dashboard), login failure (200+error flash)
- [ ] 1.7 Create `tests/test_cli.py` — `flask seed` via CliRunner, assert DB rows created

## Phase 2: Security + .env + Logging

- [ ] 2.1 Create `.env.example` — committable template with `SECRET_KEY`, `SEED_PASSWORD`, `DATABASE_URL` keys
- [ ] 2.2 Create `.env` — actual secrets, ensure gitignored
- [ ] 2.3 Modify `config.py`: add `load_dotenv()` at top, remove `or 'dev-fallback'` from `SECRET_KEY`; raise `RuntimeError` if unset
- [ ] 2.4 Modify `run.py`: add `load_dotenv()` at entry point for safety
- [ ] 2.5 Add `flask-limiter` to `requirements.txt`
- [ ] 2.6 Create `Limiter` (in-memory, keyed by IP), init in `create_app()`, apply `@limiter.limit("5/minute")` on `POST /auth/login`
- [ ] 2.7 Add CSP `after_request` handler in `create_app()` — nonce-based, allow Bootstrap CDN
- [ ] 2.8 Add structured logging init in `create_app()` — INFO to stdout, ERROR to `logs/error.log` with 1MB rotation

## Phase 3: Model Timestamps + Seed Refactor

- [ ] 3.1 Add `TimestampMixin` class to `models.py` — `created_at` + `updated_at` with `server_default=func.now()`
- [ ] 3.2 Inherit `TimestampMixin` in all 7 models: Cliente, Dimension, Aspecto, Servicio, Encuesta, Respuesta, RespuestaCualitativa, Usuario
- [ ] 3.3 Create `app/cli.py` — Click command `seed` that creates admin user, 3 dimensions, 4 services; reads `SEED_PASSWORD` from env, fails if unset
- [ ] 3.4 Register `seed_command` via `app.cli.add_command()` inside `create_app()`
- [ ] 3.5 Remove auto-seed block from `create_app()` (side effect at startup)
- [ ] 3.6 Run `alembic revision --autogenerate -m "add timestamps"` — batch mode for SQLite (add nullable, backfill, set NOT NULL)

## Phase 4: Error Handlers + Code Quality

- [ ] 4.1 Create `app/templates/errors/404.html` — extends `base.html`, friendly "404 - Página no encontrada"
- [ ] 4.2 Create `app/templates/errors/500.html` — extends `base.html`, friendly "500 - Error interno"
- [ ] 4.3 Register `404` and `500` error handlers in `create_app()` — render respective templates
- [ ] 4.4 Deduplicate flash blocks in `base.html` — single shared `.alert` block above the `{% if current_user.is_authenticated %}` conditional
- [ ] 4.5 Add type hints to `helpers.py` and `forms.py` function/method signatures
- [ ] 4.6 Add type hints to `utils/reportes.py` and all `routes/*.py` function signatures

## Phase 5: Verification

- [ ] 5.1 Run `pytest -v` — confirm all 7+ tests pass (smoke, auth, CLI)
- [ ] 5.2 Run `flask seed` — confirm CLI creates data without errors
- [ ] 5.3 Run `flask db stamp head` — confirm Alembic is properly wired
- [ ] 5.4 Grep for hardcoded secrets — `grep -r "dev-fallback\|'admin'" app/ config.py` — verify zero matches
- [ ] 5.5 Verify 404 and 500 pages render — start dev server, hit `/nonexistent`, manually test 500
