import os
import logging
import re
from logging.handlers import RotatingFileHandler

from flask import Flask, redirect, url_for, render_template, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, current_user
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
csrf = CSRFProtect()
migrate = Migrate()
limiter = Limiter(
    key_func=get_remote_address,
    storage_uri='memory://',
)


def create_app(config: str = 'development') -> Flask:
    """Create Flask app.

    Args:
        config: config class path (e.g. 'config.DevelopmentConfig')
                or short name: 'development', 'production', 'testing'
    """
    config_map = {
        'development': 'config.DevelopmentConfig',
        'production': 'config.ProductionConfig',
        'testing': 'config.TestingConfig',
    }
    config_class = config_map.get(config, config)

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    # Ensure instance folder exists
    os.makedirs(app.instance_path, exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db, render_as_batch=True)
    limiter.init_app(app)

    # Register custom Jinja2 tests
    @app.template_test('match')
    def match_test(value, pattern):
        return re.search(pattern, value) is not None

    # Register blueprints
    from app.routes.auth import auth_bp
    app.register_blueprint(auth_bp)

    from app.routes.clientes import clientes_bp
    app.register_blueprint(clientes_bp)

    from app.routes.captura import captura_bp
    app.register_blueprint(captura_bp)

    from app.routes.encuestas import encuestas_bp
    app.register_blueprint(encuestas_bp)

    from app.routes.reportes import reportes_bp
    app.register_blueprint(reportes_bp)

    # Register CLI commands
    from app.cli import seed_command, seed_questions_command
    app.cli.add_command(seed_command)
    app.cli.add_command(seed_questions_command)

    # Root route
    @app.route('/')
    def root():
        if current_user.is_authenticated:
            return redirect(url_for('auth.dashboard'))
        return redirect(url_for('auth.login'))

    # === Breadcrumb context processor ===
    _BREADCRUMB_MAP = {
        'auth.dashboard': 'Inicio',
        'clientes.listar': 'Clientes',
        'clientes.nuevo': 'Nuevo Cliente',
        'clientes.editar': 'Editar Cliente',
        'encuestas.listar': 'Encuestas',
        'encuestas.nueva': 'Nueva Encuesta',
        'encuestas.detalle': 'Detalle Encuesta',
        'captura.capturar': 'Capturar Encuesta',
        'reportes.index': 'Reportes',
    }

    @app.context_processor
    def inject_breadcrumb():
        ep = request.endpoint or ''
        return {'breadcrumb': _BREADCRUMB_MAP.get(ep, ep.split('.')[-1].capitalize())}

    # === Content Security Policy ===
    @app.after_request
    def add_csp_headers(response):
        csp = (
            "default-src 'self'; "
            "script-src 'self' https://cdn.jsdelivr.net 'unsafe-inline'; "
            "style-src 'self' https://cdn.jsdelivr.net https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css https://fonts.googleapis.com 'unsafe-inline'; "
            "font-src 'self' https://cdn.jsdelivr.net https://fonts.gstatic.com; "
            "img-src 'self' data:; "
            "connect-src 'self'; "
            "form-action 'self'; "
            "frame-ancestors 'none'; "
            "base-uri 'self'"
        )
        response.headers['Content-Security-Policy'] = csp
        return response

    # === Error Handlers ===
    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(e):
        db.session.rollback()
        return render_template('errors/500.html'), 500

    # === Structured Logging ===
    if not app.debug and not app.testing:
        os.makedirs('logs', exist_ok=True)
        file_handler = RotatingFileHandler(
            'logs/sigesat.log', maxBytes=1024 * 1024, backupCount=5
        )
        file_handler.setLevel(logging.ERROR)
        formatter = logging.Formatter(
            '%(asctime)s %(levelname)s [%(name)s] %(message)s'
        )
        file_handler.setFormatter(formatter)
        app.logger.addHandler(file_handler)

        stream_handler = logging.StreamHandler()
        stream_handler.setLevel(logging.INFO)
        stream_handler.setFormatter(formatter)
        app.logger.addHandler(stream_handler)
        app.logger.setLevel(logging.INFO)
        app.logger.info('SIGESAT application starting')

    return app


# Import models so Flask-Migrate can detect them during alembic autogenerate
import app.models  # noqa: F401
