# Reportes Estadísticos Specification

## Purpose

Reporte consolidado con filtros, promedios por aspecto/dimensión, brecha, y gráficos de tendencia usando Chart.js. Cubre RF#9 y RF#10.

## Requirements

### RQ-R01: Filtros de consulta

El sistema MUST mostrar formulario con filtros: cliente (select), servicio (select), fecha_desde, fecha_hasta. Los selects MUST cargar opciones desde la BD.

#### Scenario: Carga de filtros

- GIVEN clientes y servicios registrados
- WHEN GET `/reportes`
- THEN los selects de cliente y servicio están poblados
- AND hay inputs de fecha y botón "Generar reporte"

### RQ-R02: Reporte consolidado (RF#9)

El sistema MUST calcular promedios de importancia y satisfacción por aspecto y dimensión más la brecha (importancia − satisfacción). MUST filtrar por cliente, servicio y/o rango de fechas si se especifican.

#### Scenario: Sin filtros

- GIVEN 5 encuestas completadas con respuestas
- WHEN POST `/reportes` sin filtros
- THEN tabla muestra promedios por aspecto, subtotales por dimensión, y brecha

#### Scenario: Filtrado por cliente

- GIVEN encuestas de Cliente A y Cliente B
- WHEN POST `/reportes` filtrando solo Cliente A
- THEN los promedios solo incluyen encuestas de Cliente A

#### Scenario: Sin resultados

- GIVEN ningún dato en el período seleccionado
- WHEN POST `/reportes` con filtros sin coincidencia
- THEN muestra mensaje "No hay datos para los filtros seleccionados"

### RQ-R03: Gráfico de barras

El sistema MUST renderizar un gráfico de barras (Chart.js) con importancia y satisfacción agrupadas por aspecto.

#### Scenario: Barras con datos

- GIVEN reporte consolidado generado con resultados
- WHEN la página carga
- THEN Chart.js muestra barras agrupadas (importancia vs satisfacción) por aspecto

#### Scenario: Sin datos para gráfico

- GIVEN reporte sin resultados
- WHEN la página carga
- THEN el contenedor del gráfico muestra "No hay datos suficientes"

### RQ-R04: Tendencias (RF#10)

El sistema MUST mostrar un gráfico de líneas (Chart.js) con evolución de satisfacción e importancia por período mensual.

#### Scenario: Línea de tendencia

- GIVEN encuestas en 3 meses distintos
- WHEN GET `/reportes/tendencias`
- THEN Chart.js muestra líneas de satisfacción e importancia por mes en eje X

#### Scenario: Período insuficiente

- GIVEN solo un mes con datos
- WHEN GET `/reportes/tendencias`
- THEN muestra "Se necesitan al menos 2 períodos para mostrar tendencias"

### RQ-R05: Comparación de periodos

El sistema SHOULD permitir seleccionar dos periodos para comparar promedios lado a lado.

#### Scenario: Comparación exitosa

- GIVEN datos en Periodo A y Periodo B
- WHEN POST `/reportes/tendencias` con dos periodos seleccionados
- THEN muestra tabla comparativa con promedios de cada periodo
- AND gráfico muestra ambas series superpuestas

### RQ-R06: Protección de rutas

Todas las rutas de reportes MUST requerir autenticación.

#### Scenario: Redirección a login

- GIVEN usuario NO autenticado
- WHEN GET `/reportes`
- THEN redirige a `/login?next=/reportes`
