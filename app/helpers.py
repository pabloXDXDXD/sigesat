from typing import Any, Dict, List

from app.models import RespuestaAspecto, Aspecto, Categoria
from app import db
from sqlalchemy import func


# ──────────────────────────────────────────────
# SURVEY STRUCTURE — single source of truth
# Used for: wizard rendering (new), seed_questions, and edit rendering
# ──────────────────────────────────────────────
SURVEY_STRUCTURE: Dict[str, Any] = {
    'categorias': [
        {
            'nombre': 'Relación con el Cliente',
            'aspectos': [
                'Profesionalidad',
                'Atención personalizada, buen trato y fluidez de comunicación',
                'Viabilidad para solicitar el servicio',
                'Prontitud del Servicio',
            ],
        },
        {
            'nombre': 'Cumplimiento del Contrato',
            'aspectos': [
                'Tiempo de respuesta ante la solicitud de oferta',
                'Cumplimiento de las exigencias del contrato',
                'Cumplimiento del cronograma pactado',
                'Posibilidad de nueva solicitud de servicio',
            ],
        },
        {
            'nombre': 'Calidad Técnica del Servicio',
            'aspectos': [
                'Fiabilidad de la información',
                'Experiencia y trabajo en equipo',
                'Calidad y responsabilidad ante el trabajo',
                'Aplicación y utilización de normas y procedimientos',
            ],
        },
    ],
    'cualitativas': [
        {'texto': '¿Por qué escogió a la entidad para el servicio que solicita?', 'opciones': [
            'Mejor servicio', 'Menor precio', 'Mayor profesionalidad',
            'Único centro que realiza el servicio', 'Otros aspectos',
        ]},
        {'texto': 'En general ¿Cómo se sintió usted con el servicio recibido?', 'opciones': [
            'Muy satisfecho', 'Satisfecho', 'Indiferente', 'Insatisfecho', 'Poco satisfecho',
        ]},
        {'texto': 'El servicio recibido le resultó:', 'opciones': [
            'Mucho mejor de lo esperado', 'Algo mejor de lo esperado',
            'Tal como lo esperaba', 'Algo peor de lo esperado', 'Mucho peor de lo esperado',
        ]},
        {'texto': '¿Piensa volver a elegir nuestro servicio?', 'opciones': [
            'Seguro que sí', 'No se', 'Seguro que no',
        ]},
        {'texto': '¿Recomendaría nuestro servicio a otra entidad?', 'opciones': [
            'Seguro que sí', 'No se', 'Seguro que no',
        ]},
        {'texto': 'Sugerencias de mejora', 'opciones': []},
    ],
}


def build_survey_data() -> tuple:
    """Build template-friendly survey data with sequential temp IDs."""
    categorias: List[Dict] = []
    temp_id = 0
    for cat in SURVEY_STRUCTURE['categorias']:
        aspectos = []
        for asp_nombre in cat['aspectos']:
            aspectos.append({'temp_id': temp_id, 'nombre': asp_nombre})
            temp_id += 1
        categorias.append({'nombre': cat['nombre'], 'aspectos': aspectos})

    cualitativas_opciones: List[Dict] = []
    cualitativas_texto: List[Dict] = []
    for idx, cual in enumerate(SURVEY_STRUCTURE['cualitativas']):
        opciones = [{'idx': oi, 'texto': opt} for oi, opt in enumerate(cual['opciones'])]
        item = {
            'idx': idx,
            'texto': cual['texto'],
            'opciones': opciones,
            'has_otros': any('otros' in opt['texto'].lower() for opt in opciones),
        }
        if cual['opciones']:
            cualitativas_opciones.append(item)
        else:
            cualitativas_texto.append(item)

    return categorias, cualitativas_opciones, cualitativas_texto


def calcular_promedios(encuesta_id: int) -> Dict[str, Any]:
    """Calculate avg importance/satisfaction per aspecto, categoria, and total."""
    respuestas = RespuestaAspecto.query.filter_by(id_encuesta=encuesta_id).all()

    if not respuestas:
        return {'total': {}, 'categorias': {}, 'aspectos': {}}

    total_imp = sum(r.importancia for r in respuestas)
    total_sat = sum(r.satisfaccion for r in respuestas)
    count = len(respuestas)

    result: Dict[str, Any] = {
        'total': {
            'promedio_importancia': round(total_imp / count, 2),
            'promedio_satisfaccion': round(total_sat / count, 2),
            'brecha': round(total_imp / count - total_sat / count, 2),
        },
        'categorias': {},
        'aspectos': {}
    }

    # Per aspecto
    for r in respuestas:
        aspecto = Aspecto.query.get(r.id_aspecto)
        result['aspectos'][aspecto.id_aspecto] = {
            'nombre': aspecto.nombre,
            'importancia': r.importancia,
            'satisfaccion': r.satisfaccion,
            'categoria_id': aspecto.id_categoria
        }

    # Per categoria — only categories belonging to this encuesta's questions
    from app.models import Cuantitativa
    cuant_ids = [p.id_pregunta for p in Cuantitativa.query.filter_by(id_encuesta=encuesta_id).all()]
    categorias = Categoria.query.filter(Categoria.id_pregunta.in_(cuant_ids)).all() if cuant_ids else []
    for cat in categorias:
        asp_ids = [a.id_aspecto for a in Aspecto.query.filter_by(id_categoria=cat.id_categoria).all()]
        cat_resp = [r for r in respuestas if r.id_aspecto in asp_ids]
        if cat_resp:
            cat_imp = sum(r.importancia for r in cat_resp)
            cat_sat = sum(r.satisfaccion for r in cat_resp)
            cat_count = len(cat_resp)
            result['categorias'][cat.id_categoria] = {
                'nombre': cat.nombre,
                'promedio_importancia': round(cat_imp / cat_count, 2),
                'promedio_satisfaccion': round(cat_sat / cat_count, 2),
                'brecha': round(cat_imp / cat_count - cat_sat / cat_count, 2),
            }
        else:
            result['categorias'][cat.id_categoria] = {'nombre': cat.nombre, 'promedio_importancia': 0, 'promedio_satisfaccion': 0, 'brecha': 0}

    return result
