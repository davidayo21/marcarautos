"""
app.py
-------
Punto de entrada de la aplicacion MARCARAUTO. Crea la instancia de
Flask (application factory), inicializa SQLAlchemy, registra los
blueprints y crea/siembra la base de datos SQLite si todavia no
existe.

Para ejecutar la aplicacion:
    python app.py
"""

import os

from flask import Flask, render_template

from config import Config, BASE_DIR
from database.db import db
from routes import registrar_rutas


def crear_app():
    """Application factory: construye y configura la instancia de Flask."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Inicializa SQLAlchemy con esta instancia de la app
    db.init_app(app)

    # Registra todos los blueprints (auth, cliente, tecnico, mantenimiento, general)
    registrar_rutas(app)

    # Funciones y constantes disponibles directamente desde las plantillas Jinja2
    from services.mantenimiento_service import obtener_tareas_por_kilometraje, calcular_tier_kilometraje
    from models.cita import TIPO_MANTENIMIENTO_POR_KILOMETRAJE
    app.jinja_env.globals["tareas_por_kilometraje"] = obtener_tareas_por_kilometraje
    app.jinja_env.globals["calcular_tier_kilometraje"] = calcular_tier_kilometraje
    app.jinja_env.globals["TIPO_MANTENIMIENTO_POR_KM"] = TIPO_MANTENIMIENTO_POR_KILOMETRAJE

    # Manejadores de errores amigables
    @app.errorhandler(404)
    def pagina_no_encontrada(error):
        return render_template("404.html"), 404

    @app.errorhandler(403)
    def acceso_prohibido(error):
        return render_template("403.html"), 403

    with app.app_context():
        # Importa los modelos para que SQLAlchemy los reconozca antes de crear las tablas
        import models  # noqa: F401

        os.makedirs(os.path.join(BASE_DIR, "database"), exist_ok=True)
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

        db.create_all()

        # Siembra los usuarios y datos de demostracion solo si la base
        # de datos esta vacia (primera ejecucion).
        from database.seed import sembrar_datos_iniciales
        sembrar_datos_iniciales()

    return app


app = crear_app()

if __name__ == "__main__":
    app.run(debug=True)
