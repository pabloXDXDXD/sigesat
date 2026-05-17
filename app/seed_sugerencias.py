"""Seed texto_libre for 'Sugerencias de mejora' qualitative questions."""
import sys
import os
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import Encuesta, Pregunta, Cualitativa, RespuestaCualitativa

SUGERENCIAS = [
    "El servicio fue excelente, muy profesionales.",
    "Mejorar los tiempos de entrega.",
    "Buena atencion pero podrian mejorar la comunicacion.",
    "El sistema funciona bien pero le faltan algunas funcionalidades.",
    "Muy conforme con el resultado final.",
    "Falta de seguimiento despues de la entrega.",
    "El personal es muy amable y capacitado.",
    "Deberian implementar mas automatizaciones.",
    "Buena relacion calidad-precio.",
    "Mejorar la documentacion tecnica entregada.",
    "Excelente soporte tecnico durante el proyecto.",
    "Los plazos se cumplieron parcialmente.",
    "Recomiendo el servicio, muy profesionales.",
    "Falta de claridad en los costos iniciales.",
    "El producto final supero las expectativas.",
]


def seed():
    app = create_app('development')
    with app.app_context():
        # Find all "Sugerencias de mejora" questions
        sugerencias_qs = Cualitativa.query.join(Pregunta).filter(
            Pregunta.texto.like('%Sugerencia%')
        ).all()

        print(f"Found {len(sugerencias_qs)} 'Sugerencias de mejora' questions")

        count = 0
        for cual in sugerencias_qs:
            # Check if already has texto_libre
            existing = RespuestaCualitativa.query.filter_by(
                id_encuesta=cual.id_encuesta,
                id_pregunta=cual.id_pregunta
            ).first()

            if existing and existing.texto_libre:
                continue  # Already has text

            texto = random.choice(SUGERENCIAS)

            if existing:
                existing.texto_libre = texto
                existing.id_opcion = None
            else:
                db.session.add(RespuestaCualitativa(
                    id_encuesta=cual.id_encuesta,
                    id_pregunta=cual.id_pregunta,
                    texto_libre=texto,
                    id_opcion=None,
                ))
            count += 1

        db.session.commit()
        print(f"Seeded {count} suggestions")


if __name__ == '__main__':
    seed()
