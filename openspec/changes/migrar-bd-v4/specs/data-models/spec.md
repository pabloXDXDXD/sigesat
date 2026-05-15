# Data Models v4 — Specification

**Purpose.** Update the `data-models` spec from v3 (8 flat tables) to v4 (10 tables with IS-A hierarchy). This spec MODIFIES `openspec/specs/data-models/spec.md`.

## Model Definitions (v4)

MUST define 10 SQLAlchemy models: `Usuario`, `Cliente`, `Servicio`, `Encuesta`, `Pregunta`, `Cualitativa`, `Cuantitativa`, `Opcion`, `Categoria`, `Aspecto`, `RespuestaAspecto`, `RespuestaCualitativa`.

### Usuario (unchanged from v3)

`__tablename__ = 'usuarios'`: `id`, `username` (unique), `password_hash`, `rol`, `created_at`, `updated_at`. MUST extend `UserMixin`, support `check_password()`.

### Cliente (PK change: id → cod_revop)

`__tablename__ = 'clientes'`: `cod_revop` (Text PK), `nombre`, `tipo`, `institucion`, `telefono`, `correo`, `direccion`, `activo`, `created_at`, `updated_at`.

**BREAKING CHANGE:** Primary key changes from `id` (Integer) to `cod_revop` (Text). All FK references from `Encuesta` MUST use `cod_revop` instead of `id`.

#### Scenario: Existing data migration

- GIVEN existing clientes with auto-increment IDs / WHEN migration runs / THEN `cod_revop` is populated from existing `codigo_revop` column, PK constraint applied.

### Servicio (unchanged from v3)

`__tablename__ = 'servicios'`: `id_servicio` (Integer PK), `nombre`, `descripcion`, `created_at`, `updated_at`.

### Encuesta (FK change: cliente_id → cod_revop)

`__tablename__ = 'encuestas'`: `id_encuesta` (Integer PK), `fecha` (Date), `estado` (CHECK IN ('pendiente', 'completada', 'anulada')), `cod_revop` (FK → `cliente.cod_revop`), `id_servicio` (FK → `servicio.id_servicio`), `created_at`, `updated_at`.

**Relationships:**
- `Encuesta.preguntas` → `Pregunta`: one-to-many, cascade delete.
- `Encuesta.respuestas_aspecto` → `RespuestaAspecto`: one-to-many, cascade delete.
- `Encuesta.respuestas_cualitativas` → `RespuestaCualitativa`: one-to-many, cascade delete.

### Pregunta (polymorphic base)

`__tablename__ = 'pregunta'`: `id_pregunta` (Integer PK), `texto` (Text), `tipo` (String, discriminator), `id_encuesta` (FK → `encuestas.id_encuesta`).

SQLAlchemy: `polymorphic_on='tipo'`, `polymorphic_identity` set in subclasses.

### Cualitativa (joined inheritance)

`__tablename__ = 'cualitativa'`: `id_pregunta` (PK, FK → `pregunta.id_pregunta`).

SQLAlchemy: `polymorphic_identity='cualitativa'`.
Relationship: `cualitativa.opciones` → `Opcion`: one-to-many.

### Cuantitativa (joined inheritance)

`__tablename__ = 'cuantitativa'`: `id_pregunta` (PK, FK → `pregunta.id_pregunta`).

SQLAlchemy: `polymorphic_identity='cuantitativa'`.
Relationship: `cuantitativa.categorias` → `Categoria`: one-to-many.

### Opcion

`__tablename__ = 'opcion'`: `id_opcion` (Integer PK), `texto_opcion` (Text), `id_pregunta` (FK → `cualitativa.id_pregunta`).

Relationship: `opcion.pregunta` → `Cualitativa`: many-to-one.

### Categoria

`__tablename__ = 'categoria'`: `id_categoria` (Integer PK), `nombre` (String), `id_pregunta` (FK → `cuantitativa.id_pregunta`).

Relationship: `categoria.aspectos` → `Aspecto`: one-to-many, cascade delete.

### Aspecto (v4 — replaces old Aspecto)

`__tablename__ = 'aspecto'`: `id_aspecto` (Integer PK), `nombre` (String), `id_categoria` (FK → `categoria.id_categoria`).

**BREAKING CHANGE:** Old `Aspecto` had `dimension_id` FK. New `Aspecto` has `id_categoria` FK. The old `Dimension` table is dropped.

### RespuestaAspecto

`__tablename__ = 'respuesta_aspecto'`: `id_respuesta` (Integer PK), `id_encuesta` (FK → `encuestas.id_encuesta`), `id_aspecto` (FK → `aspecto.id_aspecto`), `importancia` (Integer, 1-5), `satisfaccion` (Integer, 1-5). `UNIQUE(id_encuesta, id_aspecto)`.

### RespuestaCualitativa (v4 — replaces old RespuestaCualitativa)

`__tablename__ = 'respuesta_cualitativa'`: `id_respuesta` (Integer PK), `id_encuesta` (FK → `encuestas.id_encuesta`), `id_pregunta` (FK → `cualitativa.id_pregunta`), `id_opcion` (FK → `opcion.id_opcion`). `UNIQUE(id_encuesta, id_pregunta)`.

**BREAKING CHANGE:** Old `RespuestaCualitativa` had 6 fixed columns (motivo_eleccion, satisfaccion_general, etc.). New version has 3 FK columns — one row per qualitative question answered.

## Dropped Models

The following v3 models MUST be removed:
- `Dimension` — replaced by `Categoria` (per-question scope)
- `Respuesta` — replaced by `RespuestaAspecto`
- `RespuestaCualitativa` (old) — replaced by `RespuestaCualitativa` (new, different schema)

## Indexes

MUST define indexes matching `SIGESAT_create_db_v4.sql`:
- `idx_encuesta_cliente` ON `encuesta(cod_revop)`
- `idx_encuesta_servicio` ON `encuesta(id_servicio)`
- `idx_pregunta_encuesta` ON `pregunta(id_encuesta)`
- `idx_opcion_pregunta` ON `opcion(id_pregunta)`
- `idx_categoria_pregunta` ON `categoria(id_pregunta)`
- `idx_aspecto_categoria` ON `aspecto(id_categoria)`
- `idx_respuesta_encuesta` ON `respuesta_aspecto(id_encuesta)`
- `idx_resp_cual_encuesta` ON `respuesta_cualitativa(id_encuesta)`

## Timestamps

All models that represent mutable business data MUST include `created_at` and `updated_at` via `TimestampMixin`: `Encuesta`, `Cliente`, `Servicio`, `Usuario`. Structural tables (`Pregunta`, `Cualitativa`, `Cuantitativa`, `Opcion`, `Categoria`, `Aspecto`, `RespuestaAspecto`, `RespuestaCualitativa`) MAY omit timestamps for simplicity (they are created/destroyed with their parent encuesta).
