"""Production entry point for SIGESAT using Waitress.

Usage:
    python run_production.py

Or behind a reverse proxy:
    waitress-serve --host=127.0.0.1 --port=5001 app:create_app\('production'\)
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

from app import create_app

app = create_app('production')

if __name__ == '__main__':
    from waitress import serve
    print("SIGESAT starting on http://0.0.0.0:5001")
    serve(app, host='0.0.0.0', port=5001)
