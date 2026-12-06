# -*- coding: utf-8 -*-
"""
Clase Reserva y generacion del codigo de recojo.
"""

import random


class Reserva:
    def __init__(self, idreserva, idproducto, idcomprador, cantidad,
                 preciounitario, codigo, estado="pendiente", fechareserva=""):
        self.idreserva = idreserva
        self.idproducto = idproducto
        self.idcomprador = idcomprador
        self.cantidad = cantidad
        self.preciounitario = preciounitario
        self.codigo = codigo
        self.estado = estado
        self.fechareserva = fechareserva

    def total(self):
        return round(self.cantidad * self.preciounitario, 2)

    @staticmethod
    def generarcodigo():
        """Codigo de recojo, por ejemplo RF-7K2Q"""
        # Sin I, O, 0 ni 1 para que no se confundan al dictarlo
        caracteres = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
        return "RF-" + "".join(random.choice(caracteres) for _ in range(4))
