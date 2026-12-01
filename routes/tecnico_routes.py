"""
routes/tecnico_routes.py
---------------------------
Rutas exclusivas del modulo de tecnico/administrador.
"""

from flask import Blueprint, render_template, redirect, url_for

from controllers.auth_controller import login_required, role_required, ROL_TECNICO
from controllers.tecnico_controller import listar_citas, obtener_dashboard_tecnico, abrir_mantenimiento

tecnico_bp = Blueprint("tecnico", __name__)


@tecnico_bp.route("/dashboard")
@login_required
@role_required(ROL_TECNICO)
def dashboard():
    datos = obtener_dashboard_tecnico()
    return render_template("dashboard_tecnico.html", **datos)


@tecnico_bp.route("/citas")
@login_required
@role_required(ROL_TECNICO)
def citas():
    lista = listar_citas()
    return render_template("dashboard_tecnico.html", citas_recientes=lista,
                            estadisticas=None, citas_por_estado=None, vista_citas_completa=True)


@tecnico_bp.route("/citas/<int:cita_id>/abrir")
@login_required
@role_required(ROL_TECNICO)
def abrir(cita_id):
    mantenimiento = abrir_mantenimiento(cita_id)
    return redirect(url_for("mantenimiento.recepcion", mantenimiento_id=mantenimiento.id))
