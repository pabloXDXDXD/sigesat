# Delta for Project Scaffold

## ADDED Requirements

### Requirement: .env Loading

`create_app()` MUST load environment variables from `.env` at project root before reading any configuration. GIVEN `.env` file with `SECRET_KEY=mykey` / WHEN `create_app()` / THEN `os.environ['SECRET_KEY']` equals `"mykey"`.

#### Scenario: No .env file

- GIVEN no `.env` file exists / WHEN app starts in development mode / THEN falls back to env variables or crashes on missing required key.

### Requirement: Logging Initialization

`create_app()` MUST configure Python logging at INFO level (stdout) with format `%(asctime)s [%(levelname)s] %(message)s`. GIVEN app starts / WHEN any module calls `app.logger.info(...)` / THEN message appears on stdout.

## MODIFIED Requirements

### Requirement: Application Factory

Flask factory, config classes, entry point, and dependencies.

MUST provide `create_app(config_name=None)` returning a configured Flask instance. Adds logging init and .env loading before config. (Previously: no logging init, no .env loading.)

#### Scenario: .env loaded before config

- GIVEN `.env` with `DATABASE_URL=sqlite:///custom.db` / WHEN `create_app('development')` / THEN config reads from env — no changes to existing DevelopmentConfig scenarios.

### Requirement: Dependencies

MUST provide `requirements.txt` with Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF, python-dotenv. NOW ALSO adds `pytest`, `pytest-flask`, `flask-limiter`, `alembic`, `flask-alembic`. (Previously: no pytest, flask-limiter, or alembic.)

#### Scenario: Full install

- GIVEN clean venv / WHEN `pip install -r requirements.txt` / THEN all 11 packages install without conflict.

