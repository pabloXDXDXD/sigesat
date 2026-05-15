# Design: Fundamentos — Project Scaffold and Foundation

## Technical Approach

Monolithic Flask application following the factory pattern. A single `create_app()` in `app/__init__.py` initializes SQLAlchemy, Flask-Login, and registers the auth blueprint. Models are centralized in `models.py`. Config is environment-based (dev/prod/test). SQLite auto-creates at `instance/sigesat.db`. The base template provides a Bootstrap 5 shell with sidebar navigation and flash messages. A seed user is created on first startup if no users exist.

## Architecture Decisions

### Decision: Flask Factory Pattern (`create_app`)

| Option | Tradeoff |
|--------|----------|
| **Factory pattern** | Delays app creation until config is known. Enables multiple instances (dev vs test). Standard Flask practice. |
| Global `app` module | Simpler but breaks testing — can't inject different configs. |

**Choice**: Factory pattern. Rationale: testing with an in-memory SQLite database requires creating the app with `TestConfig`. Also enables future blueprint registration without circular imports.

### Decision: SQLite

| Option | Tradeoff |
|--------|----------|
| **SQLite** | Zero-config, single .db file, backup by copy, embedded. Meets the explicit requirement from contexto1.txt and stack1.txt. |
| PostgreSQL | Requires server install, more RAM, overkill for 5-10 users and low data volume. |

**Choice**: SQLite. Rationale: explicit requirement, eliminates database server maintenance in a resource-constrained environment.

### Decision: Bootstrap 5 + Jinja2 (SSR)

| Option | Tradeoff |
|--------|----------|
| **Bootstrap 5 + Jinja2** | Server-rendered HTML, no SPA complexity, works without JS. Bootstrap gives responsive tables/forms/navs. |
| React/Vue SPA | Two projects to maintain, API layer needed, JS framework overhead for form-based CRUD. |

**Choice**: Bootstrap 5 + Jinja2 SSR. Rationale: internal app with <10 users, forms and tables as primary UI. SPA adds complexity with zero benefit.

### Decision: Single `models.py`

| Option | Tradeoff |
|--------|----------|
| **Single models.py** | All models visible in one file, easy cross-referencing for relationships, no import issues. |
| Separate model files | Cleaner for large projects but adds import complexity for circular FK references. |

**Choice**: Single `models.py`. Rationale: 8 models with cross-FK references work best in one file for a project this size.

## Data Flow

```
User (browser) ──HTTP──→ Flask (create_app)
                            │
                     ┌──────┼──────────┐
                     │      │          │
                SQLAlchemy   │     Flask-Login
                     │      │          │
                SQLite .db   │     Session mgmt
                     │      │          │
                     └──────┼──────────┘
                            │
                     Jinja2 templates
                            │
                     Bootstrap 5 HTML
                            │
                User (browser) ←── Response
```

On first request to `/auth/login`, the seed user is created if no users exist. Login sets the session; protected views check `current_user.is_authenticated`. The base template is rendered with `base.html` as the shell; auth templates extend it.

## File Changes

| File | Action | Description |
|------|--------|-------------|
| `sigesat/config.py` | Create | `Config`, `DevConfig`, `ProdConfig`, `TestConfig` classes. SQLite path resolution, SECRET_KEY from env, debug toggle. |
| `sigesat/requirements.txt` | Create | Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF, ReportLab, openpyxl, python-dotenv, waitress. |
| `sigesat/run.py` | Create | Entry point: `app = create_app('config.DevConfig')`, then `app.run()`. |
| `sigesat/app/__init__.py` | Create | `create_app()` factory: create Flask app, load config, init extensions (SQLAlchemy, LoginManager), register blueprints, create tables, seed user. |
| `sigesat/app/models.py` | Create | 8 SQLAlchemy models: `Cliente`, `Dimension`, `Aspecto`, `Servicio`, `Encuesta`, `Respuesta`, `RespuestaCualitativa`, `Usuario`. All relationships, `__tablename__`, typed columns. |
| `sigesat/app/routes/auth.py` | Create | `auth` blueprint: `/auth/login` (GET+POST with Flask-WTF), `/auth/logout` (GET redirect to login). LoginManager `load_user`. |
| `sigesat/app/templates/base.html` | Create | Bootstrap 5 shell: responsive navbar, sidebar nav (Clientes, Encuestas, Reportes, Admin placeholder links), main content block, flash messages block. |
| `sigesat/app/templates/auth/login.html` | Create | Login form with username+password, CSRF, error display. Extends `base.html` with `{% block content %}`. |
| `sigesat/app/static/css/style.css` | Create | Minimal custom CSS: sidebar width, spacing tweaks, flash message styling (complements Bootstrap). |
| `sigesat/app/static/js/main.js` | Create | Placeholder JS file for future Chart.js/Alpine.js setup. |

## Model Relationships

```
Cliente (1) ──── (N) Encuesta (N) ──── (1) Servicio
                           │
                    ┌──────┼──────┐
                    │             │
              Respuesta      RespuestaCualitativa
              (N por          (1 por encuesta)
               encuesta)
                    │
              Aspecto (N) ── (1) Dimension
```

## Data Model Details

- **Cliente**: `codigo_revop` (PK, string), `nombre`, `tipo` (enum: empresa estatal/persona natural/entidad gubernamental), `institucion`, `telefono`, `correo`, `direccion`.
- **Dimension**: Auto-increment PK, `nombre` (unique, enum: Relación con el Cliente/Cumplimiento del Contrato/Calidad Técnica del Servicio).
- **Aspecto**: Auto-increment PK, `nombre`, `dimension_id` (FK → Dimension), `activo` (boolean, default True).
- **Servicio**: Auto-increment PK, `nombre`, `descripcion`.
- **Encuesta**: Auto-increment PK, `cliente_id` (FK → Cliente), `servicio_id` (FK → Servicio), `fecha_aplicacion` (Date), `estado` (enum: pendiente/completada/anulada).
- **Respuesta**: Auto-increment PK, `encuesta_id` (FK → Encuesta), `aspecto_id` (FK → Aspecto), `cal_importancia` (Integer, 1-5), `cal_satisfaccion` (Integer, 1-5). Unique constraint on (encuesta_id, aspecto_id).
- **RespuestaCualitativa**: Auto-increment PK, `encuesta_id` (FK → Encuesta, unique → 1:1), `motivo_eleccion`, `satisfaccion_general`, `comparacion`, `intencion_recompra`, `recomendacion`, `sugerencias` (Text, nullable).
- **Usuario**: Auto-increment PK, `username` (unique), `password_hash`, `rol` (enum: mercadotecnia/gerencia). Implements Flask-Login `UserMixin`.

## Seed Data

On `create_app()`: after `db.create_all()`, if `Usuario.query.count() == 0`:
- Create user `admin` with role `mercadotecnia`, password from env or default `admin123`.
- Create 3 Dimension rows: "Relación con el Cliente", "Cumplimiento del Contrato", "Calidad Técnica del Servicio".
- Create 4 Servicio rows: "Desarrollo de Aplicaciones", "Despliegue de Sistemas", "Seguridad Informática", "Soporte Técnico".

## Interfaces / Contracts

No public API — pure server-rendered views. The only contract is the Flask-Login `current_user` proxy available in all templates and views.

**Config contract:**
```python
# config.py
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, '..', 'instance', 'sigesat.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
```

**Blueprint registration:**
```python
app.register_blueprint(auth.bp)  # url_prefix='/auth'
```

## Testing Strategy

| Layer | What to Test | Approach |
|-------|-------------|----------|
| Unit | Model relationships, column types, constraints | Create models with known data, verify FKs, unique constraints, enum values |
| Integration | App factory, DB init, seed data | Create app with TestConfig + in-memory SQLite, verify tables exist, seed user created |
| Integration | Auth blueprint | Test login with valid/invalid credentials, logout redirect, session lifecycle |
| E2E | *(Not covered — no browser testing infrastructure yet)* | Manual verification via `python run.py` |

## Migration / Rollout

No migration required — first change. Database tables are created on first startup via `db.create_all()`. Tables are additive (no existing data to migrate).

## Open Questions

- [ ] None — this design is self-contained per the proposal. All decisions are documented above.
