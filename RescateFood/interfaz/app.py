# -*- coding: utf-8 -*-
"""
Ventana principal: cambia entre el login y el panel de cada rol.
"""

import tkinter as tk

from logica.sistema import Sistema
from interfaz.estilos import configurarestilos
from interfaz.login import VentanaLogin
from interfaz.panelcomerciante import PanelComerciante
from interfaz.panelcomprador import PanelComprador
from interfaz.paneladministrador import PanelAdministrador


class App(tk.Tk):
    """Ventana principal. Cambia entre el login y el panel de cada rol."""

    def __init__(self):
        super().__init__()
        self.title("RescateFood - Excedentes alimentarios | Mercado Mayorista de Huancayo")
        self.geometry("1320x780")
        self.minsize(1200, 720)
        configurarestilos(self)
        self.sistema = Sistema()
        self.pantalla = None
        # Polimorfismo: cada rol abre su propio panel
        self.paneles = {"comerciante": PanelComerciante, "comprador": PanelComprador,
                        "administrador": PanelAdministrador}
        self.mostrarlogin()
        self.protocol("WM_DELETE_WINDOW", self.salir)

    def cambiarpantalla(self, nueva):
        if self.pantalla is not None:
            self.pantalla.destroy()
        self.pantalla = nueva
        self.pantalla.pack(fill="both", expand=True)

    def mostrarlogin(self):
        self.cambiarpantalla(VentanaLogin(self, self))

    def abrirpanel(self, usuario):
        clasepanel = self.paneles[usuario.rol()]
        self.cambiarpantalla(clasepanel(self, self, usuario))

    def salir(self):
        self.sistema.bd.cerrar()
        self.destroy()
