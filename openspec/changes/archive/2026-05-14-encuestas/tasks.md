# Tasks: Encuestas — Gestión y Captura

## Review Workload Forecast

| Field | Value |
|-------|-------|
| Estimated changed lines | ~660 |
| 400-line budget risk | High |
| Chained PRs recommended | Yes |
| Suggested split | PR 1 (Gestión) → PR 2 (Captura) |
| Delivery strategy | auto-chain |
| Chain strategy | stacked-to-main |

Decision needed before apply: No
Chained PRs recommended: Yes
Chain strategy: stacked-to-main
400-line budget risk: High

### Suggested Work Units

| Unit | Goal | Likely PR | Notes |
|------|------|-----------|-------|
| 1 | Gestión de encuestas (CRUD) | PR 1 → main | Forms + routes + list/new/detail templates + wiring. Base: main. |
| 2 | Captura de respuestas + promedios | PR 2 → main | captura route + capturar template + helpers + cualitativas. Base: main (depends on PR 1). |

---

## Phase 1: Foundation — Forms and Helpers

- [ ] 1.1 `app/forms.py` — Add `EncuestaForm`: SelectField cliente (activos), SelectField servicio, DateField fecha_aplicacion, SubmitField
- [ ] 1.2 `app/forms.py` — Add `RespuestaCualitativaForm`: 6 fields (motivo_eleccion, satisfaccion_general, comparacion, intencion_recompra, recomendacion, sugerencias) con choices de diseño
- [ ] 1.3 `app/helpers.py` — Create `calcular_promedios(encuesta)` → dict con promedios por aspecto, dimensión y total

## Phase 2: Core — Gestión (PR 1)

- [ ] 2.1 `app/routes/encuestas.py` — Create `encuestas_bp`: GET listar con paginación, filtros combinados (cliente, servicio, estado)
- [ ] 2.2 `app/routes/encuestas.py` — GET/POST nueva: EncuestaForm, clientes activos + servicios como choices, flash + redirect
- [ ] 2.3 `app/routes/encuestas.py` — GET detalle: muestra encuesta con promedios vía `calcular_promedios()`
- [ ] 2.4 `app/routes/encuestas.py` — POST anular: cambia estado a 'anulada', flash + redirect
- [ ] 2.5 `app/templates/encuestas/listar.html` — Table with filters, status badges, action buttons (capturar/ver/anular), pagination
- [ ] 2.6 `app/templates/encuestas/nueva.html` — Bootstrap form with datepicker, select cliente/servicio
- [ ] 2.7 `app/templates/encuestas/detalle.html` — View-only: encuesta info + promedios table + estado badge

## Phase 3: Core — Captura (PR 2)

- [ ] 3.1 `app/routes/captura.py` — Create `captura_bp`: GET capturar con Aspectos agrupados por Dimension
- [ ] 3.2 `app/routes/captura.py` — POST capturar: upsert Respuestas, save/update RespuestaCualitativa, estado→completada si todos completos
- [ ] 3.3 `app/templates/encuestas/capturar.html` — Grouped aspects table with importance(1-5) + satisfaction(1-5) inputs per row, dimension headers, promedios, cualitativas section

## Phase 4: Integration + Tests

- [ ] 4.1 `app/__init__.py` — Import and register `encuestas_bp` and `captura_bp` (captura_bp primero para evitar match temprano de ruta)
- [ ] 4.2 `app/templates/base.html` — Sidebar: `Encuestas` href → `url_for('encuestas.listar')`
- [ ] 4.3 Test: Unit `calcular_promedios()` con 3 aspectos conocidos — assert promedios exactos por aspecto, dimensión y total
- [ ] 4.4 Test: Integration POST `/encuestas/nueva` → assert Encuesta creada en DB + redirect + flash success
- [ ] 4.5 Test: Integration GET `/encuestas` con filtros combinados → assert resultados filtrados
- [ ] 4.6 Test: Integration POST `/encuestas/<id>/capturar` con todos los aspectos → assert estado='completada'
- [ ] 4.7 Test: Integration POST `/encuestas/<id>/capturar` con calificación fuera de rango → assert error + NO persist
- [ ] 4.8 Test: Integration GET `/encuestas/nueva` sin autenticación → assert redirect a login
