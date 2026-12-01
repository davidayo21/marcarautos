"""
controllers/chatbot_controller.py
-------------------------------------
Logica del chatbot de agendamiento. Mantiene una conversacion corta
en la sesion del cliente (Flask session) y combina dos fuentes de
informacion, sin mezclarlas:

    - Gemini (services/gemini_service.py): SOLO interpreta lenguaje
      natural -> intencion + datos mencionados por el cliente.
    - Base de datos (services/mantenimiento_service.py): SIEMPRE es la
      fuente real de las tareas de mantenimiento y los precios.

El agendamiento real reutiliza exactamente las mismas funciones de
validacion y registro que usa el formulario "Agendar cita"
(controllers/cliente_controller.py), para no duplicar reglas de
negocio ni relajar validaciones.
"""

import logging

from flask import session

from controllers.cliente_controller import (
    validar_formulario_cita,
    registrar_cita,
    CAMPOS_OBLIGATORIOS_CITA,
)
from models.catalogo_mantenimiento import CATEGORIA_OBLIGATORIO, CATEGORIA_SUGERIDO
from services import gemini_service
from services.mantenimiento_service import (
    calcular_tier_kilometraje,
    obtener_tareas_por_kilometraje,
    obtener_precio_por_vehiculo,
)

MAXIMO_TURNOS_HISTORIAL = 12
CLAVE_HISTORIAL = "chat_historial"
CLAVE_SLOTS = "chat_slots"

logger = logging.getLogger("marcarauto.chatbot")


def obtener_estado_chat():
    historial = session.get(CLAVE_HISTORIAL, [])
    slots = session.get(CLAVE_SLOTS, {})
    return historial, slots


def reiniciar_chat():
    session[CLAVE_HISTORIAL] = []
    session[CLAVE_SLOTS] = {}


def _guardar_estado_chat(historial, slots):
    session[CLAVE_HISTORIAL] = historial[-MAXIMO_TURNOS_HISTORIAL:]
    session[CLAVE_SLOTS] = slots


CAMPOS_CAPITALIZABLES = {"marca", "modelo", "nombre", "apellido", "tipo_mantenimiento"}


def _actualizar_slots(slots, resultado_gemini):
    claves_slot = [c for c in CAMPOS_OBLIGATORIOS_CITA] + ["observaciones"]
    for clave in claves_slot:
        valor = resultado_gemini.get(clave)
        if valor not in (None, ""):
            if clave in CAMPOS_CAPITALIZABLES and isinstance(valor, str):
                valor = valor.strip().title()
            slots[clave] = valor
    return slots


def _formatear_km(km):
    return f"{km:,}".replace(",", ".")


def _construir_bloque_cotizacion(kilometraje, marca, modelo):
    """
    Arma el texto de la cotizacion usando UNICAMENTE datos reales de la
    base de datos: las tareas salen del catalogo de MARCARAUTO (si se
    conoce el kilometraje) y el precio sale del tarifario por segmento
    de vehiculo de QUALITY AUTOMOTRIZ (si se reconoce la marca/modelo).
    Funciona con cualquier combinacion: solo kilometraje, solo
    vehiculo, o ambos.
    """
    partes = []

    km = None
    if kilometraje not in (None, ""):
        try:
            km = int(kilometraje)
        except (TypeError, ValueError):
            km = None

    if km is not None:
        tier = calcular_tier_kilometraje(km)
        tareas = obtener_tareas_por_kilometraje(tier)

        if not tareas:
            partes.append(
                f"Para los {_formatear_km(tier)} km el catalogo de mantenimientos todavia "
                "no ha sido cargado por completo en el sistema. Un asesor le confirmara "
                "los trabajos correspondientes por WhatsApp."
            )
        else:
            obligatorias = [t.tarea for t in tareas if t.categoria == CATEGORIA_OBLIGATORIO]
            sugeridas = [t.tarea for t in tareas if t.categoria == CATEGORIA_SUGERIDO]

            texto = f"Segun el plan de mantenimiento de MARCARAUTO, a los {_formatear_km(tier)} km corresponde:\n"
            if obligatorias:
                texto += "\nObligatorio:\n" + "\n".join(f"• {t}" for t in obligatorias)
            if sugeridas:
                texto += "\n\nSugerido:\n" + "\n".join(f"• {t}" for t in sugeridas)
            partes.append(texto)

    if marca or modelo:
        segmento = obtener_precio_por_vehiculo(marca, modelo)
        if segmento:
            partes.append(
                f"Precio de referencia del plan de mantenimiento periodico completo para su "
                f"vehiculo (segmento {segmento.nombre}): desde ${segmento.precio_desde:.2f} + IVA. "
                "Incluye repuestos, mano de obra e insumos del plan basico; no incluye "
                "piezas de desgaste (frenos, embrague, amortiguadores). Si solo necesita un "
                "servicio puntual (por ejemplo, unicamente una alineacion), este precio no "
                "aplica; un asesor le confirmara el valor de ese servicio especifico."
            )
        else:
            partes.append(
                "No tengo un precio de referencia exacto para ese modelo en este momento; "
                "un asesor se lo confirmara por WhatsApp."
            )

    if not partes:
        return None

    return "\n\n".join(partes)


def _construir_resumen_cita(slots):
    return (
        "Resumen de la cita:\n"
        f"• Cliente: {slots.get('nombre', '')} {slots.get('apellido', '')}\n"
        f"• Telefono: {slots.get('telefono', '')}\n"
        f"• Correo: {slots.get('correo', '')}\n"
        f"• Vehiculo: {slots.get('marca', '')} {slots.get('modelo', '')} {slots.get('anio', '')} "
        f"- Placa {slots.get('placa', '')}\n"
        f"• Kilometraje: {slots.get('kilometraje', '')} km\n"
        f"• Tipo de mantenimiento: {slots.get('tipo_mantenimiento', '')}\n"
        f"• Fecha: {slots.get('fecha', '')} a las {slots.get('hora', '')}"
    )


def procesar_mensaje(cliente_id, mensaje_usuario):
    """
    Punto de entrada principal: procesa un mensaje del cliente y
    devuelve un dict {"respuesta": str, "cita_creada": bool}.
    """
    historial, slots = obtener_estado_chat()

    try:
        resultado = gemini_service.extraer_intencion(mensaje_usuario, historial, slots)
    except Exception as error:  # pragma: no cover - depende de servicio externo
        logger.warning("Fallo la llamada a Gemini: %s", error)
        return {
            "respuesta": "En este momento no puedo procesar su mensaje automaticamente. "
                         "Por favor intente de nuevo en unos segundos o use el formulario "
                         "de 'Agendar cita' / el boton de WhatsApp.",
            "cita_creada": False,
        }

    slots = _actualizar_slots(slots, resultado)

    partes_respuesta = []
    if resultado.get("mensaje"):
        partes_respuesta.append(resultado["mensaje"])

    tiene_datos_para_cotizar = slots.get("kilometraje") or slots.get("marca") or slots.get("modelo")
    clave_cotizacion = f"{slots.get('kilometraje')}|{slots.get('marca')}|{slots.get('modelo')}"
    if (resultado.get("intencion") == "cotizar" and tiene_datos_para_cotizar
            and clave_cotizacion != slots.get("_ultima_cotizacion")):
        bloque = _construir_bloque_cotizacion(slots.get("kilometraje"), slots.get("marca"), slots.get("modelo"))
        if bloque:
            partes_respuesta.append(bloque)
            slots["_ultima_cotizacion"] = clave_cotizacion

    cita_creada = False

    if resultado.get("confirmar_agendar"):
        errores = validar_formulario_cita(slots)
        if errores:
            partes_respuesta.append(
                "Antes de agendar necesito corregir lo siguiente:\n"
                + "\n".join(f"• {error}" for error in errores)
            )
        else:
            registrar_cita(cliente_id, slots)
            partes_respuesta.append(
                "✅ Cita registrada correctamente.\n\n" + _construir_resumen_cita(slots)
            )
            cita_creada = True
            slots = {}

    respuesta_final = "\n\n".join(partes_respuesta) if partes_respuesta else \
        "¿En que puedo ayudarle? Puedo cotizar un mantenimiento por kilometraje o agendar su cita."

    historial.append({"rol": "usuario", "texto": mensaje_usuario})
    historial.append({"rol": "bot", "texto": respuesta_final})
    _guardar_estado_chat(historial, slots)

    return {"respuesta": respuesta_final, "cita_creada": cita_creada}
