# Design: Clientes CRUD

## Technical Approach

Nuevo blueprint Flask `clientes` con cuatro rutas CRUD, formulario Flask-WTF con validación de unicidad en `codigo_revop`, templates Jinja2 reutilizables, y protección de integridad referencial en eliminación. Sigue el mismo patrón que el blueprint `auth` existente.

## Architecture Decisions

### Decision: Blueprint registration

| Option | Tradeoff | Decision |
|--------|----------|----------|
| `url_prefix='/clientes'` con rutas relativas (`/`, `/nuevo`, etc.) | Coincide con patrón `auth`; rutas más limpias. | ✅ **Elegido** |
| Sin prefix con rutas absolutas (`/clientes`, `.listar/nuevo`, etc.) | Más verboso, inconsistente con el código existente. | ❌ Rechazado |

### Decision: `app/forms.py` separado vs formularios inline

| Option | Tradeoff | Decision |
|--------|----------|----------|
| Archivo `forms.py` separado | Centraliza formularios; fácil de extender para otros CRUD. | ✅ **Elegido** |
| Form inline en `routes/clientes.py` | Mezcla responsabilidades; difícil de reutilizar. | ❌ Rechazado |

### Decision: Protección de delete vs cascade del modelo

La relación `Cliente.encuestas` tiene `cascade='all, delete-orphan'` — pero NO confiamos en cascada automática para datos del negocio. El check explícito `cliente.encuestas.count() > 0` antes de eliminar es obligatorio.

### Decision: Validación de unicidad en `codigo_revop`

El modelo tiene `unique=True`. En creación validamos que no exista otro registro con el mismo código. En edición, excluimos el propio ID para permitir guardar sin cambios.

## Data Flow

```
GET /clientes
  ─→ ClienteForm() (search) → Cliente.query.filter() → render(listar.html)

POST /clientes/nuevo
  ─→ ClienteForm(request.form) → validate_on_submit()
     → db.session.add(Cliente(...)) → redirect(listar) + flash(success)

POST /clientes/<id>/editar
  ─→ Cliente = get_or_404(id) → ClienteForm(request.form, obj=cliente)
     → validate → db.session.commit() → redirect(listar) + flash(success)

POST /clientes/<id>/eliminar
  ─→ Cliente = get_or_404(id) → check encuestas.count()
     → if > 0: flash(error) + redirect
     → else: db.session.delete() + flash(success) + redirect
```

## File Changes

| File | Action | Description |
|------|--------|-------------|
| `app/routes/clientes.py` | Create | Blueprint `clientes_bp` con 4 rutas CRUD protegidas con `@login_required` |
| `app/templates/clientes/listar.html` | Create | Tabla Bootstrap con search bar, columnas sorteadas, botones editar/eliminar |
| `app/templates/clientes/form.html` | Create | Formulario único para crear/editar, rellena datos si `cliente` existe en contexto |
| `app/forms.py` | Create | `ClienteForm` con Flask-WTF: `codigo_revop`, `nombre`, `tipo` (SelectField), `institucion`, `telefono`, `correo`, `direccion`. Validación custom de `codigo_revop` único |
| `app/__init__.py` | Modify | Agregar `from app.routes.clientes import clientes_bp` + `app.register_blueprint(clientes_bp)` |
| `app/templates/base.html` | Modify | Sidebar: cambiar `<a class="nav-link" href="#">Clientes</a>` → `url_for('clientes.listar')` |

## Interfaces / Contracts

### ClienteForm (app/forms.py)

```python
class ClienteForm(FlaskForm):
    codigo_revop = StringField('Código REVOP', validators=[DataRequired()])
    nombre = StringField('Nombre', validators=[DataRequired()])
    tipo = SelectField('Tipo', choices=[
        ('empresa_estatal', 'Empresa Estatal'),
        ('persona_natural', 'Persona Natural'),
        ('entidad_gubernamental', 'Entidad Gubernamental'),
    ], validators=[DataRequired()])
    institucion = StringField('Institución')
    telefono = StringField('Teléfono')
    correo = StringField('Correo electrónico', validators=[Optional(), Email()])
    direccion = StringField('Dirección')
    submit = SubmitField('Guardar')

    def validate_codigo_revop(self, field):
        query = Cliente.query.filter_by(codigo_revop=field.data)
        if self._cliente_id:  # set during edit
            query = query.filter(Cliente.id != self._cliente_id)
        if query.first():
            raise ValidationError('Este código REVOP ya está registrado.')
```

### Blueprint routes

```python
clientes_bp = Blueprint('clientes', __name__, url_prefix='/clientes')

@clientes_bp.route('/')                         # GET → listar
@clientes_bp.route('/nuevo', methods=['GET', 'POST'])  # crear
@clientes_bp.route('/<int:id>/editar', methods=['GET', 'POST'])  # editar
@clientes_bp.route('/<int:id>/eliminar', methods=['POST'])  # eliminar
```

## Testing Strategy

No hay infraestructura de tests detectada en el proyecto (config.yaml reporta `testing.runner.available: false`). Las verificaciones se harán manuales navegando el flujo completo.

| Verificación | Método |
|-------------|--------|
| Listado muestra clientes + filtros | Navegar a /clientes, probar search |
| Creación válida redirige con flash | Crear cliente nuevo, confirmar redirect + mensaje |
| codigo_revop duplicado se rechaza | Intentar crear con código existente |
| Edición persiste cambios | Editar nombre, recargar listado, confirmar |
| Eliminar bloqueado si tiene encuestas | Intentar eliminar cliente con encuestas asociadas |
| Protección de login | Acceder a rutas sin sesión, confirmar redirect a login |

## Migration / Rollout

No migration required. El modelo `Cliente` ya existe en la base de datos; no hay cambios de esquema. Tabla se crea vía `db.create_all()` en `create_app()`.

## Open Questions

None.
