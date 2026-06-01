import io
from datetime import datetime
from typing import Any, Dict, List, Optional
from sqlalchemy import func
from app import db
from app.models import Encuesta, RespuestaAspecto, Aspecto, Categoria, Cliente, Servicio, RespuestaCualitativa, Pregunta, Cualitativa


def _apply_filtros(query, cliente_id=None, servicio_id=None, fecha_desde=None, fecha_hasta=None):
    """Apply common filters to a query."""
    if cliente_id:
        query = query.filter(Encuesta.cod_revop == cliente_id)
    if servicio_id:
        query = query.filter(Encuesta.id_servicio == servicio_id)
    if fecha_desde:
        query = query.filter(Encuesta.fecha_aplicacion >= datetime.strptime(fecha_desde, '%Y-%m-%d').date())
    if fecha_hasta:
        query = query.filter(Encuesta.fecha_aplicacion <= datetime.strptime(fecha_hasta, '%Y-%m-%d').date())
    return query


def _apply_filtros_obj(query, filtros):
    """Apply filters from a dict object."""
    return _apply_filtros(
        query,
        cliente_id=filtros.get('cliente_id'),
        servicio_id=filtros.get('servicio_id'),
        fecha_desde=filtros.get('fecha_desde'),
        fecha_hasta=filtros.get('fecha_hasta'),
    )


def get_datos_consolidados(
    cliente_id: Optional[str] = None,
    servicio_id: Optional[int] = None,
    fecha_desde: Optional[str] = None,
    fecha_hasta: Optional[str] = None,
) -> Dict[int, Any]:
    """Get consolidated averages for the report."""
    query = db.session.query(
        Aspecto.id_aspecto.label('aspecto_id'),
        Aspecto.nombre.label('aspecto_nombre'),
        Categoria.id_categoria.label('categoria_id'),
        Categoria.nombre.label('categoria_nombre'),
        func.avg(RespuestaAspecto.importancia).label('prom_importancia'),
        func.avg(RespuestaAspecto.satisfaccion).label('prom_satisfaccion'),
        func.count(RespuestaAspecto.id_respuesta).label('total_respuestas')
    ).join(Aspecto, RespuestaAspecto.id_aspecto == Aspecto.id_aspecto
    ).join(Categoria, Aspecto.id_categoria == Categoria.id_categoria
    ).join(Encuesta, RespuestaAspecto.id_encuesta == Encuesta.id_encuesta
    ).filter(Encuesta.estado == 'completada')

    query = _apply_filtros(query, cliente_id, servicio_id, fecha_desde, fecha_hasta)

    query = query.group_by(Aspecto.id_aspecto, Categoria.id_categoria).order_by(Categoria.id_categoria, Aspecto.nombre)
    rows = query.all()

    # Organize by categoria
    categorias: Dict[int, Any] = {}
    for r in rows:
        cat_id = r.categoria_id
        if cat_id not in categorias:
            categorias[cat_id] = {
                'nombre': r.categoria_nombre,
                'aspectos': [],
                'prom_importancia': 0,
                'prom_satisfaccion': 0,
            }
        categorias[cat_id]['aspectos'].append({
            'id': r.aspecto_id,
            'nombre': r.aspecto_nombre,
            'prom_importancia': round(float(r.prom_importancia), 2) if r.prom_importancia else 0,
            'prom_satisfaccion': round(float(r.prom_satisfaccion), 2) if r.prom_satisfaccion else 0,
            'brecha': round(float(r.prom_importancia or 0) - float(r.prom_satisfaccion or 0), 2),
        })

    # Calculate categoria averages
    for cat in categorias.values():
        if cat['aspectos']:
            imp_sum = sum(a['prom_importancia'] for a in cat['aspectos'])
            sat_sum = sum(a['prom_satisfaccion'] for a in cat['aspectos'])
            count = len(cat['aspectos'])
            cat['prom_importancia'] = round(imp_sum / count, 2)
            cat['prom_satisfaccion'] = round(sat_sum / count, 2)

    return categorias


def get_datos_tendencias(
    cliente_id: Optional[str] = None,
    servicio_id: Optional[int] = None,
    meses: int = 12,
    fecha_desde: Optional[str] = None,
    fecha_hasta: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Get monthly averages for trend chart."""
    query = db.session.query(
        func.strftime('%Y-%m', Encuesta.fecha_aplicacion).label('periodo'),
        func.avg(RespuestaAspecto.importancia).label('prom_importancia'),
        func.avg(RespuestaAspecto.satisfaccion).label('prom_satisfaccion'),
        func.count(RespuestaAspecto.id_respuesta).label('total')
    ).join(RespuestaAspecto, Encuesta.id_encuesta == RespuestaAspecto.id_encuesta
    ).filter(Encuesta.estado == 'completada')

    query = _apply_filtros(query, cliente_id, servicio_id, fecha_desde, fecha_hasta)

    # Use explicit date range if provided, otherwise fall back to meses
    if not fecha_desde and not fecha_hasta:
        from dateutil.relativedelta import relativedelta
        hoy = datetime.now().date()
        fecha_limite = hoy - relativedelta(months=meses)
        query = query.filter(Encuesta.fecha_aplicacion >= fecha_limite)

    query = query.group_by('periodo').order_by('periodo')
    return [{
        'periodo': r.periodo,
        'prom_importancia': round(float(r.prom_importancia), 2) if r.prom_importancia else 0,
        'prom_satisfaccion': round(float(r.prom_satisfaccion), 2) if r.prom_satisfaccion else 0,
    } for r in query.all()]


def get_globales(
    cliente_id: Optional[str] = None,
    servicio_id: Optional[int] = None,
    fecha_desde: Optional[str] = None,
    fecha_hasta: Optional[str] = None,
) -> Dict[str, Any]:
    """Get global KPIs across all aspects."""
    query = db.session.query(
        func.avg(RespuestaAspecto.importancia).label('prom_importancia'),
        func.avg(RespuestaAspecto.satisfaccion).label('prom_satisfaccion'),
        func.count(RespuestaAspecto.id_respuesta).label('total_respuestas')
    ).join(Encuesta, RespuestaAspecto.id_encuesta == Encuesta.id_encuesta
    ).filter(Encuesta.estado == 'completada')

    query = _apply_filtros(query, cliente_id, servicio_id, fecha_desde, fecha_hasta)

    row = query.first()
    prom_imp = round(float(row.prom_importancia), 2) if row.prom_importancia else 0
    prom_sat = round(float(row.prom_satisfaccion), 2) if row.prom_satisfaccion else 0

    encuestas_query = Encuesta.query.filter_by(estado='completada')
    encuestas_query = _apply_filtros(encuestas_query, cliente_id, servicio_id, fecha_desde, fecha_hasta)
    total_encuestas = encuestas_query.count()

    return {
        'prom_importancia': prom_imp,
        'prom_satisfaccion': prom_sat,
        'brecha_general': round(prom_imp - prom_sat, 2),
        'total_encuestas': total_encuestas,
    }


def get_aspectos_tabla(
    cliente_id: Optional[str] = None,
    servicio_id: Optional[int] = None,
    fecha_desde: Optional[str] = None,
    fecha_hasta: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Get a flat list of all aspects with metrics, grouped by name only."""
    query = db.session.query(
        Aspecto.nombre.label('nombre'),
        func.avg(RespuestaAspecto.importancia).label('prom_importancia'),
        func.avg(RespuestaAspecto.satisfaccion).label('prom_satisfaccion'),
        func.count(RespuestaAspecto.id_respuesta).label('total_respuestas')
    ).join(Aspecto, RespuestaAspecto.id_aspecto == Aspecto.id_aspecto
    ).join(Encuesta, RespuestaAspecto.id_encuesta == Encuesta.id_encuesta
    ).filter(Encuesta.estado == 'completada')

    query = _apply_filtros(query, cliente_id, servicio_id, fecha_desde, fecha_hasta)

    # Group by name only to merge aspects from different survey structures
    query = query.group_by(Aspecto.nombre)
    rows = query.all()

    aspectos = []
    for r in rows:
        prom_sat = round(float(r.prom_satisfaccion), 2) if r.prom_satisfaccion else 0
        prom_imp = round(float(r.prom_importancia), 2) if r.prom_importancia else 0
        aspectos.append({
            'nombre': r.nombre,
            'prom_importancia': prom_imp,
            'prom_satisfaccion': prom_sat,
            'brecha': round(prom_imp - prom_sat, 2),
        })

    return sorted(aspectos, key=lambda x: x['nombre'])


def get_top_aspectos(
    cliente_id: Optional[str] = None,
    servicio_id: Optional[int] = None,
    fecha_desde: Optional[str] = None,
    fecha_hasta: Optional[str] = None,
) -> Dict[str, List[Dict[str, Any]]]:
    """Get all aspects with satisfaction > 3 (best) and < 3 (needs improvement)."""
    query = db.session.query(
        Aspecto.id_aspecto.label('aspecto_id'),
        Aspecto.nombre.label('nombre'),
        Categoria.nombre.label('categoria'),
        func.avg(RespuestaAspecto.importancia).label('prom_importancia'),
        func.avg(RespuestaAspecto.satisfaccion).label('prom_satisfaccion')
    ).join(Aspecto, RespuestaAspecto.id_aspecto == Aspecto.id_aspecto
    ).join(Categoria, Aspecto.id_categoria == Categoria.id_categoria
    ).join(Encuesta, RespuestaAspecto.id_encuesta == Encuesta.id_encuesta
    ).filter(Encuesta.estado == 'completada')

    query = _apply_filtros(query, cliente_id, servicio_id, fecha_desde, fecha_hasta)

    query = query.group_by(Aspecto.id_aspecto, Categoria.id_categoria)
    rows = query.all()

    aspectos = []
    for r in rows:
        prom_sat = round(float(r.prom_satisfaccion), 2) if r.prom_satisfaccion else 0
        prom_imp = round(float(r.prom_importancia), 2) if r.prom_importancia else 0
        aspectos.append({
            'id': r.aspecto_id,
            'nombre': r.nombre,
            'categoria': r.categoria,
            'prom_importancia': prom_imp,
            'prom_satisfaccion': prom_sat,
            'brecha': round(prom_imp - prom_sat, 2),
        })

    # Best: satisfaction > 3, sorted descending
    mejores = sorted(
        [a for a in aspectos if a['prom_satisfaccion'] > 3],
        key=lambda x: x['prom_satisfaccion'],
        reverse=True,
    )
    # Worst: satisfaction < 3, sorted ascending (worst first)
    peores = sorted(
        [a for a in aspectos if a['prom_satisfaccion'] < 3],
        key=lambda x: x['prom_satisfaccion'],
    )

    return {
        'mejores': mejores,
        'peores': peores,
    }


def get_respuestas_cualitativas(
    cliente_id: Optional[str] = None,
    servicio_id: Optional[int] = None,
    fecha_desde: Optional[str] = None,
    fecha_hasta: Optional[str] = None,
    limit: int = 20,
) -> List[Dict[str, Any]]:
    """Get latest open-text responses: 'Sugerencias de mejora' AND 'Otros' write-ins."""
    from app.models import Opcion

    query = db.session.query(
        Encuesta.fecha_aplicacion,
        Cliente.nombre.label('cliente_nombre'),
        Servicio.nombre.label('servicio_nombre'),
        Pregunta.texto.label('pregunta_texto'),
        RespuestaCualitativa.texto_libre.label('texto_libre')
    ).join(RespuestaCualitativa, Encuesta.id_encuesta == RespuestaCualitativa.id_encuesta
    ).join(Cliente, Encuesta.cod_revop == Cliente.cod_revop
    ).join(Servicio, Encuesta.id_servicio == Servicio.id_servicio
    ).join(Pregunta, RespuestaCualitativa.id_pregunta == Pregunta.id_pregunta
    ).filter(Encuesta.estado == 'completada'
    ).filter(RespuestaCualitativa.texto_libre.isnot(None)
    ).filter(RespuestaCualitativa.texto_libre != '')

    query = _apply_filtros(query, cliente_id, servicio_id, fecha_desde, fecha_hasta)

    query = query.order_by(Encuesta.fecha_aplicacion.desc()).limit(limit)
    rows = query.all()

    return [{
        'texto_respuesta': r.texto_libre,
        'pregunta': r.pregunta_texto,
        'fecha_aplicacion': str(r.fecha_aplicacion),
        'nombre_cliente': r.cliente_nombre,
        'nombre_servicio': r.servicio_nombre,
    } for r in rows]


def get_estadisticas_cualitativas(
    cliente_id: Optional[str] = None,
    servicio_id: Optional[int] = None,
    fecha_desde: Optional[str] = None,
    fecha_hasta: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Get aggregated stats for closed qualitative questions.
    
    Approach: query responses grouped by question+option, then build the option
    text lookup separately. This avoids the SQLAlchemy legacy join issue that
    creates a Cartesian product when joining multiple entities.
    """
    from app.models import Opcion

    # Step 1: Build option text lookup BEFORE joining (avoids cross-contamination)
    all_opciones = Opcion.query.all()
    opcion_map = {o.id_opcion: o.texto_opcion for o in all_opciones}

    # Step 2: Get counts per response, grouped by question text and option id
    # CRITICAL: must join RespuestaCualitativa -> Pregunta to avoid Cartesian product
    query = db.session.query(
        Pregunta.id_pregunta,
        Pregunta.texto.label('pregunta_texto'),
        RespuestaCualitativa.id_opcion,
        func.count(RespuestaCualitativa.id_respuesta).label('cantidad')
    ).join(RespuestaCualitativa, Pregunta.id_pregunta == RespuestaCualitativa.id_pregunta
    ).join(Encuesta, RespuestaCualitativa.id_encuesta == Encuesta.id_encuesta
    ).filter(Encuesta.estado == 'completada'
    ).filter(Pregunta.tipo == 'cualitativa'
    ).filter(RespuestaCualitativa.id_opcion.isnot(None))

    query = _apply_filtros(query, cliente_id, servicio_id, fecha_desde, fecha_hasta)

    query = query.group_by(Pregunta.texto, RespuestaCualitativa.id_opcion
    ).order_by(Pregunta.texto, RespuestaCualitativa.id_opcion)
    rows = query.all()

    # Step 3: Organize by question text (aggregate across all survey instances)
    preguntas: Dict[str, Dict[str, Any]] = {}
    for r in rows:
        qtext = r.pregunta_texto
        if qtext not in preguntas:
            preguntas[qtext] = {'texto': qtext, 'opciones': {}}
        texto_opcion = opcion_map.get(r.id_opcion, f'(opcion #{r.id_opcion})')
        # Accumulate counts across all instances of the same question
        preguntas[qtext]['opciones'][texto_opcion] = preguntas[qtext]['opciones'].get(texto_opcion, 0) + r.cantidad

    # Step 4: Calculate totals and percentages per question
    result = []
    for qtext, data in preguntas.items():
        total = sum(data['opciones'].values())
        sorted_opciones = sorted(data['opciones'].items(), key=lambda x: x[1], reverse=True)
        opciones_list = []
        for opcion_texto, cantidad in sorted_opciones:
            opciones_list.append({
                'opcion': opcion_texto,
                'cantidad': cantidad,
                'porcentaje': round((cantidad / total) * 100, 1) if total > 0 else 0,
            })

        # Collect "Otros" write-in texts for this question
        otros_texts = []
        has_otros_option = any('otros' in o.texto_opcion.lower() for o in all_opciones if o.id_pregunta in [
            p.id_pregunta for p in Pregunta.query.filter_by(texto=qtext).all()
        ])
        if has_otros_option:
            otros_rows = db.session.query(
                RespuestaCualitativa.texto_libre
            ).join(Pregunta, Pregunta.id_pregunta == RespuestaCualitativa.id_pregunta
            ).join(Encuesta, Encuesta.id_encuesta == RespuestaCualitativa.id_encuesta
            ).filter(Encuesta.estado == 'completada'
            ).filter(Pregunta.texto == qtext
            ).filter(RespuestaCualitativa.texto_libre.isnot(None)
            ).filter(RespuestaCualitativa.texto_libre != ''
            ).all()
            otros_texts = [r.texto_libre for r in otros_rows]

        result.append({
            'pregunta': data['texto'],
            'total_respuestas': total,
            'opciones': opciones_list,
            'otros_textos': otros_texts,
        })

    return result


def generar_pdf(datos: Dict[int, Any], filtros: str) -> io.BytesIO:
    """Generate PDF report using ReportLab."""
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph('SIGESAT - Reporte de Satisfaccion', styles['Title']))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f'Generado: {datetime.now().strftime("%d/%m/%Y %H:%M")}', styles['Normal']))
    if filtros:
        story.append(Paragraph(f'Filtros: {filtros}', styles['Normal']))
    story.append(Spacer(1, 20))

    for cat in datos.values():
        story.append(Paragraph(f'<b>{cat["nombre"]}</b>', styles['Heading2']))
        story.append(Paragraph(f'Promedio Importancia: {cat["prom_importancia"]} | Satisfaccion: {cat["prom_satisfaccion"]}', styles['Normal']))
        story.append(Spacer(1, 6))

        if cat['aspectos']:
            data = [['Aspecto', 'Importancia', 'Satisfaccion', 'Brecha']]
            for a in cat['aspectos']:
                data.append([a['nombre'], str(a['prom_importancia']), str(a['prom_satisfaccion']), str(a['brecha'])])

            t = Table(data, colWidths=[200, 80, 80, 80])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
            ]))
            story.append(t)
        story.append(Spacer(1, 12))

    doc.build(story)
    buffer.seek(0)
    return buffer


def generar_excel(filtros: Dict[str, Any]) -> io.BytesIO:
    """Generate Excel report using openpyxl."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    wb = Workbook()

    # Sheet 1: Consolidated
    ws = wb.active
    ws.title = 'Consolidado'
    ws.append(['Categoria', 'Aspecto', 'Prom. Importancia', 'Prom. Satisfaccion', 'Brecha'])

    datos = get_datos_consolidados(**filtros)
    for cat in datos.values():
        for a in cat['aspectos']:
            ws.append([cat['nombre'], a['nombre'], a['prom_importancia'], a['prom_satisfaccion'], a['brecha']])

    # Sheet 2: Encuestas
    ws2 = wb.create_sheet('Encuestas')
    ws2.append(['ID', 'Cliente', 'Servicio', 'Fecha', 'Estado'])

    query = Encuesta.query.order_by(Encuesta.fecha_aplicacion.desc())
    if filtros.get('cliente_id'):
        query = query.filter_by(cod_revop=filtros['cliente_id'])
    if filtros.get('servicio_id'):
        query = query.filter(Encuesta.id_servicio == filtros['servicio_id'])
    if filtros.get('fecha_desde'):
        query = query.filter(Encuesta.fecha_aplicacion >= datetime.strptime(filtros['fecha_desde'], '%Y-%m-%d').date())
    if filtros.get('fecha_hasta'):
        query = query.filter(Encuesta.fecha_aplicacion <= datetime.strptime(filtros['fecha_hasta'], '%Y-%m-%d').date())

    for e in query.all():
        ws2.append([e.id_encuesta, e.cliente.nombre, e.servicio.nombre, str(e.fecha_aplicacion), e.estado])

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
