# -*- coding: utf-8 -*-
"""
Clase Sistema: une todos los gestores mediante herencia multiple.
No usa Tkinter, por eso se puede probar sin abrir ventanas.
La interfaz grafica solo llama a los metodos de esta clase.
"""

from config import RUTABD
from datos.basedatos import BaseDatos
from datos.datosdemo import cargardatosdemo
from logica.gestorusuarios import GestorUsuarios
from logica.gestorproductos import GestorProductos
from logica.gestorreservas import GestorReservas
from logica.gestorresenas import GestorResenas
from logica.gestormedidas import GestorMedidas
from logica.gestorestadisticas import GestorEstadisticas


class Sistema(GestorUsuarios, GestorProductos, GestorReservas,
              GestorResenas, GestorMedidas, GestorEstadisticas):
    """Composicion: el sistema TIENE una base de datos (self.bd).
    Herencia multiple: el sistema HEREDA los metodos de cada gestor."""

    def __init__(self, ruta=RUTABD):
        self.bd = BaseDatos(ruta)
        if self.bd.consultaruno("SELECT COUNT(*) AS n FROM usuarios")["n"] == 0:
            cargardatosdemo(self)
