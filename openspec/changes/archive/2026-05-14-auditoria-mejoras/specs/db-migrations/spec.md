# DB Migrations Specification

## Purpose

Alembic-based migration system to track schema changes versionably.

## Requirements

### Requirement: Alembic Initialization

Project MUST run `alembic init migrations` to create migration directory. GIVEN project root / WHEN `alembic init migrations` executed / THEN `migrations/` directory created with `env.py`, `script.py.mako`, `alembic.ini` at root.

### Requirement: SQLAlchemy Integration

`migrations/env.py` MUST import `app` and `db` to autogenerate migrations. GIVEN `env.py` configured / WHEN `alembic autogenerate` runs / THEN detects model changes against current schema.

#### Scenario: Autogenerate detects new column

- GIVEN a model column added / WHEN `alembic revision --autogenerate -m "msg"` / THEN migration file contains the ADD COLUMN operation.

### Requirement: Initial Stamp

Current schema MUST be stamped as the initial migration head. GIVEN existing `instance/sigesat.db` with current structure / WHEN `alembic stamp head` / THEN alembic_version table records current head, no migrations execute.

#### Scenario: Stamp on fresh DB

- GIVEN empty DB / WHEN `alembic upgrade head` runs / THEN all migrations apply in order, alembic_version table matches head.

### Requirement: Dependencies

`requirements.txt` MUST include `alembic` and `Flask-Alembic`. GIVEN activated venv / WHEN `pip install -r requirements.txt` / THEN both packages available.

