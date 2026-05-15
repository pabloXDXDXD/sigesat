from typing import Optional

from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, SubmitField, DateField
from wtforms.validators import DataRequired, Optional, Email, ValidationError
from app.models import Cliente, Servicio


class ClienteForm(FlaskForm):
    codigo_revop = StringField('Codigo REVOP', validators=[DataRequired()])
    nombre = StringField('Nombre', validators=[DataRequired()])
    tipo = SelectField('Tipo', choices=[
        ('empresa_estatal', 'Empresa Estatal'),
        ('persona_natural', 'Persona Natural'),
        ('entidad_gubernamental', 'Entidad Gubernamental'),
    ], validators=[DataRequired()])
    institucion = StringField('Institucion')
    telefono = StringField('Telefono')
    correo = StringField('Correo electronico', validators=[Optional(), Email()])
    direccion = TextAreaField('Direccion')
    submit = SubmitField('Guardar')

    def validate_codigo_revop(self, field: StringField) -> None:
        query = Cliente.query.filter_by(cod_revop=field.data)
        _cliente_cod: Optional[str] = getattr(self, '_cliente_cod', None)
        if _cliente_cod:
            query = query.filter(Cliente.cod_revop != _cliente_cod)
        if query.first():
            raise ValidationError('Este codigo REVOP ya esta registrado.')


class EncuestaForm(FlaskForm):
    cod_revop = SelectField('Cliente', coerce=str, validators=[DataRequired()])
    servicio_id = SelectField('Servicio', coerce=int, validators=[DataRequired()])
    fecha_aplicacion = DateField('Fecha de Aplicacion', validators=[DataRequired()], format='%Y-%m-%d')
    submit = SubmitField('Guardar')

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.cod_revop.choices = [(c.cod_revop, f'{c.nombre} ({c.cod_revop})') for c in Cliente.query.filter_by(activo=True).order_by(Cliente.nombre).all()]
        self.servicio_id.choices = [(s.id, s.nombre) for s in Servicio.query.order_by(Servicio.nombre).all()]
