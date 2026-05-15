# Testing Infra Specification

## Purpose

pytest-based test suite with shared fixtures and smoke tests for critical routes.

## Requirements

### Requirement: Test Runner

Project MUST provide `pytest` + `pytest-flask` as test dependencies. GIVEN activated venv / WHEN `pip install -r requirements.txt` / THEN pytest and pytest-flask install.

### Requirement: Test Directory

Tests MUST live under `tests/` at project root. GIVEN project root / WHEN `pytest` runs / THEN discovers `tests/` automatically.

### Requirement: Shared Fixtures

`tests/conftest.py` MUST provide `app` fixture using TestingConfig (in-memory SQLite). GIVEN conftest / WHEN any test requests `app` / THEN returns Flask instance with `TESTING=True` and in-memory DB.

#### Scenario: App fixture isolation

- GIVEN `app` fixture / WHEN two tests use it / THEN each gets a clean DB (tables created from scratch).

### Requirement: Smoke Tests

`tests/test_smoke.py` MUST test critical routes respond 200 or 302. Routes to verify: GET `/auth/login` (200), GET `/` (302, unauthenticated), `GET /auth/logout` (302), `GET /auth/dashboard` (302 unauthenticated).

#### Scenario: Login page loads

- GIVEN test client / WHEN GET `/auth/login` / THEN response status 200, body contains "Iniciar sesion".

#### Scenario: Unauthenticated redirect

- GIVEN test client / WHEN GET `/auth/dashboard` / THEN response status 302, redirects to `/auth/login?next=%2Fauth%2Fdashboard`.

### Requirement: Auth Route Tests

`tests/test_auth.py` MUST test login success, login failure, and logout.

#### Scenario: Login success

- GIVEN seeded admin user / WHEN POST `/auth/login` with correct credentials / THEN response 302, redirects to dashboard.

#### Scenario: Login failure

- GIVEN seeded admin user / WHEN POST `/auth/login` with wrong password / THEN response 200, page shows error flash.

