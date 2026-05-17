"""Seed script to populate the database with varied sample data."""
import sys
import os
import random
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import (
    Cliente, Servicio, Encuesta,
    Cuantitativa, Categoria, Aspecto,
    Cualitativa, Opcion,
    RespuestaAspecto, RespuestaCualitativa,
)

app = create_app('development')


def seed():
    with app.app_context():
        # Check if already seeded
        if Cliente.query.first():
            print("Database already has data. Skipping.")
            return

        # --- Clients ---
        clientes = [
            Cliente(cod_revop='CL001', nombre='Maria Elena Torres', tipo='Persona Natural', institucion=None, telefono='555-0101', correo='maria.torres@email.com', direccion='Calle 15 #45-23'),
            Cliente(cod_revop='CL002', nombre='Carlos Andres Mejia', tipo='Persona Natural', institucion=None, telefono='555-0102', correo='carlos.mejia@email.com', direccion='Av. 68 #12-80'),
            Cliente(cod_revop='CL003', nombre='Banco Nacional', tipo='Empresa', institucion='Banco Nacional de Colombia', telefono='555-0200', correo='contacto@bna.com.co', direccion='Carrera 7 #30-10'),
            Cliente(cod_revop='CL004', nombre='Alcaldia Municipal', tipo='Gobierno', institucion='Alcaldia de Bogota', telefono='555-0300', correo='info@bogota.gov.co', direccion='Calle 13 #45-67'),
            Cliente(cod_revop='CL005', nombre='Universidad Central', tipo='Educacion', institucion='Universidad Central', telefono='555-0400', correo='rectoria@ucentral.edu.co', direccion='Carrera 5 #15-80'),
            Cliente(cod_revop='CL006', nombre='Clinica del Country', tipo='Salud', institucion='Red de Salud S.A.', telefono='555-0500', correo='gerencia@clinica.co', direccion='Av. 19 #90-50'),
            Cliente(cod_revop='CL007', nombre='Distribuidora Andina', tipo='Empresa', institucion='Grupo Andino', telefono='555-0600', correo='ventas@distandina.com', direccion='Zona Industrial Nte.'),
            Cliente(cod_revop='CL008', nombre='Jorge Luis Paredes', tipo='Persona Natural', institucion=None, telefono='555-0103', correo='jorge.paredes@email.com', direccion='Transv. 93 #20-15'),
            Cliente(cod_revop='CL009', nombre='Cooperativa Financiera', tipo='Empresa', institucion='CoopFin', telefono='555-0700', correo='servicios@coopfin.co', direccion='Calle 100 #15-20'),
            Cliente(cod_revop='CL010', nombre='Hospital San Jose', tipo='Salud', institucion='Red Publica', telefono='555-0800', correo='direccion@hsanjose.gov.co', direccion='Calle 20 #10-30'),
        ]
        db.session.add_all(clientes)
        db.session.flush()

        # --- Services ---
        servicios = [
            Servicio(nombre='Atencion al Cliente', descripcion='Calidad de atencion en ventanilla y canales digitales'),
            Servicio(nombre='Servicio Tecnico', descripcion='Mantenimiento y soporte tecnico especializado'),
            Servicio(nombre='Consultoria', descripcion='Asesoria y consultoria profesional'),
            Servicio(nombre='Capacitacion', descripcion='Programas de formacion y entrenamiento'),
        ]
        db.session.add_all(servicios)
        db.session.flush()

        # --- Create surveys with varied dates and states ---
        today = date.today()
        encuestas_data = []

        # This month - completed (varied quality)
        for i in range(8):
            day = min(random.randint(1, today.day), 28)
            encuestas_data.append({
                'cod_revop': random.choice(clientes).cod_revop,
                'id_servicio': random.choice(servicios).id_servicio,
                'fecha': date(today.year, today.month, day),
                'estado': 'completada',
            })

        # This month - pending
        for i in range(3):
            day = min(random.randint(1, today.day), 28)
            encuestas_data.append({
                'cod_revop': random.choice(clientes).cod_revop,
                'id_servicio': random.choice(servicios).id_servicio,
                'fecha': date(today.year, today.month, day),
                'estado': 'pendiente',
            })

        # Last month - completed
        last_month = today.month - 1 if today.month > 1 else 12
        last_year = today.year if today.month > 1 else today.year - 1
        for i in range(5):
            day = random.randint(1, 28)
            encuestas_data.append({
                'cod_revop': random.choice(clientes).cod_revop,
                'id_servicio': random.choice(servicios).id_servicio,
                'fecha': date(last_year, last_month, day),
                'estado': 'completada',
            })

        # Older - completed
        for i in range(4):
            months_ago = random.randint(2, 6)
            m = today.month - months_ago
            y = today.year
            while m <= 0:
                m += 12
                y -= 1
            day = random.randint(1, 28)
            encuestas_data.append({
                'cod_revop': random.choice(clientes).cod_revop,
                'id_servicio': random.choice(servicios).id_servicio,
                'fecha': date(y, m, day),
                'estado': 'completada',
            })

        encuestas = []
        for d in encuestas_data:
            e = Encuesta(
                cod_revop=d['cod_revop'],
                id_servicio=d['id_servicio'],
                fecha_aplicacion=d['fecha'],
                estado=d['estado'],
            )
            encuestas.append(e)
        db.session.add_all(encuestas)
        db.session.flush()

        # --- Create categories and aspects for quantitative questions ---
        # 12 aspectos oficiales SIGESAT (3 dimensiones x 4 aspectos)
        categorias_data = [
            ('Relacion con el Cliente', ['Profesionalidad', 'Atencion personalizada', 'Viabilidad de solicitud', 'Prontitud']),
            ('Cumplimiento del Contrato', ['Tiempo de respuesta', 'Cumplimiento de exigencias', 'Cumplimiento de cronograma', 'Posibilidad de nueva solicitud']),
            ('Calidad Tecnica del Servicio', ['Fiabilidad de informacion', 'Experiencia en equipo', 'Calidad y responsabilidad', 'Aplicacion de normas y procedimientos']),
        ]

        # Create one Cuantitativa question per completed survey
        for e in encuestas:
            if e.estado != 'completada':
                continue

            cuant = Cuantitativa(texto='Evaluacion cuantitativa', id_encuesta=e.id_encuesta)
            db.session.add(cuant)
            db.session.flush()

            for cat_nombre, aspectos in categorias_data:
                cat = Categoria(nombre=cat_nombre, id_pregunta=cuant.id_pregunta)
                db.session.add(cat)
                db.session.flush()

                for asp_nombre in aspectos:
                    asp = Aspecto(nombre=asp_nombre, id_categoria=cat.id_categoria)
                    db.session.add(asp)
                    db.session.flush()

        db.session.flush()

        # --- Create responses with VARYING quality ---
        # Some surveys: high satisfaction (good gap), some: low satisfaction (bad gap)
        all_aspectos = Aspecto.query.all()
        completed_encuestas = Encuesta.query.filter_by(estado='completada').all()

        for idx, e in enumerate(completed_encuestas):
            # Vary the quality profile per survey
            if idx % 5 == 0:
                # Very satisfied (gap negative = good)
                imp_range = (3, 5)
                sat_range = (4, 5)
            elif idx % 5 == 1:
                # Satisfied
                imp_range = (3, 5)
                sat_range = (3, 5)
            elif idx % 5 == 2:
                # Neutral - importance high, satisfaction medium (gap positive = bad)
                imp_range = (4, 5)
                sat_range = (2, 3)
            elif idx % 5 == 3:
                # Dissatisfied (large gap)
                imp_range = (4, 5)
                sat_range = (1, 2)
            else:
                # Mixed
                imp_range = (2, 5)
                sat_range = (2, 4)

            survey_aspectos = Aspecto.query.join(Categoria).join(Cuantitativa).filter(
                Cuantitativa.id_encuesta == e.id_encuesta
            ).all()

            for asp in survey_aspectos:
                imp = random.randint(*imp_range)
                sat = random.randint(*sat_range)
                ra = RespuestaAspecto(
                    id_encuesta=e.id_encuesta,
                    id_aspecto=asp.id_aspecto,
                    importancia=imp,
                    satisfaccion=sat,
                )
                db.session.add(ra)

        # --- Qualitative questions for some surveys ---
        cual_texts = [
            'Como califica la atencion recibida en general?',
            'Tiene alguna sugerencia para mejorar nuestro servicio?',
        ]
        opcion_texts = ['Excelente', 'Buena', 'Regular', 'Mala', 'Muy mala']

        for e in completed_encuestas[:10]:
            for ct in cual_texts:
                cual = Cualitativa(texto=ct, id_encuesta=e.id_encuesta)
                db.session.add(cual)
                db.session.flush()

                for ot in opcion_texts:
                    op = Opcion(texto_opcion=ot, id_pregunta=cual.id_pregunta)
                    db.session.add(op)
                db.session.flush()

                # Random response
                opts = Opcion.query.filter_by(id_pregunta=cual.id_pregunta).all()
                rc = RespuestaCualitativa(
                    id_encuesta=e.id_encuesta,
                    id_pregunta=cual.id_pregunta,
                    id_opcion=random.choice(opts).id_opcion,
                )
                db.session.add(rc)

        db.session.commit()
        print(f"Seeded: {len(clientes)} clients, {len(servicios)} services, {len(encuestas)} surveys")


if __name__ == '__main__':
    seed()
