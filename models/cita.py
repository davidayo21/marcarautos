"""
models/cita.py
----------------
Cita agendada por un cliente para llevar su vehiculo al taller.
Cuando el tecnico "abre" una cita se genera un registro en la
tabla Mantenimiento asociado a esta cita.
"""

from datetime import datetime

from database.db import db

# Estados posibles de una cita
ESTADO_PENDIENTE = "Pendiente"
ESTADO_EN_PROCESO = "En proceso"
ESTADO_FINALIZADA = "Finalizada"

# Valor exacto de tipo_mantenimiento que indica que la cita es por el
# chequeo periodico completo segun el kilometraje del vehiculo (usa el
# catalogo de MARCARAUTO, ver CatalogoMantenimiento). Cualquier otro
# valor se trata como un servicio puntual especifico (ej. "Alineacion
# y balanceo") y NO debe mostrar el catalogo completo por kilometraje.
TIPO_MANTENIMIENTO_POR_KILOMETRAJE = "Mantenimiento por kilometraje"


class Cita(db.Model):
    __tablename__ = "citas"

    id = db.Column(db.Integer, primary_key=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey("clientes.id"), nullable=False)
    vehiculo_id = db.Column(db.Integer, db.ForeignKey("vehiculos.id"), nullable=False)

    tipo_mantenimiento = db.Column(db.String(120), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    hora = db.Column(db.String(10), nullable=False)
    observaciones = db.Column(db.Text, nullable=True)

    estado = db.Column(db.String(20), nullable=False, default=ESTADO_PENDIENTE)

    # Se llenara cuando se implemente la integracion con Google Calendar
    google_event_id = db.Column(db.String(255), nullable=True)

    creado_en = db.Column(db.DateTime, default=datetime.utcnow)

    cliente = db.relationship("Cliente", back_populates="citas")
    vehiculo = db.relationship("Vehiculo", back_populates="citas")
    mantenimiento = db.relationship("Mantenimiento", back_populates="cita", uselist=False, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Cita {self.id} - {self.fecha} {self.hora}>"
