"""
routes/general_routes.py
---------------------------
Rutas publicas de la aplicacion: pagina de inicio y "Nosotros".
"""

from flask import Blueprint, render_template, redirect, url_for, session

general_bp = Blueprint("general", __name__)


@general_bp.route("/")
def index():
    """Redirige segun el estado de la sesion: al dashboard correspondiente
    o al login si no hay sesion activa."""
    if "usuario_id" not in session:
        return redirect(url_for("auth.login"))
    if session.get("rol") == "tecnico":
        return redirect(url_for("tecnico.dashboard"))
    return redirect(url_for("cliente.dashboard"))


@general_bp.route("/nosotros")
def nosotros():
    return render_template("nosotros.html")
