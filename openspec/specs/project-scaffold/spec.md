# Project Scaffold Specification

**Purpose.** Flask factory, config classes, entry point, and dependencies.

**Application Factory.** MUST provide `create_app(config_name=None)` returning a configured Flask instance. Adds logging init and .env loading before config. GIVEN no `FLASK_ENV` / WHEN `create_app()` called / THEN uses `DevelopmentConfig` (DEBUG=True). GIVEN `FLASK_ENV=production` / WHEN `create_app('production')` / THEN uses `ProductionConfig` (DEBUG=False). GIVEN testing / WHEN `create_app('testing')` / THEN uses `TestingConfig` (in-memory DB).

**Config Classes.** MUST provide `Config` (base), `DevelopmentConfig`, `ProductionConfig`, `TestingConfig`. GIVEN any environment / WHEN app starts / THEN `SQLALCHEMY_DATABASE_URI` resolves to `instance/sigesat.db`.

**Entry Point.** Root MUST contain `run.py` calling `create_app()` then `app.run()`. GIVEN project root / WHEN `python run.py` executes / THEN Flask dev server starts without errors.

**.env Loading.** `create_app()` MUST load environment variables from `.env` at project root before reading any configuration. GIVEN `.env` file with `SECRET_KEY=mykey` / WHEN `create_app()` / THEN `os.environ['SECRET_KEY']` equals `"mykey"`.

#### Scenario: No .env file

- GIVEN no `.env` file exists / WHEN app starts in development mode / THEN falls back to env variables or crashes on missing required key.

**Logging Initialization.** `create_app()` MUST configure Python logging at INFO level (stdout) with format `%(asctime)s [%(levelname)s] %(message)s`. GIVEN app starts / WHEN any module calls `app.logger.info(...)` / THEN message appears on stdout.

**Dependencies.** MUST provide `requirements.txt` with Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF, python-dotenv, pytest, pytest-flask, flask-limiter, alembic, flask-alembic. GIVEN clean virtualenv / WHEN `pip install -r requirements.txt` / THEN all packages install.
