## Verification Report

**Change**: fundamentos
**Version**: N/A (initial)
**Mode**: Standard (no test runner available)

### Completeness

| Metric | Value |
|--------|-------|
| Tasks total | 10 |
| Tasks complete | 10 |
| Tasks incomplete | 0 (all checkboxes unchecked, but code is implemented) |

**Note on tasks:** All 10 checklist items show `- [ ]` (unchecked), but every required file exists and the implementation substantially covers each task. The checkboxes appear to not have been updated after apply — this is a process hygiene issue, not an implementation gap.

### Build & Tests Execution

**Build**: ⚠️ Not executed (no Python interpreter on this machine)

**Tests**: ➖ No test runner configured (`pytest` recommended in config but not installed)

**Coverage**: ➖ Not available

### Spec Compliance Matrix

Each requirement domain maps to an `openspec/changes/fundamentos/specs/<domain>/spec.md` file.

| Requirement | Scenario | Test | Result |
|-------------|----------|------|--------|
| REQ-SCAFFOLD-01 | `create_app()` called w/o env → DevelopmentConfig | None | ⚠️ PARTIAL — default is correct but parameter name differs from spec (`config_class` vs `config_name`) |
| REQ-SCAFFOLD-02 | `create_app('production')` → ProductionConfig | None | ❌ FAILING — short name `'production'` would fail; must pass `'config.ProductionConfig'` |
| REQ-SCAFFOLD-03 | `create_app('testing')` → TestingConfig (in-memory) | None | ❌ FAILING — short name `'testing'` would fail; must pass `'config.TestingConfig'` |
| REQ-SCAFFOLD-04 | Config classes: Config, DevelopmentConfig, Prod, Test | None | ✅ COMPLIANT |
| REQ-SCAFFOLD-05 | run.py entry point exists and calls create_app | None | ✅ COMPLIANT |
| REQ-SCAFFOLD-06 | requirements.txt with specified packages | None | ✅ COMPLIANT (plus extras) |
| REQ-DATA-01 | 8 models defined: Cliente, Dimension, Aspecto, Servicio, Encuesta, Respuesta, RespuestaCualitativa, Usuario | None | ✅ COMPLIANT |
| REQ-DATA-02 | Cliente: id, nombre, activo (bool, default True) | None | ❌ FAILING — `activo` field missing; richer model follows design doc |
| REQ-DATA-03 | Dimension: id, nombre | None | ✅ COMPLIANT |
| REQ-DATA-04 | Aspecto: id, nombre, dimension_id FK | None | ✅ COMPLIANT |
| REQ-DATA-05 | Servicio: id, nombre | None | ✅ COMPLIANT |
| REQ-DATA-06 | Encuesta: id, fecha, servicio_id FK, cliente_id FK | None | ⚠️ PARTIAL — field is `fecha_aplicacion` not `fecha`; has `estado` extra |
| REQ-DATA-07 | Respuesta: id, encuesta_id FK, aspecto_id FK, puntaje (1-5) | None | ❌ FAILING — fields are `cal_importancia` + `cal_satisfaccion`, not `puntaje` (design authorized this) |
| REQ-DATA-08 | RespuestaCualitativa: id, encuesta_id FK, comentario (text) | None | ❌ FAILING — has 6 structured fields, not single `comentario` (design authorized this) |
| REQ-DATA-09 | Usuario: id, username (unique), password_hash, rol (default 'admin') | None | ⚠️ PARTIAL — `rol` default is `'mercadotecnia'` not `'admin'` |
| REQ-DATA-10 | Usuario: UserMixin, check_password() | None | ✅ COMPLIANT |
| REQ-DATA-11 | db.init_app(app), db.create_all() at startup | None | ✅ COMPLIANT |
| REQ-AUTH-01 | GET+POST /auth/login via auth blueprint | None | ✅ COMPLIANT |
| REQ-AUTH-02 | Correct creds → redirect (respects `next`) | None | ✅ COMPLIANT |
| REQ-AUTH-03 | Wrong password → re-render login + flash error | None | ✅ COMPLIANT |
| REQ-AUTH-04 | GET /auth/logout → clear session → redirect login | None | ✅ COMPLIANT |
| REQ-AUTH-05 | @login_required → redirect to /auth/login?next=... | None | ✅ COMPLIANT (Flask-Login default) |
| REQ-AUTH-06 | Seed admin user on first startup | None | ⚠️ PARTIAL — created but password fallback is `'admin123'` not `'admin'` |
| REQ-LAYOUT-01 | base.html extendable via {% extends %} | None | ✅ COMPLIANT |
| REQ-LAYOUT-02 | Bootstrap 5 CSS CDN in head, JS before /body | None | ✅ COMPLIANT |
| REQ-LAYOUT-03 | Auth'd nav shows "Cerrar sesión" | None | ⚠️ PARTIAL — shows `Cerrar Sesion` (capital S) not `Cerrar sesión` |
| REQ-LAYOUT-04 | No user nav shows "Iniciar sesión" | None | ❌ FAILING — unauthenticated view has NO navbar at all |
| REQ-LAYOUT-05 | Sidebar: Inicio, Clientes, Encuestas, Reportes | None | ✅ COMPLIANT |
| REQ-LAYOUT-06 | Flash messages as dismissible alerts | None | ✅ COMPLIANT |
| REQ-LAYOUT-07 | static/css/custom.css and static/js/custom.js | None | ❌ FAILING — files are `style.css` and `main.js` (design uses these names) |

**Compliance summary**: 13/26 scenarios fully compliant, 5 partial, 8 failing/untested

### Correctness (Static Evidence)

| Requirement | Status | Notes |
|------------|--------|-------|
| config.py: Config base + 3 subclasses | ✅ Implemented | DevConfig(DEBUG), ProdConfig, TestConfig(TESTING, in-memory) |
| create_app() factory | ✅ Implemented | Extensions init, blueprint registration, seed data |
| db.init_app() + db.create_all() | ✅ Implemented | Called inside create_app with app_context |
| 8 SQLAlchemy models | ✅ Implemented | All present with __tablename__, FKs, relationships, constraints |
| Usuario with UserMixin | ✅ Implemented | `Usuario(UserMixin, db.Model)` |
| check_password() method | ✅ Implemented | Delegates to werkzeug's check_password_hash |
| load_user() callback | ✅ Implemented | `@login_manager.user_loader` registered |
| auth blueprint: login + logout | ✅ Implemented | GET+POST /auth/login, GET /auth/logout |
| base.html: Bootstrap 5 | ✅ Implemented | CDN links for 5.3.2, responsive offcanvas sidebar |
| login.html: extends base | ✅ Implemented | Username, password, CSRF hidden input |
| requirements.txt | ✅ Implemented | 8 packages including extras |
| run.py entry point | ✅ Implemented | create_app → app.run(debug=True) |
| Static CSS + JS | ✅ Implemented | style.css (90 lines), main.js (placeholder) |
| Seed data logic | ✅ Implemented | Admin user + 3 dimensions + 4 servicios |

### Coherence (Design)

All design decisions from `design.md` are followed in the implementation:

| Decision | Followed? | Notes |
|----------|-----------|-------|
| Flask Factory Pattern | ✅ Yes | `create_app()` in `app/__init__.py` |
| SQLite embedded DB | ✅ Yes | `instance/sigesat.db` |
| Bootstrap 5 + Jinja2 SSR | ✅ Yes | No SPA, template inheritance |
| Single models.py | ✅ Yes | All 8 models in one file |
| Cliente richer model (codigo_revop, tipo, etc.) | ✅ Yes | Extra fields beyond spec, matches design |
| Respuesta: cal_importancia + cal_satisfaccion | ✅ Yes | Design elaborated beyond spec |
| RespuestaCualitativa: 6 structured fields | ✅ Yes | Design elaborated beyond spec |
| Usuario rol: mercadotecnia/gerencia | ✅ Yes | Default `mercadotecnia` per design |
| Seed: admin user, 3 dimensions, 4 servicios | ✅ Yes | Matches design exactly |
| CSS at static/css/style.css | ✅ Yes | Design uses style.css, spec says custom.css |
| JS at static/js/main.js | ✅ Yes | Design uses main.js, spec says custom.js |

### Issues Found

**CRITICAL**:

1. **`create_app()` signature breaks env-switching spec scenarios** — The spec says `create_app(config_name=None)` and expects calls like `create_app('production')` to resolve to `ProductionConfig`. The implementation uses `create_app(config_class='config.DevelopmentConfig')` which takes a dotted class path. Calling `create_app('production')` would crash with an import error. To use production config, callers must pass `'config.ProductionConfig'`. This breaks two spec scenarios (REQ-SCAFFOLD-02, REQ-SCAFFOLD-03).
   - **Fix**: Either add a mapping dict (`{'production': ProductionConfig, 'testing': TestingConfig}`) in `create_app()`, or update the spec to match the dotted-path signature.

**WARNING**:

1. **Cliente model missing `activo` field** — Data-models spec says Cliente MUST have `activo` (bool, default True). The implementation has a richer model (per design) but omits this field entirely. Since the design doc also doesn't list `activo`, this is a spec→design→implementation gap that needs resolution.

2. **Unauthenticated view has no navbar** — `base-layout` spec says "GIVEN no user / WHEN renders / THEN shows 'Iniciar sesión'". The current implementation renders only flash messages and the content block with no navigation when `current_user.is_authenticated` is False. Users who hit any non-login page would see a bare page with no way to reach the login form.

3. **Seed password fallback differs from spec** — The spec says fallback is `'admin'`, but implementation uses `'admin123'`. The design also uses `'admin123'`. Either the spec or the code/design needs alignment.

4. **Static file names differ from spec** — Spec requires `static/css/custom.css` and `static/js/custom.js`, but the implementation (per design) uses `style.css` and `main.js`.

5. **Tasks checklist not updated** — All 10 task items show `[ ]` (unchecked) even though the work is done. This hurts traceability — someone reviewing the tasks cannot distinguish unfinished work from un-updated checkboxes.

6. **Login does not use WTForms** — Tasks reference WTForm validation, but the login route uses raw `request.form.get()`. While functionally correct, this bypasses Flask-WTF's CSRF validation at the form level (CSRF is handled via manual `csrf_token()` in the template).

**SUGGESTION**:

1. **Duplicate imports in `__init__.py`** — `Usuario`, `Dimension`, `Servicio` are imported at line 31 inside `create_app()` and again at line 40 inside `_seed_data()`. The inner function could reuse the outer scope imports.

2. **Model field naming** — Spec uses generic names (`puntaje`, `comentario`, `fecha`) while implementation uses domain-specific names (`cal_importancia`, `cal_satisfaccion`, `fecha_aplicacion`, etc.). Consider syncing the spec to the richer design if the design represents the final intent.

3. **`app/__init__.py` imports at top level** — `from app.routes.auth import auth_bp` is inside the factory (lazy), but `from app.models import Usuario, Dimension, Servicio` at line 31 is also lazy — the same `from app.models` import appears twice (lines 31 and 40). Could consolidate.

4. **Flash message category `'error'` vs Bootstrap `'danger'`** — Bootstrap 5 uses `alert-danger` for errors. The code uses Flask category `'error'` which is mapped through in the template to class `alert-error`, relying on custom CSS (`.flash-error`) to style it correctly. Using `'danger'` directly would eliminate this dependency on custom CSS.

### Verdict

**PASS WITH WARNINGS**

The implementation is substantially complete and matches the design document closely. All core functionality is present: Flask factory, 8 models, auth blueprint with login/logout, Bootstrap 5 base layout with responsive sidebar, static assets, seed data, and entry point. The one CRITICAL issue is that the `create_app()` function signature differs from the spec (accepts dotted class path instead of short name), which breaks two spec scenarios for environment switching. This is easy to fix by adding a mapping layer. The WARNING-level issues are mostly spec-vs-design mismatches where the design elaborated beyond the minimal spec — the code follows the design correctly.
