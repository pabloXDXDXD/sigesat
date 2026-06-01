from typing import Any, Dict

from app.models import RespuestaAspecto, Aspecto, Categoria
from app import db
from sqlalchemy import func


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
