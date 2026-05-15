# Delta for Base Layout

## MODIFIED Requirements

### Requirement: Nav Bar

Top nav MUST show app name and login/logout link by auth state. Navbar MUST be fixed at top with 64px height and `--blue-900` (#003B71) background. App name MUST use Plus Jakarta Sans font, 1.25rem, white text, weight 700. Nav links MUST use white text with 0.15s hover transition to `--blue-700` background.
(Previously: Basic Bootstrap navbar with default styling and no fixed positioning or specific color tokens)

#### Scenario: Authenticated user sees logout

- GIVEN authenticated user / WHEN page renders / THEN nav shows "Cerrar sesión" link with white text on `--blue-900` background

#### Scenario: Unauthenticated user sees login

- GIVEN no user / WHEN renders / THEN shows "Iniciar sesión" link

#### Scenario: Navbar is fixed at top

- GIVEN any page renders / WHEN scrolling down / THEN navbar remains fixed at top of viewport

### Requirement: Sidebar

MUST include left sidebar with links: Inicio, Clientes, Encuestas, Reportes. Sidebar MUST be 250px wide, fixed position, full viewport height minus navbar, with `--blue-900` (#003B71) background and white text. Active link MUST have `--blue-700` (#0066CC) background. Link hover MUST transition background over 0.15s. Sidebar text MUST use Inter font, 0.9375rem, weight 400 (500 when active).
(Previously: Basic Bootstrap sidebar with default colors and no fixed positioning or hover transitions)

#### Scenario: Sidebar renders with navigation links

- GIVEN authenticated page / WHEN renders / THEN sidebar visible with four entries (Inicio, Clientes, Encuestas, Reportes)

#### Scenario: Active link is highlighted

- GIVEN user is on Clientes page / WHEN sidebar renders / THEN Clientes link has `--blue-700` background

#### Scenario: Sidebar link hover effect

- GIVEN user hovers over a non-active sidebar link / WHEN hovering / THEN background transitions to a lighter shade over 0.15s

### Requirement: Flash Messages

MUST render flash messages as dismissible alerts with slide-in animation from top (0.3s ease-out). Flash block MUST appear ONCE in `base.html`, positioned in a shared area visible to both authenticated and unauthenticated layouts. Alert colors MUST map to semantic tokens: success → `--success` (#10B981), error → `--error` (#EF4444), warning → `--warning` (#F59E0B), info → `--blue-500` (#0099FF). Alert styling MUST use 8px border-radius, 16px padding, and Inter font.
(Previously: Bootstrap default alert styling with standard Bootstrap color classes and no animation)

#### Scenario: Flash renders with correct styling

- GIVEN any view calls `flash("Mensaje", "success")` / WHEN template renders / THEN single styled alert appears near top of page with green (`--success`) background

#### Scenario: No duplicate flash blocks

- GIVEN rendered page source / WHEN inspecting HTML / THEN `<div class="alert ...">` block appears exactly once per flash message, in a single location shared by both auth states

#### Scenario: Flash slides in on load

- GIVEN a flash message is set / WHEN page loads / THEN alert slides in from above viewport over 0.3s

### Requirement: Static Assets

SHALL provide `static/css/style.css` (renamed from `custom.css`) loaded AFTER Bootstrap CDN to ensure override precedence. SHALL provide `static/js/custom.js`. Google Fonts (Inter + Plus Jakarta Sans) MUST be loaded via `<link>` in `<head>` with `display=swap`.
(Previously: `static/css/custom.css` and `static/js/custom.js` with no font loading specification)

#### Scenario: Style sheet loads after Bootstrap

- GIVEN dev server / WHEN `/static/css/style.css` requested / THEN served without 404
- AND when inspecting page source / THEN `style.css` `<link>` appears after Bootstrap CDN `<link>`

#### Scenario: Google Fonts load

- GIVEN page renders with internet access / WHEN inspecting network requests / THEN Google Fonts requests for Inter and Plus Jakarta Sans are made
- AND computed font-family on body resolves to Inter
