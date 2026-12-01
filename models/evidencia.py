"""
models/evidencia.py
---------------------
Fotografias subidas durante el proceso de mantenimiento (recepcion
del vehiculo o avances del trabajo).
"""

from datetime import datetime

from database.db import db


class Evidencia(db.Model):
    __tablename__ = "evidencias"

    id = db.Column(db.Integer, primary_key=True)
    mantenimiento_id = db.Column(db.Integer, db.ForeignKey("mantenimientos.id"), nullable=False)

    nombre_archivo = db.Column(db.String(255), nullable=False)

    # 'recepcion' o 'proceso'
    etapa = db.Column(db.String(20), nullable=False, default="proceso")

    fecha_subida = db.Column(db.DateTime, default=datetime.utcnow)

    mantenimiento = db.relationship("Mantenimiento", back_populates="evidencias")

    def __repr__(self):
        return f"<Evidencia {self.nombre_archivo}>"
