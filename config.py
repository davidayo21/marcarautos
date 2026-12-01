"""
config.py
----------
Configuracion central de la aplicacion MARCARAUTO.
Aqui se definen rutas, llaves secretas y parametros que
pueden cambiar entre entornos (desarrollo / produccion).
"""

import os
from dotenv import load_dotenv

# Carpeta raiz del proyecto
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Carga las variables definidas en el archivo .env (API keys, etc.)
# hacia el entorno del proceso. El archivo .env nunca se sube a un
# repositorio (ver .gitignore); ver .env.example para la plantilla.
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    """Configuracion base compartida por toda la aplicacion."""

    # Llave secreta usada por Flask para firmar la sesion (cookies).
    # En produccion se debe reemplazar por una variable de entorno segura.
    SECRET_KEY = os.environ.get("SECRET_KEY", "marcarauto-clave-secreta-desarrollo")

    # Base de datos SQLite. El archivo se guarda dentro de la carpeta database/
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "database", "marcarauto.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Carpeta donde se guardan las fotografias subidas por el tecnico
    # (recepcion del vehiculo, avances del mantenimiento, etc.)
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "img", "uploads")
    EXTENSIONES_PERMITIDAS = {"png", "jpg", "jpeg", "gif", "webp"}
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB por archivo subido

    # ------------------------------------------------------------------
    # WHATSAPP
    # ------------------------------------------------------------------
    # Numero de telefono del asesor / taller que recibe los mensajes de
    # WhatsApp (formato internacional, sin '+' ni espacios).
    # Cambiar este valor para apuntar al numero real del taller.
    WHATSAPP_NUMERO_TALLER = os.environ.get("WHATSAPP_NUMERO_TALLER", "593999999999")

    # ------------------------------------------------------------------
    # GOOGLE CALENDAR (integracion futura)
    # ------------------------------------------------------------------
    # Ruta donde se debera colocar el archivo de credenciales OAuth2
    # descargado desde Google Cloud Console (client_secret.json).
    GOOGLE_CALENDAR_CREDENTIALS_FILE = os.path.join(BASE_DIR, "database", "google_credentials.json")
    GOOGLE_CALENDAR_TOKEN_FILE = os.path.join(BASE_DIR, "database", "google_token.json")
    GOOGLE_CALENDAR_ENABLED = False  # Cambiar a True cuando se configuren las credenciales

    # ID del calendario donde se crearan los eventos de las citas.
    GOOGLE_CALENDAR_ID = os.environ.get("GOOGLE_CALENDAR_ID", "primary")

    # ------------------------------------------------------------------
    # CHATBOT (Google Gemini)
    # ------------------------------------------------------------------
    # API key y modelo se leen desde el archivo .env (ver .env.example).
    # Si GEMINI_API_KEY no esta configurada, el chatbot queda deshabilitado
    # y lo indica claramente en la interfaz en lugar de fallar.
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
    CHATBOT_HABILITADO = bool(GEMINI_API_KEY)
