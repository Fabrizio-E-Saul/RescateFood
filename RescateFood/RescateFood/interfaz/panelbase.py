# -*- coding: utf-8 -*-
"""
Clase abstracta PanelBase: plantilla comun de los tres paneles.
"""

from abc import ABC, abstractmethod

import tkinter as tk
from tkinter import ttk, messagebox

from config import COLOR3, COLOR4, COLOR5
from interfaz.componentes import FormularioMixin


class PanelBase(ttk.Frame, FormularioMixin, ABC):
    """Plantilla comun de los paneles. Cada hijo define sus pestanas
    (metodo abstracto construirpestanas) y como se refresca."""

    def __init__(self, padre, app, usuario):
        super().__init__(padre)
        self.app = app
        self.sistema = app.sistema
        self.usuario = usuario
        cabecera = tk.Frame(self, bg=COLOR3, height=60)
        cabecera.pack(fill="x")
        tk.Label(cabecera, text="RescateFood", font=("Segoe UI", 18, "bold"), fg="white",
                 bg=COLOR3).pack(side="left", padx=16, pady=10)
        tk.Button(cabecera, text="Cerrar sesion", bg=COLOR5, fg="white", relief="flat",
                  font=("Segoe UI", 10, "bold"), padx=12, activebackground=COLOR4,
                  command=self.cerrarsesion).pack(side="right", padx=16)
        tk.Label(cabecera, text=f"{usuario.nombre}\n{usuario.descripcion()}", fg="white",
                 bg=COLOR3, font=("Segoe UI", 10), justify="right").pack(side="right", padx=10)
        self.cuaderno = ttk.Notebook(self)
        self.cuaderno.pack(fill="both", expand=True, padx=10, pady=10)
        self.construirpestanas()
        self.cuaderno.bind("<<NotebookTabChanged>>", lambda e: self.refrescar())
        self.refrescar()

    def nuevapestana(self, titulo):
        marco = ttk.Frame(self.cuaderno, padding=10)
        self.cuaderno.add(marco, text=titulo)
        return marco

    def cerrarsesion(self):
        if messagebox.askyesno("RescateFood", "DESEA CERRAR SESION?"):
            self.app.mostrarlogin()

    @abstractmethod
    def construirpestanas(self):
        pass

    @abstractmethod
    def refrescar(self):
        pass
