"""
services/google_calendar_service.py
--------------------------------------
Estructura preparada para integrar Google Calendar API.

Cuando el cliente agenda una cita (ver controllers/cliente_controller.py,
funcion `agendar_cita`) se llama a `crear_evento_para_cita(cita)`.
Mientras `Config.GOOGLE_CALENDAR_ENABLED` sea False, esta funcion
unicamente registra un mensaje en el log y no hace ninguna llamada
externa, por lo que el resto de la aplicacion funciona con normalidad.

------------------------------------------------------------------
PASOS PARA ACTIVAR LA INTEGRACION REAL (pendiente):
------------------------------------------------------------------
1. Instalar las dependencias oficiales de Google:
       pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
2. Crear un proyecto en Google Cloud Console y habilitar la API de
   Google Calendar.
3. Descargar el archivo de credenciales OAuth2 (client_secret.json)
   y guardarlo en la ruta definida por
   Config.GOOGLE_CALENDAR_CREDENTIALS_FILE.
4. Implementar el flujo de autenticacion (OAuth2) para obtener y
   refrescar el token de acceso, guardandolo en
   Config.GOOGLE_CALENDAR_TOKEN_FILE.
5. Reemplazar el cuerpo de `crear_evento_para_cita` para construir
   el servicio con `googleapiclient.discovery.build('calendar', 'v3', ...)`
   y llamar a `service.events().insert(...)`.
6. Cambiar Config.GOOGLE_CALENDAR_ENABLED a True.
------------------------------------------------------------------
"""

import logging
from datetime import datetime

from flask import current_app

logger = logging.getLogger("marcarauto.google_calendar")


def crear_evento_para_cita(cita):
    """
    Punto de entrada preparado para crear un evento en Google Calendar
    a partir de una Cita ya guardada en la base de datos.

    Retorna el ID del evento creado en Google Calendar (google_event_id)
    o None si la integracion todavia no esta activa / configurada.
    """
    habilitado = current_app.config.get("GOOGLE_CALENDAR_ENABLED", False)

    if not habilitado:
        logger.info(
            "Google Calendar deshabilitado. La cita #%s quedo lista para "
            "sincronizarse cuando se configuren las credenciales.",
            cita.id,
        )
        return None

    # --------------------------------------------------------------
    # Aqui debera construirse el evento real y llamar a la API de
    # Google Calendar usando las credenciales configuradas en Config.
    #
    # Ejemplo de estructura del evento (referencia, no ejecutable
    # todavia porque falta el cliente autenticado de Google):
    #
    # evento = {
    #     "summary": f"Cita MARCARAUTO - {cita.tipo_mantenimiento}",
    #     "description": cita.observaciones or "",
    #     "start": {"dateTime": f"{cita.fecha}T{cita.hora}:00", "timeZone": "America/Guayaquil"},
    #     "end": {"dateTime": f"{cita.fecha}T{cita.hora}:00", "timeZone": "America/Guayaquil"},
    # }
    # resultado = service.events().insert(
    #     calendarId=current_app.config["GOOGLE_CALENDAR_ID"], body=evento
    # ).execute()
    # return resultado.get("id")
    # --------------------------------------------------------------

    return None
