"""CLI tests — flask seed and seed-questions commands."""
import os
import pytest
from app import db
from app.models import Usuario, Servicio, Pregunta, Cualitativa, Cuantitativa, Categoria, Aspecto, Opcion
from flask import current_app


class TestSeedCommand:
    """Tests for the 'flask seed' CLI command."""

    def test_seed_creates_data(self, runner, app):
        """flask seed should create admin user and services."""
        os.environ['SEED_PASSWORD'] = 'test-password-123'

        result = runner.invoke(args=['seed'])

        assert result.exit_code == 0
        assert 'Database seeded successfully' in result.output

        with app.app_context():
            assert Usuario.query.count() == 1
            assert Servicio.query.count() == 4

    def test_seed_fails_without_password(self, runner):
        """flask seed without SEED_PASSWORD should fail."""
        if 'SEED_PASSWORD' in os.environ:
            del os.environ['SEED_PASSWORD']

        result = runner.invoke(args=['seed'])
        assert result.exit_code != 0
        assert 'SEED_PASSWORD' in result.output

    def test_seed_idempotent(self, runner, app):
        """flask seed should skip if data already exists."""
        os.environ['SEED_PASSWORD'] = 'test-password-123'

        result1 = runner.invoke(args=['seed'])
        assert result1.exit_code == 0

        result2 = runner.invoke(args=['seed'])
        assert result2.exit_code == 0
        assert 'already seeded' in result2.output


class TestSeedQuestionsCommand:
    """Tests for the 'flask seed-questions' CLI command."""

    def _create_test_encuesta(self, app, suffix='001'):
        """Helper to create a test encuesta with unique cod_revop."""
        from app.models import Cliente, Servicio, Encuesta
        with app.app_context():
            cod_revop = f'TEST-{suffix}'
            cliente = Cliente.query.get(cod_revop)
            if not cliente:
                cliente = Cliente(
                    cod_revop=cod_revop,
                    nombre=f'Test Cliente {suffix}',
                    tipo='empresa_estatal'
                )
                db.session.add(cliente)
                db.session.flush()
            servicio = Servicio.query.first()
            if not servicio:
                servicio = Servicio(nombre='Test Servicio')
                db.session.add(servicio)
                db.session.flush()

            from datetime import date
            encuesta = Encuesta(
                cod_revop=cod_revop,
                id_servicio=servicio.id_servicio,
                fecha_aplicacion=date.today(),
                estado='pendiente'
            )
            db.session.add(encuesta)
            db.session.commit()
            return encuesta.id_encuesta

    def test_seed_questions_creates_structure(self, runner, app):
        """flask seed-questions should create 7 preguntas with correct structure."""
        os.environ['SEED_PASSWORD'] = 'test-password-123'

        # First seed base data
        runner.invoke(args=['seed'])

        encuesta_id = self._create_test_encuesta(app, suffix='001')

        result = runner.invoke(args=['seed-questions', '--encuesta-id', str(encuesta_id)])

        assert result.exit_code == 0
        assert '1 cuantitativa' in result.output
        assert '6 cualitativas' in result.output

        with app.app_context():
            assert Pregunta.query.filter_by(id_encuesta=encuesta_id).count() == 7
            assert Cuantitativa.query.join(Pregunta).filter(Pregunta.id_encuesta == encuesta_id).count() == 1
            assert Cualitativa.query.join(Pregunta).filter(Pregunta.id_encuesta == encuesta_id).count() == 6

            # Check cuantitativa structure: 3 categorias, 9 aspectos
            cuant = Cuantitativa.query.join(Pregunta).filter(Pregunta.id_encuesta == encuesta_id).first()
            assert cuant.categorias.count() == 3
            total_aspectos = sum(cat.aspectos.count() for cat in cuant.categorias)
            assert total_aspectos == 9

            # Check cualitativa options
            cuals = Cualitativa.query.join(Pregunta).filter(Pregunta.id_encuesta == encuesta_id).all()
            option_counts = [c.opciones.count() for c in cuals]
            assert 5 in option_counts  # motivo_eleccion, satisfaccion, comparacion
            assert 3 in option_counts  # intencion_recompra, recomendacion
            assert 0 in option_counts  # sugerencias

    def test_seed_questions_idempotent(self, runner, app):
        """flask seed-questions should skip if questions already exist."""
        os.environ['SEED_PASSWORD'] = 'test-password-123'
        runner.invoke(args=['seed'])

        encuesta_id = self._create_test_encuesta(app, suffix='002')

        result1 = runner.invoke(args=['seed-questions', '--encuesta-id', str(encuesta_id)])
        assert result1.exit_code == 0

        result2 = runner.invoke(args=['seed-questions', '--encuesta-id', str(encuesta_id)])
        assert result2.exit_code == 0
        assert 'already has questions' in result2.output

    def test_seed_questions_fails_for_missing_encuesta(self, runner, app):
        """flask seed-questions should fail for non-existent encuesta."""
        result = runner.invoke(args=['seed-questions', '--encuesta-id', '99999'])
        assert result.exit_code != 0
        assert 'not found' in result.output
