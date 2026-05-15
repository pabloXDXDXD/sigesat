# Design: Auditoría General y Mejoras — SIGESAT

## Technical Approach

Five sequential batches that transform SIGESAT from prototype to production-grade: (1) testing infra + Alembic, (2) security + .env + logging, (3) model timestamps + seed refactor, (4) error handlers + code quality, (5) verification. Each batch is independently verifiable.

## Architecture Decisions

### Decision: Migration Strategy — flask-alembic vs raw alembic

| Option | Tradeoff |
|--------|----------|
| **flask-alembic** | Native `flask db` CLI, auto-discovers models from `create_app()`, tighter Flask integration. Requires registering with app. |
| Raw alembic + Flask CLI | More flexible but needs manual `env.py` wiring to import models from factory. |

**Choice**: flask-alembic. Rationale: `flask db init / migrate / upgrade` fits the existing project CLI pattern. Auto-discovery of models via `Alembic.init_app(app)` avoids manual import wiring. Compatible with Flask 3.0.

### Decision: Rate Limiting Backend — in-memory vs redis

| Option | Tradeoff |
|--------|----------|
| **In-memory (default)** | No external deps, sufficient for 5-10 internal users, resets on restart. |
| Redis | Requires Redis server, overkill for on-premise low-volume deployment. |

**Choice**: Flask-Limiter with default in-memory storage. Rationale: no new infrastructure, sufficient for this context.

### Decision: CSP Strategy — nonce vs hashes for inline scripts

| Option | Tradeoff |
|--------|----------|
| **Nonce-based** | Flexible for any inline script, need to inject nonce into template context via `g`. Requires `after_request` handler. |
| Hashes | Brittle — every inline content change requires hash update. |

**Choice**: Nonce-based CSP. Rationale: Bootstrap 5's JS bundle includes inline event handlers. Nonce allows them without hashes. Generated per-request and injected via `g.nonce`.

### Decision: Timestamps — mixin class vs direct column definitions

| Option | Tradeoff |
|--------|----------|
| **TimestampMixin** | DRY, add to any model by inheritance, single point of change. |
| Direct columns | Explicit but 14 extra lines across 7 models, easy to miss one. |

**Choice**: `TimestampMixin` class in `models.py`. Rationale: all 7 models need timestamps, mixin ensures consistency. SQLite-compatible with `server_default=func.now()`.

### Decision: CLI Registration — `app.cli.add_command()` vs `@app.cli.command()`

| Option | Tradeoff |
|--------|----------|
| `app.cli.add_command(cmd)` | Clean module separation, registers after `create_app()`. |
| `@app.cli.command()` | Simpler but couples command to app instance, harder to test. |

**Choice**: Click command function in `app/cli.py`, registered via `app.cli.add_command(seed_command)` inside `create_app()`. Rationale: keeps seed logic in its own module, testable independently, matches factory pattern.

### Decision: Testing Framework

| Option | Tradeoff |
|--------|----------|
| **pytest + pytest-flask** | Standard Flask testing, `conftest.py` fixtures, minimal boilerplate. |
| unittest | More verbose, no Flask-specific fixtures. |

**Choice**: pytest + pytest-flask. Rationale: Flask community standard, `client` fixture built-in, parametrize for smoke tests.

## Data Flow

```
                            ┌─────────────────┐
                            │   create_app()   │
                            │                  │
       ┌────────────────────┤ 1. Init exts    ├────────────────────┐
       │                    │ 2. Reg BPs      │                    │
       │                    │ 3. Reg CLI      │                    │
       │                    │ 4. Reg handlers │                    │
       │                    │ 5. Init logging │                    │
       │                    │ 6. Add CSP hook │                    │
       │                    └────────┬────────┘                    │
       │                             │                            │
       ▼                             ▼                            ▼
┌──────────────┐           ┌──────────────────┐          ┌──────────────┐
│  flask db    │           │  flask seed       │          │  pytest      │
│  (migrate)   │           │  (CLI command)    │          │  (smoke)     │
└──────────────┘           └──────────────────┘          └──────────────┘
```

## File Changes

| File | Action | Description |
|------|--------|-------------|
| `tests/conftest.py` | **Create** | pytest fixtures: `app` (TestingConfig + in-memory DB), `client`, `db_session` |
| `tests/test_smoke.py` | **Create** | Smoke tests: GET /login returns 200, GET /dashboard redirects to login, 404 returns custom page |
| `app/cli.py` | **Create** | Click command `seed` — creates admin user, dimensions, services. Reads SEED_PASSWORD from env, fails if unset |
| `app/templates/errors/404.html` | **Create** | Custom 404 page extending base.html |
| `app/templates/errors/500.html` | **Create** | Custom 500 page extending base.html |
| `app/__init__.py` | **Modify** | Remove seed data block, add error handlers (404/500), add CSP `after_request`, init logging, register CLI commands |
| `app/models.py` | **Modify** | Add `TimestampMixin` (created_at, updated_at), inherit in all 7 models, add type hints |
| `app/routes/auth.py` | **Modify** | Add `@limiter.limit("5/minute")` on login POST, add type hints |
| `app/templates/base.html` | **Modify** | Extract duplicate flash block above the `{% if current_user.is_authenticated %}` conditional |
| `config.py` | **Modify** | Load `.env` via `load_dotenv()` at top, remove `or 'dev-fallback'` from SECRET_KEY |
| `app/forms.py` | **Modify** | Add type hints to method signatures |
| `app/helpers.py` | **Modify** | Add type hints to function signatures |
| `app/utils/reportes.py` | **Modify** | Add type hints to function signatures |
| `run.py` | **Modify** | Add `load_dotenv()` at entry point for safety |
| `requirements.txt` | **Modify** | Add pytest, pytest-flask, flask-limiter, flask-alembic |
| `.env` | **Create** | Template env file: SECRET_KEY, SEED_PASSWORD, DATABASE_URL (optional) |
| `.env.example` | **Create** | Committable example without real secrets |
| `migrations/` (dir) | **Create** | Alembic structure via `flask db init` |

## Interfaces / Contracts

**CLI contract:**
```python
# app/cli.py
@click.command('seed')
@with_appcontext
def seed_command(): ...
```
Registered in `create_app()`:
```python
from app.cli import seed_command
app.cli.add_command(seed_command)
```

**Timestamp mixin contract:**
```python
class TimestampMixin:
    created_at = db.Column(db.DateTime, server_default=func.now(), nullable=False)
    updated_at = db.Column(db.DateTime, onupdate=func.now(), server_default=func.now(), nullable=False)
```

**CSP middleware contract:**
```python
@app.after_request
def add_security_headers(response):
    nonce = secrets.token_urlsafe(16)
    g.nonce = nonce
    response.headers['Content-Security-Policy'] = (
        f"default-src 'self'; "
        f"script-src 'self' https://cdn.jsdelivr.net 'nonce-{nonce}'; "
        f"style-src 'self' https://cdn.jsdelivr.net;"
    )
    return response
```

**Rate limit contract:**
```python
from flask_limiter import Limiter
limiter = Limiter(key_func=lambda: request.remote_addr)

# In create_app:
limiter.init_app(app)

# In auth.py:
@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def login(): ...
```

## Testing Strategy

| Layer | What to Test | Approach |
|-------|-------------|----------|
| Smoke | GET /login returns 200, /dashboard redirects, 404 page | pytest client fixture, assert status codes + redirects |
| Auth | Login with valid/invalid credentials | POST to /login, assert flash + redirect |
| Seed | CLI command creates data | Invoke via CliRunner, assert DB rows |
| Rate limit | 6th login attempt returns 429 | Send 6 POSTs, assert last one is 429 |

## Migration / Rollout

No migration required for initial Alembic setup — `flask db stamp head` marks current schema. Timestamps are added in the FIRST migration (batch mode for SQLite: add columns as nullable, backfill, then set nullable=False).

## Open Questions

None — all decisions are documented above. Verification criteria are defined in the proposal.
