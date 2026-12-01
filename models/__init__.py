"""
models/__init__.py
--------------------
Punto unico de importacion de todos los modelos de la aplicacion.
Al importar `models`, SQLAlchemy queda al tanto de todas las tablas
para poder crearlas con `db.create_all()`.
"""

from models.usuario import Usuario
from models.cliente import Cliente
from models.vehiculo import Vehiculo
from models.cita import Cita
from models.mantenimiento import Mantenimiento
from models.evidencia import Evidencia
from models.repuesto import Repuesto
from models.historial import Historial
from models.catalogo_mantenimiento import CatalogoMantenimiento
from models.segmento_vehiculo import SegmentoVehiculo

__all__ = [
    "Usuario",
    "Cliente",
    "Vehiculo",
    "Cita",
    "Mantenimiento",
    "Evidencia",
    "Repuesto",
    "Historial",
    "CatalogoMantenimiento",
    "SegmentoVehiculo",
]
