"""
models/mantenimiento.py
-------------------------
Registro del proceso de mantenimiento de un vehiculo, generado a
partir de una Cita cuando el tecnico la abre. Avanza por etapas:

    Recepcion -> En proceso -> Finalizado -> Entregado
"""

from datetime import datetime

from database.db import db

ESTADO_RECEPCION = "Recepcion"
ESTADO_EN_PROCESO = "En proceso"
ESTADO_FINALIZADO = "Finalizado"
ESTADO_ENTREGADO = "Entregado"


class Mantenimiento(db.Model):
    __tablename__ = "mantenimientos"

    id = db.Column(db.Integer, primary_key=True)
    cita_id = db.Column(db.Integer, db.ForeignKey("citas.id"), nullable=False, unique=True)
    vehiculo_id = db.Column(db.Integer, db.ForeignKey("vehiculos.id"), nullable=False)

    estado = db.Column(db.String(20), nullable=False, default=ESTADO_RECEPCION)

    # --- Paso 1: Recepcion ---
    fecha_recepcion = db.Column(db.Date, nullable=True)
    hora_recepcion = db.Column(db.String(10), nullable=True)
    kilometraje_recepcion = db.Column(db.Integer, nullable=True)
    observaciones_recepcion = db.Column(db.Text, nullable=True)

    # --- Paso 2: Detalle / seguimiento del mantenimiento ---
    observaciones_proceso = db.Column(db.Text, nullable=True)

    # --- Paso 3: Finalizacion y entrega ---
    fecha_finalizacion = db.Column(db.DateTime, nullable=True)
    fecha_entrega = db.Column(db.DateTime, nullable=True)

    creado_en = db.Column(db.DateTime, default=datetime.utcnow)

    cita = db.relationship("Cita", back_populates="mantenimiento")
    vehiculo = db.relationship("Vehiculo", back_populates="mantenimientos")
    evidencias = db.relationship("Evidencia", back_populates="mantenimiento", cascade="all, delete-orphan")
    repuestos = db.relationship("Repuesto", back_populates="mantenimiento", cascade="all, delete-orphan")
    historial = db.relationship("Historial", back_populates="mantenimiento", cascade="all, delete-orphan",
                                 order_by="Historial.fecha")

    def __repr__(self):
        return f"<Mantenimiento {self.id} - {self.estado}>"
