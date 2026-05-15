"""Shared fixtures for SIGESAT tests."""
import pytest
from app import create_app, db


@pytest.fixture(scope='session')
def app():
    """Create application with testing configuration."""
    app = create_app('testing')

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """Create a test client."""
    return app.test_client()


@pytest.fixture
def db_session(app):
    """Provide a clean database session per test."""
    with app.app_context():
        db.create_all()
        yield db.session
        db.session.rollback()
        db.drop_all()


@pytest.fixture
def runner(app):
    """Create a CLI runner for testing Click commands."""
    return app.test_cli_runner()


@pytest.fixture
def v4_models(app):
    """Provide v4 model classes for test fixtures."""
    from app.models import (
        Pregunta, Cualitativa, Cuantitativa, Opcion,
        Categoria, Aspecto, RespuestaAspecto, RespuestaCualitativa,
        Cliente, Servicio, Encuesta
    )
    return {
        'Pregunta': Pregunta,
        'Cualitativa': Cualitativa,
        'Cuantitativa': Cuantitativa,
        'Opcion': Opcion,
        'Categoria': Categoria,
        'Aspecto': Aspecto,
        'RespuestaAspecto': RespuestaAspecto,
        'RespuestaCualitativa': RespuestaCualitativa,
        'Cliente': Cliente,
        'Servicio': Servicio,
        'Encuesta': Encuesta,
    }
