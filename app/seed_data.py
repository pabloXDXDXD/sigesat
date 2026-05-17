"""Seed script with complete survey data - all fields filled, varied quality."""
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

# Official SIGESAT qualitative questions
CUALITATIVAS_DATA = [
    ('Motivo de eleccion de la entidad', [
        'Mejor servicio', 'Menor precio', 'Mayor profesionalidad', 'Unico centro', 'Otros',
    ]),
    ('Nivel general de satisfaccion', [
        'Muy satisfecho', 'Satisfecho', 'Indiferente', 'Insatisfecho', 'Poco satisfecho',
    ]),
    ('Comparacion con expectativas', [
        'Mucho mejor', 'Algo mejor', 'Tal como esperaba', 'Algo peor', 'Mucho peor',
    ]),
    ('Intencion de recompra', [
        'Seguro que si', 'No sabe', 'Seguro que no',
    ]),
    ('Recomendacion a otras entidades', [
        'Seguro que si', 'No sabe', 'Seguro que no',
    ]),
]

SUGERENCIAS = [
    "Excelente servicio, muy profesionales en todo momento.",
    "Mejorar los tiempos de entrega de los proyectos.",
    "Buena atencion pero podrian mejorar la comunicacion de avances.",
    "El sistema funciona bien pero le faltan algunas funcionalidades utiles.",
    "Muy conforme con el resultado final del proyecto.",
    "Falta de seguimiento despues de la entrega del servicio.",
    "El personal es muy amable y capacitado, felicitaciones.",
    "Deberian implementar mas automatizaciones en sus procesos.",
    "Buena relacion calidad-precio en general.",
    "Mejorar la documentacion tecnica entregada al cliente.",
    "Excelente soporte tecnico durante todo el proyecto.",
    "Los plazos se cumplieron parcialmente, hubo retrasos.",
    "Recomiendo el servicio, muy profesionales y dedicados.",
    "Falta de claridad en los costos iniciales del servicio.",
    "El producto final supero nuestras expectativas.",
    "Seria bueno tener un portal de seguimiento en linea.",
    "La calidad tecnica es buena pero el tiempo de respuesta puede mejorar.",
    "Muy buena experiencia en general, seguiremos trabajando juntos.",
]


def seed():
    with app.app_context():
        if Cliente.query.first():
            print("Database already has data. Skipping.")
            return

        # --- Clients ---
        clientes = [
            Cliente(cod_revop='CL001', nombre='Maria Elena Torres', tipo='Persona Natural', telefono='555-0101', correo='maria.torres@email.com', direccion='Calle 15 #45-23'),
            Cliente(cod_revop='CL002', nombre='Carlos Andres Mejia', tipo='Persona Natural', telefono='555-0102', correo='carlos.mejia@email.com', direccion='Av. 68 #12-80'),
            Cliente(cod_revop='CL003', nombre='Banco Nacional', tipo='Empresa', institucion='Banco Nacional', telefono='555-0200', correo='contacto@bna.com', direccion='Carrera 7 #30-10'),
            Cliente(cod_revop='CL004', nombre='Alcaldia Municipal', tipo='Gobierno', institucion='Alcaldia', telefono='555-0300', correo='info@alcaldia.gov', direccion='Calle 13 #45-67'),
            Cliente(cod_revop='CL005', nombre='Universidad Central', tipo='Educacion', institucion='Univ. Central', telefono='555-0400', correo='rectoria@ucentral.edu', direccion='Carrera 5 #15-80'),
            Cliente(cod_revop='CL006', nombre='Clinica del Country', tipo='Salud', institucion='Red de Salud', telefono='555-0500', correo='gerencia@clinica.co', direccion='Av. 19 #90-50'),
            Cliente(cod_revop='CL007', nombre='Distribuidora Andina', tipo='Empresa', institucion='Grupo Andino', telefono='555-0600', correo='ventas@distandina.com', direccion='Zona Industrial'),
            Cliente(cod_revop='CL008', nombre='Jorge Luis Paredes', tipo='Persona Natural', telefono='555-0103', correo='jorge.paredes@email.com', direccion='Transv. 93 #20-15'),
            Cliente(cod_revop='CL009', nombre='Cooperativa Financiera', tipo='Empresa', institucion='CoopFin', telefono='555-0700', correo='servicios@coopfin.co', direccion='Calle 100 #15-20'),
            Cliente(cod_revop='CL010', nombre='Hospital San Jose', tipo='Salud', institucion='Red Publica', telefono='555-0800', correo='direccion@hsanjose.gov', direccion='Calle 20 #10-30'),
        ]
        db.session.add_all(clientes)
        db.session.flush()

        # --- Services ---
        servicios = [
            Servicio(nombre='Desarrollo de aplicaciones', descripcion='Diseño y desarrollo de software a medida'),
            Servicio(nombre='Despliegue de sistemas', descripcion='Implementacion y puesta en produccion'),
            Servicio(nombre='Seguridad informatica', descripcion='Auditoria y proteccion de sistemas'),
            Servicio(nombre='Soporte tecnico', descripcion='Mantenimiento y asistencia tecnica'),
        ]
        db.session.add_all(servicios)
        db.session.flush()

        # --- Surveys ---
        today = date.today()
        encuestas_data = []

        # This month: 8 completed
        for i in range(8):
            day = min(random.randint(1, min(today.day, 28)), 28)
            encuestas_data.append({
                'cod_revop': random.choice(clientes).cod_revop,
                'id_servicio': random.choice(servicios).id_servicio,
                'fecha': date(today.year, today.month, day),
                'estado': 'completada',
            })
        # This month: 2 pending
        for i in range(2):
            day = min(random.randint(1, min(today.day, 28)), 28)
            encuestas_data.append({
                'cod_revop': random.choice(clientes).cod_revop,
                'id_servicio': random.choice(servicios).id_servicio,
                'fecha': date(today.year, today.month, day),
                'estado': 'pendiente',
            })
        # Last month: 5 completed
        last_month = today.month - 1 if today.month > 1 else 12
        last_year = today.year if today.month > 1 else today.year - 1
        for i in range(5):
            encuestas_data.append({
                'cod_revop': random.choice(clientes).cod_revop,
                'id_servicio': random.choice(servicios).id_servicio,
                'fecha': date(last_year, last_month, random.randint(1, 28)),
                'estado': 'completada',
            })
        # Older: 5 completed
        for i in range(5):
            months_ago = random.randint(2, 8)
            m = today.month - months_ago
            y = today.year
            while m <= 0:
                m += 12
                y -= 1
            encuestas_data.append({
                'cod_revop': random.choice(clientes).cod_revop,
                'id_servicio': random.choice(servicios).id_servicio,
                'fecha': date(y, m, random.randint(1, 28)),
                'estado': 'completada',
            })

        encuestas = []
        for d in encuestas_data:
            e = Encuesta(cod_revop=d['cod_revop'], id_servicio=d['id_servicio'],
                        fecha_aplicacion=d['fecha'], estado=d['estado'])
            encuestas.append(e)
        db.session.add_all(encuestas)
        db.session.flush()

        # --- Quantitative: 12 aspects per completed survey ---
        categorias_oficiales = [
            ('Relacion con el Cliente', ['Profesionalidad', 'Atencion personalizada', 'Viabilidad de solicitud', 'Prontitud']),
            ('Cumplimiento del Contrato', ['Tiempo de respuesta', 'Cumplimiento de exigencias', 'Cumplimiento de cronograma', 'Posibilidad de nueva solicitud']),
            ('Calidad Tecnica del Servicio', ['Fiabilidad de informacion', 'Experiencia en equipo', 'Calidad y responsabilidad', 'Aplicacion de normas y procedimientos']),
        ]

        completed = [e for e in encuestas if e.estado == 'completada']

        for idx, e in enumerate(completed):
            # Vary quality profile
            if idx % 5 == 0:
                imp_range, sat_range = (3, 5), (4, 5)  # Very satisfied
            elif idx % 5 == 1:
                imp_range, sat_range = (3, 5), (3, 5)  # Satisfied
            elif idx % 5 == 2:
                imp_range, sat_range = (4, 5), (2, 3)  # Neutral (gap)
            elif idx % 5 == 3:
                imp_range, sat_range = (4, 5), (1, 2)  # Dissatisfied
            else:
                imp_range, sat_range = (2, 5), (2, 4)  # Mixed

            cuant = Cuantitativa(texto='Evaluacion cuantitativa del servicio', id_encuesta=e.id_encuesta)
            db.session.add(cuant)
            db.session.flush()

            for cat_nombre, aspectos in categorias_oficiales:
                cat = Categoria(nombre=cat_nombre, id_pregunta=cuant.id_pregunta)
                db.session.add(cat)
                db.session.flush()
                for asp_nombre in aspectos:
                    asp = Aspecto(nombre=asp_nombre, id_categoria=cat.id_categoria)
                    db.session.add(asp)
                    db.session.flush()
                    ra = RespuestaAspecto(
                        id_encuesta=e.id_encuesta, id_aspecto=asp.id_aspecto,
                        importancia=random.randint(*imp_range),
                        satisfaccion=random.randint(*sat_range),
                    )
                    db.session.add(ra)

            # --- Qualitative: ALL 5 questions + suggestions ---
            for q_texto, q_opciones in CUALITATIVAS_DATA:
                cual = Cualitativa(texto=q_texto, id_encuesta=e.id_encuesta)
                db.session.add(cual)
                db.session.flush()
                for opt_texto in q_opciones:
                    db.session.add(Opcion(texto_opcion=opt_texto, id_pregunta=cual.id_pregunta))
                db.session.flush()
                # Pick a response (biased towards positive for variety)
                opts = Opcion.query.filter_by(id_pregunta=cual.id_pregunta).all()
                if 'satisfecho' in q_texto.lower() or 'mejor' in q_texto.lower() or 'si' in q_texto.lower():
                    # Bias towards positive options
                    weights = [4, 3, 1, 0, 0] if len(opts) == 5 else [3, 1, 0]
                else:
                    weights = None
                chosen = random.choices(opts, weights=weights[:len(opts)] if weights else None, k=1)[0]
                db.session.add(RespuestaCualitativa(
                    id_encuesta=e.id_encuesta, id_pregunta=cual.id_pregunta,
                    id_opcion=chosen.id_opcion,
                ))

            # Suggestions (open text) - 70% chance
            if random.random() < 0.7:
                sug_cual = Cualitativa(texto='Sugerencias de mejora', id_encuesta=e.id_encuesta)
                db.session.add(sug_cual)
                db.session.flush()
                db.session.add(RespuestaCualitativa(
                    id_encuesta=e.id_encuesta, id_pregunta=sug_cual.id_pregunta,
                    texto_libre=random.choice(SUGERENCIAS), id_opcion=None,
                ))

        db.session.commit()
        print(f"Seeded: {len(clientes)} clients, {len(servicios)} services, {len(encuestas)} surveys ({len(completed)} completed)")
        print(f"  Each completed survey has: 12 quantitative aspects + 5 qualitative questions + suggestions")


if __name__ == '__main__':
    seed()
