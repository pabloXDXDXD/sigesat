# Tasks: Migrar Base de Datos a v4

## Review Workload Forecast

| Field | Value |
|-------|-------|
| Estimated changed lines | 900-1200 (models ~200, migration ~400, routes ~150, templates ~100, forms/helpers/utils/cli ~200, tests ~200) |
| 400-line budget risk | High |
| Chained PRs recommended | Yes |
| Suggested split | PR 1 (Foundation: models + migration) -> PR 2 (Core: routes + forms + helpers + utils) -> PR 3 (UI + Tests: templates + CLI + test updates) |
| Delivery strategy | ask-on-risk |
| Chain strategy | stacked-to-main |

Decision needed before apply: Yes
Chained PRs recommended: Yes
Chain strategy: stacked-to-main
400-line budget risk: High

### Suggested Work Units

| Unit | Goal | Likely PR | Notes |
|------|------|-----------|-------|
| 1 | Models rewrite + Alembic migration (schema + data) | PR 1 | Base branch; includes migration upgrade/downgrade; verifiable via `alembic upgrade head` |
| 2 | Routes, forms, helpers, report utils adapted to v4 models | PR 2 | Depends on PR 1; verifiable via route smoke tests |
| 3 | Templates dynamic rendering + CLI seed + test fixture updates | PR 3 | Depends on PR 2; verifiable via e2e capture flow |

## Phase 1: Foundation - Models + Migration

- [ ] 1.1 Rewrite `app/models.py`: Replace `Dimension`, `Aspecto` (old), `Respuesta`, `RespuestaCualitativa` (old) with `Pregunta`, `Cualitativa`, `Cuantitativa`, `Opcion`, `Categoria`, `Aspecto` (new), `RespuestaAspecto`, `RespuestaCualitativa` (new) using joined-table inheritance
- [ ] 1.2 Update `Cliente` model: Change PK from `id` (Integer) to `cod_revop` (Text); update `Encuesta` FK reference from `cliente_id` to `cod_revop`
- [ ] 1.3 Update `Encuesta` relationships: Add `preguntas`, `respuestas_aspecto`, `respuestas_cualitativas` relationships; remove old `dimensiones`, `respuestas` relationships
- [ ] 1.4 Create `migrations/versions/migrate_to_v4.py`: Phase 1 DDL - create 8 new tables (`pregunta`, `cualitativa`, `cuantitativa`, `opcion`, `categoria`, `aspecto`, `respuesta_aspecto`, `respuesta_cualitativa`) with FKs, CHECK constraints, UNIQUE constraints, and indexes
- [ ] 1.5 Create migration Phase 2: Migrate structural data - `Dimension` -> `Categoria`, old `Aspecto` -> new `Aspecto`, seed default `Pregunta` + `Opcion` per existing encuesta
- [ ] 1.6 Create migration Phase 3: Migrate response data - `Respuesta` -> `RespuestaAspecto` (1:1), old `RespuestaCualitativa` -> new `RespuestaCualitativa` (split rows by text match), log warning for `sugerencias`
- [ ] 1.7 Create migration Phase 4: Cliente PK change via `batch_alter_table` - recreate `clientes` with `cod_revop` PK, update `encuestas` FK
- [ ] 1.8 Create migration Phase 5: Create backup tables, drop old tables (`respuestas_cualitativas`, `respuestas`, `aspectos`, `dimensiones`)
- [ ] 1.9 Write migration `downgrade()`: Reverse all 5 phases - restore old tables from backups, drop new tables, restore `Cliente` PK to `id`

## Phase 2: Core Implementation - Routes + Forms + Helpers + Utils

- [ ] 2.1 Update `app/forms.py`: Remove `RespuestaCualitativaForm`; update `EncuestaForm` to use `cod_revop` for cliente SelectField choices
- [ ] 2.2 Rewrite `app/routes/captura.py` GET: Replace `Dimension.query.all()` with `Pregunta.query.filter_by(id_encuesta=id)`, load `Categoria->Aspecto` for cuantitativas and `Opcion` for cualitativas
- [ ] 2.3 Rewrite `app/routes/captura.py` POST: Read `request.form.get(f'pregunta_{id_pregunta}')` for cualitativas, `importancia_{id_aspecto}`/`satisfaccion_{id_aspecto}` for cuantitativas; save to `RespuestaAspecto` and `RespuestaCualitativa` with upsert logic
- [ ] 2.4 Update `app/routes/encuestas.py`: Change imports to v4 models; update `listar()` to filter by `cod_revop`; update `detalle()` to load `Pregunta` hierarchy and responses from new tables
- [ ] 2.5 Update `app/helpers.py`: Rewrite `calcular_promedios()` to query `RespuestaAspecto` joined with `Aspecto->Categoria`; return same dict shape (total, categorias, aspectos)
- [ ] 2.6 Update `app/utils/reportes.py`: Rewrite `get_datos_consolidados()` joins (`RespuestaAspecto->Aspecto->Categoria`); update `get_datos_tendencias()` same way; update `generar_excel()` to use `Encuesta.cod_revop`

## Phase 3: UI Wiring + CLI + Testing

- [ ] 3.1 Update `app/templates/encuestas/capturar.html`: Render dynamic question list - cuantitativas as table (categoria->aspecto rows with 1-5 inputs), cualitativas as `<select>` from `Opcion`, textarea for sugerencias (no options)
- [ ] 3.2 Update `app/templates/encuestas/detalle.html`: Display responses from `RespuestaAspecto` (averages per categoria/aspecto) and `RespuestaCualitativa` (one row per question with option text)
- [ ] 3.3 Update `app/cli.py`: Add `seed-questions` CLI command (`flask seed-questions --encuesta-id <id>`) that creates 7 preguntas (1 cuantitativa + 6 cualitativas) with full option/aspecto structure; update existing `seed_command` to use v4 models
- [ ] 3.4 Update `tests/conftest.py`: Fix fixtures to use `cod_revop` for Cliente, create v4 model fixtures (Pregunta, Opcion, Categoria, Aspecto, RespuestaAspecto, RespuestaCualitativa)
- [ ] 3.5 Update `tests/test_e2e.py` / `tests/test_e2e_completo.py`: Fix capture flow selectors for dynamic `<select>` elements; update assertions for new response table structure
- [ ] 3.6 Update `tests/test_cli.py`: Add test for `seed-questions` command - verify 7 preguntas created with correct option/aspecto counts
- [ ] 3.7 Run `alembic upgrade head` on copy of production DB; verify all 12 tables exist, data preserved, no FK violations
- [ ] 3.8 Run `alembic downgrade -1` on upgraded DB; verify v3 schema restored, backup tables cleaned up
