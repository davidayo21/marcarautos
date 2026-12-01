"""
controllers/auth_controller.py
---------------------------------
Logica de autenticacion: inicio de sesion, cierre de sesion y los
decoradores usados para proteger rutas segun si el usuario esta
logueado y segun su rol (cliente / tecnico).
"""

from functools import wraps

from flask import session, redirect, url_for, flash

from models.usuario import Usuario

ROL_CLIENTE = "cliente"
ROL_TECNICO = "tecnico"


def autenticar_usuario(username, password):
    """
    Verifica las credenciales contra la base de datos.
    Devuelve el objeto Usuario si son correctas, o None si no.
    """
    if not username or not password:
        return None

    usuario = Usuario.query.filter_by(username=username.strip()).first()
    if usuario and usuario.check_password(password):
        return usuario
    return None


def iniciar_sesion(usuario):
    """Guarda los datos minimos necesarios del usuario en la sesion de Flask."""
    session["usuario_id"] = usuario.id
    session["username"] = usuario.username
    session["rol"] = usuario.rol
    session["cliente_id"] = usuario.cliente_id


def cerrar_sesion():
    session.clear()


def usuario_autenticado():
    return "usuario_id" in session


def login_required(vista):
    """Decorador: exige que exista una sesion activa antes de entrar a la ruta."""
    @wraps(vista)
    def envoltura(*args, **kwargs):
        if not usuario_autenticado():
            flash("Debe iniciar sesion para continuar.", "warning")
            return redirect(url_for("auth.login"))
        return vista(*args, **kwargs)
    return envoltura


def role_required(rol_requerido):
    """Decorador: exige ademas que el rol de la sesion coincida con el requerido."""
    def decorador(vista):
        @wraps(vista)
        def envoltura(*args, **kwargs):
            if not usuario_autenticado():
                flash("Debe iniciar sesion para continuar.", "warning")
                return redirect(url_for("auth.login"))
            if session.get("rol") != rol_requerido:
                flash("No tiene permisos para acceder a esa seccion.", "danger")
                destino = "tecnico.dashboard" if session.get("rol") == ROL_TECNICO else "cliente.dashboard"
                return redirect(url_for(destino))
            return vista(*args, **kwargs)
        return envoltura
    return decorador
