# Preguntas Hierarchy — IS-A Specification

**Purpose.** Define the IS-A hierarchy for survey questions: `Pregunta` (supertype) → `Cualitativa` / `Cuantitativa` (subtypes), with option catalogs for qualitative questions and category/aspect structure for quantitative questions.

## Model Definitions

### Pregunta (supertype)

MUST define: `id_pregunta` (Integer PK, autoincrement), `texto` (Text, NOT NULL), `tipo` (String, NOT NULL, CHECK IN ('cualitativa', 'cuantitativa')), `id_encuesta` (Integer FK → `encuestas.id_encuesta`, NOT NULL). GIVEN configured app / WHEN `db.create_all()` executes / THEN `pregunta` table exists with discriminator column `tipo`.

#### Scenario: Discriminator constraint

- GIVEN a new Pregunta record / WHEN `tipo` is set to 'invalid' / THEN DB raises CHECK constraint violation.

### Cualitativa (subtype — joined-table inheritance)

MUST define: `id_pregunta` (Integer PK, FK → `pregunta.id_pregunta`). This is a pure subtype table — no additional columns beyond the FK. GIVEN a Pregunta with `tipo='cualitativa'` / WHEN inserted into `cualitativa` / THEN `id_pregunta` MUST match an existing `pregunta.id_pregunta`.

### Cuantitativa (subtype — joined-table inheritance)

MUST define: `id_pregunta` (Integer PK, FK → `pregunta.id_pregunta`). Pure subtype table. GIVEN a Pregunta with `tipo='cuantitativa'` / WHEN inserted into `cuantitativa` / THEN `id_pregunta` MUST match an existing `pregunta.id_pregunta`.

### Opcion (catalog for qualitative questions)

MUST define: `id_opcion` (Integer PK, autoincrement), `texto_opcion` (Text, NOT NULL), `id_pregunta` (Integer FK → `cualitativa.id_pregunta`, NOT NULL). MUST have index on `id_pregunta`. GIVEN a Cualitativa question / WHEN options are queried / THEN all options for that question are returned.

### Categoria (grouping for quantitative questions)

MUST define: `id_categoria` (Integer PK, autoincrement), `nombre` (String, NOT NULL), `id_pregunta` (Integer FK → `cuantitativa.id_pregunta`, NOT NULL). MUST have index on `id_pregunta`. GIVEN a Cuantitativa question / WHEN categories are queried / THEN all categories for that question are returned.

### Aspecto (v4 — leaf of quantitative hierarchy)

MUST define: `id_aspecto` (Integer PK, autoincrement), `nombre` (String, NOT NULL), `id_categoria` (Integer FK → `categoria.id_categoria`, NOT NULL). MUST have index on `id_categoria`. This replaces the old `Aspecto` (which had `dimension_id` FK). GIVEN a Categoria / WHEN aspectos are queried / THEN all aspectos for that category are returned.

## Relationships

- `Encuesta` → `Pregunta`: one-to-many, delete cascade. An encuesta owns its questions.
- `Pregunta` → `Cualitativa`: one-to-one (via joined inheritance).
- `Pregunta` → `Cuantitativa`: one-to-one (via joined inheritance).
- `Cualitativa` → `Opcion`: one-to-many, delete cascade.
- `Cuantitativa` → `Categoria`: one-to-many, delete cascade.
- `Categoria` → `Aspecto`: one-to-many, delete cascade.

#### Scenario: Cascade delete from encuesta

- GIVEN an Encuesta with 3 Preguntas (2 cualitativas, 1 cuantitativa) / WHEN Encuesta is deleted / THEN all 3 Preguntas, their subtype rows, and all Opciones/Categorias/Aspectos are cascade-deleted.

## SQLAlchemy Implementation

MUST use joined-table inheritance: `Pregunta` as base class with `polymorphic_on='tipo'`, `Cualitativa` and `Cuantitativa` as subclasses with `polymorphic_identity`. GIVEN `Pregunta.query.filter_by(id_encuesta=1).all()` / THEN returns mixed list of Cualitativa and Cuantitativa instances.

#### Scenario: Polymorphic query

- GIVEN 2 Cualitativa and 1 Cuantitativa for encuesta #1 / WHEN `Pregunta.query.filter_by(id_encuesta=1).all()` / THEN returns 3 objects, 2 of type `Cualitativa`, 1 of type `Cuantitativa`.

#### Scenario: Subtype-only query

- GIVEN mixed questions for encuesta #1 / WHEN `Cualitativa.query.join(Pregunta).filter(Pregunta.id_encuesta==1).all()` / THEN returns only Cualitativa instances.

## Seed Data Requirements

MUST provide a CLI command or migration seed that creates default questions/options for a new encuesta. The seed MUST create:
- 1 Cuantitativa question with 3 categorias and 12 aspectos (matching the 3 dimensions × 4 aspects from v3)
- 6 Cualitativa questions with their respective options (motivo_eleccion: 5 options, satisfaccion_general: 5, comparacion: 5, intencion_recompra: 3, recomendacion: 3, sugerencias: 0 options — open text)

#### Scenario: Seed creates complete structure

- GIVEN empty DB / WHEN seed command runs / THEN 1 cuantitativa + 6 cualitativas exist, with correct options count per question.

## Dropped Tables

The following v3 tables MUST be removed:
- `dimensiones` — replaced by `categoria` (scoped per cuantitativa question)
- Old `aspectos` — replaced by new `aspecto` (FK to `categoria` instead of `dimension`)
