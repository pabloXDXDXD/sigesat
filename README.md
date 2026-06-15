# SIGESAT — Sistema de Gestión de Satisfacción

Aplicación web para la gestión y captura de encuestas de satisfacción de clientes, con generación de reportes, estadísticas cualitativas/cuantitativas y exportación a PDF/Excel.

## Stack

| Capa       | Tecnología                                                                 |
|------------|---------------------------------------------------------------------------|
| Backend    | Python 3.10+ / Flask 3.0                                                  |
| ORM        | SQLAlchemy + Flask-Migrate (Alembic)                                      |
| Frontend   | Bootstrap 5.3, Chart.js 4.4, CSS personalizado (shadcn-inspired)          |
| Base datos | SQLite (desarrollo) / PostgreSQL, MySQL, SQL Server (producción)          |
| Servidor   | **Waitress** (recomendado para Windows Server) / Gunicorn (Linux)         |
| Auth       | Flask-Login con contraseña hasheada (Werkzeug)                            |
| Reportes   | ReportLab (PDF) + OpenPyXL (Excel)                                        |

## Requisitos del Servidor

- **Python 3.10 o superior** (probado con 3.12)
- **Windows Server 2019/2022** o **Linux** (Ubuntu 22.04+ / Debian 12+)
- **2 GB RAM** mínimo (para uso con pocos usuarios simultáneos)
- Puerto **5001** libre (por defecto) o el que se configure

## Instalación en Servidor Local (Windows Server)

### 1. Instalar Python

1. Descargar Python 3.12+ desde [python.org](https://python.org) (marcar ✅ "Add Python to PATH" durante la instalación)
2. Verificar en PowerShell:
   ```powershell
   python --version
   pip --version
   ```

### 2. Clonar / Copiar el proyecto

```powershell
# Si usas Git:
git clone <url-del-repo> C:\sigesat
cd C:\sigesat

# O copia la carpeta directamente al servidor
```

### 3. Crear entorno virtual e instalar dependencias

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

```powershell
# Copiar el archivo de ejemplo
copy .env.example .env
```

Editar `.env` con un editor de texto (Notepad) y cambiar:

```
SECRET_KEY=generar-una-clave-segura-aleatoria
SEED_PASSWORD=admin123
# DATABASE_URL= opcional - si se omite usa SQLite en instance/
```

> **⚠️ Seguridad**: `SECRET_KEY` debe ser una cadena larga y aleatoria. En Windows puedes generar una con PowerShell:
> ```powershell
> -join ((65..90) + (97..122) + (48..57) | Get-Random -Count 64 | % {[char]$_})
> ```
> `SEED_PASSWORD` es la contraseña del usuario `admin`. En producción, cámbiala por una segura.

### 5. Inicializar la base de datos

```powershell
# Asegúrate de que el entorno virtual está activo
.\venv\Scripts\Activate.ps1

# Crear la base de datos y aplicar migraciones
flask db upgrade

# Sembrar datos iniciales (usuario admin, servicios, etc.)
flask seed
```

> Si `flask` no se reconoce, prueba:
> ```powershell
> python -m flask db upgrade
> python -m flask seed
> ```

### 6. (Opcional) Sembrar datos de prueba

```powershell
# Datos masivos con clientes, encuestas completas y respuestas variadas
python app/seed_data.py
```

### 7. Iniciar el servidor en producción

**Con Waitress (recomendado para Windows Server):**

```powershell
# Asegúrate de que el entorno virtual está activo
.\venv\Scripts\Activate.ps1

# Servidor de producción en el puerto 5001
waitress-serve --host=0.0.0.0 --port=5001 app:create_app\('production'\)

# O usando el wrapper de Python directamente:
python run_production.py
```

Si no existe `run_production.py`, créalo con este contenido:

```python
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotenv import load_dotenv
load_dotenv()
from app import create_app
app = create_app('production')

if __name__ == '__main__':
    from waitress import serve
    serve(app, host='0.0.0.0', port=5001)
```

### 8. Acceder a la aplicación

```
http://localhost:5001
```

Usuario por defecto: `admin` — Contraseña: la que pusiste en `SEED_PASSWORD`

### 9. (Opcional) Configurar como Servicio de Windows

Para que SIGESAT arranque automáticamente al iniciar el servidor:

1. Descargar [NSSM](https://nssm.cc/) (Non-Sucking Service Manager)
2. Instalar el servicio:

```powershell
nssm install SIGESAT "C:\sigesat\venv\Scripts\python.exe" "C:\sigesat\run_production.py"
nssm set SIGESAT AppDirectory "C:\sigesat"
nssm set SIGESAT Start SERVICE_AUTO_START
nssm start SIGESAT
```

## Instalación en Linux (Ubuntu/Debian)

```bash
# 1. Instalar Python y dependencias del sistema
sudo apt update
sudo apt install -y python3 python3-pip python3-venv git

# 2. Clonar y preparar
git clone <url-del-repo> /opt/sigesat
cd /opt/sigesat
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Configurar
cp .env.example .env
nano .env   # Editar SECRET_KEY y SEED_PASSWORD

# 4. Base de datos
flask db upgrade
flask seed

# 5. Iniciar con Gunicorn
gunicorn -w 4 -b 0.0.0.0:5001 "app:create_app('production')"

# 6. (Opcional) Servicio systemd
sudo nano /etc/systemd/system/sigesat.service
```

Contenido de `/etc/systemd/system/sigesat.service`:

```ini
[Unit]
Description=SIGESAT Application
After=network.target

[Service]
User=www-data
WorkingDirectory=/opt/sigesat
Environment="PATH=/opt/sigesat/venv/bin"
ExecStart=/opt/sigesat/venv/bin/gunicorn -w 4 -b 0.0.0.0:5001 "app:create_app('production')"
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable sigesat
sudo systemctl start sigesat
```

## Usar Base de Datos Propia (SQL Server, PostgreSQL, MySQL)

Por defecto SIGESAT usa SQLite (archivo en `instance/sigesat.db`), que funciona bien para hasta ~5 usuarios concurrentes.

Para producción con más usuarios, configura una base de datos real editando el `.env`:

```ini
# Para SQL Server (conectarse a un servidor SQL local):
DATABASE_URL=mssql+pyodbc://user:password@localhost/SIGESAT?driver=ODBC+Driver+17+for+SQL+Server

# Para PostgreSQL:
DATABASE_URL=postgresql://user:password@localhost:5432/sigesat

# Para MySQL:
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/sigesat
```

> **Nota**: Para SQL Server/PostgreSQL/MySQL necesitas instalar el driver adicional:
> ```powershell
> pip install pyodbc    # SQL Server
> pip install psycopg2-binary  # PostgreSQL
> pip install pymysql   # MySQL
> ```

Luego:

```bash
flask db upgrade
flask seed
```

## Migraciones de Base de Datos

Si modificas los modelos (`app/models.py`):

```bash
flask db migrate -m "descripcion del cambio"
flask db upgrade
```

## Comandos Útiles

| Comando | Descripción |
|---------|-------------|
| `flask seed` | Crear usuario admin y servicios iniciales |
| `flask seed-questions --encuesta-id <id>` | Agregar preguntas a una encuesta existente |
| `python app/seed_data.py` | Sembrar datos de prueba masivos |
| `flask db upgrade` | Aplicar migraciones pendientes |
| `flask db migrate -m "msg"` | Crear nueva migración tras cambiar modelos |
| `pytest` | Ejecutar tests automatizados |

## Estructura del Proyecto

```
sigesat/
├── app/
│   ├── __init__.py          # Fábrica de Flask, extensiones, CSP, logging
│   ├── models.py            # Modelos SQLAlchemy (Usuario, Cliente, Encuesta, etc.)
│   ├── forms.py             # Formularios WTForms
│   ├── helpers.py           # SURVEY_STRUCTURE, cálculo de promedios
│   ├── cli.py               # Comandos flask seed
│   ├── routes/
│   │   ├── auth.py          # Login, logout, dashboard
│   │   ├── clientes.py      # CRUD de clientes
│   │   ├── encuestas.py     # Creación y detalle de encuestas
│   │   ├── captura.py       # Captura de respuestas multi-paso
│   │   └── reportes.py      # Reportes, exportación, tendencias
│   ├── utils/
│   │   └── reportes.py      # Lógica de consultas + generación PDF/Excel
│   ├── templates/           # Jinja2 templates
│   ├── static/
│   │   ├── css/style.css    # Sistema de diseño completo
│   │   └── js/main.js       # Funciones JS compartidas
├── migrations/              # Migraciones Flask-Migrate/Alembic
├── tests/                   # Tests automatizados (pytest)
├── instance/                # Base de datos SQLite (creado automáticamente)
├── .env                     # Variables de entorno (NO subir a Git)
├── .env.example             # Plantilla para .env
├── config.py                # Configuración por entorno
├── requirements.txt         # Dependencias Python
└── run.py                   # Punto de entrada (desarrollo)
```

## Credenciales por Defecto

| Usuario | Rol | Descripción |
|---------|-----|-------------|
| `admin` | mercadotecnia | Acceso completo al sistema |

La contraseña se define en `SEED_PASSWORD` del `.env` al ejecutar `flask seed`.

## Solución de Problemas Comunes

| Problema | Causa | Solución |
|----------|-------|----------|
| `SECRET_KEY not set` | Falta `.env` o variable | Copiar `.env.example` a `.env` y completar |
| `flask: command not found` | Entorno virtual no activo | Ejecutar `.\venv\Scripts\Activate.ps1` |
| Puerto en uso | Otro proceso usando el puerto | Cambiar `--port=5001` a otro puerto |
| Error de migración | Base de datos inconsistente | Borrar `instance/sigesat.db` y ejecutar `flask db upgrade` de nuevo |
| PDF/Excel no se exportan | Faltan datos | Aplicar filtros en reportes que tengan datos |
