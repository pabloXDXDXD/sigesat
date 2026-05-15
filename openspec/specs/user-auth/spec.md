# User Auth Specification

**Purpose.** Flask-Login auth: login/logout, protected routes, seed CLI command.

**Login Route.** MUST expose `GET|POST /auth/login` via `auth` blueprint. MUST use Flask-WTF `LoginForm` instead of raw `request.form`. MUST apply rate limiting (5 attempts per minute per IP). GIVEN correct credentials / WHEN POST with valid CSRF token via LoginForm / THEN user redirected to `next` param or `/`. GIVEN wrong password / WHEN submitted / THEN re-renders login with flash error.

#### Scenario: Valid form submission

- GIVEN correct credentials / WHEN POST with valid CSRF token via LoginForm / THEN user redirected to `next` param or `/`.

#### Scenario: Invalid CSRF

- GIVEN POST without CSRF token / WHEN submitted / THEN 400 Bad Request (CSRF token missing).

**Logout Route.** MUST expose `GET /auth/logout`. GIVEN authenticated user / WHEN `GET /auth/logout` requested / THEN session cleared, redirect to login.

**Protected Routes.** Routes with `@login_required` MUST redirect unauthenticated requests to `/auth/login`. GIVEN no session / WHEN protected route accessed / THEN 302 redirect to `/auth/login?next=...`.

**Seed CLI Command.** App MUST register a `flask seed` CLI command via Flask's CLI that creates default admin and seed data (dimensions, services). GIVEN empty DB / WHEN `flask seed` runs / THEN admin user + 3 dimensions + 4 services created.

#### Scenario: Seed idempotent

- GIVEN already-seeded DB / WHEN `flask seed` runs again / THEN no duplicate records, command warns and exits.

**Seed User.** Seed user MUST be created via `flask seed` CLI command, NOT during `create_app()`. Password MUST come from `SEED_PASSWORD` env var (required, no fallback).

#### Scenario: Missing SEED_PASSWORD

- GIVEN no `SEED_PASSWORD` env var / WHEN `flask seed` runs / THEN command fails with error message indicating required env var.
