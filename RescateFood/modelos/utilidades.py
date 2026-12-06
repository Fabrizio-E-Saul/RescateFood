# -*- coding: utf-8 -*-
"""
Funciones de apoyo para convertir y validar datos.
"""

from datetime import datetime

from modelos.errores import ErrorValidacion


def convertirnumero(valor, nombrecampo):
    try:
        return float(str(valor).replace(",", ".").strip())
    except ValueError:
        raise ErrorValidacion(f"{nombrecampo} DEBE SER UN NUMERO")


def convertirfecha(texto):
    texto = str(texto).strip()
    for formato in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            pass
    raise ErrorValidacion("LA FECHA DEBE TENER EL FORMATO dd/mm/aaaa")


def textofecha(fecha):
    return fecha.strftime("%d/%m/%Y")


def ahora():
    return datetime.now().strftime("%Y-%m-%d %H:%M")
