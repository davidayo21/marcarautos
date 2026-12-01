"""
database/seed.py
------------------
Siembra los datos iniciales necesarios para que la aplicacion sea
utilizable desde la primera ejecucion:

    - Usuario cliente de demostracion  -> user / 123
    - Usuario tecnico/administrador    -> admin / 123
    - Un cliente y un vehiculo de ejemplo asociados al usuario 'user'
    - Catalogo de tareas de mantenimiento por kilometraje (plan
      oficial de MARCARAUTO S.A.)
    - Tarifario de referencia por segmento de vehiculo (tomado de
      QUALITY AUTOMOTRIZ, usado por el chatbot para cotizar)

Este script solo inserta datos si las tablas estan vacias, por lo que
es seguro llamarlo cada vez que arranca la aplicacion (ver app.py).
"""

from database.db import db
from models.usuario import Usuario
from models.cliente import Cliente
from models.vehiculo import Vehiculo
from models.catalogo_mantenimiento import (
    CatalogoMantenimiento,
    CATEGORIA_OBLIGATORIO,
    CATEGORIA_SUGERIDO,
)
from models.segmento_vehiculo import SegmentoVehiculo


def sembrar_usuarios_demo():
    """Crea los usuarios 'user' (cliente) y 'admin' (tecnico) con
    contrasena '123', solicitados como credenciales del prototipo."""
    if Usuario.query.first() is not None:
        return  # Ya existen usuarios, no se vuelve a sembrar

    # --- Cliente de demostracion ---
    cliente = Cliente(
        nombre="Cliente",
        apellido="Demo",
        telefono="593999999999",
        correo="cliente.demo@marcarauto.com",
    )
    db.session.add(cliente)
    db.session.flush()  # Para obtener cliente.id antes del commit

    vehiculo_demo = Vehiculo(
        cliente_id=cliente.id,
        marca="Chevrolet",
        modelo="Sail",
        anio=2021,
        placa="ABC-1234",
        kilometraje=9500,
    )
    db.session.add(vehiculo_demo)

    usuario_cliente = Usuario(username="user", rol="cliente", cliente_id=cliente.id)
    usuario_cliente.set_password("123")
    db.session.add(usuario_cliente)

    # --- Usuario tecnico / administrador ---
    usuario_admin = Usuario(username="admin", rol="tecnico")
    usuario_admin.set_password("123")
    db.session.add(usuario_admin)

    db.session.commit()


def _todos_los_tiers():
    """Los 20 niveles de kilometraje del plan (cada 5.000 km hasta 100.000)."""
    return list(range(5000, 100001, 5000))


def _cada(paso):
    """Kilometrajes multiplos de `paso`, hasta 100.000 km."""
    return list(range(paso, 100001, paso))


def sembrar_catalogo_mantenimiento():
    """
    Carga el "Plan de Mantenimiento" oficial de MARCARAUTO S.A.
    (tabla digitalizada a partir de la imagen proporcionada por el
    taller). Cada tarea se registra en todos los kilometrajes en los
    que el plan original la marca con un check.

    Nota: las filas con patrones poco frecuentes (columnas dispersas,
    como Bujias, Catalizador, ABC de Motor y la seccion "Mantenimiento
    Sugerido") fueron transcritas a partir de la imagen y se
    recomienda validarlas contra la tabla original del taller si se
    requiere precision exacta.
    """
    if CatalogoMantenimiento.query.first() is not None:
        return  # El catalogo ya fue cargado

    todos = _todos_los_tiers()
    cada_10k = _cada(10000)

    tareas_obligatorias = [
        ("Puntos de Control Visual", todos),
        ("Cambio de Aceite de Motor", todos),
        ("Cambio de Filtro de Combustible Interno", [60000, 100000]),
        ("Cambio / Revision de Filtro de Aire", todos),
        ("Cambio / Revision de Filtro de Cabina", todos),
        ("Cambio de Filtro de Combustible Externo", cada_10k),
        ("Cambio de Filtro de Aceite de Motor", todos),
        ("Revision del Estado de Bateria (Test de Bateria)", todos),
        ("Revision y Limpieza del Sistema de Frenos (ABC)", cada_10k),
        ("Limpieza del Cuerpo de Aceleracion", cada_10k),
        ("Limpieza y Revision de Sensores (MAP, PCV, etc.)", cada_10k),
        ("Revision de Bujias (revision desde 20.000 km, cambio cada 40.000 km)",
         [20000, 40000, 60000, 80000, 100000]),
        ("Lubricacion de Cerraduras", cada_10k),
        ("Alineacion, Balanceo y Rotacion de Neumaticos", cada_10k),
        ("Cambio / Revision de Liquido de Frenos", cada_10k),
        ("Revision y Ajuste de Suspension", cada_10k),
        ("Revision / Cambio de Plumas", cada_10k),
        ("Diagnostico del Sistema Electronico del Vehiculo", cada_10k),
        ("Limpieza de Catalizador", [20000, 60000, 100000]),
    ]

    tareas_sugeridas = [
        ("ABC de Motor", [25000, 50000, 100000]),
        ("Inspeccion o Cambio de Aceite de Caja, Transmision y Diferencial",
         [20000, 40000, 60000, 80000, 100000]),
        ("Cambio de Liquido Refrigerante - Inspeccion", [20000, 40000, 60000, 80000, 100000]),
        ("Cambio de Correa de Distribucion", [40000, 100000]),
        ("Limpieza de Inyectores", [20000, 40000, 60000, 80000, 100000]),
        ("Aditivo Limpia Inyectores", cada_10k),
        ("Aditivo Elevador de Octanaje",
         [5000, 15000, 25000, 35000, 45000, 55000, 65000, 75000, 85000, 95000]),
    ]

    for tarea, kilometrajes in tareas_obligatorias:
        for km in kilometrajes:
            db.session.add(CatalogoMantenimiento(
                kilometraje=km, tarea=tarea, categoria=CATEGORIA_OBLIGATORIO,
            ))

    for tarea, kilometrajes in tareas_sugeridas:
        for km in kilometrajes:
            db.session.add(CatalogoMantenimiento(
                kilometraje=km, tarea=tarea, categoria=CATEGORIA_SUGERIDO,
            ))

    db.session.commit()


def sembrar_segmentos_vehiculo():
    """
    Tarifario de referencia por segmento de vehiculo, tomado del plan
    de mantenimiento publicado por QUALITY AUTOMOTRIZ
    (https://qualitycentroautomotriz.com/planes-mantenimiento/).

    Los precios son "desde" (incluyen repuestos, mano de obra e
    insumos del plan basico; no incluyen IVA ni piezas de desgaste
    como frenos, embrague o amortiguadores).
    """
    if SegmentoVehiculo.query.first() is not None:
        return  # El tarifario ya fue cargado

    segmentos = [
        ("A", "Vehiculos Urbanos", 76.65, "I10, Picanto, Spark, Kwid"),
        ("B", "Vehiculos Utilitarios", 76.06, "Logan, Yaris, Aveo, Sandero, Accent, Sail, Versa, Rio"),
        ("C", "Hibridos", 104.05, "Prius, Sonata, Optima, Niro, Ionic, Corolla Cross"),
        ("D", "SUV Tipo I", 96.92, "CX3, 2008, Kicks, Stepway, M4, Creta, Scross, C3, 208, Sonet, ASX"),
        ("E", "SUV Tipo II", 97.20,
         "Sportage, Tucson, Rav4, Qashqai, Duster, X70, SZ, 3008, C5, Escape, T30, T31, G-Vitara"),
        ("F", "SUV Tipo III", 100.45, "Sorento, Santa Fe, Tiguan, Captiva, 5008, T32, Outlander"),
        ("G", "SUV Tipo IV", 128.99, "Highlander, Fortuner, Trail Blazer, Explorer, 4Runner, Tahoe"),
        ("H", "Camioneta Pickup Tipo I", 152.27, "Dmax, Hilux, Amarok, Navara, T6, T8, Ranger, BT50, L200"),
        ("I", "Camioneta Pickup Tipo II", 182.23, "F150, RAM 1500"),
        ("J", "Furgoneta / Mini Van", 129.40, "Berlingo, Partner, Vivaro, Jumpy"),
    ]

    for codigo, nombre, precio, ejemplos in segmentos:
        db.session.add(SegmentoVehiculo(
            codigo=codigo, nombre=nombre, precio_desde=precio, ejemplos=ejemplos,
        ))

    db.session.commit()


def sembrar_datos_iniciales():
    sembrar_usuarios_demo()
    sembrar_catalogo_mantenimiento()
    sembrar_segmentos_vehiculo()
