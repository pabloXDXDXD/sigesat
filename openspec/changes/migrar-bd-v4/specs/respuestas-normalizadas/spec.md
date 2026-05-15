# Respuestas Normalizadas — Specification

**Purpose.** Define the normalized response tables that separate survey responses from question definitions, enabling historical tracking and option-based qualitative answers.

## Model Definitions

### RespuestaAspecto (quantitative responses)

MUST define: `id_respuesta` (Integer PK, autoincrement), `id_encuesta` (Integer FK → `encuestas.id_encuesta`, NOT NULL), `id_aspecto` (Integer FK → `aspecto.id_aspecto`, NOT NULL), `importancia` (Integer, CHECK BETWEEN 1 AND 5), `satisfaccion` (Integer, CHECK BETWEEN 1 AND 5). MUST have `UNIQUE(id_encuesta, id_aspecto)`. MUST have index on `id_encuesta`.

#### Scenario: Range validation

- GIVEN a new RespuestaAspecto / WHEN `importancia=6` / THEN DB raises CHECK constraint violation.

#### Scenario: Uniqueness per survey

- GIVEN RespuestaAspecto(encuesta_id=1, aspecto_id=1) exists / WHEN inserting another with same keys / THEN DB raises UNIQUE constraint violation.

### RespuestaCualitativa (qualitative responses — v4)

MUST define: `id_respuesta` (Integer PK, autoincrement), `id_encuesta` (Integer FK → `encuestas.id_encuesta`, NOT NULL), `id_pregunta` (Integer FK → `cualitativa.id_pregunta`, NOT NULL), `id_opcion` (Integer FK → `opcion.id_opcion`, NOT NULL). MUST have `UNIQUE(id_encuesta, id_pregunta)`. MUST have index on `id_encuesta`.

This replaces the old `RespuestaCualitativa` which had 6 fixed columns (motivo_eleccion, satisfaccion_general, etc.). In v4, each qualitative answer is ONE ROW linking encuesta + pregunta + opcion.

#### Scenario: One response per question per survey

- GIVEN RespuestaCualitativa(encuesta_id=1, id_pregunta=2) exists / WHEN inserting another for same encuesta+pregunta / THEN DB raises UNIQUE constraint violation.

#### Scenario: Option must exist

- GIVEN a RespuestaCualitativa / WHEN `id_opcion` references a non-existent option / THEN DB raises FK constraint violation.

## Relationships

- `Encuesta` → `RespuestaAspecto`: one-to-many, delete cascade.
- `Encuesta` → `RespuestaCualitativa`: one-to-many, delete cascade.
- `Aspecto` → `RespuestaAspecto`: one-to-many (no cascade — aspects are structural).
- `Cualitativa` → `RespuestaCualitativa`: one-to-many (no cascade — questions are structural).
- `Opcion` → `RespuestaCualitativa`: one-to-many (no cascade — options are structural).

## Migration from v3 Responses

### Quantitative migration

Old `Respuesta` (encuesta_id, aspecto_id, cal_importancia, cal_satisfaccion) MUST be migrated to `RespuestaAspecto` (id_encuesta, id_aspecto, importancia, satisfaccion). Column names change but data maps 1:1.

#### Scenario: Quantitative data preserved

- GIVEN 10 Respuesta records in v3 DB / WHEN migration runs / THEN 10 RespuestaAspecto records exist with identical values.

### Qualitative migration

Old `RespuestaCualitativa` (encuesta_id, motivo_eleccion, satisfaccion_general, comparacion, intencion_recompra, recomendacion, sugerencias) MUST be migrated to multiple `RespuestaCualitativa` rows (one per answered question). Each old column becomes a row with `id_pregunta` pointing to the corresponding cualitativa question and `id_opcion` pointing to the matching option text.

**Migration mapping:**
| Old column | New pregunta texto | Option matching |
|---|---|---|
| `motivo_eleccion` | 'Motivo de elección de la entidad' | Match `texto_opcion` by normalized value |
| `satisfaccion_general` | 'Nivel general de satisfacción' | Match `texto_opcion` by normalized value |
| `comparacion` | 'Comparación con expectativas' | Match `texto_opcion` by normalized value |
| `intencion_recompra` | 'Intención de recompra' | Match `texto_opcion` by normalized value |
| `recomendacion` | 'Recomendación a otras entidades' | Match `texto_opcion` by normalized value |
| `sugerencias` | 'Sugerencias de mejora' | NO option match — stored as text (see below) |

**IMPORTANT:** The `sugerencias` field has NO corresponding option (it's open text). The v4 schema does NOT have a text field in `RespuestaCualitativa`. The migration MUST handle this by either:
- (A) Creating a special "open text" option for the sugerencias question, OR
- (B) Storing sugerencias separately (out of scope for this migration — document as data loss)

The chosen approach MUST be documented in the migration file. For academic simplicity, option (B) is acceptable with a comment noting the limitation.

#### Scenario: Qualitative data migrated

- GIVEN 1 RespuestaCualitativa v3 record with all 6 fields filled / WHEN migration runs / THEN 5 RespuestaCualitativa v4 rows exist (one per question with options, excluding sugerencias).

## Dropped Tables

The following v3 table MUST be removed:
- `respuestas_cualitativas` (old version with 6 fixed columns) — replaced by `respuesta_cualitativa` (normalized, one row per question)
- `respuestas` — replaced by `respuesta_aspecto` (renamed, same structure)
