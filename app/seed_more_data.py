"""Add more survey data to test scroll behavior."""
import sys
import os
import random
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import (
    Cliente, Servicio, Encuesta,
    Cuantitativa, Categoria, Aspecto,
    RespuestaAspecto,
)

app = create_app('development')


def add_more_data():
    with app.app_context():
        clientes = Cliente.query.all()
        servicios = Servicio.query.all()
        today = date.today()

        # Add 30 more completed surveys spread across months
        for i in range(30):
            months_ago = random.randint(0, 8)
            m = today.month - months_ago
            y = today.year
            while m <= 0:
                m += 12
                y -= 1
            day = random.randint(1, 28)
            fecha = date(y, m, day)

            e = Encuesta(
                cod_revop=random.choice(clientes).cod_revop,
                id_servicio=random.choice(servicios).id_servicio,
                fecha_aplicacion=fecha,
                estado='completada',
            )
            db.session.add(e)
            db.session.flush()

            # Create quantitative question + categories + aspects
            cuant = Cuantitativa(texto='Evaluacion cuantitativa', id_encuesta=e.id_encuesta)
            db.session.add(cuant)
            db.session.flush()

            categorias_data = [
                ('Calidad del Servicio', ['Amabilidad del personal', 'Tiempo de espera', 'Resolucion del problema', 'Claridad en la informacion']),
                ('Infraestructura', ['Comodidad de las instalaciones', 'Limpieza', 'Senalizacion', 'Accesibilidad']),
                ('Valor Percibido', ['Relacion costo-beneficio', 'Cumplimiento de plazos', 'Calidad del entregable']),
            ]

            for cat_nombre, aspectos in categorias_data:
                cat = Categoria(nombre=cat_nombre, id_pregunta=cuant.id_pregunta)
                db.session.add(cat)
                db.session.flush()

                for asp_nombre in aspectos:
                    asp = Aspecto(nombre=asp_nombre, id_categoria=cat.id_categoria)
                    db.session.add(asp)
                    db.session.flush()

            # Responses with varied quality
            quality = i % 5
            if quality == 0:
                imp_r, sat_r = (3, 5), (4, 5)
            elif quality == 1:
                imp_r, sat_r = (3, 5), (3, 5)
            elif quality == 2:
                imp_r, sat_r = (4, 5), (2, 3)
            elif quality == 3:
                imp_r, sat_r = (4, 5), (1, 2)
            else:
                imp_r, sat_r = (2, 5), (2, 4)

            survey_aspectos = Aspecto.query.join(Categoria).join(Cuantitativa).filter(
                Cuantitativa.id_encuesta == e.id_encuesta
            ).all()

            for asp in survey_aspectos:
                ra = RespuestaAspecto(
                    id_encuesta=e.id_encuesta,
                    id_aspecto=asp.id_aspecto,
                    importancia=random.randint(*imp_r),
                    satisfaccion=random.randint(*sat_r),
                )
                db.session.add(ra)

        db.session.commit()
        total = Encuesta.query.count()
        completed = Encuesta.query.filter_by(estado='completada').count()
        print(f"Added 30 surveys. Total: {total} ({completed} completed)")


if __name__ == '__main__':
    add_more_data()
