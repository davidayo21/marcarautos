"""
controllers/tecnico_controller.py
-------------------------------------
Logica de negocio del modulo del tecnico/administrador: listado de
citas, apertura del flujo de mantenimiento y estadisticas del
dashboard.
"""

from database.db import db
from models.cita import Cita, ESTADO_EN_PROCESO
from models.mantenimiento import Mantenimiento
from models.historial import Historial
from services.mantenimiento_service import (
    obtener_estadisticas_dashboard,
    obtener_citas_por_estado,
)


def listar_citas():
    """Todas las citas registradas, mas recientes primero."""
    return Cita.query.order_by(Cita.fecha.desc(), Cita.hora.desc()).all()


def obtener_dashboard_tecnico():
    return {
        "estadisticas": obtener_estadisticas_dashboard(),
        "citas_por_estado": obtener_citas_por_estado(),
        "citas_recientes": Cita.query.order_by(Cita.creado_en.desc()).limit(8).all(),
    }


def abrir_mantenimiento(cita_id):
    """
    Obtiene (o crea si no existe) el registro de Mantenimiento asociado
    a una cita, y marca la cita como 'En proceso'. Este es el punto de
    entrada al flujo: Recepcion -> Detalle -> Entrega.
    """
    cita = Cita.query.get_or_404(cita_id)

    mantenimiento = Mantenimiento.query.filter_by(cita_id=cita.id).first()
    if not mantenimiento:
        mantenimiento = Mantenimiento(cita_id=cita.id, vehiculo_id=cita.vehiculo_id)
        db.session.add(mantenimiento)

        historial = Historial(mantenimiento=mantenimiento, accion="Mantenimiento abierto",
                               descripcion=f"Cita #{cita.id} abierta por el tecnico.")
        db.session.add(historial)

        cita.estado = ESTADO_EN_PROCESO
        db.session.commit()

    return mantenimiento
