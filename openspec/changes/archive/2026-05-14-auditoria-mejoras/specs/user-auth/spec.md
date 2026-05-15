# Delta for User Auth

## ADDED Requirements

### Requirement: Seed CLI Command

App MUST register a `flask seed` CLI command via Flask's CLI that creates default admin and seed data (dimensions, services). GIVEN empty DB / WHEN `flask seed` runs / THEN admin user + 3 dimensions + 4 services created.

#### Scenario: Seed idempotent

- GIVEN already-seeded DB / WHEN `flask seed` runs again / THEN no duplicate records, command warns and exits.

## REMOVED Requirements

### Requirement: Seed User (auto on startup)

Seed user MUST NOT be created automatically during `create_app()`. Seed moves to explicit CLI command. (Reason: removes side effect from factory, enables tests with clean DB.)

## MODIFIED Requirements

### Requirement: Login Route

MUST expose `GET|POST /auth/login` via `auth` blueprint. MUST use Flask-WTF `LoginForm` instead of raw `request.form`. MUST apply rate limiting (5 attempts per minute per IP). (Previously: raw request.form, no rate limiting.)

#### Scenario: Valid form submission

- GIVEN correct credentials / WHEN POST with valid CSRF token via LoginForm / THEN user redirected to `next` param or `/`.

#### Scenario: Invalid CSRF

- GIVEN POST without CSRF token / WHEN submitted / THEN 400 Bad Request (CSRF token missing).

### Requirement: Seed User

Seed user MUST be created via `flask seed` CLI command, NOT during `create_app()`. Password MUST come from `SEED_PASSWORD` env var (required, no fallback). (Previously: auto-created on DB empty, fallback `'admin'`.)

#### Scenario: Missing SEED_PASSWORD

- GIVEN no `SEED_PASSWORD` env var / WHEN `flask seed` runs / THEN command fails with error message indicating required env var.

