"""
database/db.py
----------------
Instancia unica de SQLAlchemy compartida por toda la aplicacion.
Se crea aqui (y no en app.py) para evitar importaciones circulares:
los modelos importan `db` desde este archivo y `app.py` importa
tanto `db` como los modelos.
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
