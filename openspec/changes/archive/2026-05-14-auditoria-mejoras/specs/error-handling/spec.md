# Error Handling Specification

## Purpose

Custom error pages (404, 500) and structured logging instead of bare Flask errors.

## Requirements

### Requirement: Custom 404 Page

App MUST register `404` handler rendering `templates/errors/404.html`. GIVEN non-existent route (e.g. `/nonexistent`) / WHEN requested / THEN response 200 (the error page itself) with "404 - Pagina no encontrada".

### Requirement: Custom 500 Page

App MUST register `500` handler rendering `templates/errors/500.html`. GIVEN internal server error / WHEN triggered / THEN response renders 500 page without exposing stack trace.

#### Scenario: Debug mode exception

- GIVEN `DEBUG=True` / WHEN error occurs / THEN Werkzeug debugger still shows (not overridden).

#### Scenario: Production exception

- GIVEN `DEBUG=False` / WHEN error occurs / THEN 500 page renders, no traceback in response body.

### Requirement: Error Templates

Templates MUST exist at `app/templates/errors/404.html` and `app/templates/errors/500.html`. Both MUST extend `base.html`, display error code and user-friendly message.

### Requirement: Structured Logging

App MUST configure Python logging on startup: `INFO` level to stdout, `ERROR` level to file `logs/error.log`. GIVEN app starts / WHEN `create_app()` runs / THEN `logs/error.log` file created on first error, stdout receives INFO messages.

#### Scenario: Log rotation

- GIVEN continuous operation / WHEN error.log grows beyond 1MB / THEN it rotates (1 backup kept).

### Requirement: No Stack Traces in Production

Config `ProductionConfig` MUST set `PROPAGATE_EXCEPTIONS = False` or equivalent. GIVEN production mode / WHEN 500 error / THEN response body has no Python traceback.

