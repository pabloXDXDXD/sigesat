from flask import Blueprint, render_template, redirect, url_for, flash, request, Response
from flask_login import login_required
from app.models import Encuesta, Cliente, Servicio, Pregunta, Cualitativa, Cuantitativa, RespuestaAspecto, RespuestaCualitativa, Aspecto
from app import db
from app.forms import EncuestaForm
from app.helpers import calcular_promedios

encuestas_bp = Blueprint('encuestas', __name__, url_prefix='/encuestas')


@encuestas_bp.route('/')
@login_required
def listar() -> str:
    page = request.args.get('page', 1, type=int)
    cod_revop = request.args.get('cliente_id', '')
    servicio_id = request.args.get('servicio_id', type=int)
    estado = request.args.get('estado', '').strip()

    query = Encuesta.query.order_by(Encuesta.fecha_aplicacion.desc())

    if cod_revop:
        query = query.filter_by(cod_revop=cod_revop)
    if servicio_id:
        query = query.filter_by(servicio_id=servicio_id)
    if estado:
        query = query.filter_by(estado=estado)

    pagination = query.paginate(page=page, per_page=15, error_out=False)
    encuestas = pagination.items
    clientes = Cliente.query.filter_by(activo=True).order_by(Cliente.nombre).all()
    servicios = Servicio.query.order_by(Servicio.nombre).all()

    return render_template('encuestas/listar.html',
                         encuestas=encuestas, pagination=pagination,
                         clientes=clientes, servicios=servicios,
                         filtro_cliente=cod_revop, filtro_servicio=servicio_id, filtro_estado=estado)


@encuestas_bp.route('/nueva', methods=['GET', 'POST'])
@login_required
def nueva() -> Response | str:
    form = EncuestaForm()
    if form.validate_on_submit():
        encuesta = Encuesta(
            cod_revop=form.cod_revop.data,
            servicio_id=form.servicio_id.data,
            fecha_aplicacion=form.fecha_aplicacion.data,
            estado='pendiente'
        )
        db.session.add(encuesta)
        db.session.commit()
        flash('Encuesta creada correctamente.', 'success')
        return redirect(url_for('encuestas.listar'))
    return render_template('encuestas/nueva.html', form=form)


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
