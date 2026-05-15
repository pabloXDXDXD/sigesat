# Delta for Data Models

## MODIFIED Requirements

### Requirement: Model Definitions

MUST define Cliente, Dimension, Aspecto, Servicio, Encuesta, Respuesta, RespuestaCualitativa, Usuario. ALL models MUST now include `created_at` (DateTime, default=utcnow) and `updated_at` (DateTime, default=utcnow, onupdate=utcnow). (Previously: no timestamps.)

#### Scenario: Timestamps on new record

- GIVEN new Cliente created / WHEN saved to DB / THEN `created_at` and `updated_at` are non-null, close to current time.

#### Scenario: Timestamp on update

- GIVEN existing Cliente / WHEN nombre changed and saved / THEN `updated_at` changes, `created_at` stays original.

### Requirement: Fields

Cliente: `id`, `codigo_revop`, `nombre`, `tipo`, `institucion`, `telefono`, `correo`, `direccion`, `activo` + `created_at`, `updated_at`.
Dimension: `id`, `nombre` + `created_at`, `updated_at`.
Aspecto: `id`, `nombre`, `dimension_id` FK, `activo` + `created_at`, `updated_at`.
Servicio: `id`, `nombre`, `descripcion` + `created_at`, `updated_at`.
Encuesta: `id`, `fecha`, `servicio_id` FK, `cliente_id` FK, `estado` + `created_at`, `updated_at`.
Respuesta: `id`, `encuesta_id` FK, `aspecto_id` FK, `puntaje` (1-5) + `created_at`, `updated_at`.
RespuestaCualitativa: `id`, `encuesta_id` FK, `comentario` (text) + `created_at`, `updated_at`.
Usuario: `id`, `username` (unique), `password_hash`, `rol` + `created_at`, `updated_at`.

(Previously: none had timestamps.)

#### Scenario: Existing data migration

- GIVEN existing rows in `clientes` / WHEN migration adds `created_at`/`updated_at` / THEN existing rows get `created_at = NOW`, `updated_at = NOW` (server_default).

