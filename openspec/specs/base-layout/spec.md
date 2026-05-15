# Base Layout Specification

**Purpose.** Bootstrap 5 base template: nav, sidebar, flash messages, static assets.

**Base Template.** MUST provide `base.html` extendable via `{% extends "base.html" %}`. GIVEN any child template / WHEN it extends `base.html` / THEN renders nav, sidebar, and content block.

**Bootstrap 5.** MUST load Bootstrap 5 CSS (CDN) in `<head>` and JS bundle before `</body>`. GIVEN rendered page / WHEN inspecting source / THEN both Bootstrap 5 CDN links present.

**Nav Bar.** Top nav MUST show app name and login/logout link by auth state. GIVEN authenticated user / WHEN page renders / THEN nav shows "Cerrar sesión". GIVEN no user / WHEN renders / THEN shows "Iniciar sesión".

**Sidebar.** MUST include left sidebar with links: Inicio, Clientes, Encuestas, Reportes. GIVEN authenticated page / WHEN renders / THEN sidebar visible with four entries.

**Flash Messages.** MUST render flash messages as Bootstrap dismissible alerts. Flash block MUST appear ONCE in `base.html`, positioned in a shared area visible to both authenticated and unauthenticated layouts. GIVEN any view calls `flash("Mensaje", "success")` / WHEN template renders / THEN single `.alert` div appears near top of page, regardless of auth state.

#### Scenario: No duplicate flash blocks

- GIVEN rendered page source / WHEN inspecting HTML / THEN `<div class="alert ...">` block appears exactly once per flash message, in a single location shared by both auth states.

**Static Assets.** SHALL provide `static/css/custom.css` and `static/js/custom.js`. GIVEN dev server / WHEN `/static/css/custom.css` requested / THEN served without 404.
