# Design: Encuestas — Gestión y Captura

## Technical Approach

Dos blueprints Flask siguiendo el patrón de `clientes.py`: `encuestas_bp` (gestión CRUD) y `captura_bp` (captura de respuestas). Ambos registrados en `create_app()`. Formularios WTForms con choices dinámicos para cliente/servicio. Templates Bootstrap 5.3 reusando `base.html`. Helper de promedios como función independiente en `app/helpers.py`.

## Architecture Decisions

| Option | Tradeoff | Decision |
|--------|----------|----------|
| Un solo blueprint vs dos | Uno es más simple; dos separan concerns captura vs gestión | Dos blueprints — siguen RF boundaries |
| WTForms QuerySelectField vs choices dinámicos | QuerySelectField requiere dependencia extra; choices en ruta es simple y project-consistent | Choices dinámicos en la ruta (consistente con codebase actual) |
| Helper de promedios en modelo vs función aparte | En modelo mezcla persistencia con cálculo; función aparte es testeable | `app/helpers.py` — función pura |
| Captura single-POST vs multi-POST | Multi-POST es más complejo con estado parcial; single-POST es transaccional | Single-POST — guarda todo junto, consistencia garantizada |

## Data Flow

```
[GET /encuestas] → encuestas_bp.listar() → filtra (cliente, servicio, estado) → render(listar.html)
[POST /encuestas/nueva] → EncuestaForm → db.session.add → redirect(listar)
[GET /encuestas/<id>/capturar] → captura_bp.capturar() → query Aspectos agrupados por Dimension → render(capturar.html)
[POST /encuestas/<id>/capturar] → valida Respuestas (1-5 c/aspecto) + RespuestaCualitativa → commit → estado="completada" → redirect(detalle)
[GET /encuestas/<id>] → encuestas_bp.detalle() → calcula promedios → render(detalle.html)
```

## File Changes

| File | Action | Description |
|------|--------|-------------|
| `app/routes/encuestas.py` | Create | Blueprint `encuestas_bp`: listar, nueva, detalle, eliminar |
| `app/routes/captura.py` | Create | Blueprint `captura_bp`: capturar (GET/POST) |
| `app/helpers.py` | Create | `calcular_promedios(encuesta)` — avg por aspecto, dimensión, total |
| `app/forms.py` | Modify | Add `EncuestaForm`, `RespuestaCualitativaForm` |
| `app/templates/encuestas/listar.html` | Create | Tabla con filtros, badges de estado, acciones |
| `app/templates/encuestas/nueva.html` | Create | Formulario crear encuesta |
| `app/templates/encuestas/capturar.html` | Create | Tabla de aspectos × dimension + cualitativas |
| `app/templates/encuestas/detalle.html` | Create | Detalle view-only con promedios |
| `app/templates/base.html` | Modify | Sidebar: `Encuestas` → `url_for('encuestas.listar')` |
| `app/__init__.py` | Modify | `register_blueprint(encuestas_bp)`, `register_blueprint(captura_bp)` |

## Interfaces / Contracts

```python
# app/helpers.py
def calcular_promedios(encuesta) -> dict:
    """Retorna {aspectos: [{id, nombre, avg_importancia, avg_satisfaccion}],
                dimensiones: [{nombre, avg_importancia, avg_satisfaccion}],
                total: {avg_importancia, avg_satisfaccion}}"""
```

```python
# app/forms.py — Campos select
choices_motivo = [('atencion', 'Atención'), ('precio', 'Precio'), ...]
choices_ranking = [('muy_bajo', 'Muy bajo'), ('bajo', 'Bajo'),
                   ('regular', 'Regular'), ('alto', 'Alto'), ('muy_alto', 'Muy alto')]
choices_sino = [('si', 'Sí'), ('no', 'No'), ('probablemente', 'Probablemente')]
```

```python
# Blueprint registration — order matters: captura_bp BEFORE encuestas_bp
# to avoid /<id>/capturar matching /<id> first
```

## State Transitions

```
pendiente ──[capturar POST con todas las respuestas]──→ completada
pendiente ──[POST /eliminar]──→ (borrado físico)
completada ──[POST /eliminar]──→ (borrado físico)
cualquier estado ──[POST /anular]──→ anulada  (futuro)
```

Regla: en `captura.py` POST, verificar que todas las `Respuesta` tienen cal_importancia y cal_satisfaccion → `encuesta.estado = 'completada'`.

## Testing Strategy

| Layer | What | How |
|-------|------|-----|
| Unit | `calcular_promedios()` | Datos conocidos, assert valores exactos |
| Integration | Crear encuesta, capturar respuestas | Flask test client, assert DB + redirect |
| Integration | Filtros listar | GET con args, assert resultados filtrados |
| Integration | Transición estado | POST capturar sin todas las respuestas → sigue pendiente; con todas → completada |

## Open Questions

- [ ] ¿Validar que cliente y servicio estén activos al crear encuesta? (propuesta: sí, filtrar `Cliente.activo == True`)
- [ ] ¿Mostrar capturar.html como formulario único o separar cuantitativo/cualitativo con tabs? (propuesta: único, sección cualitativa abajo)
- [ ] ¿Paginación en listar? Seguir patrón de clientes (15 por página)
