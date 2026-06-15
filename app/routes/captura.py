from flask import Blueprint, render_template, redirect, url_for, flash, request, Response
from flask_login import login_required
from app.models import Encuesta, Pregunta, Cualitativa, Cuantitativa, RespuestaAspecto, RespuestaCualitativa, Opcion, Cliente, Servicio
from app import db
from app.helpers import calcular_promedios

captura_bp = Blueprint('captura', __name__, url_prefix='/encuestas')


@captura_bp.route('/<int:id>/capturar', methods=['GET', 'POST'])
@login_required
def capturar(id: int) -> Response | str:
    encuesta = Encuesta.query.get_or_404(id)

    if encuesta.estado == 'anulada':
        flash('No se puede capturar una encuesta anulada.', 'error')
        return redirect(url_for('encuestas.detalle', id=id))

    # Load preguntas for this encuesta
    preguntas = Pregunta.query.filter_by(id_encuesta=id).all()
    cualitativas = [p for p in preguntas if isinstance(p, Cualitativa)]
    cuantitativas = [p for p in preguntas if isinstance(p, Cuantitativa)]

    if request.method == 'POST':
        errores = []

        # Save quantitative responses (RespuestaAspecto)
        for cuant in cuantitativas:
            for cat in cuant.categorias:
                for aspecto in cat.aspectos:
                    if not aspecto.activo:
                        continue
                    importancia = request.form.get(f'importancia_{aspecto.id_aspecto}', type=int)
                    satisfaccion = request.form.get(f'satisfaccion_{aspecto.id_aspecto}', type=int)

                    if not importancia or not satisfaccion or importancia < 1 or importancia > 5 or satisfaccion < 1 or satisfaccion > 5:
                        errores.append(aspecto.nombre)
                        continue

                    existing = RespuestaAspecto.query.filter_by(
                        id_encuesta=id, id_aspecto=aspecto.id_aspecto
                    ).first()
                    if existing:
                        existing.importancia = importancia
                        existing.satisfaccion = satisfaccion
                    else:
                        db.session.add(RespuestaAspecto(
                            id_encuesta=id, id_aspecto=aspecto.id_aspecto,
                            importancia=importancia, satisfaccion=satisfaccion
                        ))

        # Save qualitative responses (RespuestaCualitativa)
        for cual in cualitativas:
            opciones = cual.opciones.all()
            value = request.form.get(f'pregunta_{cual.id_pregunta}', '').strip()
            texto_libre = request.form.get(f'texto_libre_{cual.id_pregunta}', '').strip()

            existing = RespuestaCualitativa.query.filter_by(
                id_encuesta=id, id_pregunta=cual.id_pregunta
            ).first()

            if opciones:
                # Closed question with options
                if value:
                    # Check if selected option is "Otros" — save text too
                    opcion = Opcion.query.get(int(value))
                    es_otros = opcion and 'otros' in opcion.texto_opcion.lower()

                    if existing:
                        existing.id_opcion = int(value)
                        existing.texto_libre = texto_libre if es_otros and texto_libre else None
                    else:
                        db.session.add(RespuestaCualitativa(
                            id_encuesta=id, id_pregunta=cual.id_pregunta,
                            id_opcion=int(value),
                            texto_libre=texto_libre if es_otros and texto_libre else None
                        ))
            else:
                # Open-text question
                if value:
                    if existing:
                        existing.texto_libre = value
                        existing.id_opcion = None
                    else:
                        db.session.add(RespuestaCualitativa(
                            id_encuesta=id, id_pregunta=cual.id_pregunta,
                            texto_libre=value, id_opcion=None
                        ))

        # Update step 1 fields (cliente / servicio) if user changed them
        nuevo_cod_revop = request.form.get('cod_revop', '').strip()
        nuevo_servicio_id = request.form.get('servicio_id', type=int)
        if nuevo_cod_revop and nuevo_servicio_id:
            encuesta.cod_revop = nuevo_cod_revop
            encuesta.id_servicio = nuevo_servicio_id

        if not errores:
            encuesta.estado = 'completada'

        db.session.commit()

        if errores:
            flash(f'No se pudo completar: {len(errores)} aspecto(s) con valores invalidos: {", ".join(errores[:3])}.', 'error')
        else:
            flash('Respuestas guardadas correctamente.', 'success')
        return redirect(url_for('encuestas.detalle', id=id))

    # GET: load existing responses for re-entry
    respuestas_existentes = RespuestaAspecto.query.filter_by(id_encuesta=id).all()
    respuestas_dict = {r.id_aspecto: r for r in respuestas_existentes}

    resp_cuali = RespuestaCualitativa.query.filter_by(id_encuesta=id).all()
    resp_cuali_map = {r.id_pregunta: r for r in resp_cuali}

    # Separate option-based cualitativas from text-only (sugerencias)
    cualitativas_opciones = [c for c in cualitativas if c.opciones.count() > 0]
    cualitativas_texto = [c for c in cualitativas if c.opciones.count() == 0]

    promedios = calcular_promedios(id)

    clientes = Cliente.query.filter_by(activo=True).order_by(Cliente.nombre).all()
    servicios = Servicio.query.order_by(Servicio.nombre).all()

    return render_template('encuestas/capturar.html',
                           encuesta=encuesta,
                           clientes=clientes,
                           servicios=servicios,
                           cualitativas_opciones=cualitativas_opciones,
                           cualitativas_texto=cualitativas_texto,
                           cuantitativas=cuantitativas,
                           respuestas=respuestas_dict,
                           resp_cuali_map=resp_cuali_map,
                           promedios=promedios,
                           no_chrome=True)
