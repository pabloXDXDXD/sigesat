# Proposal: Migrar Base de Datos a v4

## Intent

El modelo actual (v3) usa una tabla \RespuestaCualitativa\ con columnas fijas por pregunta, lo que impide agregar preguntas cualitativas dinámicamente. El modelo v4 introduce una jerarquía IS-A (\Pregunta\ → \Cualitativa\/\Cuantitativa\), catálogos de opciones configurables, y tablas de respuesta separadas que vinculan encuesta con aspectos/opciones de forma normalizada.

## Scope

### In Scope
- Actualizar modelos SQLAlchemy (\models.py\) al esquema v4 con IS-A hierarchy
- Crear migración Alembic con data migration (preservar datos existentes)
- Adaptar rutas de captura (\captura.py\) a nueva estructura de preguntas/opciones
- Adaptar formularios (\orms.py\) para usar catálogos dinámicos vs campos fijos
- Actualizar templates de captura y detalle de encuestas
- Actualizar helpers de promedios (\helpers.py\) y reportes (\eportes.py\)

### Out of Scope
- Migración de datos históricos de \RespuestaCualitativa\ a \espuesta_cualitativa\ (se preservan como texto libre, no como selección de opción)
- Rediseño de UI/UX de la captura
- Nuevas funcionalidades de gestión de preguntas

## Capabilities

### New Capabilities
- \preguntas-hierarchy\: IS-A hierarchy for Pregunta → Cualitativa/Cuantitativa with option catalogs and category/aspect structure per survey
- \espuestas-normalizadas\: Separate response tables (respuesta_aspecto, respuesta_cualitativa) linking surveys to aspects and options

### Modified Capabilities
- \data-models\: Replace flat Dimension/Aspecto/Respuesta/RespuestaCualitativa with v4 hierarchy; change Cliente PK from \id\ to \cod_revop\
- \encuestas-captura\: Capture route now reads questions/options per survey instead of global dimensions/aspects; qualitative responses use option selection instead of fixed fields
- \db-migrations\: New Alembic migration with complex data transformation

## Approach

1. **Alembic migration**: Single migration file with DDL (new tables) + data migration script. Create new tables first, migrate data, then drop old tables.
2. **SQLAlchemy models**: Replace \Dimension\, \Aspecto\, \Respuesta\, \RespuestaCualitativa\ with \Pregunta\, \Cualitativa\, \Cuantitativa\, \Opcion\, \Categoria\, \Aspecto\ (new), \RespuestaAspecto\, \RespuestaCualitativa\ (new). Use joined-table inheritance for IS-A.
3. **Forms**: Replace \RespuestaCualitativaForm\ (fixed fields) with dynamic forms built from \Opcion\ catalog per question.
4. **Routes**: \captura.py\ reads \Pregunta\ records per encuesta instead of global \Dimension\/\Aspecto\. Saves to \espuesta_aspecto\ and \espuesta_cualitativa\.
5. **Templates**: Render dynamic question lists instead of hardcoded qualitative fields.

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| \pp/models.py\ | Modified | Replace 4 models with 8 models; IS-A hierarchy via joined-table inheritance |
| \migrations/versions/\ | New | Alembic migration with DDL + data migration |
| \pp/forms.py\ | Modified | Dynamic qualitative form from Opcion catalog |
| \pp/routes/captura.py\ | Modified | Read questions per survey, save to new response tables |
| \pp/routes/encuestas.py\ | Modified | Adjust list/detail views for new model relationships |
| \pp/routes/reportes.py\ | Modified | Update queries for new table structure |
| \pp/helpers.py\ | Modified | \calcular_promedios()\ uses \espuesta_aspecto\ |
| \pp/utils/reportes.py\ | Modified | PDF/Excel export queries |
| \	emplates/encuestas/capturar.html\ | Modified | Dynamic question rendering |
| \	emplates/encuestas/detalle.html\ | Modified | Display responses from new tables |
| \openspec/specs/data-models/spec.md\ | Modified | Update model definitions |
| \openspec/specs/encuestas-captura/spec.md\ | Modified | Update capture requirements |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Data loss during migration | Medium | Backup DB before migration; write reversible data migration script; test on copy |
| Breaking capture UI during transition | High | Feature flag or dual-read during migration; thorough manual testing |
| Cliente PK change (\id\ → \cod_revop\) breaks FKs | Medium | Migration must update all FK references; test cascade behavior |
| Complexity of IS-A inheritance in SQLAlchemy | Low | Use joined-table inheritance pattern; test queries thoroughly |

## Rollback Plan

1. Keep backup of \instance/sigesat.db\ before running migration
2. If migration fails: restore backup, delete new migration file, re-stamp to previous head
3. If UI breaks after migration: revert code changes, restore DB backup
4. Alembic \downgrade\ script MUST be written alongside \upgrade\ (drop new tables, recreate old schema, restore data from backup tables)

## Dependencies

- Alembic configured and working (already in place per \db-migrations\ spec)
- Database backup mechanism (manual copy of \instance/sigesat.db\)

## Success Criteria

- [ ] Alembic \upgrade head\ applies cleanly on existing database with data
- [ ] All 8 v4 tables exist with correct constraints and indexes
- [ ] Existing cliente/servicio/encuesta data preserved after migration
- [ ] Existing quantitative responses migrated to \espuesta_aspecto\
- [ ] \models.py\ defines all v4 models with correct relationships
- [ ] Capture route (\/encuestas/<id>/capturar\) works with new structure
- [ ] Alembic \downgrade\ restores previous schema
- [ ] All existing specs pass (or are updated and pass)
