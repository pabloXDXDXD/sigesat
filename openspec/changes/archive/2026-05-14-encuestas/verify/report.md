# Verification Report

**Change**: encuestas
**Version**: specs (encuestas-gestion v1, encuestas-captura v1)
**Mode**: Standard

## Completeness

| Metric | Value |
|--------|-------|
| Tasks total | 19 |
| Tasks complete | 12 (Phase 1-3 implementation) |
| Tasks incomplete | 7 (Phase 4: tests — 4.3 through 4.8) |

**Tasks 1.1-3.3**: All implemented (code exists).
**Tasks 4.1-4.2**: Integration wiring done (blueprints registered, sidebar linked).
**Tasks 4.3-4.8**: ❌ **Zero test files found** in the project — all test tasks are incomplete.

## Build & Tests Execution

**Build**: ⚠️ Not run (no build step for Python Flask projects — import validation only)

**Tests**: ❌ No test files exist (`test_*.py`, `conftest.py`, or `tests/` directory absent). Tasks 4.3–4.8 explicitly list 6 test cases and none are implemented.

**Coverage**: ➖ Not available

## Spec Compliance Matrix

| Requirement | Scenario | Evidence | Result |
|---|---|---|---|
| **RQ-G01** Crear encuesta | Creación exitosa | `routes/encuestas.py:nueva()` sets estado='pendiente', redirects with flash | ✅ IMPLEMENTED |
| RQ-G01 | Campos obligatorios faltantes | `wtforms` validators + template error display | ✅ IMPLEMENTED |
| **RQ-G02** Listar encuestas | Listado sin filtros | paginate(page, per_page=15), order_by fecha DESC | ⚠️ PARTIAL — spec says 10/page, code uses 15 |
| RQ-G02 | Filtros combinados | Filter by cliente_id, servicio_id, estado | ⚠️ PARTIAL — query params are `cliente_id`/`servicio_id` vs spec's `cliente`/`servicio` |
| RQ-G02 | Filtro sin resultados | Empty list → `alert info` | ⚠️ PARTIAL — message says "No hay encuestas registradas" vs spec's "No se encontraron encuestas" |
| **RQ-G03** Protección rutas | Redirección a login | `@login_required` on listar, nueva | ✅ IMPLEMENTED |
| **RQ-C01** Aspectos x dimensión | Carga aspectos activos | Grouped by Dimension, select inputs 1-5 | ✅ IMPLEMENTED |
| RQ-C01 | Encuesta no existe | `get_or_404(id)` | ✅ IMPLEMENTED |
| **RQ-C02** Guardar cuantitativas | Guardado exitoso | Upsert Respuesta via POST | ✅ IMPLEMENTED |
| RQ-C02 | Calificación fuera de rango | Silently skipped, no error message | ❌ **FAILING** — spec says re-renderiza con error, code provides no feedback |
| **RQ-C03** Guardar cualitativas | Cualitativas opcionales | Form validation skips save when empty | ✅ IMPLEMENTED |
| RQ-C03 | Cualitativas con datos | Creates/updates RespuestaCualitativa | ✅ IMPLEMENTED |
| **RQ-C04** Calcular promedios | Visualización | `calcular_promedios` called in detalle + capturar, rendered in templates | ✅ IMPLEMENTED |
| **RQ-C05** Transición estado | Estado cambia a completada | `encuesta.estado = 'completada'` on POST | ❌ **FAILING** — sets completada UNCONDITIONALLY, even when not all aspectos rated |
| RQ-C05 | Estado sigue pendiente si faltan aspectos | (not implemented) | ❌ **FAILING** — always sets completada regardless |
| **RQ-C06** Protección rutas captura | Redirección a login | `@login_required` on capturar | ✅ IMPLEMENTED |

**Compliance summary**: 11/16 scenarios compliant, 2 failing, 3 partial

## Correctness (Static Evidence)

| Requirement | Status | Notes |
|---|---|---|
| RF#4: Create encuesta (cliente + servicio + date) | ✅ Implemented | EncuestaForm with dynamic choices, estado='pendiente' |
| RF#5: List encuestas (filters + pagination) | ⚠️ Partial | Works, but per_page=15 vs spec's 10; query params differ from spec |
| RF#6: Capture 1-5 por aspecto, grouped by dimension | ⚠️ Partial | Rendering ✓, but no validation error feedback for out-of-range |
| RF#7: Qualitative responses (6 fields) | ✅ Implemented | RespuestaCualitativaForm, populate_obj |
| RF#8: Auto-calculate averages | ✅ Implemented | helpers.py, displayed in detalle + capturar |
| State transition: pendiente → completada | ❌ Failing | Sets completada unconditionally, ignores missing aspectos |
| Anular: can't capturar anulada | ✅ Implemented | check in captura.py redirects to detalle |
| @login_required on all routes | ✅ Implemented | All 5 routes decorated |

## Coherence (Design)

| Decision | Followed? | Notes |
|---|---|---|
| Two blueprints (encuestas_bp + captura_bp) | ✅ Yes | `routes/encuestas.py` and `routes/captura.py` |
| Captura_bp registered before encuestas_bp | ✅ Yes | In `__init__.py`: captura first, then encuestas |
| Dynamic choices in route/form | ✅ Yes | In `EncuestaForm.__init__` |
| Helper pure function in helpers.py | ⚠️ Partial | Takes `encuesta_id` (not `encuesta` object as designed), queries DB internally |
| Single-POST for captura | ✅ Yes | One form, all data saved together |
| State transition only when ALL aspectos rated | ❌ No | Code unconditionally sets to completada |
| WTForms for validation | ✅ Yes | EncuestaForm, RespuestaCualitativaForm |

## Issues Found

### CRITICAL

1. **State transition unconditionally sets 'completada'** — `captura.py:65` sets `encuesta.estado = 'completada'` on EVERY POST regardless of how many aspectos were rated. Spec (RQ-C05) requires it only transition when ALL active aspectos have valid calificaciones. If only 4 of 6 aspectos are filled, estado must remain `pendiente`.

2. **No test files exist** — Tasks 4.3–4.8 (unit test for `calcular_promedios`, integration tests for crear, listar, capturar, estado transition, out-of-range validation, login redirect) are all incomplete. Zero test coverage for the entire feature.

3. **Out-of-range values silently ignored** — `captura.py:40` validates `1 <= x <= 5` but silently skips invalid values. Spec scenario (RQ-C02) says "el formulario re-renderiza con error". The user receives no feedback when they submit invalid data.

### WARNING

4. **Pagination size mismatch** — Spec scenario (RQ-G02) says 10 per page, implementation uses 15 (`per_page=15`). Design mentions "Seguir patrón de clientes (15)" but specs take precedence.

5. **Filter query parameter names differ from spec** — Spec defines `?cliente=` and `?servicio=`, code uses `cliente_id` and `servicio_id`. While consistent internally, deviates from the spec contract.

6. **Filter-no-results message wording** — Spec says "No se encontraron encuestas", template shows "No hay encuestas registradas." Same message used for both empty DB and empty filter results (spec has a distinct scenario for this).

7. **`calcular_promedios` signature mismatch with design** — Design contract says `def calcular_promedios(encuesta) -> dict`, implementation takes `encuesta_id` (int). Calling code passes int, so it works — but the interface differs from the documented contract.

### SUGGESTION

8. **Dead import** — `helpers.py` imports `from sqlalchemy import func` which is never used. Remove it.

9. **N+1 query in helpers** — Each response triggers `Aspecto.query.get(r.aspecto_id)` (N queries). Can be optimized with a single eager-loaded join.

10. **Anular route has no state guard** — The route accepts POST for any encuesta regardless of current estado. The template only shows the button for `pendiente`, but direct POSTs to `/encuestas/X/anular` would succeed on any state. Consider adding an explicit check.

11. **Capturar "anulada" guard uses flash 'error'** — `captura.py:17` flashes with category `'error'`, but the base template only conditionally formats `success`, `error`, `info`, `warning`; `'error'` will fall through to `alert-info`. Consider using `'danger'` instead (Bootstrap 5 default) or ensure `'error'` is styled in base.html.

## Verdict

**FAIL**

Two CRITICAL defects (unconditional state transition + no tests/validation) violate explicit spec requirements. The state transition bug means data integrity is broken — encuestas are marked completed even with partial data. Additionally, zero test coverage means no runtime verification of any behavior exists.

**One-line reason**: State transition to `completada` is unconditional (violating RQ-C05), out-of-range values are silently dropped (violating RQ-C02), and zero test coverage (tasks 4.3–4.8 incomplete).
