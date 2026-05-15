from flask import Blueprint, render_template, redirect, url_for, flash, request, Response
from flask_login import login_user, logout_user, login_required, current_user
from app.models import Usuario, Encuesta, Cliente, Servicio
from app import db, limiter

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("5/minute", methods=['POST'])
def login() -> Response | str:
    if current_user.is_authenticated:
        return redirect(url_for('auth.dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = Usuario.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            flash(f'Bienvenido, {user.username}!', 'success')
            return redirect(next_page or url_for('auth.dashboard'))

        flash('Usuario o contrasena incorrectos.', 'error')

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout() -> Response:
    logout_user()
    flash('Sesion cerrada correctamente.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/')
@auth_bp.route('/dashboard')
@login_required
def dashboard() -> str:
    total_clientes = Cliente.query.count()
    total_servicios = Servicio.query.count()
    encuestas_pendientes = Encuesta.query.filter_by(estado='pendiente').count()
    encuestas_completadas = Encuesta.query.filter_by(estado='completada').count()
    ultimas_encuestas = Encuesta.query.order_by(Encuesta.fecha_aplicacion.desc()).limit(5).all()
    return render_template('dashboard.html', total_clientes=total_clientes,
                           total_servicios=total_servicios,
                           encuestas_pendientes=encuestas_pendientes,
                           encuestas_completadas=encuestas_completadas,
                           ultimas_encuestas=ultimas_encuestas)
