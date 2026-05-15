# Proposal: Clientes — CRUD de Gestión de Clientes

## Intent

Implementar el CRUD completo de clientes (RF#1, RF#2, RF#3). El modelo `Cliente` ya existe en `app/models.py` con todos sus campos y relaciones. Este cambio agrega las vistas, rutas, formularios y templates que permiten al personal de Mercadotecnia gestionar el catálogo de clientes del sistema.

## Scope

### In Scope
- Listado de clientes con búsqueda/filtro por nombre, tipo e institución
- Formulario de registro de nuevo cliente
- Formulario de edición de cliente existente
- Eliminación con verificación de integridad referencial (bloquear si tiene encuestas)
- Flash messages para feedback de éxito/error
- Blueprint `clientes` con todas las rutas protegidas por `@login_required`
- Sidebar link de Clientes actualizado de `href="#"` a ruta real

### Out of Scope
- Exportación a Excel/PDF de clientes (futuro)
- Importación masiva (futuro)
- Módulo de administración

## Capabilities

### New Capabilities
- `clientes-crud`: CRUD completo de clientes — listar, crear, editar, eliminar con validación de integridad referencial, búsqueda y filtros por nombre, tipo e institución

### Modified Capabilities
None — no existing spec changes at the requirement level. `base-layout` sidebar link changes are implementation-only.

## Approach

Nuevo blueprint `clientes` en `app/routes/clientes.py` registrado en `create_app()`. Vistas:

- `GET /clientes` — listado con search form (filtros: nombre, tipo, institucion)
- `GET/POST /clientes/nuevo` — crear cliente
- `GET/POST /clientes/<id>/editar` — editar cliente
- `POST /clientes/<id>/eliminar` — eliminar con check: si `cliente.encuestas.count() > 0`, bloquea con flash error

Templates: `clientes/listar.html`, `clientes/formulario.html` (reusable para crear/editar). Formularios con Flask-WTF. Todos los campos del modelo Cliente expuestos excepto `id` y `activo` (toggle en listado). Validación de `codigo_revop` único.

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `app/routes/clientes.py` | New | Blueprint `clientes` con 4 rutas CRUD |
| `app/templates/clientes/listar.html` | New | Listado con tabla + filtros |
| `app/templates/clientes/formulario.html` | New | Formulario crear/editar |
| `app/__init__.py` | Modified | Registrar blueprint `clientes` |
| `app/templates/base.html` | Modified | Sidebar link Clientes → ruta real |
| `app/forms.py` | New | ClienteForm (Flask-WTF) |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| `codigo_revop` duplicado al editar sin excluirse a sí mismo | Low | Validar uniqueness con exclude del propio ID en edición |
| Eliminar cliente con encuestas (cascade config actual) | Low | Check manual antes de eliminar — cascade en modelo es irrelevante si bloqueamos |

## Rollback Plan

Eliminar `openspec/changes/clientes/` y revertir cambios: remover blueprint de `__init__.py`, restaurar `base.html`, borrar `routes/clientes.py`, `forms.py` y templates.

## Success Criteria

- [ ] Listado de clientes muestra todos los registros con filtros funcionales
- [ ] Crear cliente válido redirige al listado con flash success
- [ ] Editar cliente existente persiste cambios correctamente
- [ ] Eliminar cliente sin encuestas lo borra; con encuestas muestra flash error
- [ ] Campos `nombre`, `tipo`, `codigo_revop` son requeridos según el modelo
- [ ] Todas las rutas redirigen a login si no hay sesión activa
