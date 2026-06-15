# SIGESAT — Sistema de Gestión de Satisfacción

App web para gestionar encuestas de satisfacción de clientes con reportes PDF/Excel.

**Stack:** Python 3.10+ / Flask 3.0 / SQLAlchemy / Bootstrap 5.3 / Chart.js / Waitress

## Requisitos del Servidor

- Python 3.10+ • 2 GB RAM • Puerto 5001 libre

## Instalación Rápida (Windows Server)

```powershell
# 1. Clonar
git clone https://github.com/pabloXDXDXD/sigesat.git C:\sigesat
cd C:\sigesat

# 2. Entorno virtual
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

# 3. Configurar
copy .env.example .env
# Editar .env: poner SECRET_KEY segura y SEED_PASSWORD para el admin

# 4. Inicializar (crea DB + usuario admin)
flask db upgrade
flask seed

# 5. Iniciar
waitress-serve --host=0.0.0.0 --port=5001 app:create_app\('production'\)
```

Acceder a `http://localhost:5001` — Usuario: `admin` / contraseña: la de `SEED_PASSWORD`.

> ⚠️ La base de datos arranca **vacía** (solo el usuario admin). Los clientes, servicios, encuestas y datos de prueba se crean desde la interfaz o con `python app/seed_data.py`.

## Instalación Rápida (Linux)

```bash
git clone https://github.com/pabloXDXDXD/sigesat.git /opt/sigesat
cd /opt/sigesat
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Editar .env
flask db upgrade
flask seed
gunicorn -w 4 -b 0.0.0.0:5001 "app:create_app('production')"
```

## Como Servicio de Windows (NSSM)

```powershell
nssm install SIGESAT "C:\sigesat\venv\Scripts\python.exe" "C:\sigesat\run_production.py"
nssm set SIGESAT AppDirectory "C:\sigesat"
nssm set SIGESAT Start SERVICE_AUTO_START
nssm start SIGESAT
```

## Como Servicio Linux (systemd)

```ini
# /etc/systemd/system/sigesat.service
[Unit]
Description=SIGESAT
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
sudo systemctl daemon-reload && sudo systemctl enable --now sigesat
```

## Base de Datos Propia

Por defecto SQLite. Para PostgreSQL, MySQL o SQL Server, editar `.env`:

```ini
DATABASE_URL=postgresql://user:pass@localhost:5432/sigesat
# DATABASE_URL=mysql+pymysql://user:pass@localhost:3306/sigesat
# DATABASE_URL=mssql+pyodbc://user:pass@localhost/SIGESAT?driver=ODBC+Driver+17+for+SQL+Server
```

```bash
pip install psycopg2-binary  # o pymysql / pyodbc según corresponda
flask db upgrade
flask seed
```

## Comandos Útiles

| Comando | Descripción |
|---------|-------------|
| `flask seed` | Crea usuario admin + servicios |
| `flask db upgrade` | Aplica migraciones |
| `flask db migrate -m "msg"` | Crea migración tras cambiar modelos |
| `python app/seed_data.py` | Datos de prueba masivos |
| `pytest` | Tests automatizados |

## Estructura

```
sigesat/
├── app/
│   ├── __init__.py    # Fábrica Flask, extensiones
│   ├── models.py      # Modelos SQLAlchemy
│   ├── routes/        # auth, clientes, encuestas, captura, reportes
│   ├── utils/         # Lógica de reportes + PDF/Excel
│   ├── templates/     # Jinja2
│   └── static/        # CSS/JS
├── doc/               # Documentación adicional
├── migrations/        # Migraciones de BD
├── tests/             # Tests
├── .env               # Variables de entorno
├── config.py          # Config por entorno
├── run.py             # Desarrollo
├── run_production.py  # Producción (Waitress)
└── requirements.txt
```
