# Delta for Clientes CRUD

## ADDED Requirements

### Requirement: Ghost Button Styles for Icon Actions

The system MUST provide `.btn-ghost` and `.btn-ghost-danger` CSS classes for icon-only action buttons in the client list table.

`.btn-ghost` MUST render with transparent background, no border, subtle hover using `--accent` color, and icon-sized padding.
`.btn-ghost-danger` MUST inherit ghost styles but use `--error-bg` background and `--error` text color on hover.

#### Scenario: Ghost button renders correctly

- GIVEN a button with class `btn btn-sm btn-ghost`
- WHEN the page renders
- THEN the button shows transparent background, no border, and icon content visible

#### Scenario: Ghost button hover state

- GIVEN a ghost button is visible
- WHEN the user hovers over it
- THEN the background subtly changes to `--accent` color

#### Scenario: Ghost danger button hover state

- GIVEN a button with class `btn btn-sm btn-ghost btn-ghost-danger`
- WHEN the user hovers over it
- THEN the background changes to `--error-bg` and icon text to `--error` color

#### Scenario: Ghost buttons do not affect other .btn classes

- GIVEN other pages use standard `.btn` classes
- WHEN those pages render
- THEN no visual regressions occur — ghost styles are scoped and non-conflicting

## MODIFIED Requirements

### Requirement: Listar Clientes con Filtros

The system MUST list active clientes with pagination and filter by nombre, tipo, institucion and fecha de registro. The list page MUST display an inline search box with search icon, table columns for Nombre, Tipo, Institucion, and Acciones (icon-only edit/delete buttons). The cod_revop column MUST NOT be displayed.

(Previously: Listed clientes with pagination and filter fields — no specific UI layout requirements)

#### Scenario: Listado completo

- GIVEN existen clientes registrados
- WHEN el usuario accede a /clientes
- THEN el sistema muestra una tabla paginada con columnas Nombre, Tipo, Institucion, Acciones

#### Scenario: Filtrar por nombre

- GIVEN existen clientes con distintos nombres
- WHEN el usuario ingresa un término de búsqueda en el campo inline search
- THEN el sistema filtra mostrando solo coincidencias parciales en nombre, tipo o institucion

#### Scenario: Filtros combinados

- GIVEN existen clientes de varios tipos e instituciones
- WHEN el usuario ingresa un término que coincide con tipo e institucion
- THEN el sistema aplica el filtro concurrentemente

#### Scenario: Acciones icono-only

- GIVEN un cliente en la lista
- WHEN el usuario ve la columna Acciones
- THEN muestra botones icono-only para editar (lápiz) y eliminar (basurero) con estilos ghost

## REMOVED Requirements

(None — no behavioral requirements removed; cod_revop column was already removed from template)
