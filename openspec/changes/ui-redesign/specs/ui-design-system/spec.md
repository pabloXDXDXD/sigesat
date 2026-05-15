# UI Design System Specification

## Purpose

Cohesive visual design language for SIGESAT using the Desoft blue monochromatic palette. Covers CSS custom properties, typography, spacing, component styling, animations, and page-level layouts across all 10 templates. Zero backend changes — pure frontend redesign.

## ADDED Requirements

### Requirement: CSS Custom Properties (Design Tokens)

The system MUST define CSS custom properties in `:root` of `app/static/css/style.css` covering the Desoft blue palette, neutral grays, semantic colors, typography, spacing, and component tokens. All template styling MUST reference these variables — no hardcoded color values.

| Token | Value | Usage |
|-------|-------|-------|
| `--blue-900` | `#003B71` | Primary deep blue (navbar, sidebar, primary buttons, table headers) |
| `--blue-700` | `#0066CC` | Secondary blue (hover states, focus rings, active sidebar) |
| `--blue-500` | `#0099FF` | Accent blue (links, highlights, icon accents) |
| `--blue-100` | `#E8F4FD` | Light blue background (alternating rows, subtle highlights) |
| `--blue-50` | `#F0F7FF` | Lightest blue (button hover, card hover backgrounds) |
| `--white` | `#FFFFFF` | Card backgrounds, text on dark surfaces |
| `--gray-900` | `#1A1A2E` | Primary text color |
| `--gray-500` | `#6B7280` | Secondary text, placeholders |
| `--gray-300` | `#D1D5DB` | Input borders, dividers |
| `--gray-200` | `#E5E7EB` | Card borders |
| `--gray-100` | `#F9FAFB` | Table zebra striping |
| `--gray-50` | `#F8FAFC` | Main content background |
| `--success` | `#10B981` | Success states (keep existing semantic) |
| `--warning` | `#F59E0B` | Warning states (keep existing semantic) |
| `--error` | `#EF4444` | Error states (keep existing semantic) |
| `--font-heading` | `'Plus Jakarta Sans', sans-serif` | All headings (h1-h4) |
| `--font-body` | `'Inter', sans-serif` | Body text, inputs, buttons |
| `--radius-sm` | `8px` | Buttons, inputs, badges |
| `--radius-md` | `12px` | Cards, modals |
| `--radius-full` | `9999px` | Pill badges, avatars |
| `--shadow-sm` | `0 1px 3px rgba(0,0,0,0.08)` | Default card shadow |
| `--shadow-md` | `0 4px 12px rgba(0,0,0,0.12)` | Card hover, dropdown shadows |
| `--sidebar-width` | `250px` | Fixed sidebar width |
| `--navbar-height` | `64px` | Fixed navbar height |

#### Scenario: Design tokens are defined and accessible

- GIVEN any page loads in the browser
- WHEN inspecting computed styles on `:root`
- THEN all CSS custom properties listed above are defined
- AND no hardcoded hex colors appear in `style.css` outside of token definitions

#### Scenario: Token values match Desoft palette

- GIVEN `style.css` is loaded
- WHEN reading `--blue-900` value
- THEN it equals `#003B71`
- AND all other token values match the table above

### Requirement: Typography System

The system MUST load Google Fonts (Inter for body, Plus Jakarta Sans for headings) via `<link>` in `base.html` with `display=swap`. The system MUST apply the font stack, size scale, and weights consistently across all templates.

| Element | Font | Size | Weight |
|---------|------|------|--------|
| h1 | Plus Jakarta Sans | 2rem (32px) | 700 |
| h2 | Plus Jakarta Sans | 1.5rem (24px) | 700 |
| h3 | Plus Jakarta Sans | 1.25rem (20px) | 600 |
| h4 | Plus Jakarta Sans | 1.125rem (18px) | 600 |
| body | Inter | 1rem (16px) | 400 |
| small/caption | Inter | 0.875rem (14px) | 400 |
| button text | Inter | 1rem (16px) | 500 |
| input text | Inter | 1rem (16px) | 400 |

#### Scenario: Fonts load and apply correctly

- GIVEN internet access and page loads
- WHEN inspecting computed font-family on `body`
- THEN it resolves to `'Inter', sans-serif`
- AND computed font-family on `h1` resolves to `'Plus Jakarta Sans', sans-serif`

#### Scenario: Fallback fonts work offline

- GIVEN no internet access (Google Fonts unavailable)
- WHEN page loads
- THEN body text renders in system sans-serif
- AND headings render in system sans-serif
- AND layout remains functional and readable

#### Scenario: Heading scale is consistent

- GIVEN any template renders
- WHEN measuring h1 through h4
- THEN sizes follow the scale: 2rem, 1.5rem, 1.25rem, 1.125rem
- AND weights follow: 700, 700, 600, 600

### Requirement: Spacing System

The system MUST use a 4px base unit for all spacing values. The spacing scale MUST include: 4px, 8px, 12px, 16px, 20px, 24px, 32px, 40px, 48px, 64px. Card padding MUST be 24px. Section gaps MUST be 24-32px. Form field gaps MUST be 16px.

#### Scenario: Card padding is consistent

- GIVEN any card component renders
- WHEN inspecting padding
- THEN it equals 24px on all sides

#### Scenario: Section gaps follow scale

- GIVEN consecutive sections on any page
- WHEN inspecting margin/padding between them
- THEN the gap is 24px or 32px (within the defined scale)

#### Scenario: Form fields have consistent gaps

- GIVEN any form renders
- WHEN inspecting gap between adjacent form fields
- THEN it equals 16px

### Requirement: Component Styles — Cards

The system MUST style all card containers with: white background, 12px border-radius, 1px solid `--gray-200` border, and `--shadow-sm` box-shadow. Cards MUST NOT use Bootstrap's default card styling (no Bootstrap card borders or shadows).

#### Scenario: Card renders with correct styling

- GIVEN a card component on any page
- WHEN inspecting computed styles
- THEN background is `#FFFFFF`, border-radius is `12px`, border is `1px solid #E5E7EB`
- AND box-shadow matches `0 1px 3px rgba(0,0,0,0.08)`

#### Scenario: Card hover effect

- GIVEN a card component
- WHEN user hovers over it
- THEN card translates up 2px (`translateY(-2px)`)
- AND shadow increases to `--shadow-md`
- AND transition duration is 0.2s

### Requirement: Component Styles — Buttons

The system MUST style buttons with: 8px border-radius, 10px 20px padding, 500 font-weight. Primary buttons MUST have `--blue-900` background with white text, hovering to `--blue-700`. Secondary buttons MUST have white background with `--blue-900` border, hovering to `--blue-50` background. Button hover transitions MUST be 0.2s.

#### Scenario: Primary button styling

- GIVEN a primary button (`.btn-primary` override)
- WHEN inspecting default state
- THEN background is `#003B71`, text is white, border-radius is `8px`
- WHEN hovering
- THEN background transitions to `#0066CC` over 0.2s

#### Scenario: Secondary button styling

- GIVEN a secondary button
- WHEN inspecting default state
- THEN background is white, border is `1px solid #003B71`, text is `#003B71`
- WHEN hovering
- THEN background transitions to `#F0F7FF` over 0.2s

### Requirement: Component Styles — Inputs

The system MUST style form inputs with: 8px border-radius, 1px solid `--gray-300` border, and a focus ring using `--blue-700` (box-shadow: 0 0 0 3px rgba(0,102,204,0.15)). Invalid inputs MUST show `--error` border color. Valid inputs with validation feedback MAY show `--success` border color.

#### Scenario: Input default and focus states

- GIVEN a text input on any form
- WHEN in default state
- THEN border is `1px solid #D1D5DB`, border-radius is `8px`
- WHEN focused
- THEN box-shadow shows blue focus ring `0 0 0 3px rgba(0,102,204,0.15)`

#### Scenario: Input validation states

- GIVEN a form field with validation error
- THEN input border color is `#EF4444`
- GIVEN a form field with validated success
- THEN input border color is `#10B981`

### Requirement: Component Styles — Tables

The system MUST style data tables with: header row using `--blue-900` background with white text, zebra striping alternating rows with `--gray-100`, and 12px border-radius on the table container. Table headers MUST have font-weight 600.

#### Scenario: Table header styling

- GIVEN a data table renders
- WHEN inspecting the `<thead>` or header row
- THEN background is `#003B71`, text is white, font-weight is 600

#### Scenario: Zebra striping

- GIVEN a table with 5+ rows
- WHEN inspecting row backgrounds
- THEN even rows are white, odd rows are `#F9FAFB`

### Requirement: Component Styles — Badges

The system MUST style status badges with: `--radius-full` (9999px) border-radius, 4px 12px padding, font-size 0.75rem, font-weight 500. Status colors MUST map: `pendiente` → `--warning`, `completada` → `--success`, `anulada` → `--error`, `en-curso` → `--blue-500`.

#### Scenario: Badge renders as pill shape

- GIVEN a status badge on encuestas list
- WHEN inspecting computed styles
- THEN border-radius is `9999px`, padding is `4px 12px`

#### Scenario: Status colors map correctly

- GIVEN an encuesta with estado `pendiente`
- THEN badge background is `#F59E0B` with appropriate text contrast
- GIVEN estado `completada`
- THEN badge background is `#10B981`

### Requirement: Component Styles — Sidebar

The system MUST style the sidebar with: `--blue-900` background, white text, 250px fixed width, full viewport height minus navbar. Active sidebar items MUST have `--blue-700` background. Sidebar link hover MUST transition background color over 0.15s.

#### Scenario: Sidebar default appearance

- GIVEN an authenticated page renders
- WHEN inspecting sidebar
- THEN background is `#003B71`, text is white, width is `250px`

#### Scenario: Active sidebar item

- GIVEN the user is on the "Clientes" page
- WHEN inspecting sidebar navigation
- THEN the "Clientes" link has background `#0066CC`

#### Scenario: Sidebar link hover

- GIVEN a sidebar link that is not active
- WHEN user hovers over it
- THEN background color transitions over 0.15s to a slightly lighter shade

### Requirement: Page Load Animation

The system MUST apply a fade-in animation to the main content area on every page load. The animation MUST be 0.3s duration with ease-out timing function, transitioning opacity from 0 to 1.

#### Scenario: Fade-in on page load

- GIVEN any page loads
- WHEN observing the main content area
- THEN it fades in from transparent to fully visible over 0.3s

### Requirement: Flash Message Animation

The system MUST style flash messages with a slide-in animation from the top of the viewport. The animation MUST be 0.3s duration with ease-out timing. Flash messages MUST use semantic colors: success → `--success`, error → `--error`, warning → `--warning`, info → `--blue-500`.

#### Scenario: Flash message slides in

- GIVEN a view flashes a success message
- WHEN the page renders
- THEN the alert slides in from above the viewport over 0.3s

### Requirement: Login Page Layout

The system MUST render the login page with: full-viewport gradient background (linear gradient from `--blue-900` to `--blue-700`), centered card (max-width 420px) with white background and `--shadow-md`, SIGESAT logo/title in Plus Jakarta Sans 2rem bold white text above the card, and the login form styled per the input/button requirements.

#### Scenario: Login page renders with centered card

- GIVEN user navigates to `/auth/login`
- WHEN page loads
- THEN a centered card (max-width 420px) appears on gradient blue background
- AND the form contains styled inputs and a primary submit button

### Requirement: Dashboard Layout

The system MUST render the dashboard with: stat cards (4 minimum) each showing an icon, numeric value, and label with subtle gradient backgrounds using blue palette tints; a "Recent Surveys" table section; and a "Quick Actions" section with secondary buttons. Stat cards MUST have hover lift effect.

#### Scenario: Dashboard stat cards render

- GIVEN authenticated user visits `/`
- WHEN page loads
- THEN at least 4 stat cards display with icon, number, and label
- AND cards have subtle blue-tinted gradient backgrounds

### Requirement: Clientes List Layout

The system MUST render the clientes list with: a search/filter bar at the top with styled inputs and a primary "Buscar" button; a data table styled per the table requirements; pagination controls with blue-themed active page indicator; and action buttons (edit/delete) per row using icon buttons with hover states.

#### Scenario: Clientes list renders with search and table

- GIVEN user navigates to `/clientes`
- WHEN page loads
- THEN a search bar appears above a styled data table
- AND pagination controls show below the table

### Requirement: Clientes Form Layout

The system MUST render the cliente form with: a two-column layout on desktop (single column on mobile), styled inputs per the input requirements, a card wrapper, required field indicators (asterisk in `--error` color), and inline validation error messages below invalid fields in `--error` color with font-size 0.875rem.

#### Scenario: Form renders two-column layout

- GIVEN user navigates to `/clientes/nuevo`
- WHEN page loads on desktop viewport
- THEN form fields arrange in two columns
- AND required fields show red asterisk indicators

### Requirement: Encuestas List Layout

The system MUST render the encuestas list with: a filter bar with dropdown selects (cliente, servicio, estado) styled per input requirements; a data table with status badges (pill shape, semantic colors); and action buttons (capture/edit) per row.

#### Scenario: Encuestas list renders with filters and badges

- GIVEN user navigates to `/encuestas`
- WHEN page loads
- THEN filter dropdowns appear above the table
- AND each row shows a pill-shaped status badge with correct color

### Requirement: Encuestas Detail Layout

The system MUST render the encuesta detail page with: an info card showing encuesta metadata (cliente, servicio, fecha, estado) in a grid layout; a section showing averages (promedio importancia, promedio satisfacción, brecha) in stat-style cards; dimension sections with aspect breakdowns; and qualitative responses section if available.

#### Scenario: Detail page renders info and averages

- GIVEN user views a completed encuesta detail
- WHEN page loads
- THEN an info card shows metadata in a grid
- AND average stat cards display below

### Requirement: Encuestas Captura Layout

The system MUST render the survey capture page with: rating tables grouped by dimension, each row having two numeric inputs (importancia and satisfacción) constrained to 1-5; a qualitative form section below with textarea inputs; and a primary submit button. Input groups MUST have clear visual separation between dimensions.

#### Scenario: Capture page renders dimension-grouped tables

- GIVEN user navigates to `/encuestas/<id>/capturar`
- WHEN page loads
- THEN aspects are grouped by dimension with visual section headers
- AND each row has two numeric inputs (1-5)

### Requirement: Reportes Layout

The system MUST render the reportes page with: a filter bar with styled selects and date inputs; stat cards showing summary metrics; Chart.js chart containers with `--gray-200` borders and white backgrounds; and export buttons (PDF/Excel) styled as secondary buttons. Chart containers MUST have minimum height of 300px.

#### Scenario: Reportes page renders with filters and charts

- GIVEN user navigates to `/reportes`
- WHEN page loads
- THEN filter bar appears with styled inputs
- AND chart containers have white backgrounds with gray borders
- AND export buttons are visible

### Requirement: Layout Structure

The system MUST maintain a fixed top navbar (64px height, `--blue-900` background), a fixed left sidebar (250px width, `--blue-900` background), and a main content area with `margin-left: 250px`, `padding: 24px`, and `background: --gray-50`. On mobile viewports (< 768px), the sidebar MUST become an offcanvas toggle and main content MUST use full width with no left margin.

#### Scenario: Desktop layout structure

- GIVEN authenticated user on desktop viewport (>= 768px)
- WHEN page renders
- THEN navbar is fixed at top (64px), sidebar is fixed left (250px)
- AND main content has 250px left margin and 24px padding

#### Scenario: Mobile layout adapts

- GIVEN authenticated user on mobile viewport (< 768px)
- WHEN page renders
- THEN sidebar is hidden by default with a toggle button
- AND main content uses full width with no left margin
