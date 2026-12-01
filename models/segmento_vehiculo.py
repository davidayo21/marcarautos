"""
models/segmento_vehiculo.py
------------------------------
Tarifario de referencia por segmento de vehiculo, tomado del plan de
mantenimiento publicado por QUALITY AUTOMOTRIZ
(https://qualitycentroautomotriz.com/planes-mantenimiento/).

Quality Automotriz no publica un precio por kilometraje sino un
precio "desde" por segmento/categoria de vehiculo (los costos de
mano de obra e insumos varian segun el tamano/tipo del vehiculo, no
segun el kilometraje del mantenimiento). Por eso el precio de la
cotizacion del chatbot se calcula asi:

    tareas a realizar  -> tabla CatalogoMantenimiento (segun kilometraje)
    precio de referencia -> tabla SegmentoVehiculo (segun marca/modelo)
"""

from database.db import db


class SegmentoVehiculo(db.Model):
    __tablename__ = "segmentos_vehiculo"

    id = db.Column(db.Integer, primary_key=True)

    codigo = db.Column(db.String(2), nullable=False, unique=True)  # A, B, C, ... J
    nombre = db.Column(db.String(80), nullable=False)
    precio_desde = db.Column(db.Float, nullable=False)

    # Lista de modelos de ejemplo separados por coma, tal como los
    # publica Quality Automotriz (usada para identificar a que
    # segmento pertenece el vehiculo de un cliente).
    ejemplos = db.Column(db.String(300), nullable=False)

    def coincide_con_modelo(self, modelo):
        if not modelo:
            return False
        modelo_normalizado = modelo.strip().lower()
        ejemplos_normalizados = [e.strip().lower() for e in self.ejemplos.split(",")]
        return any(modelo_normalizado == e or modelo_normalizado in e or e in modelo_normalizado
                   for e in ejemplos_normalizados)

    def __repr__(self):
        return f"<SegmentoVehiculo {self.codigo} - {self.nombre}>"
