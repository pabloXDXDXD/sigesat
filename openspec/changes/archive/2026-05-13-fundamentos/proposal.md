# Proposal: Fundamentos — Project Scaffold and Foundation

## Intent

First change of SIGESAT. Establish the project structure, database models, authentication, and base UI layout so subsequent changes can add features on a solid foundation.

## Scope

### In Scope
- Project directory structure (Flask factory pattern, blueprints)
- All SQLAlchemy models (Cliente, Encuesta, Dimension, Aspecto, Servicio, Respuesta, RespuestaCualitativa, Usuario)
- SQLite database initialization
- Flask application factory (create_app)
- Environment-based config (dev/production/testing)
- Dependencies (requirements.txt)
- Flask-Login authentication (single role, seed user)
- Base Bootstrap 5 layout (nav, sidebar)
- Static assets setup (CSS, JS directories)

### Out of Scope
- CRUD operations for any entity
- Survey response capture
- Report generation
- Admin module
- Tests

## Capabilities

### New Capabilities
- `project-scaffold`: Flask factory, config classes, requirements.txt, directory structure
- `data-models`: All SQLAlchemy models, DB init, model relationships
- `user-auth`: Flask-Login setup, login/logout blueprint, seed user
- `base-layout`: Bootstrap 5 shell, nav, sidebar, flash messages

### Modified Capabilities
None — first change, no existing specs.

## Approach

Flask application factory (`create_app` in `app/__init__.py`) initializes SQLAlchemy, Flask-Login, and registers blueprints. Models in `app/models.py`. Config is environment-based in `config.py` (DevConfig, ProdConfig, TestConfig). SQLite database auto-creates at `instance/sigesat.db`. Auth blueprint handles login/logout. `base.html` provides the Bootstrap 5 shell with navigation and sidebar.

## Affected Areas

| Area | Impact | Description |
|------|--------|-------------|
| `sigesat/app/__init__.py` | New | Flask factory, DB init, login manager |
| `sigesat/app/models.py` | New | All SQLAlchemy models |
| `sigesat/app/routes/auth.py` | New | Login/logout blueprint |
| `sigesat/app/templates/base.html` | New | Bootstrap 5 layout |
| `sigesat/app/templates/auth/login.html` | New | Login page |
| `sigesat/app/static/css/` | New | Custom styles directory |
| `sigesat/app/static/js/` | New | Custom JS directory |
| `sigesat/config.py` | New | Environment config classes |
| `sigesat/requirements.txt` | New | Python dependencies |
| `sigesat/run.py` | New | Application entry point |

## Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Model relationship misconfiguration | Low | Review entity diagram from stack1.txt before coding |
| SQLite path resolution in production | Low | Use absolute path resolution in config |

## Rollback Plan

Delete the project directory and `openspec/changes/fundamentos/` folder.

## Dependencies

- Python 3.8+
- pip package manager

## Success Criteria

- [ ] `python run.py` starts Flask without errors
- [ ] `instance/sigesat.db` created with all model tables
- [ ] Seed user can log in via `/auth/login`
- [ ] Base template renders with Bootstrap 5, nav, sidebar
