# Project Scaffold Specification

**Purpose.** Flask factory, config classes, entry point, and dependencies.

**Application Factory.** MUST provide `create_app(config_name=None)` returning a configured Flask instance. GIVEN no `FLASK_ENV` / WHEN `create_app()` called / THEN uses `DevelopmentConfig` (DEBUG=True). GIVEN `FLASK_ENV=production` / WHEN `create_app('production')` / THEN uses `ProductionConfig` (DEBUG=False). GIVEN testing / WHEN `create_app('testing')` / THEN uses `TestingConfig` (in-memory DB).

**Config Classes.** MUST provide `Config` (base), `DevelopmentConfig`, `ProductionConfig`, `TestingConfig`. GIVEN any environment / WHEN app starts / THEN `SQLALCHEMY_DATABASE_URI` resolves to `instance/sigesat.db`.

**Entry Point.** Root MUST contain `run.py` calling `create_app()` then `app.run()`. GIVEN project root / WHEN `python run.py` executes / THEN Flask dev server starts without errors.

**Dependencies.** MUST provide `requirements.txt` with Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF, python-dotenv. GIVEN clean virtualenv / WHEN `pip install -r requirements.txt` / THEN all packages install.
