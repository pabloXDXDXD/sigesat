# Security Hardening Specification

## Purpose

Eliminate hardcoded secrets, add CSP headers, and rate-limit login attempts.

## Requirements

### Requirement: Secrets from Environment

All secrets MUST come from `.env` file or environment variables — no hardcoded fallbacks in `SECRET_KEY` or `SEED_PASSWORD`. GIVEN `SECRET_KEY` not in .env or env / WHEN app starts / THEN `create_app()` raises `RuntimeError`.

#### Scenario: Missing SECRET_KEY

- GIVEN no SECRET_KEY in env / WHEN `create_app('production')` / THEN `RuntimeError` raised.

#### Scenario: .env file loaded

- GIVEN `.env` with `SECRET_KEY=abc123` / WHEN `create_app()` / THEN config reads `abc123`.

### Requirement: CSP Headers

Every HTTP response MUST include `Content-Security-Policy` header. GIVEN any route / WHEN response returned / THEN header `Content-Security-Policy` present, default-src `'self'`, Bootstrap CDN allowed.

#### Scenario: CSP allows Bootstrap CDN

- GIVEN rendered page / WHEN inspecting response headers / THEN `script-src` includes `cdn.jsdelivr.net`.

### Requirement: Login Rate Limiting

`POST /auth/login` MUST return 429 after N rapid failed attempts (N configurable via env var, default 5). GIVEN 6 consecutive failed logins from same IP / WHEN 6th POST /auth/login / THEN response 429, flash rate-limit warning.

#### Scenario: Successful login resets counter

- GIVEN 3 failed attempts then correct credentials / WHEN POST correct credentials / THEN login succeeds, counter resets.

#### Scenario: Configurable limit

- GIVEN `LOGIN_RATE_LIMIT=10` in .env / WHEN 11th failed login / THEN 429 returned.

### Requirement: Dependencies

`requirements.txt` MUST include `Flask-Limiter`. GIVEN activated venv / WHEN install / THEN Flask-Limiter available.

