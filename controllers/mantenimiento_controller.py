"""
controllers/mantenimiento_controller.py
------------------------------------------
Logica de negocio del flujo de mantenimiento paso a paso:

    1. Recepcion            (controllers -> guardar_recepcion)
    2. Detalle / seguimiento (controllers -> guardar_seguimiento, catalogo)
    3. Repuestos adicionales (controllers -> agregar_repuesto, cotizar_repuesto)
    4. Finalizacion y entrega (controllers -> finalizar_mantenimiento, notificar_entrega)
"""

import os
from datetime import datetime

from flask import current_app
from werkzeug.utils import secure_filename

from database.db import db
from models.mantenimiento import (
    Mantenimiento,
    ESTADO_EN_PROCESO,
    ESTADO_FINALIZADO,
    ESTADO_ENTREGADO,
)
from models.evidencia import Evidencia
from models.repuesto import Repuesto
from models.historial import Historial
from models.cita import Cita, ESTADO_FINALIZADA, TIPO_MANTENIMIENTO_POR_KILOMETRAJE
from models.catalogo_mantenimiento import CATEGORIA_OBLIGATORIO, CATEGORIA_SUGERIDO
from services.mantenimiento_service import (
    obtener_tareas_por_kilometraje,
    calcular_tier_kilometraje,
    obtener_precio_por_vehiculo,
)
from services.whatsapp_service import (
    generar_enlace_whatsapp,
    mensaje_ingreso_taller,
    mensaje_cotizacion_repuesto,
    mensaje_vehiculo_listo,
)
from services.validaciones_service import es_fecha_valida, campo_no_vacio


def _extension_permitida(nombre_archivo):
    if "." not in nombre_archivo:
        return False
    extension = nombre_archivo.rsplit(".", 1)[1].lower()
    return extension in current_app.config["EXTENSIONES_PERMITIDAS"]


def guardar_evidencias(mantenimiento, archivos, etapa):
    """
    Guarda en disco las fotografias subidas (request.files.getlist(...))
    dentro de static/img/uploads/<mantenimiento_id>/ y crea el registro
    correspondiente en la tabla Evidencia.
    """
    carpeta_destino = os.path.join(current_app.config["UPLOAD_FOLDER"], str(mantenimiento.id))
    os.makedirs(carpeta_destino, exist_ok=True)

    guardadas = []
    for archivo in archivos:
        if not archivo or archivo.filename == "":
            continue
        if not _extension_permitida(archivo.filename):
            continue

        nombre_seguro = secure_filename(archivo.filename)
        marca_tiempo = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
        nombre_final = f"{marca_tiempo}_{nombre_seguro}"
        archivo.save(os.path.join(carpeta_destino, nombre_final))

        evidencia = Evidencia(
            mantenimiento_id=mantenimiento.id,
            nombre_archivo=f"{mantenimiento.id}/{nombre_final}",
            etapa=etapa,
        )
        db.session.add(evidencia)
        guardadas.append(evidencia)

    return guardadas


def guardar_recepcion(mantenimiento, datos, archivos):
    """Paso 1: registra los datos de recepcion del vehiculo."""
    errores = []
    if not campo_no_vacio(datos.get("fecha")) or not es_fecha_valida(datos.get("fecha")):
        errores.append("La fecha de recepcion no es valida.")
    if not campo_no_vacio(datos.get("hora")):
        errores.append("La hora de recepcion es obligatoria.")
    if not campo_no_vacio(datos.get("kilometraje")):
        errores.append("El kilometraje es obligatorio.")

    if errores:
        return errores

    mantenimiento.fecha_recepcion = datetime.strptime(datos["fecha"], "%Y-%m-%d").date()
    mantenimiento.hora_recepcion = datos["hora"].strip()
    mantenimiento.kilometraje_recepcion = int(datos["kilometraje"])
    mantenimiento.observaciones_recepcion = (datos.get("observaciones") or "").strip()
    mantenimiento.estado = ESTADO_EN_PROCESO

    guardar_evidencias(mantenimiento, archivos, etapa="recepcion")

    db.session.add(Historial(
        mantenimiento=mantenimiento,
        accion="Recepcion registrada",
        descripcion=f"Kilometraje: {mantenimiento.kilometraje_recepcion} km",
    ))
    db.session.commit()
    return []


def es_mantenimiento_por_kilometraje(mantenimiento):
    """True solo si la cita se agendo como el chequeo periodico completo
    ('Mantenimiento por kilometraje'). Si el cliente vino por un servicio
    puntual (ej. solo una alineacion), devuelve False."""
    return mantenimiento.cita.tipo_mantenimiento == TIPO_MANTENIMIENTO_POR_KILOMETRAJE


def obtener_tareas_sugeridas(mantenimiento):
    """
    Busca en el catalogo las tareas correspondientes al kilometraje de
    recepcion del vehiculo (o al tier mas cercano).

    IMPORTANTE: solo devuelve tareas cuando la cita es de tipo
    'Mantenimiento por kilometraje'. Si el cliente pidio un servicio
    puntual (ej. solo una alineacion), el catalogo completo del chequeo
    periodico NO aplica y esta funcion devuelve una lista vacia; el
    servicio especifico solicitado se muestra por separado usando
    mantenimiento.cita.tipo_mantenimiento.
    """
    if not es_mantenimiento_por_kilometraje(mantenimiento):
        return []

    km = mantenimiento.kilometraje_recepcion
    if km is None:
        return []
    tareas = obtener_tareas_por_kilometraje(km)
    if not tareas:
        tier = calcular_tier_kilometraje(km)
        tareas = obtener_tareas_por_kilometraje(tier)
    return tareas


def obtener_datos_orden_trabajo(mantenimiento):
    """
    Reune todo lo necesario para mostrar/imprimir la Orden de Trabajo
    del mantenimiento: las tareas que corresponden al kilometraje
    (catalogo de MARCARAUTO, separadas en Obligatorio/Sugerido) y el
    precio de referencia del vehiculo (tarifario por segmento de
    QUALITY AUTOMOTRIZ, ver services/mantenimiento_service.py).

    Ambos solo se calculan si la cita es 'Mantenimiento por
    kilometraje': el precio de Quality Automotriz corresponde al plan
    periodico completo, no a un servicio puntual, asi que mostrarlo
    para un servicio especifico (ej. solo una alineacion) seria
    enganoso.
    """
    vehiculo = mantenimiento.vehiculo
    km = mantenimiento.kilometraje_recepcion or vehiculo.kilometraje
    es_por_km = es_mantenimiento_por_kilometraje(mantenimiento)

    tareas = obtener_tareas_sugeridas(mantenimiento)
    tareas_obligatorias = [t for t in tareas if t.categoria == CATEGORIA_OBLIGATORIO]
    tareas_sugeridas = [t for t in tareas if t.categoria == CATEGORIA_SUGERIDO]

    segmento = obtener_precio_por_vehiculo(vehiculo.marca, vehiculo.modelo) if es_por_km else None

    total_repuestos = sum(r.subtotal for r in mantenimiento.repuestos)

    return {
        "es_mantenimiento_km": es_por_km,
        "tier_kilometraje": calcular_tier_kilometraje(km) if (es_por_km and km) else None,
        "tareas_obligatorias": tareas_obligatorias,
        "tareas_sugeridas": tareas_sugeridas,
        "segmento": segmento,
        "total_repuestos": total_repuestos,
    }


def guardar_seguimiento(mantenimiento, datos, archivos):
    """Paso 2: guarda observaciones y evidencias del avance del trabajo."""
    mantenimiento.observaciones_proceso = (datos.get("observaciones") or "").strip()
    guardar_evidencias(mantenimiento, archivos, etapa="proceso")

    db.session.add(Historial(
        mantenimiento=mantenimiento,
        accion="Avance registrado",
        descripcion=mantenimiento.observaciones_proceso or "Sin observaciones adicionales.",
    ))
    db.session.commit()


def enlace_actualizacion_whatsapp(telefono_cliente):
    numero = telefono_cliente
    return generar_enlace_whatsapp(numero, mensaje_ingreso_taller())


def agregar_repuesto(mantenimiento, datos):
    errores = []
    if not campo_no_vacio(datos.get("nombre")):
        errores.append("El nombre del repuesto es obligatorio.")
    try:
        cantidad = int(datos.get("cantidad") or 1)
        if cantidad <= 0:
            errores.append("La cantidad debe ser mayor a cero.")
    except ValueError:
        errores.append("La cantidad debe ser numerica.")
        cantidad = 1
    try:
        precio = float(datos.get("precio") or 0)
        if precio < 0:
            errores.append("El precio no puede ser negativo.")
    except ValueError:
        errores.append("El precio debe ser numerico.")
        precio = 0.0

    if errores:
        return None, errores

    repuesto = Repuesto(
        mantenimiento_id=mantenimiento.id,
        nombre=datos["nombre"].strip(),
        cantidad=cantidad,
        precio=precio,
        observaciones=(datos.get("observaciones") or "").strip(),
    )
    db.session.add(repuesto)
    db.session.add(Historial(
        mantenimiento=mantenimiento,
        accion="Repuesto agregado",
        descripcion=f"{repuesto.nombre} x{repuesto.cantidad} (${repuesto.precio:.2f})",
    ))
    db.session.commit()
    return repuesto, []


def enlace_cotizacion_repuesto(telefono_cliente, repuesto):
    mensaje = mensaje_cotizacion_repuesto(repuesto.nombre, repuesto.subtotal)
    repuesto.cotizacion_enviada = True
    db.session.commit()
    return generar_enlace_whatsapp(telefono_cliente, mensaje)


def finalizar_mantenimiento(mantenimiento):
    mantenimiento.estado = ESTADO_FINALIZADO
    mantenimiento.fecha_finalizacion = datetime.utcnow()

    cita = Cita.query.get(mantenimiento.cita_id)
    if cita:
        cita.estado = ESTADO_FINALIZADA

    db.session.add(Historial(
        mantenimiento=mantenimiento,
        accion="Mantenimiento finalizado",
        descripcion="El vehiculo esta listo para ser entregado.",
    ))
    db.session.commit()


def notificar_entrega(mantenimiento, telefono_cliente):
    mantenimiento.estado = ESTADO_ENTREGADO
    mantenimiento.fecha_entrega = datetime.utcnow()

    db.session.add(Historial(
        mantenimiento=mantenimiento,
        accion="Entrega notificada",
        descripcion="Se notifico al cliente por WhatsApp.",
    ))
    db.session.commit()

    return generar_enlace_whatsapp(telefono_cliente, mensaje_vehiculo_listo())
