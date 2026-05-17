from typing import Any, Dict

from flask import Blueprint, render_template, request, jsonify, send_file, Response
from flask_login import login_required
from app.models import Cliente, Servicio, Encuesta
from app.utils.reportes import get_datos_consolidados, get_datos_tendencias, generar_pdf, generar_excel

reportes_bp = Blueprint('reportes', __name__, url_prefix='/reportes')


@reportes_bp.route('/')
@login_required
def index() -> str:
    clientes = Cliente.query.filter_by(activo=True).order_by(Cliente.nombre).all()
    servicios = Servicio.query.order_by(Servicio.nombre).all()
    return render_template('reportes/reportes.html', clientes=clientes, servicios=servicios)


@reportes_bp.route('/datos')
@login_required
def datos() -> Response:
    data = get_datos_consolidados(
        cliente_id=request.args.get('cliente_id', ''),
        servicio_id=request.args.get('servicio_id', type=int),
        fecha_desde=request.args.get('fecha_desde'),
        fecha_hasta=request.args.get('fecha_hasta'),
    )
    # Calculate total surveys count for the KPI
    query = Encuesta.query.filter_by(estado='completada')
    if request.args.get('cliente_id'):
        query = query.filter_by(cod_revop=request.args['cliente_id'])
    if request.args.get('servicio_id'):
        query = query.filter_by(servicio_id=request.args.get('servicio_id', type=int))
    if request.args.get('fecha_desde'):
        from datetime import datetime
        query = query.filter(Encuesta.fecha_aplicacion >= datetime.strptime(request.args['fecha_desde'], '%Y-%m-%d').date())
    if request.args.get('fecha_hasta'):
        from datetime import datetime
        query = query.filter(Encuesta.fecha_aplicacion <= datetime.strptime(request.args['fecha_hasta'], '%Y-%m-%d').date())
    total_encuestas = query.count()
    result = list(data.values())
    # Attach total_encuestas to the first item (or create a wrapper if empty)
    if result:
        result[0]['total_encuestas'] = total_encuestas
    else:
        result = [{'total_encuestas': total_encuestas}]
    return jsonify(result)


@reportes_bp.route('/tendencias/datos')
@login_required
def tendencias_datos() -> Response:
    data = get_datos_tendencias(
        servicio_id=request.args.get('servicio_id', type=int),
        meses=request.args.get('meses', 12, type=int),
    )
    return jsonify(data)


@reportes_bp.route('/exportar/pdf')
@login_required
def exportar_pdf() -> Response:
    filtros_desc = ', '.join(f'{k}={v}' for k, v in request.args.items() if v)
    datos = get_datos_consolidados(
        cliente_id=request.args.get('cliente_id', ''),
        servicio_id=request.args.get('servicio_id', type=int),
        fecha_desde=request.args.get('fecha_desde'),
        fecha_hasta=request.args.get('fecha_hasta'),
    )
    pdf = generar_pdf(datos, filtros_desc)
    return send_file(pdf, mimetype='application/pdf', as_attachment=True, download_name='reporte_sigesat.pdf')


@reportes_bp.route('/exportar/excel')
@login_required
def exportar_excel() -> Response:
    filtros: Dict[str, Any] = {
        'cliente_id': request.args.get('cliente_id', ''),
        'servicio_id': request.args.get('servicio_id', type=int),
        'fecha_desde': request.args.get('fecha_desde'),
        'fecha_hasta': request.args.get('fecha_hasta'),
    }
    excel = generar_excel({k: v for k, v in filtros.items() if v})
    return send_file(excel, mimetype='application/vnd.openxmlformats-offdedocument.spreadsheetml.sheet',
                     as_attachment=True, download_name='reporte_sigesat.xlsx')
