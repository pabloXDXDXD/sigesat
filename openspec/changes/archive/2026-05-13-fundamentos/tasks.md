# Tasks: Fundamentos — Project Scaffold and Foundation

## Review Workload Forecast

| Field | Value |
|-------|-------|
| Estimated changed lines | 280–350 |
| 400-line budget risk | Low |
| Chained PRs recommended | No |
| Suggested split | Single PR |
| Delivery strategy | auto-chain |
| Chain strategy | stacked-to-main |

Decision needed before apply: No
Chained PRs recommended: No
Chain strategy: stacked-to-main
400-line budget risk: Low

## Phase 1: Foundation — Scaffold & Config

- [ ] 1.1 Create `sigesat/config.py` — `Config` base, `DevelopmentConfig`, `ProductionConfig`, `TestingConfig`, SQLite path to `instance/sigesat.db`, SECRET_KEY from env, DEBUG flag
- [ ] 1.2 Create `sigesat/requirements.txt` — Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF, python-dotenv, ReportLab, openpyxl, waitress
- [ ] 1.3 Create `sigesat/run.py` — entry point: `create_app('config.DevelopmentConfig')`, `app.run()`

## Phase 2: Core — Data Models & App Factory

- [ ] 2.1 Create `sigesat/app/models.py` — 8 models (Cliente, Dimension, Aspecto, Servicio, Encuesta, Respuesta, RespuestaCualitativa, Usuario) with typed columns, FK relationships, cascade deletes, unique constraints, UserMixin on Usuario, `check_password()`/`set_password()`
- [ ] 2.2 Create `sigesat/app/__init__.py` — `create_app()` factory: init SQLAlchemy + LoginManager, register auth blueprint (lazy import inside factory), `db.create_all()`, seed: 3 Dimension rows, 4 Servicio rows, admin user (password from SEED_PASSWORD env, fallback `admin`)

## Phase 3: Layout — Templates & Static Assets

- [ ] 3.1 Create `sigesat/app/templates/base.html` — Bootstrap 5 CDN (CSS head / JS before `</body>`), responsive top navbar (SIGESAT brand, login/logout toggle via `current_user`), left sidebar (Inicio, Clientes, Encuestas, Reportes), flash messages block, `{% block content %}`
- [ ] 3.2 Create `sigesat/app/templates/auth/login.html` — extends `base.html`, WTForm login (username + password + CSRF), error display
- [ ] 3.3 Create `sigesat/app/static/css/style.css` — sidebar width, spacing tweaks, flash message overrides
- [ ] 3.4 Create `sigesat/app/static/js/main.js` — placeholder

## Phase 4: Auth Blueprint

- [ ] 4.1 Create `sigesat/app/routes/auth.py` — `auth` blueprint: `GET|POST /auth/login` (WTForm validate, flash error on mismatch, redirect respecting `next`), `GET /auth/logout` (clear session, redirect login), `@login_manager.user_loader`
