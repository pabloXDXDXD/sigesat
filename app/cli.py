import os
import click
from flask.cli import with_appcontext
from werkzeug.security import generate_password_hash


@click.command('seed')
@with_appcontext
def seed_command() -> None:
    """Seed the database with initial data (admin user, categorias, aspectos, services).

    Requires SEED_PASSWORD environment variable to be set.
    """
    from app import db
    from app.models import Usuario, Servicio, Categoria, Aspecto, Pregunta, Cuantitativa, Cualitativa, Opcion

    seed_password = os.environ.get('SEED_PASSWORD')
    if not seed_password:
        click.echo('ERROR: SEED_PASSWORD environment variable is not set.', err=True)
        raise click.Abort()

    if Usuario.query.count() > 0:
        click.echo('Database already seeded — skipping.')
        return

    # Seed admin user
    admin = Usuario(
        username='admin',
        password_hash=generate_password_hash(seed_password),
        rol='mercadotecnia'
    )
    db.session.add(admin)

    # Seed services
    for nombre in ['Desarrollo de Aplicaciones', 'Despliegue de Sistemas', 'Seguridad Informatica', 'Soporte Tecnico']:
        db.session.add(Servicio(nombre=nombre))

    db.session.commit()

    # Note: Dimensions and aspects are now created per-encuesta via seed-questions command
    click.echo('Database seeded successfully: admin user, 4 services.')
    click.echo('Run "flask seed-questions --encuesta-id <id>" to create questions for an encuesta.')


@click.command('seed-questions')
@click.option('--encuesta-id', required=True, type=int, help='ID of the encuesta to seed questions for.')
@with_appcontext
def seed_questions_command(encuesta_id: int) -> None:
    """Seed default questions (1 cuantitativa + 6 cualitativas) for an encuesta."""
    from app import db
    from app.models import Encuesta, Pregunta, Cuantitativa, Cualitativa, Categoria, Aspecto, Opcion

    encuesta = Encuesta.query.get(encuesta_id)
    if not encuesta:
        click.echo(f'ERROR: Encuesta with id={encuesta_id} not found.', err=True)
        raise click.Abort()

    if Pregunta.query.filter_by(id_encuesta=encuesta_id).count() > 0:
        click.echo(f'Encuesta {encuesta_id} already has questions — skipping.')
        return

    # 1 Cuantitativa question with 3 categorias and 12 aspectos
    cuant = Cuantitativa(
        texto='Evaluacion cuantitativa del servicio',
        id_encuesta=encuesta_id
    )
    db.session.add(cuant)
    db.session.flush()

    categorias_data = {
        'Relacion con el Cliente': [
            'Atencion al cliente',
            'Tiempo de respuesta',
            'Amabilidad del personal',
        ],
        'Cumplimiento del Contrato': [
            'Cumplimiento de plazos',
            'Calidad de entregables',
            'Comunicacion de avances',
        ],
        'Calidad Tecnica del Servicio': [
            'Funcionalidad del sistema',
            'Rendimiento',
            'Seguridad',
        ],
    }

    for cat_nombre, aspectos in categorias_data.items():
        cat = Categoria(nombre=cat_nombre, id_pregunta=cuant.id_pregunta)
        db.session.add(cat)
        db.session.flush()
        for asp_nombre in aspectos:
            db.session.add(Aspecto(nombre=asp_nombre, id_categoria=cat.id_categoria))

    # 6 Cualitativa questions with options
    cualitativa_data = [
        ('Motivo de eleccion de la entidad', [
            'Mejor servicio', 'Menor precio', 'Mayor profesionalidad',
            'Unico centro', 'Otros',
        ]),
        ('Nivel general de satisfaccion', [
            'Muy satisfecho', 'Satisfecho', 'Indiferente',
            'Insatisfecho', 'Poco satisfecho',
        ]),
        ('Comparacion con expectativas', [
            'Mucho mejor', 'Algo mejor', 'Tal como esperaba',
            'Algo peor', 'Mucho peor',
        ]),
        ('Intencion de recompra', [
            'Seguro que si', 'No sabe', 'Seguro que no',
        ]),
        ('Recomendacion a otras entidades', [
            'Seguro que si', 'No sabe', 'Seguro que no',
        ]),
        ('Sugerencias de mejora', []),  # No options — open text
    ]

    for texto, opciones in cualitativa_data:
        cual = Cualitativa(texto=texto, id_encuesta=encuesta_id)
        db.session.add(cual)
        db.session.flush()
        for texto_opcion in opciones:
            db.session.add(Opcion(texto_opcion=texto_opcion, id_pregunta=cual.id_pregunta))

    db.session.commit()
    click.echo(f'Seeded {encuesta_id}: 1 cuantitativa (3 categorias, 12 aspectos) + 6 cualitativas.')
