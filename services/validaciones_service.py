"""
services/validaciones_service.py
------------------------------------
Validaciones reutilizables para los formularios de la aplicacion.
Todas las funciones devuelven True/False (o una lista de errores)
para que los controladores decidan como responder al usuario.
"""

import re
from datetime import datetime

REGEX_CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
REGEX_TELEFONO = re.compile(r"^\+?[0-9]{7,15}$")

# Horario de atencion del taller (0=Lunes ... 5=Sabado, segun date.weekday()).
# Domingo (6) no aparece en el diccionario: el taller permanece cerrado.
HORARIO_ATENCION = {
    0: ("08:30", "17:30"),  # Lunes
    1: ("08:30", "17:30"),  # Martes
    2: ("08:30", "17:30"),  # Miercoles
    3: ("08:30", "17:30"),  # Jueves
    4: ("08:30", "17:30"),  # Viernes
    5: ("08:30", "15:30"),  # Sabado
}

DESCRIPCION_HORARIO_ATENCION = (
    "Lunes a Viernes de 8:30am a 5:30pm, Sabados de 8:30am a 3:30pm. "
    "Domingos permanecemos cerrados."
)


def es_correo_valido(correo):
    return bool(correo) and bool(REGEX_CORREO.match(correo.strip()))


def es_telefono_valido(telefono):
    if not telefono:
        return False
    limpio = telefono.strip().replace(" ", "").replace("-", "")
    return bool(REGEX_TELEFONO.match(limpio))


def es_fecha_valida(fecha_texto, formato="%Y-%m-%d"):
    if not fecha_texto:
        return False
    try:
        datetime.strptime(fecha_texto, formato)
        return True
    except ValueError:
        return False


def es_hora_valida(hora_texto, formato="%H:%M"):
    if not hora_texto:
        return False
    try:
        datetime.strptime(hora_texto, formato)
        return True
    except ValueError:
        return False


def _combinar_fecha_hora(fecha_texto, hora_texto):
    """Devuelve un datetime combinando fecha (YYYY-MM-DD) y hora (HH:MM),
    o None si alguno de los dos formatos no es valido."""
    if not es_fecha_valida(fecha_texto) or not es_hora_valida(hora_texto):
        return None
    return datetime.strptime(f"{fecha_texto} {hora_texto}", "%Y-%m-%d %H:%M")


def es_fecha_hora_futura(fecha_texto, hora_texto):
    """La cita debe ser en una fecha/hora que todavia no haya pasado."""
    momento = _combinar_fecha_hora(fecha_texto, hora_texto)
    if momento is None:
        return False
    return momento > datetime.now()


def es_horario_atencion_valido(fecha_texto, hora_texto):
    """
    Verifica que la fecha/hora caiga dentro del horario de atencion del
    taller (ver HORARIO_ATENCION). Los domingos (weekday 6) siempre
    devuelven False porque el taller permanece cerrado.
    """
    momento = _combinar_fecha_hora(fecha_texto, hora_texto)
    if momento is None:
        return False

    horario_dia = HORARIO_ATENCION.get(momento.weekday())
    if horario_dia is None:
        return False  # Domingo: taller cerrado

    apertura, cierre = horario_dia
    hora_apertura = datetime.strptime(apertura, "%H:%M").time()
    hora_cierre = datetime.strptime(cierre, "%H:%M").time()
    return hora_apertura <= momento.time() <= hora_cierre


def campo_no_vacio(valor):
    return valor is not None and str(valor).strip() != ""


def es_password_valida(password, longitud_minima=3):
    """Longitud minima baja a proposito para no romper las credenciales
    de demostracion (user/123, admin/123) solicitadas para el prototipo."""
    return bool(password) and len(password) >= longitud_minima


def validar_campos_requeridos(datos, campos):
    """
    Recibe un diccionario `datos` (por ejemplo request.form) y una lista
    de nombres de campos obligatorios. Devuelve la lista de nombres de
    campos que faltan o estan vacios.
    """
    faltantes = []
    for campo in campos:
        if not campo_no_vacio(datos.get(campo)):
            faltantes.append(campo)
    return faltantes
