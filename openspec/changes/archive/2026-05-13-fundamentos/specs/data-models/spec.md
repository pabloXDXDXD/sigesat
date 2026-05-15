# Data Models Specification

**Purpose.** 8 SQLAlchemy models, relationships, and DB initialization.

**Model Definitions.** MUST define: Cliente, Dimension, Aspecto, Servicio, Encuesta, Respuesta, RespuestaCualitativa, Usuario. GIVEN configured app / WHEN `db.create_all()` executes / THEN all 8 tables exist in SQLite.

**Fields.** Cliente: `id`, `nombre`, `activo` (bool, default True). Dimension: `id`, `nombre`. Aspecto: `id`, `nombre`, `dimension_id` FK. Servicio: `id`, `nombre`. Encuesta: `id`, `fecha`, `servicio_id` FK, `cliente_id` FK. Respuesta: `id`, `encuesta_id` FK, `aspecto_id` FK, `puntaje` (1-5). RespuestaCualitativa: `id`, `encuesta_id` FK, `comentario` (text). Usuario: `id`, `username` (unique), `password_hash`, `rol` (default `'admin'`).

**Relationships.** Servicio→Encuesta: one-to-many, delete cascade. Dimension→Aspecto: one-to-many, delete cascade. Encuesta→Respuesta: one-to-many, delete cascade. GIVEN Servicio with Encuestas / WHEN Servicio deleted / THEN all Encuestas cascade-deleted.

**Usuario Auth.** MUST extend `UserMixin`, support `check_password()`. GIVEN user with hashed password / WHEN `check_password("secret123")` called / THEN returns True for correct, False for wrong.

**DB Init.** Factory MUST call `db.init_app(app)`, create tables at startup. GIVEN app fully configured / WHEN `create_app()` finishes / THEN `instance/sigesat.db` exists.
