# -*- coding: utf-8 -*-
"""
RESCATEFOOD
Sistema de escritorio para la gestion y aprovechamiento de excedentes
alimentarios del Mercado Mayorista de Huancayo.

Ejecutar desde esta carpeta:  python main.py
"""

from interfaz.app import App


if __name__ == "__main__":
    app = App()
    app.mainloop()
