# Proposal: Reportes — Reportes Estadísticos y Exportación

## Intent

Último cambio de SIGESAT. Implementar reportes consolidados que cruzan datos de todas las encuestas completadas, permitiendo al personal de Mercadotecnia y Gerencia visualizar tendencias y exportar resultados. Sin esto, el sistema captura datos pero no ofrece valor analítico.

## Scope

### In Scope
- Página de reportes con formulario de filtros (cliente, servicio, fecha desde, fecha hasta)
- Reporte consolidado: promedios de importancia y satisfacción por aspecto y dimensión, más brecha (importancia - satisfacción)
- Reporte de tendencias: evolución de indicadores en el tiempo, comparando periodos
- Gráfico de barras por aspecto/dimensión (Chart.js)
- Gráfico de líneas de tendencia (Chart.js)
- Exportación a PDF con ReportLab (reporte completo con gráficos)
- Exportación a Excel con openpyxl (datos crudos)
- Enlace en sidebar a Reportes

### Out of Scope
- Radar chart (diferido)
- Envío automático de reportes por email
- Predicciones o analytics avanzados

## Capabilities

### New Capabilities
- `reportes-estadisticos`: Reporte consolidado con filtros, promedios por aspecto/dimensión, brecha, gráficos de barras y tendencias
- `exportacion-pdf-excel`: Exportación de resultados a PDF (ReportLab) y Excel (openpyxl)

### Modified Capabilities
- None

## Approach

Nuevo blueprint Flask `reportes` (patrón `clientes.py`/`encuestas.py`). Tres rutas: `GET /reportes` (filtros + consolidado), `GET /reportes/tendencias` (evolución temporal), y `POST /reportes/exportar?formato=pdf|xlsx`. Consultas SQLAlchemy con `func.avg` agrupando por aspecto/dimensión para el consolidado, y por periodo para tendencias. Chart.js en plantillas Jinja2. Exportación PDF con `reportlab.platypus.SimpleDocTemplate` + tabla y gráfico estático; exportación Excel con `openpyxl.Workbook` + datos planos.

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `app/routes/reportes.py` | New | Blueprint con rutas de reportes |
| `app/templates/reportes/` | New | 2-3 plantillas (consolidado, tendencias) |
| `app/templates/base.html` | Modified | Sidebar link a Reportes |
| `app/helpers.py` | Modified | Nuevas funciones de agregación y exportación |
| `app/__init__.py` | Modified | Registro del blueprint |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Chart.js no se renderiza en PDF | Medium | PDF exporta tabla + descripción, no imágenes de Chart.js |
| Consultas lentas con muchos datos | Low | Data volumne baja (~5-10 usuarios, SQLite local es suficiente) |
| openpyxl no instalado | Low | Ya en stack según config.yaml |

## Rollback Plan

Revertir cambios en `app/__init__.py` (quitar registro del blueprint) y `app/templates/base.html` (quitar link). Eliminar `app/routes/reportes.py` y `app/templates/reportes/`. Revertir cambios en `app/helpers.py`.

## Dependencies

- Flask blueprint registration pattern (established in clientes, encuestas)
- Chart.js (already in base.html via CDN)

## Success Criteria

- [ ] RF#9: Reporte consolidado muestra promedios correctos filtrando por cliente, servicio y rango de fechas
- [ ] RF#10: Reporte de tendencias muestra evolución correcta comparando periodos
- [ ] RF#14: PDF descargable contiene datos del reporte; Excel descargable contiene datos crudos
- [ ] Sidebar muestra enlace "Reportes" funcional
