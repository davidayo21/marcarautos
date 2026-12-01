"""
models/repuesto.py
--------------------
Repuestos adicionales detectados durante el mantenimiento que el
tecnico cotiza y envia al cliente para su autorizacion via WhatsApp.
"""

from datetime import datetime

from database.db import db


class Repuesto(db.Model):
    __tablename__ = "repuestos"

    id = db.Column(db.Integer, primary_key=True)
    mantenimiento_id = db.Column(db.Integer, db.ForeignKey("mantenimientos.id"), nullable=False)

    nombre = db.Column(db.String(150), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False, default=1)
    precio = db.Column(db.Float, nullable=False, default=0.0)
    observaciones = db.Column(db.Text, nullable=True)

    cotizacion_enviada = db.Column(db.Boolean, default=False)
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)

    mantenimiento = db.relationship("Mantenimiento", back_populates="repuestos")

    @property
    def subtotal(self):
        return round(self.cantidad * self.precio, 2)

    def __repr__(self):
        return f"<Repuesto {self.nombre}>"
