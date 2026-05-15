# Design: Reportes — Reportes Estadísticos y Exportación

## Technical Approach

Nuevo blueprint `reportes` siguiendo el patrón establecido en `clientes.py`/`encuestas.py`. Tres capas: rutas Flask en `routes/reportes.py`, lógica de agregación y exportación en `utils/reportes.py` (separado de `helpers.py` que es por-encuesta), y template con Chart.js en `templates/reportes/reportes.html`. Los datos viajan como JSON desde endpoints dedicados (`/reportes/datos`, `/reportes/tendencias/datos`) que Chart.js consume directamente. Exportaciones PDF/Excel como GET directos (sin CSRF ni forms).

## Architecture Decisions

| Decisión | Opciones | Tradeoff | Decisión |
|----------|----------|----------|----------|
| ¿Dónde poner queries agregadas? | `helpers.py` vs `utils/reportes.py` | helpers.py es per-encuesta; mezclar agregaciones rompe cohesión | `utils/reportes.py` separado |
| ¿Ruta única con query param vs endpoints separados para exportar? | `POST /reportes/exportar?formato=` vs `GET /reportes/exportar/{formato}` | POST es más REST pero GET simplifica los botones de descarga (href directo) | GET por simplicidad |
| ¿Renderizar gráficos en PDF? | ReportLab native vs captura PNG de Chart.js | Chart.js en PDF requiere headless browser; ReportLab nativo es más confiable | Tabla + descripción en PDF, sin gráficos |

## Data Flow

```
Usuario → /reportes (GET)
           ├── Renderiza template con filtros (clientes, servicios activos)
           │
Usuario → selecciona filtros → JS fetch(/reportes/datos?cliente_id=X&servicio_id=Y&desde=...&hasta=...)
           └── reportes.py → utils/reportes.get_datos_consolidados()
                              ├── func.avg(Respuesta.cal_importancia) GROUP BY Dimension
                              ├── func.avg(Respuesta.cal_satisfaccion) GROUP BY Dimension
                              └── JSON: {dimensiones: [...], totales: {importancia, satisfaccion, brecha}}

Usuario → JS fetch(/reportes/tendencias/datos?servicio_id=X&meses=12)
           └── reportes.py → utils/reportes.get_datos_tendencias()
                              ├── func.avg GROUP BY strftime('%Y-%m', Encuesta.fecha_aplicacion)
                              └── JSON: [{periodo, importancia, satisfaccion}, ...]

Usuario → clic Exportar PDF → GET /reportes/exportar/pdf?filtros...
           └── reportes.py → utils/reportes.generar_pdf(data)
                              ├── ReportLab SimpleDocTemplate
                              └── Response(content_type='application/pdf')

Usuario → clic Exportar Excel → GET /reportes/exportar/excel?filtros...
           └── reportes.py → utils/reportes.generar_excel(data)
                              ├── openpyxl Workbook
                              └── Response(content_type='application/vnd.openxmlformats')
```

## File Changes

| File | Acción | Descripción |
|------|--------|-------------|
| `app/routes/reportes.py` | Create | Blueprint `reportes_bp` con 5 rutas GET |
| `app/utils/reportes.py` | Create | 4 funciones: consultas agregadas + generación PDF/Excel |
| `app/templates/reportes/reportes.html` | Create | Template con filtros, Chart.js bar + line, summary cards, botones export |
| `app/__init__.py` | Modify | Registrar `reportes_bp` al final de `create_app()` |
| `app/templates/base.html` | Modify | Cambiar `href="#"` → `url_for('reportes.reportes')` en sidebar |
| `app/static/js/main.js` | Modify | Agregar funciones `cargarReportes(filtros)` y `cargarTendencias(filtros)` con fetch + Chart.js |

## Interfaces / Contracts

### JSON Endpoint: `GET /reportes/datos`

```json
{
  "totales": {"promedio_importancia": 4.2, "promedio_satisfaccion": 3.8, "brecha": 0.4},
  "dimensiones": [
    {"nombre": "Relacion con el Cliente", "promedio_importancia": 4.5, "promedio_satisfaccion": 3.9, "brecha": 0.6},
    {"nombre": "Cumplimiento del Contrato", "promedio_importancia": 4.0, "promedio_satisfaccion": 3.7, "brecha": 0.3}
  ]
}
```

### JSON Endpoint: `GET /reportes/tendencias/datos`

```json
[
  {"periodo": "2025-01", "importancia": 4.1, "satisfaccion": 3.6},
  {"periodo": "2025-02", "importancia": 4.3, "satisfaccion": 3.8}
]
```

### SQL Queries (SQLAlchemy)

```python
# Consolidado por dimensión
db.session.query(
    Dimension.nombre,
    func.avg(Respuesta.cal_importancia).label('promedio_importancia'),
    func.avg(Respuesta.cal_satisfaccion).label('promedio_satisfaccion')
).select_from(Respuesta)\
 .join(Aspecto).join(Dimension)\
 .join(Encuesta)\
 .filter(Encuesta.estado == 'completada')\
 .filter(Encuesta.fecha_aplicacion.between(desde, hasta))\
 .filter(Encuesta.cliente_id == cliente_id)  # opcional\
 .filter(Encuesta.servicio_id == servicio_id)  # opcional\
 .group_by(Dimension.id, Dimension.nombre)
```

## Testing Strategy

| Capa | Qué probar | Cómo |
|------|-----------|------|
| Unit | `get_datos_consolidados` con datos mock | Assert promedios calculados correctamente |
| Unit | `generar_pdf` y `generar_excel` | Assert archivo generado no vacío, content-type |
| Integration | Endpoints JSON responden 200 con JSON válido | pytest + test client |
| Manual | PDF/Excel descargables se abren correctamente | Visual |

## Migration / Rollout

No requiere migración. ReportLab (4.0.8) y openpyxl (3.1.2) ya están en `requirements.txt`. Solo registrar blueprint y crear archivos.

## Open Questions

- [ ] Ninguna — alcance y diseño están claros
