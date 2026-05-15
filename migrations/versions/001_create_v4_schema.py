"""create v4 schema

Revision ID: create_v4_schema
Revises: 
Create Date: 2026-05-15 21:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'create_v4_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    """Create all v4 tables."""
    
    # 1. usuario
    op.create_table(
        'usuarios',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('username', sa.String(80), nullable=False, unique=True),
        sa.Column('password_hash', sa.String(256), nullable=False),
        sa.Column('rol', sa.String(50), nullable=False, server_default='mercadotecnia'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
    )

    # 2. cliente
    op.create_table(
        'clientes',
        sa.Column('cod_revop', sa.Text(), primary_key=True),
        sa.Column('nombre', sa.String(200), nullable=False),
        sa.Column('tipo', sa.String(50), nullable=False),
        sa.Column('institucion', sa.String(200)),
        sa.Column('telefono', sa.String(50)),
        sa.Column('correo', sa.String(100)),
        sa.Column('direccion', sa.String(300)),
        sa.Column('activo', sa.Boolean(), server_default='1'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
    )

    # 3. servicio
    op.create_table(
        'servicios',
        sa.Column('id_servicio', sa.Integer(), primary_key=True),
        sa.Column('nombre', sa.String(200), nullable=False),
        sa.Column('descripcion', sa.Text()),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
    )

    # 4. encuesta
    op.create_table(
        'encuestas',
        sa.Column('id_encuesta', sa.Integer(), primary_key=True),
        sa.Column('cod_revop', sa.Text(), sa.ForeignKey('clientes.cod_revop'), nullable=False),
        sa.Column('id_servicio', sa.Integer(), sa.ForeignKey('servicios.id_servicio'), nullable=False),
        sa.Column('fecha_aplicacion', sa.Date(), nullable=False),
        sa.Column('estado', sa.String(50), nullable=False, server_default='pendiente'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
    )
    op.create_index('idx_encuesta_cliente', 'encuestas', ['cod_revop'])
    op.create_index('idx_encuesta_servicio', 'encuestas', ['id_servicio'])

    # 5. pregunta (base for IS-A)
    op.create_table(
        'pregunta',
        sa.Column('id_pregunta', sa.Integer(), primary_key=True),
        sa.Column('texto', sa.Text(), nullable=False),
        sa.Column('tipo', sa.String(20), nullable=False),
        sa.Column('id_encuesta', sa.Integer(), sa.ForeignKey('encuestas.id_encuesta'), nullable=False),
    )
    op.create_index('idx_pregunta_encuesta', 'pregunta', ['id_encuesta'])

    # 6. cualitativa (subtype)
    op.create_table(
        'cualitativa',
        sa.Column('id_pregunta', sa.Integer(), sa.ForeignKey('pregunta.id_pregunta'), primary_key=True),
    )

    # 7. cuantitativa (subtype)
    op.create_table(
        'cuantitativa',
        sa.Column('id_pregunta', sa.Integer(), sa.ForeignKey('pregunta.id_pregunta'), primary_key=True),
    )

    # 8. opcion
    op.create_table(
        'opcion',
        sa.Column('id_opcion', sa.Integer(), primary_key=True),
        sa.Column('texto_opcion', sa.Text(), nullable=False),
        sa.Column('id_pregunta', sa.Integer(), sa.ForeignKey('cualitativa.id_pregunta'), nullable=False),
    )
    op.create_index('idx_opcion_pregunta', 'opcion', ['id_pregunta'])

    # 9. categoria
    op.create_table(
        'categoria',
        sa.Column('id_categoria', sa.Integer(), primary_key=True),
        sa.Column('nombre', sa.String(100), nullable=False),
        sa.Column('id_pregunta', sa.Integer(), sa.ForeignKey('cuantitativa.id_pregunta'), nullable=False),
    )
    op.create_index('idx_categoria_pregunta', 'categoria', ['id_pregunta'])

    # 10. aspecto
    op.create_table(
        'aspecto',
        sa.Column('id_aspecto', sa.Integer(), primary_key=True),
        sa.Column('nombre', sa.String(200), nullable=False),
        sa.Column('id_categoria', sa.Integer(), sa.ForeignKey('categoria.id_categoria'), nullable=False),
        sa.Column('activo', sa.Boolean(), server_default='1'),
    )
    op.create_index('idx_aspecto_categoria', 'aspecto', ['id_categoria'])

    # 11. respuesta_aspecto
    op.create_table(
        'respuesta_aspecto',
        sa.Column('id_respuesta', sa.Integer(), primary_key=True),
        sa.Column('id_encuesta', sa.Integer(), sa.ForeignKey('encuestas.id_encuesta'), nullable=False),
        sa.Column('id_aspecto', sa.Integer(), sa.ForeignKey('aspecto.id_aspecto'), nullable=False),
        sa.Column('importancia', sa.Integer(), nullable=False),
        sa.Column('satisfaccion', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.UniqueConstraint('id_encuesta', 'id_aspecto'),
    )
    op.create_index('idx_respuesta_encuesta', 'respuesta_aspecto', ['id_encuesta'])

    # 12. respuesta_cualitativa
    op.create_table(
        'respuesta_cualitativa',
        sa.Column('id_respuesta', sa.Integer(), primary_key=True),
        sa.Column('id_encuesta', sa.Integer(), sa.ForeignKey('encuestas.id_encuesta'), nullable=False),
        sa.Column('id_pregunta', sa.Integer(), sa.ForeignKey('cualitativa.id_pregunta'), nullable=False),
        sa.Column('id_opcion', sa.Integer(), sa.ForeignKey('opcion.id_opcion'), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.UniqueConstraint('id_encuesta', 'id_pregunta'),
    )
    op.create_index('idx_resp_cual_encuesta', 'respuesta_cualitativa', ['id_encuesta'])


def downgrade():
    """Drop all v4 tables."""
    op.drop_table('respuesta_cualitativa')
    op.drop_table('respuesta_aspecto')
    op.drop_table('aspecto')
    op.drop_table('categoria')
    op.drop_table('opcion')
    op.drop_table('cuantitativa')
    op.drop_table('cualitativa')
    op.drop_table('pregunta')
    op.drop_table('encuestas')
    op.drop_table('servicios')
    op.drop_table('clientes')
    op.drop_table('usuarios')
