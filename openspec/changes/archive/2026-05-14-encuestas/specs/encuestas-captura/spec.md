# Encuestas — Captura

## Purpose

Captura de respuestas cuantitativas (calificaciones 1-5) y cualitativas por encuesta, con promedios automáticos.

## Requirements

### RQ-C01: Visualizar aspectos por dimensión

El sistema MUST exponer `GET /encuestas/<id>/capturar` mostrando todos los `Aspecto` activos agrupados por su `Dimension`, en una tabla editable de página única.

#### Scenario: Carga de aspectos activos

- GIVEN una encuesta con estado `pendiente`
- WHEN GET `/encuestas/1/capturar`
- THEN se muestran todos los aspectos activos agrupados por dimensión
- AND cada fila tiene inputs numéricos (1-5) para importancia y satisfacción

#### Scenario: Encuesta no existe

- GIVEN un id de encuesta inexistente
- WHEN GET `/encuestas/999/capturar`
- THEN retorna 404

### RQ-C02: Guardar respuestas cuantitativas

El sistema MUST aceptar `POST /encuestas/<id>/capturar` con calificaciones 1-5 para cada aspecto. MUST respetar el `UniqueConstraint(encuesta_id, aspecto_id)`: si ya existe, la actualiza (upsert). Cada calificación MUST estar en rango [1,5].

#### Scenario: Guardado exitoso

- GIVEN una encuesta pendiente con 6 aspectos activos
- WHEN POST `/encuestas/1/capturar` con 12 pares (importancia + satisfacción) válidos
- THEN se crean o actualizan 6 registros `Respuesta`
- AND se muestran los promedios actualizados

#### Scenario: Calificación fuera de rango

- GIVEN una encuesta pendiente
- WHEN POST `/encuestas/1/capturar` con cal_importancia=6
- THEN el formulario re-renderiza con error
- AND NO se persisten los datos inválidos

### RQ-C03: Guardar respuestas cualitativas

El sistema MUST guardar en `RespuestaCualitativa` (relación 1:1 con Encuesta) los 6 campos: motivo_eleccion, satisfaccion_general, comparacion, intencion_recompra, recomendacion, sugerencias. Si ya existe, la actualiza.

#### Scenario: Cualitativas opcionales

- GIVEN una encuesta pendiente
- WHEN POST `/encuestas/1/capturar` con campos cualitativos vacíos y cuantitativos válidos
- THEN las cuantitativas se guardan
- AND NO se crea `RespuestaCualitativa`

#### Scenario: Cualitativas con datos

- GIVEN una encuesta pendiente
- WHEN POST `/encuestas/1/capturar` con los 6 campos cualitativos completos
- THEN se crea/actualiza `RespuestaCualitativa` con los valores enviados

### RQ-C04: Calcular promedios automáticos

El sistema MUST calcular y mostrar: promedio por aspecto (promedio de cal_importancia y cal_satisfaccion), promedio por dimensión (promedio de todos los aspectos de esa dimensión), y promedio total de la encuesta (promedio de todas las respuestas). Los cálculos MUST hacerse al cargar la vista POST-guardado.

#### Scenario: Visualización de promedios

- GIVEN una encuesta con 3 aspectos en Dimensión A (respuestas guardadas)
- WHEN GET `/encuestas/1/capturar`
- THEN cada fila muestra su promedio aspecto
- AND la sección Dimensión A muestra su promedio dimensional
- AND el pie de página muestra el promedio total de la encuesta

### RQ-C05: Transición a completada

El sistema MUST cambiar estado a `completada` cuando POST incluye TODOS los aspectos activos con calificaciones válidas.

#### Scenario: Estado cambia a completada

- GIVEN una encuesta con 6 aspectos activos
- WHEN POST `/encuestas/1/capturar` con los 6 aspectos calificados
- THEN `encuesta.estado` cambia a `completada`
- AND flash message informa "Encuesta completada"

#### Scenario: Estado sigue pendiente si faltan aspectos

- GIVEN una encuesta con 6 aspectos activos
- WHEN POST `/encuestas/1/capturar` con solo 4 aspectos calificados
- THEN `encuesta.estado` sigue siendo `pendiente`

### RQ-C06: Protección de rutas

Todas las rutas de captura MUST requerir autenticación.

#### Scenario: Redirección a login

- GIVEN un usuario NO autenticado
- WHEN GET `/encuestas/1/capturar`
- THEN redirige a `/login?next=/encuestas/1/capturar`
