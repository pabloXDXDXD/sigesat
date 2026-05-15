# Encuestas — Gestión

## Purpose

Creación de encuestas de satisfacción y listado paginado con filtros combinados.

## Requirements

### RQ-G01: Crear encuesta

El sistema MUST exponer `GET /encuestas/nueva` (formulario) y `POST /encuestas/nueva` (creación). El formulario MUST ofrecer `<select>` con clientes activos y servicios disponibles. La fecha MUST ser seleccionable con datepicker. El estado inicial MUST ser `pendiente`. Tras crear, MUST redirigir al listado con mensaje flash de éxito.

#### Scenario: Creación exitosa

- GIVEN un usuario autenticado
- WHEN POST a `/encuestas/nueva` con cliente_id, servicio_id y fecha_aplicacion válidos
- THEN se crea un registro `Encuesta` con estado `pendiente`
- AND redirige a `/encuestas` con flash `success`

#### Scenario: Campos obligatorios faltantes

- GIVEN un usuario autenticado
- WHEN POST a `/encuestas/nueva` sin cliente_id o sin servicio_id
- THEN el formulario SHOW re-renderiza con errores de validación
- AND NO se persiste ninguna encuesta

### RQ-G02: Listar encuestas

El sistema MUST exponer `GET /encuestas` con listado paginado ordenado por `fecha_aplicacion DESC`. MUST soportar filtros por cliente (`?cliente=`), servicio (`?servicio=`) y estado (`?estado=`), combinables entre sí. Cada fila MUST mostrar: cliente, servicio, fecha, estado, y un enlace a captura.

#### Scenario: Listado sin filtros

- GIVEN existen 15 encuestas con distintas fechas
- WHEN GET `/encuestas`
- THEN se muestran las encuestas ordenadas por fecha DESC
- AND paginadas a 10 por página

#### Scenario: Filtros combinados

- GIVEN existen encuestas de distintos clientes, servicios y estados
- WHEN GET `/encuestas?cliente=1&estado=pendiente`
- THEN SOLO se muestran encuestas del cliente 1 con estado pendiente

#### Scenario: Filtro sin resultados

- GIVEN no hay encuestas que coincidan
- WHEN GET `/encuestas?estado=anulada`
- THEN se muestra mensaje "No se encontraron encuestas"
- AND la paginación NO muestra páginas

### RQ-G03: Protección de rutas

Todas las rutas de gestión MUST requerir autenticación via Flask-Login.

#### Scenario: Redirección a login

- GIVEN un usuario NO autenticado
- WHEN GET `/encuestas/nueva`
- THEN redirige a `/login?next=/encuestas/nueva`
