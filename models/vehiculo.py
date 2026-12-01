"""
models/vehiculo.py
--------------------
Vehiculo perteneciente a un cliente. Se usa tanto para agendar citas
como para llevar el historial de mantenimientos.
"""

from database.db import db


class Vehiculo(db.Model):
    __tablename__ = "vehiculos"

    id = db.Column(db.Integer, primary_key=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey("clientes.id"), nullable=False)

    marca = db.Column(db.String(60), nullable=False)
    modelo = db.Column(db.String(60), nullable=False)
    anio = db.Column(db.Integer, nullable=False)
    placa = db.Column(db.String(20), nullable=False)
    kilometraje = db.Column(db.Integer, nullable=False, default=0)

    cliente = db.relationship("Cliente", back_populates="vehiculos")
    citas = db.relationship("Cita", back_populates="vehiculo", cascade="all, delete-orphan")
    mantenimientos = db.relationship("Mantenimiento", back_populates="vehiculo", cascade="all, delete-orphan")

    @property
    def descripcion(self):
        return f"{self.marca} {self.modelo} {self.anio} - {self.placa}"

    def __repr__(self):
        return f"<Vehiculo {self.descripcion}>"
