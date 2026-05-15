# Tasks: Clientes — CRUD de Gestión de Clientes

## Review Workload Forecast

| Field | Value |
|-------|-------|
| Estimated changed lines | ~250 |
| 400-line budget risk | Low |
| Chained PRs recommended | No |
| Suggested split | Single PR |
| Delivery strategy | auto-chain |
| Chain strategy | stacked-to-main |

Decision needed before apply: No
Chained PRs recommended: No
Chain strategy: stacked-to-main
400-line budget risk: Low

## Phase 1: Foundation

- [x] 1.1 Create `app/forms.py` with `ClienteForm` — fields: codigo_revop, nombre, tipo (SelectField), institucion, telefono, correo (Email validator), direccion. Custom `validate_codigo_revop` checks uniqueness excluding own ID via `_cliente_id` set in edit routes

## Phase 2: Core Implementation

- [x] 2.1 Create `app/routes/clientes.py` with `clientes_bp` (`url_prefix='/clientes'`), all 4 routes decorated with `@login_required`
- [x] 2.2 Route `GET /clientes` — paginated query filtered by nombre, tipo, institucion; renders `listar.html`
- [x] 2.3 Route `GET/POST /clientes/nuevo` — `ClienteForm()` validate, create Cliente on success, redirect listar + flash; show errors on failure
- [x] 2.4 Route `GET/POST /clientes/<int:id>/editar` — `get_or_404`, set `_cliente_id`, validate, commit on success
- [x] 2.5 Route `POST /clientes/<int:id>/eliminar` — block if `cliente.encuestas.count() > 0` (flash error), otherwise delete + flash success

## Phase 3: Templates

- [x] 3.1 Create `app/templates/clientes/listar.html` — Bootstrap table with search/filter form (nombre, tipo, institucion), paginated rows, editar/eliminar buttons, flash messages
- [x] 3.2 Create `app/templates/clientes/form.html` — renders `ClienteForm` fields with Bootstrap + CSRF + submit; pre-fills when `cliente` in context (edit mode)

## Phase 4: Integration

- [x] 4.1 Modify `app/__init__.py` — import and register `clientes_bp` after auth blueprint
- [x] 4.2 Modify `app/templates/base.html` — change sidebar Clientes href from `"#"` to `url_for('clientes.listar')`

## Manual Verification (no test infra available)

- [ ] V.1 Navigate /clientes — list renders, filters work
- [ ] V.2 Create valid cliente — redirect + success flash
- [ ] V.3 Required fields missing — validation errors shown
- [ ] V.4 Duplicate codigo_revop — rejected with error message
- [ ] V.5 Edit cliente — form pre-filled, changes saved
- [ ] V.6 Edit same codigo_revop — no false uniqueness error
- [ ] V.7 Delete without encuestas — success
- [ ] V.8 Delete with encuestas — blocked with error
- [ ] V.9 Unauthenticated access — redirects to login
