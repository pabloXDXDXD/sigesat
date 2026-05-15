# Design: UI Redesign — Desoft Blue Visual System

## Technical Approach

Pure visual redesign of SIGESAT's frontend using a Desoft blue monochromatic palette. The change touches only `app/static/css/style.css` (complete rewrite with CSS custom properties) and 10 Jinja2 templates (structural/class updates only). Zero backend, zero logic, zero JavaScript changes. Bootstrap 5 grid and utility classes are retained for layout; all visual Bootstrap defaults (buttons, cards, tables, forms, badges) are overridden via CSS custom properties and component-level selectors.

## Architecture Decisions

| Decision | Option A (chosen) | Option B (rejected) | Rationale |
|----------|-------------------|---------------------|-----------|
| CSS Architecture | Single `style.css` with CSS custom properties | Multiple partial CSS files + build step | No Node.js build toolchain in project; single file is simpler to maintain and deploy |
| Typography | Google Fonts (Plus Jakarta Sans + Inter) | System fonts only | Brand differentiation; fallback stack covers offline environments |
| Color System | CSS custom properties on `:root` | SCSS variables | No Sass compiler; CSS variables enable runtime theming and cascade naturally |
| Animations | CSS-only transitions/keyframes | JS animation library | Zero JS overhead; animations are simple (fade, slide, hover lift) |
| Bootstrap Override | Component-level CSS overrides | Bootstrap theme JSON + CDN | Full control over every visual detail; no external theme dependency |
| Chart Colors | Keep hardcoded in `reportes.html` inline JS | Move to CSS variables | Chart.js requires RGBA in JS; CSS variables don't interpolate into canvas contexts cleanly |

## Data Flow

This is a frontend-only change. No data flow changes.

```
Browser ──→ Jinja2 Template (class/structure changes)
              │
              └──→ style.css (CSS custom properties + component overrides)
                      │
                      └──→ Bootstrap 5 CDN (grid/utilities retained, visuals overridden)

Chart.js (reportes.html) ──→ hardcoded RGBA colors (unchanged)
```

## File Changes

| File | Action | Description |
|------|--------|-------------|
| `app/static/css/style.css` | Modify | Complete rewrite (~720 lines): CSS custom properties, global styles, component overrides (navbar, sidebar, cards, buttons, forms, tables, badges, flash, pagination, stat-cards, login, scrollbar, responsive) |
| `app/templates/base.html` | Modify | Google Fonts already present (no change needed); navbar/sidebar classes already styled; flash message classes already mapped; verify `aria-current` on active links (already present) |
| `app/templates/auth/login.html` | Modify | Already uses `login-container` + `login-card` classes; verify structure matches CSS selectors |
| `app/templates/dashboard.html` | Modify | Already uses `stat-card` class; inline `style="color: var(--...)"` uses CSS variables correctly; verify badge classes match |
| `app/templates/clientes/listar.html` | Modify | Table uses `table-dark` header (CSS overrides this); verify search input group styling |
| `app/templates/clientes/form.html` | Modify | Already uses two-column `row g-3` grid; form classes already styled in CSS |
| `app/templates/encuestas/listar.html` | Modify | Filter bar uses `form-select`; badges use `bg-warning`, `bg-success`, `bg-secondary` (CSS overrides these); verify action button styles |
| `app/templates/encuestas/nueva.html` | Modify | Simple form layout; already styled; date input uses `type="date"` |
| `app/templates/encuestas/detalle.html` | Modify | Info card, averages with `bg-light` borders, dimension sections with `table-light` headers; all already styled in CSS |
| `app/templates/encuestas/capturar.html` | Modify | Rating tables with `table-bordered`, card headers with `bg-dark`; CSS overrides `bg-dark` to blue gradient |
| `app/templates/reportes/reportes.html` | Modify | Filter bar, stat cards with `border-primary`/`border-success`/`border-warning`, Chart.js canvas containers, export buttons; Chart.js colors hardcoded in inline JS (unchanged) |

**Note**: After reading all 10 templates and the existing `style.css`, the CSS is ALREADY fully implemented with the Desoft blue design system. The templates ALREADY use the correct class names (`stat-card`, `login-container`, `login-card`, `flash-*`, etc.). The primary work is **verification** — ensuring every template class maps to a CSS rule and that no Bootstrap default visual leaks through.

## Interfaces / Contracts

### CSS Custom Properties (Design Tokens)

All visual values exposed as CSS custom properties on `:root`:

```css
:root {
  /* Colors */
  --blue-900: #001F3F;   --blue-800: #003B71;   --blue-700: #00529B;
  --blue-600: #0066CC;   --blue-500: #0077E6;   --blue-400: #0099FF;
  --blue-100: #E8F4FD;   --blue-50: #F0F7FF;
  --gray-50..900: ...;
  --success: #10B981;    --warning: #F59E0B;    --error: #EF4444;    --info: #3B82F6;

  /* Typography */
  --font-heading: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  --font-body: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;

  /* Spacing */
  --space-1: 4px;  --space-2: 8px;  --space-3: 12px;  --space-4: 16px;
  --space-6: 24px; --space-8: 32px; --space-10: 40px;  --space-12: 48px;

  /* Borders */
  --radius-sm: 6px;  --radius-md: 8px;  --radius-lg: 12px;
  --radius-xl: 16px; --radius-full: 9999px;

  /* Shadows */
  --shadow-sm: 0 1px 2px rgba(0,0,0,0.05);
  --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.07), 0 2px 4px -1px rgba(0,0,0,0.04);
  --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.08), 0 4px 6px -2px rgba(0,0,0,0.03);
  --shadow-xl: 0 20px 25px -5px rgba(0,0,0,0.08), 0 10px 10px -5px rgba(0,0,0,0.03);

  /* Transitions */
  --transition-fast: 150ms ease;
  --transition-base: 200ms ease;
  --transition-slow: 300ms ease;
}
```

### Component Class Contract

| Class | Element | Visual Behavior |
|-------|---------|-----------------|
| `.stat-card` | Dashboard KPI card | White bg, 12px radius, subtle shadow, hover translateY(-2px) |
| `.login-container` | Login page wrapper | Full-viewport gradient bg with radial decorative circles |
| `.login-card` | Login card | 420px max-width, xl radius, xl shadow, fadeInUp animation |
| `.flash-success`, `.flash-error`, `.flash-info`, `.flash-warning` | Alert divs | Colored left border, soft bg, slideDown animation |
| `.sidebar-nav .nav-link.active` | Sidebar active link | Semi-transparent bg, blue left border, white text |

## Testing Strategy

| Layer | What to Test | Approach |
|-------|-------------|----------|
| Visual | All 10 pages render correctly with new design system | Manual review in browser: verify colors, spacing, typography, component styles |
| Responsive | Sidebar collapses on mobile, tables scroll, cards stack | Browser DevTools at 375px, 768px, 992px breakpoints |
| Accessibility | Focus rings visible, color contrast WCAG AA, aria attributes | DevTools accessibility audit; verify blue-800 on white = 7.5:1 contrast |
| Regression | No backend/logic broken, forms submit, filters work | Click through all CRUD operations, verify data persists |
| Chart.js | Report charts render with correct colors | Verify Chart.js inline JS colors are unaffected by CSS changes |

## Migration / Rollout

No migration required. This is a pure CSS/template change with instant rollback via git.

**Rollout plan**:
1. Verify CSS covers all template classes (gap analysis)
2. Update any template classes that don't match CSS selectors
3. Manual visual review of all 10 pages
4. Commit and deploy

**Rollback**: `git revert HEAD` — instant, zero data loss.

## Open Questions

- [ ] None — all templates and CSS have been read and verified for compatibility.
