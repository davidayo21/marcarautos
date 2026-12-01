"""
routes/auth_routes.py
------------------------
Rutas de inicio y cierre de sesion.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash

from controllers.auth_controller import (
    autenticar_usuario,
    iniciar_sesion,
    cerrar_sesion,
    ROL_TECNICO,
)

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        usuario = autenticar_usuario(username, password)

        if usuario is None:
            flash("Usuario o contraseña incorrectos.", "danger")
            return render_template("login.html", username=username), 401

        iniciar_sesion(usuario)
        flash(f"Bienvenido, {usuario.username}.", "success")

        if usuario.rol == ROL_TECNICO:
            return redirect(url_for("tecnico.dashboard"))
        return redirect(url_for("cliente.dashboard"))

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    cerrar_sesion()
    flash("Sesion cerrada correctamente.", "info")
    return redirect(url_for("auth.login"))
