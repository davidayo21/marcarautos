"""
models/cliente.py
-------------------
Datos personales de un cliente del taller. Un cliente puede tener
uno o mas vehiculos y uno o mas citas registradas.
"""

from database.db import db


class Cliente(db.Model):
    __tablename__ = "clientes"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(80), nullable=False)
    apellido = db.Column(db.String(80), nullable=False)
    telefono = db.Column(db.String(20), nullable=False)
    correo = db.Column(db.String(120), nullable=False)

    usuario = db.relationship("Usuario", back_populates="cliente", uselist=False)
    vehiculos = db.relationship("Vehiculo", back_populates="cliente", cascade="all, delete-orphan")
    citas = db.relationship("Cita", back_populates="cliente", cascade="all, delete-orphan")

    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"

    def __repr__(self):
        return f"<Cliente {self.nombre_completo}>"
