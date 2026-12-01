"""
models/usuario.py
-------------------
Tabla de usuarios que pueden iniciar sesion en el sistema.
Cada usuario tiene un rol ('cliente' o 'tecnico') que determina
que dashboard y que rutas puede visitar.
"""

from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

from database.db import db


class Usuario(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    # Rol determina el flujo de la aplicacion: 'cliente' o 'tecnico'
    rol = db.Column(db.String(20), nullable=False)

    # Solo se llena cuando el rol es 'cliente'
    cliente_id = db.Column(db.Integer, db.ForeignKey("clientes.id"), nullable=True)

    creado_en = db.Column(db.DateTime, default=datetime.utcnow)

    cliente = db.relationship("Cliente", back_populates="usuario", uselist=False)

    def set_password(self, password_plano):
        """Genera y guarda el hash de la contrasena (nunca se guarda en texto plano)."""
        self.password_hash = generate_password_hash(password_plano)

    def check_password(self, password_plano):
        """Verifica una contrasena en texto plano contra el hash guardado."""
        return check_password_hash(self.password_hash, password_plano)

    def __repr__(self):
        return f"<Usuario {self.username} ({self.rol})>"
