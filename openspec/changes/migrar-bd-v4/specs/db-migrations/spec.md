# DB Migrations v4 — Specification

**Purpose.** Define the Alembic migration strategy for transitioning from v3 schema (8 tables) to v4 schema (10 tables with IS-A hierarchy). This spec MODIFIES `openspec/specs/db-migrations/spec.md`.

## Migration Strategy

### Phase 1: Create new tables (no data loss)

The migration MUST create all new v4 tables BEFORE dropping any old tables. Order:
1. `pregunta` (with FK to `encuestas`)
2. `cualitativa` (FK to `pregunta`)
3. `cuantitativa` (FK to `pregunta`)
4. `opcion` (FK to `cualitativa`)
5. `categoria` (FK to `cuantitativa`)
6. `aspecto` (new, FK to `categoria`) — note: old `aspectos` table still exists at this point
7. `respuesta_aspecto` (FK to `encuestas`, `aspecto`)
8. `respuesta_cualitativa` (new, FK to `encuestas`, `cualitativa`, `opcion`)

#### Scenario: New tables created without errors

- GIVEN existing v3 DB with data / WHEN migration Phase 1 runs / THEN all 8 new tables exist, old tables untouched.

### Phase 2: Migrate structural data

MUST migrate `Dimension` → `Categoria` and old `Aspecto` → new `Aspecto`:
1. For each existing `Dimension`, create a `Categoria` linked to the Cuantitativa question (id_pregunta=1).
2. For each existing `Aspecto`, create a new `Aspecto` linked to the corresponding `Categoria`.
3. Create default `Pregunta` records (1 cuantitativa + 6 cualitativas) for each existing encuesta that doesn't have questions.
4. Create default `Opcion` records for each `Cualitativa` question.

**Mapping:**
| Old Dimension | New Categoria |
|---|---|
| 'Relación con el Cliente' | 'Relación con el Cliente' |
| 'Cumplimiento del Contrato' | 'Cumplimiento del Contrato' |
| 'Calidad Técnica del Servicio' | 'Calidad Técnica del Servicio' |

#### Scenario: Structural data migrated

- GIVEN 3 Dimensions and 12 Aspectos / WHEN Phase 2 runs / THEN 3 Categorias and 12 new Aspectos exist with correct FK chain.

### Phase 3: Migrate response data

MUST migrate response data:
1. `Respuesta` → `RespuestaAspecto`: 1:1 copy with column rename (`cal_importancia` → `importancia`, `cal_satisfaccion` → `satisfaccion`, `encuesta_id` → `id_encuesta`, `aspecto_id` → `id_aspecto`).
2. `RespuestaCualitativa` (old) → `RespuestaCualitativa` (new): Split each row into 5 rows (one per question with options), matching old text values to new `Opcion.texto_opcion`.

**Qualitative migration detail:**
For each old `RespuestaCualitativa` row:
- If `motivo_eleccion` = 'mejor_servicio' → create row with `id_pregunta` = pregunta "Motivo de elección", `id_opcion` = option "Mejor servicio"
- If `satisfaccion_general` = 'muy_satisfecho' → create row with `id_pregunta` = pregunta "Nivel general de satisfacción", `id_opcion` = option "Muy satisfecho"
- ... (repeat for all 5 mappable fields)
- `sugerencias` field: NOT migrated (no corresponding option in v4 schema) — log a warning.

#### Scenario: Quantitative responses preserved

- GIVEN 20 Respuesta records / WHEN Phase 3 runs / THEN 20 RespuestaAspecto records exist with identical values.

#### Scenario: Qualitative responses migrated

- GIVEN 5 RespuestaCualitativa v3 records / WHEN Phase 3 runs / THEN up to 25 RespuestaCualitativa v4 rows exist (5 per original record, one per mappable field).

### Phase 4: Update Cliente PK

MUST change `Cliente` primary key from `id` (Integer) to `cod_revop` (Text):
1. Add `cod_revop` column to `clientes` if not exists (populate from `codigo_revop`).
2. Drop FK constraints on `encuestas.cliente_id`.
3. Add `cod_revop` column to `encuestas` (populate from `clientes.codigo_revop` via JOIN).
4. Drop old `cliente_id` column from `encuestas`.
5. Rename `clientes.codigo_revop` to `cod_revop` (or keep as-is if already named correctly).
6. Set `cod_revop` as new PK for `clientes`.
7. Add FK `encuestas.cod_revop` → `clientes.cod_revop`.

**NOTE:** SQLite has limited ALTER TABLE support. This MUST use batch mode (recreate table with new schema, copy data, drop old table).

#### Scenario: Cliente PK changed

- GIVEN clientes with `codigo_revop` values / WHEN Phase 4 runs / THEN `clientes` PK is `cod_revop`, `encuestas` references `cod_revop`.

### Phase 5: Drop old tables

MUST drop old tables in dependency order:
1. `respuestas_cualitativas` (old)
2. `respuestas`
3. `aspectos` (old)
4. `dimensiones`

#### Scenario: Old tables dropped

- GIVEN all data migrated / WHEN Phase 5 runs / THEN old tables no longer exist, v4 schema is complete.

## Alembic Implementation

### Migration file structure

The migration MUST be a SINGLE Alembic revision (not multiple) to ensure atomicity. Use `op.batch_alter_table` for SQLite-compatible operations. The migration file MUST include:
- `upgrade()`: Phases 1-5 as described above
- `downgrade()`: Reverse operations — recreate old tables, restore data from backup tables

### Backup tables

Before dropping any old table, MUST create a backup copy:
- `respuestas_cualitativas_backup`
- `respuestas_backup`
- `aspectos_backup`
- `dimensiones_backup`

These MUST be dropped in `downgrade()` after data is restored.

#### Scenario: Downgrade restores v3 schema

- GIVEN v4 schema with data / WHEN `alembic downgrade -1` runs / THEN v3 schema is restored with data from backup tables.

### Batch mode

All table modifications MUST use `op.batch_alter_table()` for SQLite compatibility. GIVEN SQLite backend / WHEN migration runs / THEN no "ALTER TABLE not supported" errors.

## Seed Data

MUST provide a separate seed function (CLI command or migration helper) that creates default questions/options for NEW encuestas created after migration. This seed MUST NOT run during migration (existing encuestas get their questions via Phase 2).

The seed MUST be callable as: `flask seed-questions --encuesta-id <id>`

#### Scenario: Seed for new encuesta

- GIVEN a new encuesta with no questions / WHEN seed command runs / THEN 7 preguntas (1 cuantitativa + 6 cualitativas) are created with correct structure.

## Indexes

MUST create all indexes defined in `SIGESAT_create_db_v4.sql` as part of the migration:
- `idx_encuesta_cliente`, `idx_encuesta_servicio`, `idx_pregunta_encuesta`, `idx_opcion_pregunta`, `idx_categoria_pregunta`, `idx_aspecto_categoria`, `idx_respuesta_encuesta`, `idx_resp_cual_encuesta`

## Rollback Requirements

The `downgrade()` function MUST:
1. Recreate old tables from backup copies
2. Restore `Respuesta` from `respuestas_backup`
3. Restore `RespuestaCualitativa` (old) from `respuestas_cualitativas_backup` — NOTE: qualitative data migrated to v4 format CANNOT be perfectly reversed (option selections → text values). The downgrade MUST restore from backup, not from v4 tables.
4. Drop all new v4 tables
5. Restore `Cliente` PK to `id` (Integer)
6. Drop backup tables
