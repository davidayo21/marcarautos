# MARCARAUTO

Prototipo funcional de sistema web para la gestion de un taller automotriz:
citas, recepcion de vehiculos, seguimiento del mantenimiento, repuestos
adicionales, entrega y notificaciones por WhatsApp.

Stack: **Python 3 · Flask · SQLAlchemy · SQLite · Jinja2 · Bootstrap 5**.

---

## 1. Requisitos previos

- Python 3.10 o superior instalado y disponible en el PATH.
- Visual Studio Code (recomendado) con la extension de Python.

## 2. Instalacion

Abrir una terminal en la carpeta del proyecto (`MARCARAUTO/`) y ejecutar:

```bash
# 1. Crear entorno virtual
python -m venv venv

# 2. Activar el entorno virtual
# Windows (PowerShell):
venv\Scripts\Activate.ps1
# Windows (cmd):
venv\Scripts\activate.bat
# macOS / Linux:
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt
```

### Configurar el chatbot (Google Gemini)

1. Copiar `.env.example` como `.env`.
2. Obtener una API key gratuita en https://aistudio.google.com/apikey
3. Pegarla en `.env`:

```
GEMINI_API_KEY=su_api_key_aqui
GEMINI_MODEL=gemini-2.5-flash
```

Si no se configura `GEMINI_API_KEY`, el resto del sistema funciona
con normalidad: el widget de chat simplemente indica que todavia no
esta disponible y el cliente puede usar el formulario "Agendar cita"
o el boton de WhatsApp.

## 3. Ejecucion

```bash
python app.py
```

La aplicacion queda disponible en: **http://127.0.0.1:5000**

En la primera ejecucion se crea automaticamente el archivo
`database/marcarauto.db` (SQLite) y se siembran los usuarios de
demostracion.

## 4. Credenciales de demostracion

| Rol      | Usuario | Contraseña |
|----------|---------|------------|
| Cliente  | `user`  | `123`      |
| Tecnico  | `admin` | `123`      |

## 5. Estructura del proyecto

```
MARCARAUTO/
├── app.py                     # Punto de entrada (application factory)
├── config.py                  # Configuracion (BD, WhatsApp, Google Calendar, Gemini)
├── requirements.txt
├── .env                       # API keys locales (no se sube a repositorios)
├── .env.example                # Plantilla de .env
├── models/                    # Tablas de SQLAlchemy
├── routes/                    # Blueprints (rutas HTTP), incluye chatbot_routes.py
├── controllers/                # Logica de negocio y validaciones
├── services/                  # WhatsApp, Google Calendar, Gemini, catalogo, validaciones
├── database/
│   ├── db.py                  # Instancia de SQLAlchemy
│   ├── seed.py                # Datos iniciales (usuarios demo, catalogo, tarifario)
│   └── marcarauto.db          # Base de datos SQLite (se genera sola)
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   ├── js/chatbot.js          # Widget de chat flotante
│   └── img/ (logo.png + uploads/ generado en tiempo de ejecucion)
└── templates/                 # Vistas Jinja2
```

## 6. Catalogo de mantenimientos por kilometraje

La tabla `CatalogoMantenimiento` (`models/catalogo_mantenimiento.py`)
se carga automaticamente en `database/seed.py`
(`sembrar_catalogo_mantenimiento`) a partir del "Plan de Mantenimiento"
oficial de MARCARAUTO S.A. (20 niveles, cada 5.000 km hasta 100.000 km,
separado en tareas Obligatorias y Sugeridas). Esa funcion fue
digitalizada a partir de la tabla/imagen entregada por el taller; si
se detecta alguna diferencia con la tabla original, ajustar los
kilometrajes directamente ahi.

## 7. Configuracion de WhatsApp

El numero del asesor/taller se define en `config.py`
(`WHATSAPP_NUMERO_TALLER`) o mediante la variable de entorno del mismo
nombre. Formato internacional, solo digitos (ej. `593999999999`).

## 8. Integracion con Google Calendar (pendiente)

La estructura ya esta preparada en `services/google_calendar_service.py`.
Mientras `Config.GOOGLE_CALENDAR_ENABLED` sea `False`, las citas se
guardan normalmente en la base de datos sin sincronizarse. El archivo
contiene, en comentarios, los pasos exactos para activar la
integracion real (credenciales OAuth2, dependencias de Google, etc.).

## 9. Chatbot de cotizacion y agendamiento (Google Gemini)

El cliente ve un boton de chat flotante (esquina inferior derecha) en
todas sus paginas. Permite:

- **Cotizar**: el cliente indica marca, modelo y kilometraje (ej. "mi
  chevrolet sail tiene 50000 km") y el bot responde con las tareas
  obligatorias/sugeridas de `CatalogoMantenimiento` para ese
  kilometraje y el precio de referencia de `SegmentoVehiculo`.
- **Agendar**: el bot va pidiendo los datos faltantes de la cita
  (nombre, telefono, correo, vehiculo, fecha, hora, etc.) y, al
  confirmar, crea la cita real usando exactamente las mismas
  funciones de validacion/registro que el formulario "Agendar cita"
  (`controllers/cliente_controller.py`).

**Importante sobre los precios**: Quality Automotriz no publica un
precio por kilometraje, sino un precio "desde" por segmento/categoria
de vehiculo (ver `models/segmento_vehiculo.py`, tabla
`SegmentoVehiculo`, sembrada en `database/seed.py` con los valores
publicados en https://qualitycentroautomotriz.com/planes-mantenimiento/).
Por eso el chatbot cotiza combinando dos fuentes reales: las tareas
del kilometraje (tabla de MARCARAUTO) + el precio de referencia del
segmento del vehiculo (tabla de Quality Automotriz). Gemini nunca
inventa precios ni tareas: solo interpreta el mensaje del cliente
(ver el comentario al inicio de `services/gemini_service.py`).

Si el modelo del vehiculo no se reconoce dentro de los segmentos
cargados, el bot lo indica y sugiere contactar a un asesor por
WhatsApp en lugar de inventar un precio.

## 10. Proximas mejoras sugeridas

- Autenticacion real basada en Flask-Login (actualmente se usan
  Flask Sessions con decoradores propios en `controllers/auth_controller.py`).
- Integracion real con Google Calendar API.
- Integracion con WhatsApp Business API para envio automatico de
  mensajes (actualmente se generan enlaces `wa.me` que el tecnico
  envia manualmente con un clic).
- Persistir el historial del chatbot en base de datos (hoy vive en la
  sesion del navegador) si se necesita auditoria a largo plazo.
- Modulo de inventario y facturacion.
- Panel de administracion completo (gestion de usuarios, precios, etc.).
