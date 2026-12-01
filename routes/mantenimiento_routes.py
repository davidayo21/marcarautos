"""
routes/mantenimiento_routes.py
----------------------------------
Rutas del flujo paso a paso de un mantenimiento:
recepcion -> seguimiento (detalle + repuestos) -> entrega.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash

from controllers.auth_controller import login_required, role_required, ROL_TECNICO
from models.mantenimiento import Mantenimiento
from models.repuesto import Repuesto
from controllers.mantenimiento_controller import (
    guardar_recepcion,
    guardar_seguimiento,
    obtener_tareas_sugeridas,
    obtener_datos_orden_trabajo,
    enlace_actualizacion_whatsapp,
    agregar_repuesto,
    enlace_cotizacion_repuesto,
    finalizar_mantenimiento,
    notificar_entrega,
)

mantenimiento_bp = Blueprint("mantenimiento", __name__)


def _cargar_mantenimiento(mantenimiento_id):
    mantenimiento = Mantenimiento.query.get_or_404(mantenimiento_id)
    cita = mantenimiento.cita
    cliente = cita.cliente
    vehiculo = mantenimiento.vehiculo
    return mantenimiento, cita, cliente, vehiculo


@mantenimiento_bp.route("/<int:mantenimiento_id>/recepcion", methods=["GET", "POST"])
@login_required
@role_required(ROL_TECNICO)
def recepcion(mantenimiento_id):
    mantenimiento, cita, cliente, vehiculo = _cargar_mantenimiento(mantenimiento_id)

    if request.method == "POST":
        archivos = request.files.getlist("fotos")
        errores = guardar_recepcion(mantenimiento, request.form, archivos)
        if errores:
            for error in errores:
                flash(error, "danger")
        else:
            flash("Recepcion guardada correctamente.", "success")
            return redirect(url_for("mantenimiento.seguimiento", mantenimiento_id=mantenimiento.id))

    return render_template("recepcion.html", mantenimiento=mantenimiento, cita=cita,
                            cliente=cliente, vehiculo=vehiculo)


@mantenimiento_bp.route("/<int:mantenimiento_id>/seguimiento", methods=["GET", "POST"])
@login_required
@role_required(ROL_TECNICO)
def seguimiento(mantenimiento_id):
    mantenimiento, cita, cliente, vehiculo = _cargar_mantenimiento(mantenimiento_id)

    if request.method == "POST":
        archivos = request.files.getlist("fotos")
        guardar_seguimiento(mantenimiento, request.form, archivos)
        flash("Avance guardado correctamente.", "success")
        return redirect(url_for("mantenimiento.seguimiento", mantenimiento_id=mantenimiento.id))

    tareas_sugeridas = obtener_tareas_sugeridas(mantenimiento)
    enlace_whatsapp_actualizacion = enlace_actualizacion_whatsapp(cliente.telefono)

    return render_template(
        "seguimiento.html",
        mantenimiento=mantenimiento, cita=cita, cliente=cliente, vehiculo=vehiculo,
        tareas_sugeridas=tareas_sugeridas,
        enlace_whatsapp_actualizacion=enlace_whatsapp_actualizacion,
    )


@mantenimiento_bp.route("/<int:mantenimiento_id>/orden")
@login_required
@role_required(ROL_TECNICO)
def orden_trabajo(mantenimiento_id):
    mantenimiento, cita, cliente, vehiculo = _cargar_mantenimiento(mantenimiento_id)
    datos_orden = obtener_datos_orden_trabajo(mantenimiento)

    return render_template(
        "orden_trabajo.html",
        mantenimiento=mantenimiento, cita=cita, cliente=cliente, vehiculo=vehiculo,
        **datos_orden,
    )


@mantenimiento_bp.route("/<int:mantenimiento_id>/repuestos/agregar", methods=["POST"])
@login_required
@role_required(ROL_TECNICO)
def agregar_repuesto_ruta(mantenimiento_id):
    mantenimiento, *_ = _cargar_mantenimiento(mantenimiento_id)
    repuesto, errores = agregar_repuesto(mantenimiento, request.form)

    if errores:
        for error in errores:
            flash(error, "danger")
    else:
        flash("Repuesto agregado correctamente.", "success")

    return redirect(url_for("mantenimiento.seguimiento", mantenimiento_id=mantenimiento.id))


@mantenimiento_bp.route("/<int:mantenimiento_id>/repuestos/<int:repuesto_id>/cotizar")
@login_required
@role_required(ROL_TECNICO)
def cotizar_repuesto(mantenimiento_id, repuesto_id):
    mantenimiento, cita, cliente, vehiculo = _cargar_mantenimiento(mantenimiento_id)
    repuesto = Repuesto.query.get_or_404(repuesto_id)

    enlace = enlace_cotizacion_repuesto(cliente.telefono, repuesto)
    return redirect(enlace)


@mantenimiento_bp.route("/<int:mantenimiento_id>/finalizar", methods=["POST"])
@login_required
@role_required(ROL_TECNICO)
def finalizar(mantenimiento_id):
    mantenimiento, *_ = _cargar_mantenimiento(mantenimiento_id)
    finalizar_mantenimiento(mantenimiento)
    flash("Mantenimiento finalizado.", "success")
    return redirect(url_for("mantenimiento.entrega", mantenimiento_id=mantenimiento.id))


@mantenimiento_bp.route("/<int:mantenimiento_id>/entrega")
@login_required
@role_required(ROL_TECNICO)
def entrega(mantenimiento_id):
    mantenimiento, cita, cliente, vehiculo = _cargar_mantenimiento(mantenimiento_id)
    return render_template("entrega.html", mantenimiento=mantenimiento, cita=cita,
                            cliente=cliente, vehiculo=vehiculo)


@mantenimiento_bp.route("/<int:mantenimiento_id>/notificar-entrega")
@login_required
@role_required(ROL_TECNICO)
def notificar_entrega_ruta(mantenimiento_id):
    mantenimiento, cita, cliente, vehiculo = _cargar_mantenimiento(mantenimiento_id)
    enlace = notificar_entrega(mantenimiento, cliente.telefono)
    return redirect(enlace)
