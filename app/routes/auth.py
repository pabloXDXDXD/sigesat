from datetime import datetime, date

from flask import Blueprint, render_template, redirect, url_for, flash, request, Response
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import func

from app.models import Usuario, Encuesta, Cliente, Servicio, RespuestaAspecto
from app import db, limiter

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("5/minute", methods=['POST'])
def login() -> Response | str:
    if current_user.is_authenticated:
        return redirect(url_for('auth.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash('Completá todos los campos para iniciar sesión.', 'error')
            return render_template('auth/login.html')

        user = Usuario.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            flash(f'Bienvenido, {user.username}!', 'success')
            return redirect(next_page or url_for('auth.dashboard'))

        flash('Usuario o contraseña incorrectos.', 'error')

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout() -> Response:
    logout_user()
    flash('Sesión cerrada correctamente.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/')
@auth_bp.route('/dashboard')
@login_required
def dashboard() -> str:
    # Compute current month boundaries
    today = date.today()
    mes_inicio = date(today.year, today.month, 1)
    if today.month == 12:
        mes_siguiente = date(today.year + 1, 1, 1)
    else:
        mes_siguiente = date(today.year, today.month + 1, 1)

    # Monthly metrics
    encuestas_mes = db.session.query(func.count(Encuesta.id_encuesta)).filter(
        Encuesta.fecha_aplicacion >= mes_inicio,
        Encuesta.fecha_aplicacion < mes_siguiente,
        Encuesta.estado == 'completada'
    ).scalar() or 0

    satisfaccion_promedio = db.session.query(func.avg(RespuestaAspecto.satisfaccion)).join(
        Encuesta, RespuestaAspecto.id_encuesta == Encuesta.id_encuesta
    ).filter(
        Encuesta.fecha_aplicacion >= mes_inicio,
        Encuesta.fecha_aplicacion < mes_siguiente,
        Encuesta.estado == 'completada'
    ).scalar()

    brecha_promedio = db.session.query(
        func.avg(RespuestaAspecto.importancia - RespuestaAspecto.satisfaccion)
    ).join(
        Encuesta, RespuestaAspecto.id_encuesta == Encuesta.id_encuesta
    ).filter(
        Encuesta.fecha_aplicacion >= mes_inicio,
        Encuesta.fecha_aplicacion < mes_siguiente,
        Encuesta.estado == 'completada'
    ).scalar()

    clientes_mes = db.session.query(func.count(func.distinct(Encuesta.cod_revop))).filter(
        Encuesta.fecha_aplicacion >= mes_inicio,
        Encuesta.fecha_aplicacion < mes_siguiente,
        Encuesta.estado == 'completada'
    ).scalar() or 0

    # Recent surveys table
    ultimas_encuestas = Encuesta.query.filter_by(estado='completada').order_by(
        Encuesta.fecha_aplicacion.desc()
    ).limit(5).all()

    return render_template(
        'dashboard.html',
        encuestas_mes=encuestas_mes,
        satisfaccion_promedio=satisfaccion_promedio,
        brecha_promedio=brecha_promedio,
        clientes_mes=clientes_mes,
        ultimas_encuestas=ultimas_encuestas
    )
