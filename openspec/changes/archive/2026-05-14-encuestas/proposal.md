# Proposal: Encuestas — Gestión y Captura

## Intent

Implementar el core de SIGESAT: creación y listado de encuestas (RF#4, RF#5) y captura de respuestas cuantitativas y cualitativas con cálculo automático de promedios (RF#6, RF#7, RF#8). Los modelos (`Encuesta`, `Respuesta`, `RespuestaCualitativa`) ya existen del cambio `fundamentos`. Este cambio agrega las vistas, rutas, formularios, templates y lógica de negocio.

## Scope

### In Scope
- Formulario de creación de encuesta: seleccionar cliente + servicio + fecha, estado inicial "pendiente"
- Listado de encuestas ordenado por fecha, con filtros por cliente, servicio y estado
- Página de captura: tabla de aspectos agrupados por dimensión, inputs 1-5 para importancia y satisfacción
- Formulario de respuestas cualitativas (motivo elección, satisfacción general, comparación, recompra, recomendación, sugerencias)
- Cálculo automático de promedios por aspecto, dimensión y encuesta completa
- Transición de estado a "completada" al guardar todas las respuestas

### Out of Scope
- Reportes y exportaciones (próximo cambio)
- Análisis de tendencias (próximo cambio)
- PDF/Excel generation (próximo cambio)
- Configuración de aspectos/servicios (diferido)

## Capabilities

### New Capabilities
- `encuestas-gestion`: Creación de encuestas asociadas a cliente+servicio con fecha y estado, listado paginado con filtros combinados por cliente, servicio y estado
- `encuestas-captura`: Captura de calificaciones 1-5 por aspecto agrupado por dimensión, respuestas cualitativas, cálculo automático de promedios (aspecto, dimensión, encuesta) y cambio de estado a completada

### Modified Capabilities
None — no existing spec changes at requirement level. `base-layout` sidebar link changes are implementation-only.

## Approach

Dos blueprints nuevos en `app/routes/`:

**`encuestas.py` (gestión):**
- `GET /encuestas` — listado con filtros (cliente, servicio, estado)
- `GET/POST /encuestas/nueva` — crear encuesta, carga clientes activos y servicios como `<select>`
- `POST /encuestas/<id>/eliminar` — eliminar con integridad referencial

**`captura.py` (respuestas):**
- `GET/POST /encuestas/<id>/capturar` — tabla de Aspectos agrupados por Dimension, inputs 1-5 lado a lado (importancia + satisfacción), más formulario cualitativo al final
- Lógica de promedios en modelo o helper: avg por aspecto en Respuesta, avg por dimensión vía relación Aspecto→Dimension, avg global de la encuesta
- POST setea estado a "completada" si todas las respuestas tienen datos

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `app/routes/encuestas.py` | New | Blueprint `encuestas` — CRUD de encuestas |
| `app/routes/captura.py` | New | Blueprint `captura` — formulario de respuestas |
| `app/templates/encuestas/` | New | lista.html, formulario.html |
| `app/templates/captura/` | New | capturar.html (tabla + cualitativas) |
| `app/__init__.py` | Modified | Registrar blueprints `encuestas`, `captura` |
| `app/forms.py` | Modified | EncuestaForm, RespuestasForm, CualitativasForm |
| `app/templates/base.html` | Modified | Sidebar link Encuestas → ruta real |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Guardado parcial de respuestas (unas sí, otras no) | Medium | Formulario único que guarda todo en POST transaccional |
| Navegación pesada con ~12 aspectos | Low | Agrupar por dimensión con cabeceras visuales |

## Rollback Plan

Eliminar `openspec/changes/encuestas/`, remover blueprints de `__init__.py`, borrar `routes/encuestas.py`, `routes/captura.py`, templates y formularios de `forms.py`.

## Success Criteria

- [ ] Crear encuesta con cliente+servicio+fecha válidos redirige al listado con flash success
- [ ] Listado filtra correctamente por cliente, servicio y estado, combinables
- [ ] Página de captura muestra todos los aspectos agrupados por dimensión
- [ ] Guardar respuestas 1-5 persiste en DB y calcula promedios correctos
- [ ] Guardar respuestas cualitativas persiste en DB
- [ ] Al guardar todas las respuestas, estado cambia a "completada"
- [ ] Todas las rutas requieren login
