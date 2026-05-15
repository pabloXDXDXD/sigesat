# Design: Migrar Base de Datos a v4

## Technical Approach

Single Alembic migration (5 phases) transitions the schema from v3 (8 flat tables) to v4 (12 tables with IS-A hierarchy). SQLAlchemy models use joined-table inheritance for `Pregunta → Cualitativa/Cuantitativa`. The capture route abandons fixed WTForms for dynamic `<select>` rendering from the `Opcion` catalog. Data migration preserves existing quantitative responses 1:1 and maps qualitative fixed-column values to normalized option rows. Backup tables enable downgrade safety.

References: proposal `sdd/migrar-bd-v4/proposal`, specs `preguntas-hierarchy`, `respuestas-normalizadas`, `data-models`, `encuestas-captura`, `db-migrations`.

## Architecture Decisions

### Decision: Joined-table inheritance for Pregunta hierarchy

| Option | Tradeoff | Decision |
|--------|----------|----------|
| Joined-table (separate `cualitativa`/`cuantitativa` tables) | More tables, but clean FK to subtype-specific children (`Opcion` → `cualitativa`, `Categoria` → `cuantitativa`) | **Chosen** — matches v4 SQL DDL exactly |
| Single-table (all columns in `pregunta`, nullable subtype cols) | Simpler queries, but FK integrity lost (Opcion could reference a cuantitativa) | Rejected |
| Concrete-table (no base table) | No polymorphic queries | Rejected — need `Pregunta.query.filter_by(id_encuesta=id)` |

**Rationale:** The v4 DDL defines separate subtype tables with FK to `pregunta.id_pregunta`. Joined-table inheritance maps 1:1 to this schema and enables polymorphic queries.

### Decision: Dynamic form rendering (no WTForms for qualitative)

| Option | Tradeoff | Decision |
|--------|----------|----------|
| Template-level `<select>` from DB data | No form class to maintain; POST reads `request.form.get(f'pregunta_{id}')` | **Chosen** — simplest, matches spec Option B |
| Dynamic WTForms class with `__init__` field injection | More "Flask-y" but complex field lifecycle, harder to debug | Rejected |

**Rationale:** The qualitative form has no server-side validation beyond "option exists" (enforced by FK). WTForms adds no value here.

### Decision: Single migration file (not split)

| Option | Tradeoff | Decision |
|--------|----------|----------|
| Single migration with 5 phases | Large file (~400 lines), but atomic and easy to reason about | **Chosen** |
| Multiple migrations (DDL → data → cleanup) | Smaller files, but risk of partial state between migrations | Rejected |

**Rationale:** Atomicity matters for schema+data migrations. A single revision ensures either all phases succeed or none apply.

### Decision: Sugerencias data loss accepted

| Option | Tradeoff | Decision |
|--------|----------|----------|
| Store as text in new table (add column) | Schema deviation from v4 DDL | Rejected |
| Create special "open text" option | Semantic mismatch (option implies selection) | Rejected |
| Document as data loss, log warning | Simplest, academically acceptable | **Chosen** |

**Rationale:** Per spec `respuestas-normalizadas`, option (B) is acceptable. The migration logs a warning per row.

### Decision: Cliente PK migration via table recreation

| Option | Tradeoff | Decision |
|--------|----------|----------|
| `batch_alter_table` recreate with new PK | Alembic handles it; proven pattern in existing migration | **Chosen** |
| Manual CREATE TABLE + INSERT + DROP | More control but error-prone | Rejected |

**Rationale:** The existing timestamp migration already uses `batch_alter_table` successfully. Same pattern for PK change.

## Data Flow

```
  ┌─────────────┐     ┌──────────────┐     ┌──────────────────┐
  │  Encuesta   │────▶│  Pregunta    │────▶│ Cualitativa      │
  │  (owner)    │  1:N│  (base)      │  1:1│  + Opcion (1:N)  │
  └──────┬──────┘     └──────┬───────┘     └──────────────────┘
         │                   │
         │                   └─────────────┐
         │                                 ▼
         │                          ┌──────────────┐
         │                          │ Cuantitativa │
         │                          │ + Categoria  │
         │                          │   + Aspecto  │
         │                          └──────┬───────┘
         │                                 │
         ▼                                 ▼
  ┌──────────────────┐            ┌──────────────────┐
  │ RespuestaCualit. │            │ RespuestaAspecto │
  │ (FK→cualitativa) │            │ (FK→aspecto)     │
  └──────────────────┘            └──────────────────┘

  Capture flow:
  GET  /encuestas/<id>/capturar → load Preguntas + Opciones/Categorias/Aspectos
  POST /encuestas/<id>/capturar → save RespuestaAspecto + RespuestaCualitativa
```

## File Changes

| File | Action | Description |
|------|--------|-------------|
| `app/models.py` | Modify | Replace `Dimension`, `Aspecto` (old), `Respuesta`, `RespuestaCualitativa` (old) with `Pregunta`, `Cualitativa`, `Cuantitativa`, `Opcion`, `Categoria`, `Aspecto` (new), `RespuestaAspecto`, `RespuestaCualitativa` (new). Keep `Usuario`, `Cliente`, `Servicio`, `Encuesta`, `TimestampMixin`. Update `Encuesta` relationships. Change `Cliente` PK to `cod_revop`. |
| `migrations/versions/migrate_to_v4.py` | Create | Single Alembic migration: Phase 1 (create 8 new tables), Phase 2 (migrate dimensions→categorias, aspectos), Phase 3 (migrate responses), Phase 4 (Cliente PK change), Phase 5 (drop old tables + backup). Full `downgrade()` reverse. |
| `app/forms.py` | Modify | Remove `RespuestaCualitativaForm`. Keep `ClienteForm`, `EncuestaForm`. Update `EncuestaForm` to use `cod_revop` for choices if needed. |
| `app/routes/captura.py` | Modify | Replace `Dimension.query.all()` + fixed form with dynamic `Pregunta` loading. POST reads `request.form.get(f'pregunta_{id_pregunta}')` for cualitativas, `importancia_{id_aspecto}`/`satisfaccion_{id_aspecto}` for cuantitativas. Save to new response tables. |
| `app/routes/encuestas.py` | Modify | Update imports (new models). `detalle()` loads `Pregunta` hierarchy instead of `Dimension`/`Aspecto`. `listar()` filter by `cod_revop` instead of `cliente_id`. |
| `app/routes/reportes.py` | No change | Route layer unchanged — delegates to `app.utils.reportes`. |
| `app/helpers.py` | Modify | `calcular_promedios()` queries `RespuestaAspecto` joined with `Aspecto` → `Categoria`. Returns same dict shape (total, dimensiones→categorias, aspectos). |
| `app/utils/reportes.py` | Modify | `get_datos_consolidados()`: join `RespuestaAspecto` → `Aspecto` → `Categoria` (replace `Dimension`). `get_datos_tendencias()`: same query (no Dimension dependency). `generar_excel()`: update `Encuesta.cliente_id` → `Encuesta.cod_revop`. |
| `app/cli.py` | Modify | Add `seed-questions` CLI command. Update `seed_command` to use `Categoria`/`Aspecto` (v4) instead of `Dimension`/`Aspecto` (v3). |
| `templates/encuestas/capturar.html` | Modify | Render dynamic question list: cuantitativas as table (categoria→aspecto rows with inputs), cualitativas as `<select>` from `Opcion`. |
| `templates/encuestas/detalle.html` | Modify | Display responses from `RespuestaAspecto` and `RespuestaCualitativa` (v4). |

## Interfaces / Contracts

### SQLAlchemy IS-A pattern (non-obvious — include in models.py)

```python
class Pregunta(db.Model):
    __tablename__ = 'pregunta'
    id_pregunta = db.Column(db.Integer, primary_key=True, autoincrement=True)
    texto = db.Column(db.Text, nullable=False)
    tipo = db.Column(db.String(20), nullable=False)
    id_encuesta = db.Column(db.Integer, db.ForeignKey('encuestas.id_encuesta'), nullable=False)

    __mapper_args__ = {
        'polymorphic_on': tipo,
        'with_polymorphic': '*',
    }

class Cualitativa(Pregunta):
    __tablename__ = 'cualitativa'
    id_pregunta = db.Column(db.Integer, db.ForeignKey('pregunta.id_pregunta'), primary_key=True)
    opciones = db.relationship('Opcion', backref='pregunta', lazy='dynamic', cascade='all, delete-orphan')
    __mapper_args__ = {'polymorphic_identity': 'cualitativa'}

class Cuantitativa(Pregunta):
    __tablename__ = 'cuantitativa'
    id_pregunta = db.Column(db.Integer, db.ForeignKey('pregunta.id_pregunta'), primary_key=True)
    categorias = db.relationship('Categoria', backref='pregunta', lazy='dynamic', cascade='all, delete-orphan')
    __mapper_args__ = {'polymorphic_identity': 'cuantitativa'}
```

### Cliente PK change

`Cliente.id` (Integer) → `Cliente.cod_revop` (Text, PK). `Encuesta.cliente_id` (Integer FK) → `Encuesta.cod_revop` (Text FK). All queries filtering by `cliente_id` must use `cod_revop`.

### Capture POST contract

```
POST /encuestas/<id>/capturar
  Body: importancia_<id_aspecto>=N& satisfaccion_<id_aspecto>=N  (for each aspecto)
        pregunta_<id_pregunta>=<id_opcion>  (for each cualitativa)
```

## Testing Strategy

| Layer | What to Test | Approach |
|-------|-------------|----------|
| Unit | `calcular_promedios()` returns correct averages from `RespuestaAspecto` | Create test fixtures with known values, assert dict structure |
| Unit | Polymorphic queries return correct types | Insert `Cualitativa` + `Cuantitativa`, assert `isinstance()` |
| Integration | Migration `upgrade()` creates all 12 tables | Run on fresh SQLite DB, inspect `sqlite_master` |
| Integration | Migration `downgrade()` restores v3 schema | Run upgrade → downgrade, verify old tables exist |
| Integration | Data migration preserves quantitative responses | Seed v3 data, run migration, count `RespuestaAspecto` rows |
| Integration | Qualitative migration maps old columns to new rows | Seed v3 `RespuestaCualitativa`, run migration, verify row count |
| Manual | Capture route renders dynamic questions | Create encuesta with seeded questions, visit `/capturar` |
| Manual | Capture route saves to new tables | Submit form, verify `RespuestaAspecto` + `RespuestaCualitativa` rows |

## Migration / Rollout

### 5-Phase Migration Plan

1. **Phase 1 — Create new tables**: `pregunta`, `cualitativa`, `cuantitativa`, `opcion`, `categoria`, `aspecto` (new), `respuesta_aspecto`, `respuesta_cualitativa` (new). No data loss.
2. **Phase 2 — Migrate structural data**: `Dimension` → `Categoria`, old `Aspecto` → new `Aspecto`. Seed default `Pregunta` + `Opcion` records per existing encuesta.
3. **Phase 3 — Migrate response data**: `Respuesta` → `RespuestaAspecto` (1:1). Old `RespuestaCualitativa` → new `RespuestaCualitativa` (split into rows, match by normalized text). Log warning for `sugerencias`.
4. **Phase 4 — Cliente PK change**: Use `batch_alter_table` to recreate `clientes` with `cod_revop` as PK. Update `encuestas` FK.
5. **Phase 5 — Drop old tables**: Create backups first, then drop `respuestas_cualitativas`, `respuestas`, `aspectos` (old), `dimensiones`.

### Rollback

- Backup `instance/sigesat.db` before running migration.
- `downgrade()` recreates old tables from backup copies, restores data, drops new tables.
- If UI breaks post-migration: revert code + restore DB backup.

### Seed Command

New CLI: `flask seed-questions --encuesta-id <id>` creates 7 preguntas (1 cuantitativa + 6 cualitativas) with full option/aspecto structure for new encuestas created after migration.

## Open Questions

- [ ] Should `EncuestaForm.cliente_id` field remain as `SelectField` with `cod_revop` as value, or switch to a text search? (Current implementation uses `cliente_id` as int — after PK change, the FK is `cod_revop` as Text. The form should use `cod_revop` as the SelectField value.)
- [ ] Does the existing `alembic.ini` script location point to `migrations/versions/`? (Confirmed: yes, standard Flask-Migrate setup.)
- [ ] Template files location: `templates/` directory not found at project root — may be under a different path or not yet created. Need to verify before apply phase.
