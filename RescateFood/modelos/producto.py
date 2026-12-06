# -*- coding: utf-8 -*-
"""
Clase Producto: un excedente alimentario y el algoritmo de descuento.
"""

from datetime import date

from config import CATEGORIAS, UNIDADES, DESCUENTOMAXIMO
from modelos.errores import ErrorValidacion
from modelos.utilidades import convertirnumero, convertirfecha


class Producto:
    """Un excedente alimentario publicado por un comerciante."""

    def __init__(self, idproducto, idcomerciante, nombre, categoria, unidad,
                 cantidad, preciooriginal, descuento, fechavence, horario,
                 estado="activo", vendido=0, desechado=0):
        self.idproducto = idproducto
        self.idcomerciante = idcomerciante
        self.nombre = nombre
        self.categoria = categoria
        self.unidad = unidad
        self.cantidad = cantidad
        self.preciooriginal = preciooriginal
        self.descuento = descuento
        self.fechavence = fechavence
        self.horario = horario
        self.estado = estado
        self.vendido = vendido
        self.desechado = desechado

    @property
    def nombre(self):
        return self.__nombre

    @nombre.setter
    def nombre(self, valor):
        valor = str(valor).strip()
        if len(valor) < 2:
            raise ErrorValidacion("INGRESE EL NOMBRE DEL PRODUCTO")
        self.__nombre = valor

    @property
    def categoria(self):
        return self.__categoria

    @categoria.setter
    def categoria(self, valor):
        if valor not in CATEGORIAS:
            raise ErrorValidacion("SELECCIONE UNA CATEGORIA VALIDA")
        self.__categoria = valor

    @property
    def unidad(self):
        return self.__unidad

    @unidad.setter
    def unidad(self, valor):
        if valor not in UNIDADES:
            raise ErrorValidacion("SELECCIONE UNA UNIDAD DE MEDIDA VALIDA")
        self.__unidad = valor

    @property
    def cantidad(self):
        return self.__cantidad

    @cantidad.setter
    def cantidad(self, valor):
        valor = convertirnumero(valor, "LA CANTIDAD")
        if valor < 0:
            raise ErrorValidacion("LA CANTIDAD NO PUEDE SER NEGATIVA")
        self.__cantidad = round(valor, 2)

    @property
    def preciooriginal(self):
        return self.__preciooriginal

    @preciooriginal.setter
    def preciooriginal(self, valor):
        valor = convertirnumero(valor, "EL PRECIO")
        if valor <= 0:
            raise ErrorValidacion("EL PRECIO ORIGINAL DEBE SER MAYOR A 0")
        self.__preciooriginal = round(valor, 2)

    @property
    def descuento(self):
        return self.__descuento

    @descuento.setter
    def descuento(self, valor):
        valor = convertirnumero(valor, "EL DESCUENTO")
        if valor < 0 or valor > DESCUENTOMAXIMO:
            raise ErrorValidacion(f"EL DESCUENTO DEBE ESTAR ENTRE 0 Y {DESCUENTOMAXIMO} %")
        self.__descuento = round(valor, 2)

    @property
    def fechavence(self):
        return self.__fechavence

    @fechavence.setter
    def fechavence(self, valor):
        # Acepta date o texto "dd/mm/aaaa" o "aaaa-mm-dd"
        if isinstance(valor, date):
            self.__fechavence = valor
        else:
            self.__fechavence = convertirfecha(valor)

    # ---- Algoritmo de descuento ----
    def preciofinal(self):
        """precio final = precio original x (1 - descuento / 100)"""
        return round(self.preciooriginal * (1 - self.descuento / 100), 2)

    def ahorrounitario(self):
        return round(self.preciooriginal - self.preciofinal(), 2)

    def diasparavencer(self):
        return (self.fechavence - date.today()).days

    @staticmethod
    def sugerirdescuento(dias):
        """Recomienda un descuento segun los dias que faltan para vencer.
        Mientras mas cerca del vencimiento, mayor descuento."""
        if dias <= 1:
            return 50
        elif dias <= 3:
            return 30
        elif dias <= 7:
            return 20
        else:
            return 10

    def estadovisible(self):
        if self.estado == "retirado":
            return "Retirado"
        if self.cantidad <= 0:
            return "Agotado"
        if self.diasparavencer() < 0:
            return "Vencido"
        return "Disponible"
