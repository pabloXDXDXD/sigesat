# Proposal: encuestas-list-ui

## Intent

Renovar la UI de la página de listado de encuestas al estilo shadcn/ui ya adoptado en layout, dashboard y lista de clientes. Eliminar ruido visual: título redundante, card wrapper de filtros, columna/filtro de estado (solo existe un estado), y botones de acción con texto.

## Scope

### In Scope
- Rewrite `app/templates/encuestas/listar.html`
- Inline search bar + "+ Nueva Encuesta" button (no page title)
- Compact inline selects (cliente, servicio) sin card wrapper
- Remove "Estado" filter and "Estado" column
- Remove "#" column
- Icon-only ghost action buttons (play, eye, x-circle)
- Keep pagination as-is

### Out of Scope
- Backend route changes (filters are optional, no changes needed)
- Data model changes
- Other survey pages (captura, detalle, nueva)

## Capabilities

### New Capabilities
None

### Modified Capabilities
- `encuestas-gestion`: RQ-G02 — table columns change (remove #, estado); filters reduce to cliente + servicio only. Visual/UI-only change, no behavioral requirement changes.

## Approach

- Rewrite the Jinja2 template in place
- Use Bootstrap utility classes + icon-only buttons (Bootstrap Icons already in use)
- Pagination links drop `estado` param (still accepted by backend for compatibility)
- Empty state card kept with minimal styling

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `app/templates/encuestas/listar.html` | Modified | Full template rewrite — layout, filters, table, actions |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Backend still passes `estado` filter param in pagination URLs | Low | Backend accepts it as optional; harmless if present |
| Icon buttons less discoverable than text labels | Low | Standard icons (play/eye/x-circle) with tooltip or aria-label |

## Rollback Plan

Revert the single file `app/templates/encuestas/listar.html` via git checkout to restore previous version.

## Dependencies

- Bootstrap Icons must be available in base template (already in use)

## Success Criteria

- [ ] Page renders without `<h1>` title
- [ ] Filters are inline selects (cliente, servicio) without card wrapper
- [ ] No "Estado" column or filter visible
- [ ] No "#" column visible
- [ ] Action buttons are icon-only with ghost styling
- [ ] Pagination works with remaining filter params
