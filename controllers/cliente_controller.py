"""
controllers/cliente_controller.py
-------------------------------------
Logica de negocio del modulo de cliente: dashboard, historial de
mantenimientos, agendamiento de citas y contacto con el asesor.
"""

from datetime import datetime, date

from flask import current_app

from database.db import db
from models.cliente import Cliente
from models.vehiculo import Vehiculo
from models.cita import Cita, ESTADO_PENDIENTE
from models.mantenimiento import Mantenimiento
from services.validaciones_service import (
    validar_campos_requeridos,
    es_correo_valido,
    es_telefono_valido,
    es_fecha_valida,
    es_hora_valida,
    es_fecha_hora_futura,
    es_horario_atencion_valido,
    DESCRIPCION_HORARIO_ATENCION,
)
from services.whatsapp_service import generar_enlace_whatsapp, mensaje_contactar_asesor
from services.google_calendar_service import crear_evento_para_cita

CAMPOS_OBLIGATORIOS_CITA = [
    "nombre", "apellido", "telefono", "correo", "marca", "modelo",
    "anio", "placa", "kilometraje", "tipo_mantenimiento", "fecha", "hora",
]


def obtener_datos_dashboard(cliente_id):
    """Reune la informacion que se muestra en el dashboard del cliente."""
    cliente = Cliente.query.get(cliente_id)
    vehiculo = Vehiculo.query.filter_by(cliente_id=cliente_id).first()

    proxima_cita = None
    if vehiculo:
        proxima_cita = (
            Cita.query.filter(Cita.cliente_id == cliente_id, Cita.fecha >= date.today())
            .order_by(Cita.fecha.asc(), Cita.hora.asc())
            .first()
        )

    ultimo_mantenimiento = None
    if vehiculo:
        ultimo_mantenimiento = (
            Mantenimiento.query.filter_by(vehiculo_id=vehiculo.id)
            .order_by(Mantenimiento.creado_en.desc())
            .first()
        )

    return {
        "cliente": cliente,
        "vehiculo": vehiculo,
        "proxima_cita": proxima_cita,
        "ultimo_mantenimiento": ultimo_mantenimiento,
    }


def obtener_mis_mantenimientos(cliente_id):
    """Lista de mantenimientos historicos del/los vehiculo(s) del cliente."""
    vehiculos_ids = [v.id for v in Vehiculo.query.filter_by(cliente_id=cliente_id).all()]
    if not vehiculos_ids:
        return []

    return (
        Mantenimiento.query.filter(Mantenimiento.vehiculo_id.in_(vehiculos_ids))
        .order_by(Mantenimiento.creado_en.desc())
        .all()
    )


def obtener_datos_prefill_cita(cliente_id):
    """
    Devuelve un diccionario con los datos ya conocidos del cliente y de
    su vehiculo (si existen) para pre-llenar el formulario "Agendar
    cita" y que un cliente recurrente no tenga que volver a escribirlo
    todo. Los campos que dependen de la cita puntual (kilometraje,
    tipo de mantenimiento, fecha, hora, observaciones) se dejan vacios.
    """
    cliente = Cliente.query.get(cliente_id)
    vehiculo = Vehiculo.query.filter_by(cliente_id=cliente_id).first()

    datos = {
        "nombre": cliente.nombre if cliente else "",
        "apellido": cliente.apellido if cliente else "",
        "telefono": cliente.telefono if cliente else "",
        "correo": cliente.correo if cliente else "",
    }

    if vehiculo:
        datos.update({
            "marca": vehiculo.marca,
            "modelo": vehiculo.modelo,
            "anio": vehiculo.anio,
            "placa": vehiculo.placa,
            "kilometraje": vehiculo.kilometraje,
        })

    return datos


def validar_formulario_cita(datos):
    """Valida los datos del formulario de 'Agendar cita'. Devuelve una
    lista de mensajes de error (vacia si todo es correcto)."""
    errores = []

    faltantes = validar_campos_requeridos(datos, CAMPOS_OBLIGATORIOS_CITA)
    if faltantes:
        errores.append("Todos los campos son obligatorios. Falta completar: " + ", ".join(faltantes))

    if datos.get("correo") and not es_correo_valido(datos["correo"]):
        errores.append("El correo electronico no tiene un formato valido.")

    if datos.get("telefono") and not es_telefono_valido(datos["telefono"]):
        errores.append("El numero de telefono no es valido.")

    if datos.get("fecha") and not es_fecha_valida(datos["fecha"]):
        errores.append("La fecha ingresada no es valida.")

    if datos.get("hora") and not es_hora_valida(datos["hora"]):
        errores.append("La hora ingresada no es valida.")

    if (datos.get("fecha") and datos.get("hora")
            and es_fecha_valida(datos["fecha"]) and es_hora_valida(datos["hora"])):
        if not es_fecha_hora_futura(datos["fecha"], datos["hora"]):
            errores.append("La fecha y hora seleccionadas ya pasaron. Elija una fecha y hora futuras.")
        elif not es_horario_atencion_valido(datos["fecha"], datos["hora"]):
            errores.append(
                "Ese horario esta fuera de la atencion del taller. Horario: " + DESCRIPCION_HORARIO_ATENCION
            )

    if datos.get("anio"):
        try:
            anio = int(datos["anio"])
            if anio < 1980 or anio > date.today().year + 1:
                errores.append("El anio del vehiculo no es valido.")
        except ValueError:
            errores.append("El anio del vehiculo debe ser numerico.")

    if datos.get("kilometraje"):
        try:
            km = int(datos["kilometraje"])
            if km < 0:
                errores.append("El kilometraje no puede ser negativo.")
        except ValueError:
            errores.append("El kilometraje debe ser numerico.")

    return errores


def registrar_cita(cliente_id, datos):
    """
    Guarda cliente/vehiculo/cita en la base de datos a partir del
    formulario de 'Agendar cita'. Reutiliza el vehiculo si ya existe
    uno con la misma placa para el cliente.
    """
    cliente = Cliente.query.get(cliente_id)

    # Mantiene los datos de contacto del cliente actualizados
    cliente.nombre = datos["nombre"].strip()
    cliente.apellido = datos["apellido"].strip()
    cliente.telefono = datos["telefono"].strip()
    cliente.correo = datos["correo"].strip()

    placa = datos["placa"].strip().upper()
    vehiculo = Vehiculo.query.filter_by(cliente_id=cliente_id, placa=placa).first()
    if not vehiculo:
        vehiculo = Vehiculo(cliente_id=cliente_id, placa=placa)
        db.session.add(vehiculo)

    vehiculo.marca = datos["marca"].strip()
    vehiculo.modelo = datos["modelo"].strip()
    vehiculo.anio = int(datos["anio"])
    vehiculo.kilometraje = int(datos["kilometraje"])

    fecha_cita = datetime.strptime(datos["fecha"], "%Y-%m-%d").date()

    cita = Cita(
        cliente_id=cliente_id,
        vehiculo=vehiculo,
        tipo_mantenimiento=datos["tipo_mantenimiento"].strip(),
        fecha=fecha_cita,
        hora=datos["hora"].strip(),
        observaciones=(datos.get("observaciones") or "").strip(),
        estado=ESTADO_PENDIENTE,
    )
    db.session.add(cita)
    db.session.commit()

    # Estructura preparada para sincronizar con Google Calendar (no-op
    # mientras GOOGLE_CALENDAR_ENABLED sea False, ver services/google_calendar_service.py)
    try:
        evento_id = crear_evento_para_cita(cita)
        if evento_id:
            cita.google_event_id = evento_id
            db.session.commit()
    except Exception as error:  # pragma: no cover - integracion futura
        current_app.logger.warning("No se pudo sincronizar con Google Calendar: %s", error)

    return cita


def enlace_contactar_asesor(cliente_nombre=""):
    numero = current_app.config["WHATSAPP_NUMERO_TALLER"]
    mensaje = mensaje_contactar_asesor(cliente_nombre)
    return generar_enlace_whatsapp(numero, mensaje)
