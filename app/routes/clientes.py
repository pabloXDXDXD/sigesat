from flask import Blueprint, render_template, redirect, url_for, flash, request, Response
from flask_login import login_required
from app.models import Cliente
from app import db
from app.forms import ClienteForm

clientes_bp = Blueprint('clientes', __name__, url_prefix='/clientes')


@clientes_bp.route('/')
@login_required
def listar() -> str:
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', '').strip()
    query = Cliente.query.order_by(Cliente.nombre)

    if q:
        query = query.filter(
            Cliente.nombre.ilike(f'%{q}%') |
            Cliente.tipo.ilike(f'%{q}%') |
            Cliente.institucion.ilike(f'%{q}%')
        )

    pagination = query.paginate(page=page, per_page=15, error_out=False)
    clientes = pagination.items
    return render_template('clientes/listar.html', clientes=clientes, pagination=pagination, q=q)


@clientes_bp.route('/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo() -> Response | str:
    form = ClienteForm()
    if form.validate_on_submit():
        cliente = Cliente(
            cod_revop=form.codigo_revop.data,
            nombre=form.nombre.data,
            tipo=form.tipo.data,
            institucion=form.institucion.data or None,
            telefono=form.telefono.data or None,
            correo=form.correo.data or None,
            direccion=form.direccion.data or None,
        )
        db.session.add(cliente)
        db.session.commit()
        flash('Cliente creado correctamente.', 'success')
        return redirect(url_for('clientes.listar'))

    return render_template('clientes/form.html', form=form, titulo='Nuevo Cliente')


@clientes_bp.route('/<cod_revop>/editar', methods=['GET', 'POST'])
@login_required
def editar(cod_revop: str) -> Response | str:
    cliente = Cliente.query.get_or_404(cod_revop)
    form = ClienteForm(obj=cliente)
    form._cliente_cod = cliente.cod_revop

    if form.validate_on_submit():
        cliente.cod_revop = form.codigo_revop.data
        cliente.nombre = form.nombre.data
        cliente.tipo = form.tipo.data
        cliente.institucion = form.institucion.data or None
        cliente.telefono = form.telefono.data or None
        cliente.correo = form.correo.data or None
        cliente.direccion = form.direccion.data or None
        db.session.commit()
        flash('Cliente actualizado correctamente.', 'success')
        return redirect(url_for('clientes.listar'))

    return render_template('clientes/form.html', form=form, titulo='Editar Cliente', cliente=cliente)


@clientes_bp.route('/<cod_revop>/eliminar', methods=['POST'])
@login_required
def eliminar(cod_revop: str) -> Response:
    cliente = Cliente.query.get_or_404(cod_revop)

    if cliente.encuestas.count() > 0:
        flash('No se puede eliminar el cliente porque tiene encuestas asociadas.', 'error')
        return redirect(url_for('clientes.listar'))

    db.session.delete(cliente)
    db.session.commit()
    flash('Cliente eliminado correctamente.', 'success')
    return redirect(url_for('clientes.listar'))
