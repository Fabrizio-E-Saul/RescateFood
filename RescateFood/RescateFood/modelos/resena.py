# -*- coding: utf-8 -*-
"""
Clase Resena: calificacion y reporte de un pedido.
"""

from modelos.errores import ErrorValidacion
from modelos.utilidades import convertirnumero


class Resena:
    def __init__(self, idreserva, calificacion, comentario="",
                 esreporte=False, motivo=""):
        self.idreserva = idreserva
        self.calificacion = calificacion
        self.comentario = comentario.strip()
        self.esreporte = esreporte
        self.motivo = motivo

    @property
    def calificacion(self):
        return self.__calificacion

    @calificacion.setter
    def calificacion(self, valor):
        valor = int(convertirnumero(valor, "LA CALIFICACION"))
        if valor < 1 or valor > 5:
            raise ErrorValidacion("LA CALIFICACION DEBE SER DE 1 A 5 ESTRELLAS")
        self.__calificacion = valor

    def validar(self):
        if self.esreporte and not self.motivo:
            raise ErrorValidacion("SELECCIONE EL MOTIVO DEL REPORTE")
