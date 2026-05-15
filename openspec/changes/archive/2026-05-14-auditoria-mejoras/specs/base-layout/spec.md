# Delta for Base Layout

## MODIFIED Requirements

### Requirement: Flash Messages

MUST render flash messages as Bootstrap dismissible alerts. Flash block MUST appear ONCE in `base.html`, positioned in a shared area visible to both authenticated and unauthenticated layouts. (Previously: duplicated in both logged-in and not-logged-in branches.)

#### Scenario: Flash from any route

- GIVEN any view calls `flash("Mensaje", "success")` / WHEN template renders / THEN single `.alert` div appears near top of page, regardless of auth state.

#### Scenario: No duplicate flash blocks

- GIVEN rendered page source / WHEN inspecting HTML / THEN `<div class="alert ...">` block appears exactly once per flash message, in a single location shared by both auth states.

