# Data Models Specification

**Purpose.** 8 SQLAlchemy models, relationships, and DB initialization.

**Model Definitions.** MUST define: Cliente, Dimension, Aspecto, Servicio, Encuesta, Respuesta, RespuestaCualitativa, Usuario. ALL models MUST include `created_at` (DateTime, default=utcnow) and `updated_at` (DateTime, default=utcnow, onupdate=utcnow). GIVEN configured app / WHEN `db.create_all()` executes / THEN all 8 tables exist in SQLite.

#### Scenario: Timestamps on new record

- GIVEN new Cliente created / WHEN saved to DB / THEN `created_at` and `updated_at` are non-null, close to current time.

#### Scenario: Timestamp on update

- GIVEN existing Cliente / WHEN nombre changed and saved / THEN `updated_at` changes, `created_at` stays original.

**Fields.** Cliente: `id`, `codigo_revop`, `nombre`, `tipo`, `institucion`, `telefono`, `correo`, `direccion`, `activo` + `created_at`, `updated_at`.
Dimension: `id`, `nombre` + `created_at`, `updated_at`.
Aspecto: `id`, `nombre`, `dimension_id` FK, `activo` + `created_at`, `updated_at`.
Servicio: `id`, `nombre`, `descripcion` + `created_at`, `updated_at`.
Encuesta: `id`, `fecha`, `servicio_id` FK, `cliente_id` FK, `estado` + `created_at`, `updated_at`.
Respuesta: `id`, `encuesta_id` FK, `aspecto_id` FK, `puntaje` (1-5) + `created_at`, `updated_at`.
RespuestaCualitativa: `id`, `encuesta_id` FK, `comentario` (text) + `created_at`, `updated_at`.
Usuario: `id`, `username` (unique), `password_hash`, `rol` + `created_at`, `updated_at`.

#### Scenario: Existing data migration

- GIVEN existing rows in `clientes` / WHEN migration adds `created_at`/`updated_at` / THEN existing rows get `created_at = NOW`, `updated_at = NOW` (server_default).

**Relationships.** Servicio→Encuesta: one-to-many, delete cascade. Dimension→Aspecto: one-to-many, delete cascade. Encuesta→Respuesta: one-to-many, delete cascade. GIVEN Servicio with Encuestas / WHEN Servicio deleted / THEN all Encuestas cascade-deleted.

**Usuario Auth.** MUST extend `UserMixin`, support `check_password()`. GIVEN user with hashed password / WHEN `check_password("secret123")` called / THEN returns True for correct, False for wrong.

**DB Init.** Factory MUST call `db.init_app(app)`, create tables at startup. GIVEN app fully configured / WHEN `create_app()` finishes / THEN `instance/sigesat.db` exists.
