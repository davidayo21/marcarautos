"""
routes/__init__.py
--------------------
Registra todos los blueprints de la aplicacion en la instancia de
Flask. app.py solo necesita llamar a `registrar_rutas(app)`.
"""


def registrar_rutas(app):
    from routes.general_routes import general_bp
    from routes.auth_routes import auth_bp
    from routes.cliente_routes import cliente_bp
    from routes.tecnico_routes import tecnico_bp
    from routes.mantenimiento_routes import mantenimiento_bp
    from routes.chatbot_routes import chatbot_bp

    app.register_blueprint(general_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(cliente_bp, url_prefix="/cliente")
    app.register_blueprint(tecnico_bp, url_prefix="/tecnico")
    app.register_blueprint(mantenimiento_bp, url_prefix="/tecnico/mantenimiento")
    app.register_blueprint(chatbot_bp, url_prefix="/cliente/chatbot")
