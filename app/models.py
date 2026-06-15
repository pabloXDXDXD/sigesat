from datetime import datetime

from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import check_password_hash
from sqlalchemy import func


@login_manager.user_loader
def load_user(user_id: str):
    return Usuario.query.get(int(user_id))


class TimestampMixin:
    """Mixin that adds created_at and updated_at timestamp columns."""
    created_at = db.Column(
        db.DateTime, server_default=func.now(), nullable=False
    )
    updated_at = db.Column(
        db.DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )


class Usuario(UserMixin, TimestampMixin, db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    rol = db.Column(db.String(50), nullable=False, default='mercadotecnia')

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Cliente(TimestampMixin, db.Model):
    __tablename__ = 'clientes'
    cod_revop = db.Column(db.Text, primary_key=True)
    nombre = db.Column(db.String(200), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)
    institucion = db.Column(db.String(200))
    telefono = db.Column(db.String(50))
    correo = db.Column(db.String(100))
    direccion = db.Column(db.String(300))
    activo = db.Column(db.Boolean, default=True)

    encuestas = db.relationship('Encuesta', backref='cliente', lazy='dynamic', cascade='all, delete-orphan')


class Servicio(TimestampMixin, db.Model):
    __tablename__ = 'servicios'
    id_servicio = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text)

    encuestas = db.relationship('Encuesta', backref='servicio', lazy='dynamic')


class Encuesta(TimestampMixin, db.Model):
    __tablename__ = 'encuestas'
    id_encuesta = db.Column(db.Integer, primary_key=True)
    cod_revop = db.Column(db.Text, db.ForeignKey('clientes.cod_revop'), nullable=False)
    id_servicio = db.Column(db.Integer, db.ForeignKey('servicios.id_servicio'), nullable=False)
    fecha_aplicacion = db.Column(db.Date, nullable=False)
    estado = db.Column(db.String(50), nullable=False, default='completada')

    preguntas = db.relationship('Pregunta', backref='encuesta', lazy='dynamic', cascade='all, delete-orphan')
    respuestas_aspecto = db.relationship('RespuestaAspecto', backref='encuesta', lazy='dynamic', cascade='all, delete-orphan')
    respuestas_cualitativas = db.relationship('RespuestaCualitativa', backref='encuesta', lazy='dynamic', cascade='all, delete-orphan')


# === Pregunta IS-A Hierarchy (joined-table inheritance) ===

class Pregunta(db.Model):
    __tablename__ = 'pregunta'
    id_pregunta = db.Column(db.Integer, primary_key=True, autoincrement=True)
    texto = db.Column(db.Text, nullable=False)
    tipo = db.Column(db.String(20), nullable=False)
    id_encuesta = db.Column(db.Integer, db.ForeignKey('encuestas.id_encuesta'), nullable=False)

    __mapper_args__ = {
        'polymorphic_on': tipo,
        'with_polymorphic': '*',
    }


class Cualitativa(Pregunta):
    __tablename__ = 'cualitativa'
    id_pregunta = db.Column(db.Integer, db.ForeignKey('pregunta.id_pregunta'), primary_key=True)

    opciones = db.relationship('Opcion', backref='pregunta', lazy='dynamic', cascade='all, delete-orphan')
    respuestas = db.relationship('RespuestaCualitativa', backref='pregunta', lazy='dynamic')

    __mapper_args__ = {'polymorphic_identity': 'cualitativa'}


class Cuantitativa(Pregunta):
    __tablename__ = 'cuantitativa'
    id_pregunta = db.Column(db.Integer, db.ForeignKey('pregunta.id_pregunta'), primary_key=True)

    categorias = db.relationship('Categoria', backref='pregunta', lazy='dynamic', cascade='all, delete-orphan')

    __mapper_args__ = {'polymorphic_identity': 'cuantitativa'}


class Opcion(db.Model):
    __tablename__ = 'opcion'
    id_opcion = db.Column(db.Integer, primary_key=True, autoincrement=True)
    texto_opcion = db.Column(db.Text, nullable=False)
    id_pregunta = db.Column(db.Integer, db.ForeignKey('cualitativa.id_pregunta'), nullable=False)

    respuestas = db.relationship('RespuestaCualitativa', backref='opcion', lazy='dynamic')


class Categoria(db.Model):
    __tablename__ = 'categoria'
    id_categoria = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(100), nullable=False)
    id_pregunta = db.Column(db.Integer, db.ForeignKey('cuantitativa.id_pregunta'), nullable=False)

    aspectos = db.relationship('Aspecto', backref='categoria', lazy='dynamic', cascade='all, delete-orphan')


class Aspecto(db.Model):
    __tablename__ = 'aspecto'
    id_aspecto = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(200), nullable=False)
    id_categoria = db.Column(db.Integer, db.ForeignKey('categoria.id_categoria'), nullable=False)
    activo = db.Column(db.Boolean, default=True)

    respuestas = db.relationship('RespuestaAspecto', backref='aspecto', lazy='dynamic')


class RespuestaAspecto(db.Model):
    __tablename__ = 'respuesta_aspecto'
    id_respuesta = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_encuesta = db.Column(db.Integer, db.ForeignKey('encuestas.id_encuesta'), nullable=False)
    id_aspecto = db.Column(db.Integer, db.ForeignKey('aspecto.id_aspecto'), nullable=False)
    importancia = db.Column(db.Integer, nullable=False)
    satisfaccion = db.Column(db.Integer, nullable=False)

    __table_args__ = (
        db.UniqueConstraint('id_encuesta', 'id_aspecto'),
    )


class RespuestaCualitativa(db.Model):
    __tablename__ = 'respuesta_cualitativa'
    id_respuesta = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_encuesta = db.Column(db.Integer, db.ForeignKey('encuestas.id_encuesta'), nullable=False)
    id_pregunta = db.Column(db.Integer, db.ForeignKey('cualitativa.id_pregunta'), nullable=False)
    id_opcion = db.Column(db.Integer, db.ForeignKey('opcion.id_opcion'), nullable=True)
    texto_libre = db.Column(db.Text, nullable=True)

    __table_args__ = (
        db.UniqueConstraint('id_encuesta', 'id_pregunta'),
    )
