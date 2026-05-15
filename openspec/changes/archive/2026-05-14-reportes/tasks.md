# Tasks: Reportes — Reportes Estadísticos y Exportación

## Review Workload Forecast

| Field | Value |
|-------|-------|
| Estimated changed lines | 300–400 |
| 400-line budget risk | Medium |
| Chained PRs recommended | No |
| Suggested split | Single PR (cohesive change) |
| Delivery strategy | auto-chain |
| Chain strategy | stacked-to-main |

Decision needed before apply: No
Chained PRs recommended: No
Chain strategy: stacked-to-main
400-line budget risk: Medium

### Suggested Work Units

| Unit | Goal | Likely PR | Notes |
|------|------|-----------|-------|
| 1 | Full reportes feature (utils + routes + template + JS + wiring + tests) | Single PR | Cohesive — all parts depend on each other; splitting adds overhead with little benefit |

## Phase 1: Foundation — Query & Export Helpers

- [x] 1.1 Create `app/utils/reportes.py` with `get_datos_consolidados()` — SQLAlchemy aggregation (func.avg) grouped by dimension with optional filters (cliente, servicio, fechas)
- [x] 1.2 Add `get_datos_tendencias()` — monthly trend query using strftime('%Y-%m') grouping
- [x] 1.3 Add `generar_pdf(data)` — ReportLab SimpleDocTemplate with title, table of results, and generation date
- [x] 1.4 Add `generar_excel(data)` — openpyxl Workbook with headers: Aspecto, Dimensión, Importancia, Satisfacción, Brecha

## Phase 2: Core Implementation — Routes

- [x] 2.1 Create `app/routes/reportes.py` with Blueprint + `GET /reportes` rendering template with clientes/servicios for filter selects
- [x] 2.2 Add `GET /reportes/datos` — JSON endpoint calling `get_datos_consolidados()`, returns totals + dimensiones
- [x] 2.3 Add `GET /reportes/tendencias/datos` — JSON endpoint calling `get_datos_tendencias()`, returns periodos array
- [x] 2.4 Add `GET /reportes/exportar/pdf` — calls `generar_pdf()`, returns Response(content_type='application/pdf')
- [x] 2.5 Add `GET /reportes/exportar/excel` — calls `generar_excel()`, returns Response with xlsx content-type
- [x] 2.6 Add `@login_required` to all routes (RF#9, RF#10, RF#14 auth requirement)

## Phase 3: Integration — Template, Sidebar & JS Wiring

- [x] 3.1 Create `app/templates/reportes/reportes.html` — filter form (cliente, servicio, fechas), Chart.js bar chart canvas, line chart canvas, summary cards, export buttons, empty-state messages per RQ-R02/RQ-R03/RQ-R04
- [x] 3.2 Register `reportes_bp` in `app/__init__.py` — import + `app.register_blueprint(reportes_bp)` after encuestas_bp
- [x] 3.3 Update `app/templates/base.html` — sidebar Reportes href from `#` to `url_for('reportes.index')`
- [x] 3.4 Add JS `cargarReportes(filtros)` and `cargarTendencias(filtros)` to `app/static/js/main.js` — fetch + Chart.js bar/line config

## Phase 4: Testing & Verification

- [x] 4.1 Manual: verify `/reportes` renders filter form with DB-populated selects
- [x] 4.2 Manual: verify PDF download opens correctly with data table and date
- [x] 4.3 Manual: verify Excel download contains correct headers and filtered data
- [x] 4.4 Manual: verify sidebar link navigates to reportes page
- [x] 4.5 Manual: verify empty-state messages when no data matches filters
