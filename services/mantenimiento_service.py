"""
services/mantenimiento_service.py
------------------------------------
Logica de negocio relacionada al catalogo de mantenimientos por
kilometraje y a las estadisticas mostradas en el dashboard del
tecnico.
"""

from datetime import date

from database.db import db
from models.catalogo_mantenimiento import CatalogoMantenimiento
from models.segmento_vehiculo import SegmentoVehiculo
from models.cita import Cita, ESTADO_PENDIENTE
from models.mantenimiento import (
    Mantenimiento,
    ESTADO_RECEPCION,
    ESTADO_EN_PROCESO,
    ESTADO_FINALIZADO,
    ESTADO_ENTREGADO,
)
from models.vehiculo import Vehiculo

KILOMETRAJE_MAXIMO_PLAN = 100000


def obtener_tareas_por_kilometraje(kilometraje):
    """
    Devuelve la lista de tareas del catalogo que corresponden al nivel
    de kilometraje indicado (coincidencia exacta con el tier, p.ej.
    10000, 20000, 40000...).

    Si el catalogo aun no ha sido cargado (tabla vacia) simplemente
    devuelve una lista vacia; la plantilla debe mostrar un mensaje
    indicando que el catalogo esta pendiente de configurar.
    """
    if kilometraje is None:
        return []

    return (
        CatalogoMantenimiento.query
        .filter_by(kilometraje=kilometraje)
        .order_by(CatalogoMantenimiento.id)
        .all()
    )


def calcular_tier_kilometraje(kilometraje, paso=5000):
    """
    Redondea un kilometraje al tier de mantenimiento mas cercano hacia
    abajo (ej. 12500 -> 10000, 53000 -> 50000). Se usa cuando el
    kilometraje exacto no coincide con ningun tier del catalogo.
    El plan de MARCARAUTO llega hasta 100.000 km.
    """
    if not kilometraje or kilometraje < paso:
        return paso
    if kilometraje >= KILOMETRAJE_MAXIMO_PLAN:
        return KILOMETRAJE_MAXIMO_PLAN
    return (kilometraje // paso) * paso


def obtener_precio_por_vehiculo(marca, modelo):
    """
    Busca en el tarifario de referencia (segmentos de vehiculo, ver
    models/segmento_vehiculo.py) el segmento cuyo listado de ejemplos
    coincide con la marca/modelo indicados. Devuelve el objeto
    SegmentoVehiculo o None si no se reconoce el modelo (en ese caso
    no debe inventarse un precio: se debe derivar al asesor).
    """
    if not modelo:
        return None

    for segmento in SegmentoVehiculo.query.all():
        if segmento.coincide_con_modelo(modelo):
            return segmento

    # Si no hubo coincidencia por modelo, se intenta por marca como
    # ultimo recurso (menos preciso, pero mejor que no responder nada).
    if marca:
        for segmento in SegmentoVehiculo.query.all():
            if segmento.coincide_con_modelo(marca):
                return segmento

    return None


def obtener_estadisticas_dashboard():
    """Calcula los numeros que se muestran en las tarjetas y graficos
    del dashboard del tecnico."""
    total_citas = Cita.query.count()
    vehiculos_atendidos = db.session.query(Mantenimiento.vehiculo_id).distinct().count()
    en_proceso = Mantenimiento.query.filter(
        Mantenimiento.estado.in_([ESTADO_RECEPCION, ESTADO_EN_PROCESO])
    ).count()
    finalizados = Mantenimiento.query.filter(
        Mantenimiento.estado.in_([ESTADO_FINALIZADO, ESTADO_ENTREGADO])
    ).count()
    proximas_citas = Cita.query.filter(
        Cita.fecha >= date.today(), Cita.estado == ESTADO_PENDIENTE
    ).count()

    return {
        "total_citas": total_citas,
        "vehiculos_atendidos": vehiculos_atendidos,
        "en_proceso": en_proceso,
        "finalizados": finalizados,
        "proximas_citas": proximas_citas,
    }


def obtener_citas_por_estado():
    """Cuenta de citas agrupadas por estado, usado para el grafico de barras/pie."""
    resultados = (
        db.session.query(Cita.estado, db.func.count(Cita.id))
        .group_by(Cita.estado)
        .all()
    )
    return {estado: cantidad for estado, cantidad in resultados}
