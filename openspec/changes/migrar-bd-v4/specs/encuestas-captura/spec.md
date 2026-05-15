# Encuestas — Captura v4 — Specification

**Purpose.** Update the `encuestas-captura` spec from v3 (fixed dimensions/aspects + 6-column qualitative form) to v4 (dynamic questions per survey + option-based qualitative responses). This spec MODIFIES `openspec/specs/encuestas-captura/spec.md`.

## Requirements

### RQ-C01: Load questions per survey (replaces old "load aspects by dimension")

El sistema MUST expose `GET /encuestas/<id>/capturar` loading ALL `Pregunta` records for the given encuesta, grouped by type. For `Cuantitativa` questions, MUST load associated `Categoria` → `Aspecto` hierarchy. For `Cualitativa` questions, MUST load associated `Opcion` catalogs.

#### Scenario: Load quantitative questions

- GIVEN an encuesta with 1 Cuantitativa question / WHEN GET `/encuestas/1/capturar` / THEN the question text is displayed with a table of Categoria → Aspecto rows, each with importance/satisfaction inputs (1-5).

#### Scenario: Load qualitative questions

- GIVEN an encuesta with 6 Cualitativa questions / WHEN GET `/encuestas/1/capturar` / THEN each question is displayed as a `<select>` with its `Opcion` choices (or `<textarea>` if no options exist, e.g., sugerencias).

#### Scenario: No questions exist

- GIVEN an encuesta with no Preguntas / WHEN GET `/encuestas/1/capturar` / THEN a message indicates no questions are configured.

### RQ-C02: Save quantitative responses (unchanged logic, new table)

El sistema MUST accept `POST /encuestas/<id>/capturar` with califications 1-5 for each aspecto. MUST save to `RespuestaAspecto` (not old `Respuesta`). MUST respect `UNIQUE(id_encuesta, id_aspecto)`: upsert if exists.

#### Scenario: Save to new table

- GIVEN an encuesta with 12 aspectos / WHEN POST with valid values / THEN 12 `RespuestaAspecto` records exist.

### RQ-C03: Save qualitative responses (NEW — option-based)

El sistema MUST save qualitative responses to `RespuestaCualitativa` as ONE ROW per question. Each row contains `(id_encuesta, id_pregunta, id_opcion)`. The form MUST render a `<select>` populated from `Opcion` records for each Cualitativa question.

#### Scenario: Select option for qualitative question

- GIVEN a Cualitativa question with 5 options / WHEN user selects option #3 and submits / THEN `RespuestaCualitativa(id_encuesta, id_pregunta, id_opcion=3)` is created.

#### Scenario: Open text question (sugerencias)

- GIVEN a Cualitativa question with NO options / WHEN user types text and submits / THEN the system MUST handle this gracefully (either skip, store in a separate field, or create a special option — see respuestas-normalizadas spec for migration approach).

### RQ-C04: Calculate averages (updated queries)

El sistema MUST calculate averages using `RespuestaAspecto` (not old `Respuesta`). The `calcular_promedios()` helper MUST query `respuesta_aspecto` joined with `aspecto` and `categoria` (not `dimension`).

#### Scenario: Averages by category

- GIVEN respuestas for 3 aspectos in Categoria A / WHEN averages calculated / THEN categoria-level average is computed from those 3 aspectos.

### RQ-C05: Transition to completed (unchanged)

El sistema MUST change state to `completada` when POST includes ALL active aspectos with valid califications.

### RQ-C06: Route protection (unchanged)

All capture routes MUST require authentication.

## Form Changes

### RespuestaCualitativaForm (v3 → v4)

The old `RespuestaCualitativaForm` with 6 fixed `SelectField`s MUST be replaced with a dynamic form approach:

- **Option A:** A single form class that accepts a list of `(pregunta, opciones)` tuples and builds fields dynamically in `__init__`.
- **Option B:** No WTForms class — render `<select>` elements directly in the template from DB data, read values by `id_pregunta` in POST.

Option B is simpler and avoids the complexity of dynamic WTForms field generation. The capture route MUST read `request.form.get(f'pregunta_{id_pregunta}')` for each cualitativa question.

#### Scenario: Dynamic select rendering

- GIVEN 6 Cualitativa questions with options / WHEN capture page loads / THEN 6 `<select>` elements render, each with correct options for its question.

## Affected Code

| File | Change |
|------|--------|
| `app/routes/captura.py` | Replace `Dimension.query.all()` + `Aspecto.query` with `Pregunta.query.filter_by(id_encuesta=id)`; replace qualitative form handling with dynamic option reading |
| `app/forms.py` | Remove or replace `RespuestaCualitativaForm` with dynamic approach |
| `app/helpers.py` | Update `calcular_promedios()` to query `RespuestaAspecto` + `Aspecto` + `Categoria` |
| `app/utils/reportes.py` | Update `get_datos_consolidados()` joins: `RespuestaAspecto` → `Aspecto` → `Categoria` (remove `Dimension` join) |
| `app/templates/encuestas/capturar.html` | Render dynamic question list instead of hardcoded qualitative fields |
| `app/templates/encuestas/detalle.html` | Display responses from `RespuestaAspecto` and `RespuestaCualitativa` (v4) |
