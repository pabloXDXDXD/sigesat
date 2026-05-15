# Proposal: UI Redesign — SIGESAT

## Intent

The current SIGESAT UI uses Bootstrap 5 default colors and styling, resulting in a bland, generic appearance with too many colors and no cohesive visual identity. This change modernizes the interface with a minimalist, professional design using the Desoft blue monochromatic palette, improving user experience and brand alignment without altering any backend functionality.

## Scope

### In Scope
- Complete rewrite of `app/static/css/style.css` with CSS custom properties (Desoft blue palette)
- Redesign `base.html` navbar, sidebar, and layout structure
- Redesign all 10 page templates: login, dashboard, clientes (list + form), encuestas (list + new + detail + capture), reportes
- Add Google Fonts (Inter + Plus Jakarta Sans)
- Subtle CSS animations, transitions, and micro-interactions
- Modern card designs, form styling, table styling, button variants

### Out of Scope
- Backend logic, routes, models, or database changes
- New features or functionality
- Chart.js visual redesign (charts keep their colors; only container styling changes)
- Mobile responsive overhaul (Bootstrap grid retained as-is)
- Error page templates (404/500) — deferred to future pass

## Capabilities

### New Capabilities
- `ui-design-system`: Cohesive visual design language with Desoft blue palette, typography, spacing, and component styling across all templates

### Modified Capabilities
- `base-layout`: Visual styling of navbar, sidebar, flash messages, and layout structure changes (requirements unchanged, only presentation)

## Approach

1. **CSS Custom Properties**: Define `--blue-900` through `--blue-50`, neutral grays, and semantic tokens in `:root`. All templates reference these variables.
2. **Bootstrap override**: Keep Bootstrap 5 grid and utility classes but override all visual components (cards, buttons, forms, tables, alerts, navbar) via `style.css` loaded after Bootstrap CDN.
3. **Typography**: Load Inter (body) and Plus Jakarta Sans (headings) via Google Fonts CDN in `base.html`.
4. **Template updates**: Each template receives updated class names, wrapper divs for card layouts, and refined spacing. No Jinja logic changes.
5. **Animations**: CSS `@keyframes` for fade-in on page load, `transition` on hover for cards/buttons/links.
6. **Zero backend changes**: All Flask routes, models, forms, and logic remain untouched.

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `app/static/css/style.css` | Modified | Complete rewrite with CSS variables, component overrides, animations |
| `app/templates/base.html` | Modified | Navbar, sidebar, Google Fonts, flash message styling |
| `app/templates/auth/login.html` | Modified | Centered card layout, gradient background |
| `app/templates/dashboard.html` | Modified | Stat cards with subtle gradients, icon badges |
| `app/templates/clientes/listar.html` | Modified | Table styling, filter form, pagination |
| `app/templates/clientes/form.html` | Modified | Form card, input styling, validation states |
| `app/templates/encuestas/listar.html` | Modified | Table + status badges redesign |
| `app/templates/encuestas/nueva.html` | Modified | Form layout, datepicker styling |
| `app/templates/encuestas/detalle.html` | Modified | Detail card layout, info grid |
| `app/templates/encuestas/capturar.html` | Modified | Rating inputs, grouped by dimension |
| `app/templates/reportes/reportes.html` | Modified | Filter form, chart containers, export buttons |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Bootstrap CDN conflict with overrides | Low | Load `style.css` after Bootstrap; use `!important` only where necessary |
| Font loading slows page | Low | Use `display=swap` for Google Fonts; fonts are lightweight |
| Chart.js colors clash with new palette | Medium | Chart containers styled; chart colors left as-is (functional, not decorative) |
| Template changes break Jinja logic | Low | Only class names and wrapper divs change; no `{% %}` logic modified |

## Rollback Plan

1. Revert all template files and `style.css` via git: `git checkout -- app/templates/ app/static/css/style.css`
2. No database migrations or backend changes to roll back.
3. If partial deployment causes issues, the previous commit restores the full working UI instantly.

## Dependencies

- Bootstrap 5 CDN already loaded in `base.html` (no version change needed)
- Google Fonts CDN access (requires internet; fallback to system fonts if offline)

## Success Criteria

- [ ] All 10 templates render with Desoft blue palette (no Bootstrap default primary/danger/success colors visible)
- [ ] Inter + Plus Jakarta Sans fonts load and apply correctly
- [ ] All existing functionality works: login, CRUD, survey capture, reports, exports
- [ ] CSS transitions visible on hover for cards, buttons, and links
- [ ] Page load entrance animation (fade-in) applied to main content
- [ ] No JavaScript errors in browser console
- [ ] Visual consistency across all pages (same spacing, border-radius, shadow patterns)
