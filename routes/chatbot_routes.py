"""
routes/chatbot_routes.py
----------------------------
Endpoints JSON usados por el widget de chat flotante (ver
static/js/chatbot.js). Exclusivos del rol cliente.
"""

from flask import Blueprint, request, jsonify, session, current_app

from controllers.auth_controller import login_required, role_required, ROL_CLIENTE
from controllers.chatbot_controller import procesar_mensaje, reiniciar_chat, obtener_estado_chat

chatbot_bp = Blueprint("chatbot", __name__)


@chatbot_bp.route("/estado")
@login_required
@role_required(ROL_CLIENTE)
def estado():
    """Devuelve si el chatbot esta habilitado y el historial actual (para repintar el widget)."""
    historial, _ = obtener_estado_chat()
    return jsonify({
        "habilitado": bool(current_app.config.get("CHATBOT_HABILITADO")),
        "historial": historial,
    })


@chatbot_bp.route("/mensaje", methods=["POST"])
@login_required
@role_required(ROL_CLIENTE)
def mensaje():
    if not current_app.config.get("CHATBOT_HABILITADO"):
        return jsonify({
            "respuesta": "El chatbot todavia no esta configurado. Por favor use el formulario "
                         "de 'Agendar cita' o el boton de WhatsApp.",
            "cita_creada": False,
        }), 503

    datos = request.get_json(silent=True) or {}
    texto = (datos.get("mensaje") or "").strip()

    if not texto:
        return jsonify({"respuesta": "Escriba un mensaje para poder ayudarle.", "cita_creada": False}), 400

    resultado = procesar_mensaje(session["cliente_id"], texto)
    return jsonify(resultado)


@chatbot_bp.route("/reiniciar", methods=["POST"])
@login_required
@role_required(ROL_CLIENTE)
def reiniciar():
    reiniciar_chat()
    return jsonify({"ok": True})
