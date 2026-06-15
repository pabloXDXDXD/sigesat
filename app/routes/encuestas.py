from datetime import date

from flask import Blueprint, render_template, redirect, url_for, flash, request, Response
from flask_login import login_required
from sqlalchemy import or_

from app.models import (
    Encuesta, Cliente, Servicio, Pregunta, Cualitativa, Cuantitativa,
    RespuestaAspecto, RespuestaCualitativa, Aspecto, Categoria, Opcion,
)
from app import db
from app.helpers import calcular_promedios

encuestas_bp = Blueprint('encuestas', __name__, url_prefix='/encuestas')


def _seed_questions(encuesta_id: int) -> None:
    """Create default questions for a new encuesta using SURVEY_STRUCTURE."""
    from app.helpers import SURVEY_STRUCTURE

    cuant = Cuantitativa(
        texto='Evaluacion cuantitativa del servicio',
        id_encuesta=encuesta_id,
    )
    db.session.add(cuant)
    db.session.flush()

    for cat_data in SURVEY_STRUCTURE['categorias']:
        cat = Categoria(nombre=cat_data['nombre'], id_pregunta=cuant.id_pregunta)
        db.session.add(cat)
        db.session.flush()
        for asp_nombre in cat_data['aspectos']:
            db.session.add(Aspecto(nombre=asp_nombre, id_categoria=cat.id_categoria))

    for cual_data in SURVEY_STRUCTURE['cualitativas']:
        cual = Cualitativa(texto=cual_data['texto'], id_encuesta=encuesta_id)
        db.session.add(cual)
        db.session.flush()
        for texto_opcion in cual_data['opciones']:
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
    if request.method == 'POST':
        cod_revop = request.form.get('cod_revop', '').strip()
        servicio_id = request.form.get('servicio_id', type=int)

        if not cod_revop or not servicio_id:
            flash('Seleccioná un cliente y un servicio.', 'error')
            return redirect(url_for('encuestas.nueva'))

        encuesta = Encuesta(
            cod_revop=cod_revop,
            id_servicio=servicio_id,
            fecha_aplicacion=date.today(),
            estado='completada'
        )
        db.session.add(encuesta)
        db.session.flush()

        _seed_questions(encuesta.id_encuesta)

        # ---- Save quantitative responses (mapped by sequential temp_id) ----
        aspectos_creados = db.session.query(Aspecto).join(Categoria).join(Cuantitativa)\
            .filter(Cuantitativa.id_encuesta == encuesta.id_encuesta)\
            .order_by(Aspecto.id_aspecto).all()

        errores = []
        for temp_id, aspecto in enumerate(aspectos_creados):
            importancia = request.form.get(f'importancia_{temp_id}', type=int)
            satisfaccion = request.form.get(f'satisfaccion_{temp_id}', type=int)

            if not importancia or not satisfaccion or importancia < 1 or importancia > 5 or satisfaccion < 1 or satisfaccion > 5:
                errores.append(aspecto.nombre)
                continue

            db.session.add(RespuestaAspecto(
                id_encuesta=encuesta.id_encuesta, id_aspecto=aspecto.id_aspecto,
                importancia=importancia, satisfaccion=satisfaccion
            ))

        # ---- Save qualitative responses (mapped by sequential idx) ----
        cualitativas_creadas = Cualitativa.query\
            .filter_by(id_encuesta=encuesta.id_encuesta)\
            .order_by(Cualitativa.id_pregunta).all()

        for idx, cual in enumerate(cualitativas_creadas):
            value = request.form.get(f'pregunta_{idx}', '').strip()
            texto_libre = request.form.get(f'texto_libre_{idx}', '').strip()
            opciones = Opcion.query.filter_by(id_pregunta=cual.id_pregunta)\
                .order_by(Opcion.id_opcion).all()

            if opciones:
                if value:
                    opt_idx = int(value)
                    opcion = opciones[opt_idx] if 0 <= opt_idx < len(opciones) else None
                    if opcion:
                        es_otros = 'otros' in opcion.texto_opcion.lower()
                        db.session.add(RespuestaCualitativa(
                            id_encuesta=encuesta.id_encuesta, id_pregunta=cual.id_pregunta,
                            id_opcion=opcion.id_opcion,
                            texto_libre=texto_libre if es_otros and texto_libre else None
                        ))
            else:
                if value:
                    db.session.add(RespuestaCualitativa(
                        id_encuesta=encuesta.id_encuesta, id_pregunta=cual.id_pregunta,
                        texto_libre=value, id_opcion=None
                    ))

        if errores:
            db.session.rollback()
            flash(f'No se pudo guardar: {len(errores)} aspecto(s) con valores inválidos: {", ".join(errores[:3])}.', 'error')
            return redirect(url_for('encuestas.nueva'))

        db.session.commit()
        flash('Encuesta guardada correctamente.', 'success')
        return redirect(url_for('encuestas.detalle', id=encuesta.id_encuesta))

    # GET — render 4-step wizard
    from app.helpers import build_survey_data
    clientes = Cliente.query.filter_by(activo=True).order_by(Cliente.nombre).all()
    servicios = Servicio.query.order_by(Servicio.nombre).all()
    categorias, cualitativas_opciones, cualitativas_texto = build_survey_data()
    today = date.today().strftime('%d/%m/%Y')

    return render_template('encuestas/nueva.html',
                           clientes=clientes,
                           servicios=servicios,
                           categorias=categorias,
                           cualitativas_opciones=cualitativas_opciones,
                           cualitativas_texto=cualitativas_texto,
                           no_chrome=True,
                           today=today)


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
