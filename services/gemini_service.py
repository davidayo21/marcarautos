"""
services/gemini_service.py
------------------------------
Integracion con la API de Google Gemini, usada exclusivamente para
interpretar el lenguaje natural del cliente en el chatbot de
agendamiento (controllers/chatbot_controller.py).

IMPORTANTE - separacion de responsabilidades:
Gemini NUNCA calcula ni inventa precios ni tareas de mantenimiento.
Su unico trabajo es leer el mensaje del cliente y devolver un JSON
con la intencion detectada y los datos que el cliente menciono
(kilometraje, vehiculo, datos de contacto, fecha, hora, etc.). Los
precios y las tareas siempre se obtienen de la base de datos
(services/mantenimiento_service.py) en controllers/chatbot_controller.py.

Requiere la variable de entorno GEMINI_API_KEY (ver .env.example).
Si no esta configurada, `esta_disponible()` devuelve False y el
chatbot lo indica en la interfaz en lugar de fallar.
"""

import json
from datetime import date

from flask import current_app
from google import genai
from google.genai import types

from services.validaciones_service import DESCRIPCION_HORARIO_ATENCION
from models.cita import TIPO_MANTENIMIENTO_POR_KILOMETRAJE

_cliente_gemini = None
_ultima_api_key = None

ESQUEMA_RESPUESTA_CHAT = {
    "type": "object",
    "properties": {
        "intencion": {
            "type": "string",
            "enum": ["cotizar", "agendar", "conversacion"],
            "description": "cotizar: pregunta por precio/tareas de un mantenimiento. "
                            "agendar: quiere reservar una cita. conversacion: saludo u otro tema.",
        },
        "kilometraje": {"type": "integer", "nullable": True},
        "marca": {"type": "string", "nullable": True},
        "modelo": {"type": "string", "nullable": True},
        "anio": {"type": "integer", "nullable": True},
        "placa": {"type": "string", "nullable": True},
        "nombre": {"type": "string", "nullable": True},
        "apellido": {"type": "string", "nullable": True},
        "telefono": {"type": "string", "nullable": True},
        "correo": {"type": "string", "nullable": True},
        "tipo_mantenimiento": {"type": "string", "nullable": True},
        "fecha": {"type": "string", "nullable": True, "description": "Formato YYYY-MM-DD"},
        "hora": {"type": "string", "nullable": True, "description": "Formato HH:MM (24h)"},
        "observaciones": {"type": "string", "nullable": True},
        "confirmar_agendar": {
            "type": "boolean",
            "description": "true solo cuando el cliente ya confirmo explicitamente que desea "
                            "registrar la cita con los datos recopilados (ej. dijo 'si', 'confirmo', 'agenda').",
        },
        "mensaje": {
            "type": "string",
            "description": "Respuesta conversacional para mostrar al cliente (en español, "
                            "amable y breve). No debe incluir precios ni listas de tareas: eso lo agrega el sistema.",
        },
    },
    "required": ["intencion", "confirmar_agendar", "mensaje"],
}


def esta_disponible():
    return bool(current_app.config.get("CHATBOT_HABILITADO"))


def _obtener_cliente():
    """Crea (o reutiliza) el cliente de Gemini con la API key configurada."""
    global _cliente_gemini, _ultima_api_key

    api_key = current_app.config.get("GEMINI_API_KEY")
    if not api_key:
        return None

    if _cliente_gemini is None or _ultima_api_key != api_key:
        _cliente_gemini = genai.Client(api_key=api_key)
        _ultima_api_key = api_key

    return _cliente_gemini


def _instrucciones_sistema(slots_conocidos):
    datos_conocidos = ", ".join(f"{clave}={valor}" for clave, valor in slots_conocidos.items() if valor) or "ninguno"

    return f"""Eres el asistente virtual de MARCARAUTO, un taller automotriz.
Ayudas a los clientes a:
1) Consultar que mantenimiento le corresponde a su vehiculo segun el kilometraje.
2) Agendar una cita para ese mantenimiento.

Fecha de hoy: {date.today().isoformat()}. Si el cliente menciona una fecha relativa
("mañana", "el viernes", "la otra semana") calculala y devuelvela en formato YYYY-MM-DD.

Horario de atencion del taller: {DESCRIPCION_HORARIO_ATENCION}
Nunca propongas ni aceptes una fecha/hora fuera de ese horario, ni una fecha/hora que ya
haya pasado. Si el cliente pide un domingo o un horario fuera de atencion, explicaselo y
pidele que elija otro momento dentro del horario indicado.

Datos que YA conoces de esta conversacion (no los vuelvas a pedir si ya estan aqui,
pero SI puedes actualizarlos si el cliente da un dato distinto): {datos_conocidos}

Para poder agendar una cita necesitas eventualmente: nombre, apellido, telefono,
correo, marca, modelo, anio, placa, kilometraje, tipo_mantenimiento, fecha y hora.
Pide los datos faltantes de forma conversacional, de a pocos por mensaje (no los 12 de una vez).
Cuando ya tengas TODOS los datos requeridos, resume la cita y pregunta si el cliente confirma.
Solo pon confirmar_agendar=true cuando el cliente ya haya confirmado explicitamente que si.

Sobre el campo "tipo_mantenimiento" (MUY IMPORTANTE, se usa para decidir que vera el tecnico):
- Si el cliente pide el chequeo/mantenimiento periodico general segun su kilometraje (el caso
  tipico: "que mantenimiento le toca a mi carro", "vengo por el mantenimiento de los X km"),
  usa exactamente el texto "{TIPO_MANTENIMIENTO_POR_KILOMETRAJE}".
- Si el cliente pide un servicio puntual especifico (por ejemplo: alineacion y balanceo, cambio
  de aceite y filtros, revision de frenos, revision general, diagnostico de fallas, u otro
  servicio concreto que NO es el chequeo periodico completo), usa el nombre de ese servicio
  especifico (ej. "Alineacion y balanceo"), NUNCA "{TIPO_MANTENIMIENTO_POR_KILOMETRAJE}".
- Si tienes dudas de cual es, pregunta al cliente si viene por el chequeo periodico completo
  o por un servicio puntual antes de decidir.

Nunca inventes precios ni tareas de mantenimiento: eso lo agrega el sistema automaticamente
despues de tu respuesta, tu solo debes concentrarte en identificar la intencion y los datos.
No repitas precios ni listas de tareas en tu campo "mensaje".
Responde siempre en español, de forma breve, amable y profesional."""


def extraer_intencion(mensaje_usuario, historial, slots_conocidos):
    """
    Envia el mensaje del cliente (mas un historial corto de la
    conversacion) a Gemini y devuelve el JSON estructurado ya
    parseado (dict). Lanza una excepcion si la llamada falla; el
    controlador debe capturarla y responder con un mensaje de
    respaldo (ver controllers/chatbot_controller.py).
    """
    cliente = _obtener_cliente()
    if cliente is None:
        raise RuntimeError("El chatbot no esta configurado (falta GEMINI_API_KEY).")

    contenidos = []
    for turno in historial:
        rol = "user" if turno["rol"] == "usuario" else "model"
        contenidos.append(types.Content(role=rol, parts=[types.Part(text=turno["texto"])]))
    contenidos.append(types.Content(role="user", parts=[types.Part(text=mensaje_usuario)]))

    respuesta = cliente.models.generate_content(
        model=current_app.config.get("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=contenidos,
        config=types.GenerateContentConfig(
            system_instruction=_instrucciones_sistema(slots_conocidos),
            response_mime_type="application/json",
            response_schema=ESQUEMA_RESPUESTA_CHAT,
            temperature=0.3,
        ),
    )

    return json.loads(respuesta.text)
