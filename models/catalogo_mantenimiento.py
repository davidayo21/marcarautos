"""
models/catalogo_mantenimiento.py
----------------------------------
Catalogo maestro de tareas de mantenimiento agrupadas por
kilometraje (5000 km, 10000 km, 15000 km, ... 100000 km).

Los datos se cargan desde el "Plan de Mantenimiento" oficial de
MARCARAUTO S.A. (ver database/seed.py, funcion
`sembrar_catalogo_mantenimiento`).
"""

from database.db import db

CATEGORIA_OBLIGATORIO = "Obligatorio"
CATEGORIA_SUGERIDO = "Sugerido"


class CatalogoMantenimiento(db.Model):
    __tablename__ = "catalogo_mantenimiento"

    id = db.Column(db.Integer, primary_key=True)

    # Nivel de kilometraje al que pertenece la tarea (5000, 10000, 15000, ...)
    kilometraje = db.Column(db.Integer, nullable=False, index=True)

    tarea = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)

    # 'Obligatorio' o 'Sugerido', segun el plan de mantenimiento de MARCARAUTO
    categoria = db.Column(db.String(20), nullable=False, default=CATEGORIA_OBLIGATORIO)

    def __repr__(self):
        return f"<CatalogoMantenimiento {self.kilometraje}km - {self.tarea}>"
