from datetime import date

from flask import Blueprint, render_template, redirect, url_for, flash, request, Response
from flask_login import login_required
from sqlalchemy import or_

from app.models import (
    Encuesta, Cliente, Servicio, Pregunta, Cualitativa, Cuantitativa,
    RespuestaAspecto, RespuestaCualitativa, Aspecto, Categoria, Opcion,
)
from app import db
from app.forms import EncuestaForm
from app.helpers import calcular_promedios

encuestas_bp = Blueprint('encuestas', __name__, url_prefix='/encuestas')


def _seed_questions(encuesta_id: int) -> None:
    """Create default questions for a new encuesta."""
    # Cuantitativa: 3 categorias, 12 aspectos (encuesta oficial SIGESAT)
    cuant = Cuantitativa(
        texto='Evaluacion cuantitativa del servicio',
        id_encuesta=encuesta_id,
    )
    db.session.add(cuant)
    db.session.flush()

    categorias_data = {
        'Relación con el Cliente': [
            'Profesionalidad',
            'Atención personalizada, buen trato y fluidez de comunicación',
            'Viabilidad para solicitar el servicio',
            'Prontitud del Servicio',
        ],
        'Cumplimiento del Contrato': [
            'Tiempo de respuesta ante la solicitud de oferta',
            'Cumplimiento de las exigencias del contrato',
            'Cumplimiento del cronograma pactado',
            'Posibilidad de nueva solicitud de servicio',
        ],
        'Calidad Técnica del Servicio': [
            'Fiabilidad de la información',
            'Experiencia y trabajo en equipo',
            'Calidad y responsabilidad ante el trabajo',
            'Aplicación y utilización de normas y procedimientos',
        ],
    }

    for cat_nombre, aspectos in categorias_data.items():
        cat = Categoria(nombre=cat_nombre, id_pregunta=cuant.id_pregunta)
        db.session.add(cat)
        db.session.flush()
        for asp_nombre in aspectos:
            db.session.add(Aspecto(nombre=asp_nombre, id_categoria=cat.id_categoria))

    # Cualitativas — opciones fieles a la encuesta original
    cualitativa_data = [
        ('¿Por qué escogió a la entidad para el servicio que solicita?', [
            'Mejor servicio', 'Menor precio', 'Mayor profesionalidad',
            'Único centro que realiza el servicio', 'Otros aspectos',
        ]),
        ('En general ¿Cómo se sintió usted con el servicio recibido?', [
            'Muy satisfecho', 'Satisfecho', 'Indiferente', 'Insatisfecho', 'Poco satisfecho',
        ]),
        ('El servicio recibido le resultó:', [
            'Mucho mejor de lo esperado', 'Algo mejor de lo esperado',
            'Tal como lo esperaba', 'Algo peor de lo esperado', 'Mucho peor de lo esperado',
        ]),
        ('¿Piensa volver a elegir nuestro servicio?', [
            'Seguro que sí', 'No se', 'Seguro que no',
        ]),
        ('¿Recomendaría nuestro servicio a otra entidad?', [
            'Seguro que sí', 'No se', 'Seguro que no',
        ]),
        ('Sugerencias de mejora', []),  # texto libre
    ]

    for texto, opciones in cualitativa_data:
        cual = Cualitativa(texto=texto, id_encuesta=encuesta_id)
        db.session.add(cual)
        db.session.flush()
        for texto_opcion in opciones:
            db.session.add(Opcion(texto_opcion=texto_opcion, id_pregunta=cual.id_pregunta))


@encuestas_bp.route('/')
@login_required
def listar() -> str:
    page = request.args.get('page', 1, type=int)
    cod_revop = request.args.get('cliente_id', '')
    servicio_id = request.args.get('servicio_id', type=int)
    q = request.args.get('q', '').strip()

    query = Encuesta.query.join(Cliente).join(Servicio).order_by(Encuesta.fecha_aplicacion.desc())

    if cod_revop:
        query = query.filter(Encuesta.cod_revop == cod_revop)
    if servicio_id:
        query = query.filter(Encuesta.id_servicio == servicio_id)
    if q:
        query = query.filter(
            or_(
                Cliente.nombre.ilike(f'%{q}%'),
                Servicio.nombre.ilike(f'%{q}%'),
            )
        )

    pagination = query.paginate(page=page, per_page=15, error_out=False)
    encuestas = pagination.items
    clientes = Cliente.query.filter_by(activo=True).order_by(Cliente.nombre).all()
    servicios = Servicio.query.order_by(Servicio.nombre).all()

    return render_template('encuestas/listar.html',
                         encuestas=encuestas, pagination=pagination,
                         clientes=clientes, servicios=servicios,
                         filtro_cliente=cod_revop, filtro_servicio=servicio_id, q=q)


@encuestas_bp.route('/nueva', methods=['GET', 'POST'])
@login_required
def nueva() -> Response | str:
    form = EncuestaForm()
    if form.validate_on_submit():
        encuesta = Encuesta(
            cod_revop=form.cod_revop.data,
            id_servicio=form.servicio_id.data,
            fecha_aplicacion=date.today(),
            estado='completada'
        )
        db.session.add(encuesta)
        db.session.flush()

        # Auto-create questions for this encuesta
        _seed_questions(encuesta.id_encuesta)

        db.session.commit()
        flash('Encuesta creada correctamente.', 'success')
        return redirect(url_for('captura.capturar', id=encuesta.id_encuesta))

    # Set default date for display
    today = date.today().strftime('%d/%m/%Y')
    return render_template('encuestas/nueva.html', form=form, no_chrome=True, today=today)


@encuestas_bp.route('/<int:id>')
@login_required
def detalle(id: int) -> str:
    encuesta = Encuesta.query.get_or_404(id)
    promedios = calcular_promedios(id)

    # Load preguntas hierarchy
    preguntas = Pregunta.query.filter_by(id_encuesta=id).all()
    cualitativas = [p for p in preguntas if isinstance(p, Cualitativa)]
    cuantitativas = [p for p in preguntas if isinstance(p, Cuantitativa)]

    # Load qualitative responses
    resp_cuali = RespuestaCualitativa.query.filter_by(id_encuesta=id).all()
    resp_cuali_map = {r.id_pregunta: r for r in resp_cuali}

    # Load categoria->aspecto hierarchy for cuantitativas
    aspectos_por_cat = {}
    for cuant in cuantitativas:
        for cat in cuant.categorias:
            aspectos = Aspecto.query.filter_by(id_categoria=cat.id_categoria, activo=True).all()
            aspectos_por_cat[cat] = aspectos

    return render_template('encuestas/detalle.html',
                         encuesta=encuesta,
                         promedios=promedios,
                         cualitativas=cualitativas,
                         resp_cuali_map=resp_cuali_map,
                         aspectos_por_cat=aspectos_por_cat)


@encuestas_bp.route('/<int:id>/anular', methods=['POST'])
@login_required
def anular(id: int) -> Response:
    encuesta = Encuesta.query.get_or_404(id)
    encuesta.estado = 'anulada'
    db.session.commit()
    flash('Encuesta anulada.', 'warning')
    return redirect(url_for('encuestas.listar'))
