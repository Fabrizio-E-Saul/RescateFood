# -*- coding: utf-8 -*-
"""
Configuracion general: rutas, listas fijas, reglas y colores.
"""

import os


# La base de datos se guarda junto a main.py

RUTABD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rescatefood.db")
CATEGORIAS = ["Frutas", "Verduras", "Tuberculos", "Abarrotes", "Lacteos",
              "Panaderia", "Carnes", "Otros"]
UNIDADES = ["kg", "unidad", "atado", "caja", "saco"]
MOTIVOSREPORTE = ["Producto en mal estado", "Cantidad incompleta",
                  "No respeto el precio", "Mala atencion", "No entrego el pedido", "Otro"]
DESCUENTOMAXIMO = 90
ADVERTENCIASPARASUSPENDER = 3

# Paleta de colores del proyecto
COLOR1 = "#EFD765"
COLOR2 = "#EDBB49"
COLOR3 = "#E88630"
COLOR4 = "#D55F2B"
COLOR5 = "#B33327"
FONDO = "#FFF9EC"
