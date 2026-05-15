# Archive Report: Reportes

**Change**: reportes
**Archived at**: 2026-05-14
**Archive path**: `openspec/changes/archive/2026-05-14-reportes/`
**Mode**: hybrid (filesystem + Engram)

## Overview

Último y final cambio de SIGESAT. Implementa reportes consolidados con filtros (cliente, servicio, rango de fechas), promedios por aspecto/dimensión, brecha (importancia − satisfacción), gráficos de barras y tendencias con Chart.js, y exportación a PDF (ReportLab) y Excel (openpyxl). Cubre RF#9, RF#10 y RF#14.

## Specs Synced (Delta → Main)

| Domain | Action | Details |
|--------|--------|---------|
| reportes-estadisticos | Updated (no changes — already identical) | 6 requirements (RQ-R01 through RQ-R06), 11 scenarios |
| exportacion-pdf-excel | Updated (no changes — already identical) | 3 requirements (RQ-E01 through RQ-E03), 6 scenarios |

**Nota**: Los delta specs ya eran idénticos a los main specs — no se requirió merge.

## Archive Contents

| Artifact | Status | Notes |
|----------|--------|-------|
| `proposal.md` | ✅ | Intent, scope, approach, risks, rollback plan |
| `specs/reportes-estadisticos/spec.md` | ✅ | Delta spec — reportes estadísticos |
| `specs/exportacion-pdf-excel/spec.md` | ✅ | Delta spec — exportación PDF/Excel |
| `design.md` | ✅ | Architecture decisions, data flow, interfaces |
| `tasks.md` | ✅ | 18 tasks across 4 phases — all completed |

## Engram Artifact IDs

| Artifact | Observation ID |
|----------|---------------|
| proposal | #50 |
| spec | #52 |
| design | #51 |
| tasks | #53 |
| apply-progress | #54 |
| archive-report | (this) |

## Files Created (Reportes)

- `app/routes/reportes.py` — Blueprint `reportes_bp` con 5 rutas GET
- `app/utils/__init__.py` — Package init para utils
- `app/utils/reportes.py` — Lógica de agregación (`get_datos_consolidados`, `get_datos_tendencias`) y generación PDF/Excel (`generar_pdf`, `generar_excel`)
- `app/templates/reportes/reportes.html` — Template con filtros, Chart.js bar + line, summary cards, botones export

## Files Modified (Reportes)

- `app/__init__.py` — Registrado `reportes_bp` al final de `create_app()`
- `app/templates/base.html` — Sidebar link Reportes: `href="#"` → `url_for('reportes.index')`
- `app/static/js/main.js` — Agregadas funciones `cargarReportes(filtros)` y `cargarTendencias(filtros)` con fetch + Chart.js
- `requirements.txt` — Agregado `python-dateutil==2.9.0`

## Source of Truth Updated

- `openspec/specs/reportes-estadisticos/spec.md` — Ya actualizado (idéntico al delta)
- `openspec/specs/exportacion-pdf-excel/spec.md` — Ya actualizado (idéntico al delta)

## SDD Cycle Complete

The change has been fully planned, implemented, and archived.

---

# PROYECTO SIGESAT — RESUMEN FINAL

## Cambios Implementados

| # | Cambio | Archivado | RFs Cubiertas |
|---|--------|-----------|---------------|
| 1 | **fundamentos** | 2026-05-13 | Scaffold, modelos, auth, layout base |
| 2 | **clientes** | 2026-05-13 | RF#1, RF#2, RF#3 |
| 3 | **encuestas** | 2026-05-14 | RF#4, RF#5, RF#6, RF#7, RF#8 |
| 4 | **reportes** | 2026-05-14 | RF#9, RF#10, RF#14 |

## Total de Archivos Creados (25)

### Fundamentos (10)
| Archivo | Descripción |
|---------|-------------|
| `config.py` | Config Dev/Prod/Test |
| `requirements.txt` | Dependencias del proyecto |
| `run.py` | Punto de entrada de la app |
| `app/__init__.py` | Factory `create_app()`, DB init, seed data |
| `app/models.py` | 8 modelos (Usuario, Cliente, Dimension, Aspecto, etc.) |
| `app/routes/auth.py` | Login, logout, dashboard |
| `app/templates/base.html` | Layout Bootstrap 5 + sidebar |
| `app/templates/auth/login.html` | Formulario de login |
| `app/static/css/style.css` | Estilos personalizados |
| `app/static/js/main.js` | JS base |

### Clientes (4)
| Archivo | Descripción |
|---------|-------------|
| `app/forms.py` | ClienteForm con validación unique |
| `app/routes/clientes.py` | CRUD de clientes (listar, crear, editar, eliminar) |
| `app/templates/clientes/listar.html` | Tabla con filtros y paginación |
| `app/templates/clientes/form.html` | Formulario reutilizable crear/editar |

### Encuestas (7)
| Archivo | Descripción |
|---------|-------------|
| `app/routes/encuestas.py` | CRUD de encuestas (crear, listar, detalle, anular) |
| `app/routes/captura.py` | Captura de respuestas (rating 1-5 + cualitativas) |
| `app/helpers.py` | `calcular_promedios()` y helpers |
| `app/templates/encuestas/listar.html` | Listado de encuestas |
| `app/templates/encuestas/nueva.html` | Formulario nueva encuesta |
| `app/templates/encuestas/detalle.html` | Detalle de encuesta con respuestas |
| `app/templates/encuestas/capturar.html` | Captura de respuestas por aspecto |

### Reportes (4)
| Archivo | Descripción |
|---------|-------------|
| `app/routes/reportes.py` | Blueprint con 5 rutas (reportes, datos, tendencias, export PDF/Excel) |
| `app/utils/__init__.py` | Package init para utils |
| `app/utils/reportes.py` | Agregaciones SQL + generación PDF/Excel |
| `app/templates/reportes/reportes.html` | Filtros, Chart.js, export buttons |

## Archivos Modificados

| Archivo | Cambios |
|---------|---------|
| `app/__init__.py` | Registro progresivo de blueprints (auth → clientes → captura → encuestas → reportes) |
| `app/templates/base.html` | Sidebar links (Clientes, Encuestas, Reportes) |
| `app/static/js/main.js` | Funciones Chart.js helpers |
| `app/forms.py` | EncuestaForm, RespuestaCualitativaForm |
| `requirements.txt` | python-dateutil |

## Cobertura de Requisitos Funcionales

| RF | Descripción | Cambio |
|----|-------------|--------|
| **RF#1** | Catálogo de clientes (CRUD) | clientes |
| **RF#2** | Filtros de búsqueda de clientes | clientes |
| **RF#3** | Integridad referencial al eliminar clientes | clientes |
| **RF#4** | Gestión de encuestas (crear, listar, detalle, anular) | encuestas |
| **RF#5** | Encuesta asociada a cliente+servicio con estado | encuestas |
| **RF#6** | Captura de respuestas cuantitativas (importancia 1-5, satisfacción 1-5) | encuestas |
| **RF#7** | Captura de respuestas cualitativas (comentarios) | encuestas |
| **RF#8** | Promedios calculados automáticamente | encuestas |
| **RF#9** | Reporte consolidado con filtros y brecha | reportes |
| **RF#10** | Tendencias temporales | reportes |
| **RF#14** | Exportación PDF/Excel | reportes |

**RFs excluidos por solicitud del usuario:**
- RF#11: Dashboard con indicadores en tarjetas
- RF#12: Ficha o reporte individual por encuesta
- RF#13: Gráficos de radar en reportes

## Stack Tecnológico

| Capa | Tecnología | Uso |
|------|-----------|-----|
| Backend | Flask 3.0 (Python) | Framework web, blueprints, Jinja2 |
| ORM | Flask-SQLAlchemy 3.1 | Modelos, consultas, migraciones |
| BD | SQLite | `instance/sigesat.db` |
| Frontend | Bootstrap 5 | Layout responsive, componentes UI |
| Gráficos | Chart.js | Barras, líneas de tendencia |
| Interactividad | Alpine.js (opcional) | Comportamiento frontend liviano |
| Auth | Flask-Login | Sesiones, `@login_required` |
| Forms | Flask-WTF | CSRF, validación de formularios |
| PDF | ReportLab 4.0.8 | Exportación de reportes |
| Excel | openpyxl 3.1.2 | Exportación de datos crudos |
| WSGI | Waitress 2.1 (Win) / Gunicorn (Linux) | Servidor de producción |
| Proxy | IIS (Win) / Nginx (Linux) | Reverse proxy |

## Estado del Proyecto

✅ **Completado**. Los 4 cambios SDD han sido planificados, especificados, diseñados, implementados y archivados.

### Para poner en marcha:

```bash
cd C:\Users\USUARIO\Documents\sigesat
pip install -r requirements.txt
python run.py
```

Credenciales por defecto: `admin` / `admin123` (configurable vía `SEED_PASSWORD`)

### Pendientes / Deuda Técnica

- Sin infraestructura de tests automatizados (se recomienda pytest)
- Issue de transición de estado en captura (ver archive-report de encuestas)
- Sin validación de rango [1,5] en calificaciones con feedback al usuario
- Sin cobertura de tests (ver reporte de verificación de encuestas)
