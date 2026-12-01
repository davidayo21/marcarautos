"""
routes/cliente_routes.py
---------------------------
Rutas exclusivas del modulo de cliente (protegidas con login_required
y role_required('cliente')).
"""

from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash, session

from controllers.auth_controller import login_required, role_required, ROL_CLIENTE
from controllers.cliente_controller import (
    obtener_datos_dashboard,
    obtener_mis_mantenimientos,
    obtener_datos_prefill_cita,
    validar_formulario_cita,
    registrar_cita,
    enlace_contactar_asesor,
)
from services.validaciones_service import DESCRIPCION_HORARIO_ATENCION

cliente_bp = Blueprint("cliente", __name__)


@cliente_bp.route("/dashboard")
@login_required
@role_required(ROL_CLIENTE)
def dashboard():
    datos = obtener_datos_dashboard(session["cliente_id"])
    return render_template("dashboard_cliente.html", **datos)


@cliente_bp.route("/mantenimientos")
@login_required
@role_required(ROL_CLIENTE)
def mantenimientos():
    lista = obtener_mis_mantenimientos(session["cliente_id"])
    return render_template("mantenimiento.html", mantenimientos=lista)


@cliente_bp.route("/citas", methods=["GET", "POST"])
@login_required
@role_required(ROL_CLIENTE)
def citas():
    if request.method == "POST":
        errores = validar_formulario_cita(request.form)
        if errores:
            for error in errores:
                flash(error, "danger")
            return render_template("citas.html", datos=request.form, hoy=date.today().isoformat(),
                                    horario=DESCRIPCION_HORARIO_ATENCION), 400

        registrar_cita(session["cliente_id"], request.form)
        flash("Cita registrada correctamente.", "success")
        return redirect(url_for("cliente.citas"))

    datos_prefill = obtener_datos_prefill_cita(session["cliente_id"])
    return render_template("citas.html", datos=datos_prefill, hoy=date.today().isoformat(),
                            horario=DESCRIPCION_HORARIO_ATENCION)


@cliente_bp.route("/contactar")
@login_required
@role_required(ROL_CLIENTE)
def contactar():
    enlace = enlace_contactar_asesor(session.get("username", ""))
    return redirect(enlace)
