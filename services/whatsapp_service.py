"""
services/whatsapp_service.py
------------------------------
Genera enlaces de WhatsApp (https://wa.me/) con mensajes
pre-formateados. No requiere ninguna API de pago: simplemente arma
la URL y el navegador la abre en una nueva pestana.

Cuando se quiera migrar a WhatsApp Business API (envio automatico
sin intervencion del usuario) este es el unico archivo que debe
modificarse: basta con reemplazar `generar_enlace_whatsapp` por una
llamada real a la API, manteniendo la misma firma de funciones.
"""

from urllib.parse import quote


def _limpiar_numero(numero):
    """Deja solo digitos en el numero de telefono (formato internacional)."""
    return "".join(filter(str.isdigit, numero or ""))


def generar_enlace_whatsapp(numero_telefono, mensaje):
    """
    Construye la URL de wa.me lista para usar en un <a href="..."> o
    para abrir con window.open() desde JavaScript.
    """
    numero = _limpiar_numero(numero_telefono)
    texto_codificado = quote(mensaje)
    return f"https://wa.me/{numero}?text={texto_codificado}"


def mensaje_contactar_asesor(cliente_nombre=""):
    saludo = f"Hola, soy {cliente_nombre}." if cliente_nombre else "Hola."
    return (
        f"{saludo}\n"
        "Quisiera mas informacion sobre el servicio de mi vehiculo en MARCARAUTO."
    )


def mensaje_ingreso_taller():
    return (
        "Hola.\n"
        "Su vehiculo ya ingreso al taller.\n"
        "Actualmente estamos realizando el mantenimiento correspondiente.\n"
        "Adjuntaremos fotografias del proceso.\n"
        "Muchas gracias por confiar en MARCARAUTO."
    )


def mensaje_cotizacion_repuesto(nombre_repuesto, valor):
    return (
        "Durante la inspeccion encontramos que es recomendable reemplazar:\n"
        f"{nombre_repuesto}.\n\n"
        f"Valor:\n${valor:.2f}\n\n"
        "¿Autoriza realizar este cambio?"
    )


def mensaje_vehiculo_listo():
    return (
        "Su vehiculo ya se encuentra listo.\n"
        "Puede acercarse a retirarlo.\n"
        "Muchas gracias por confiar en MARCARAUTO."
    )
