"""
models/historial.py
---------------------
Bitacora de acciones registradas durante el proceso de mantenimiento
(auditoria interna: quien hizo que y cuando).
"""

from datetime import datetime

from database.db import db


class Historial(db.Model):
    __tablename__ = "historial"

    id = db.Column(db.Integer, primary_key=True)
    mantenimiento_id = db.Column(db.Integer, db.ForeignKey("mantenimientos.id"), nullable=False)

    accion = db.Column(db.String(120), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)

    mantenimiento = db.relationship("Mantenimiento", back_populates="historial")

    def __repr__(self):
        return f"<Historial {self.accion}>"
