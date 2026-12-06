# -*- coding: utf-8 -*-
"""
Ventanas de inicio de sesion y de registro.
"""

import tkinter as tk
from tkinter import ttk

from config import COLOR5, FONDO
from modelos.errores import ErrorValidacion
from interfaz.componentes import FormularioMixin


class VentanaLogin(ttk.Frame, FormularioMixin):
    def __init__(self, padre, app):
        super().__init__(padre)
        self.app = app
        tarjeta = ttk.Frame(self, padding=30)
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(tarjeta, text="RescateFood", font=("Segoe UI", 30, "bold"),
                 fg=COLOR5, bg=FONDO).grid(row=0, column=0, columnspan=2)
        ttk.Label(tarjeta, text="Gestion de excedentes alimentarios\nMercado Mayorista de Huancayo",
                  style="Subtitulo.TLabel", justify="center").grid(row=1, column=0,
                                                                   columnspan=2, pady=(0, 20))
        self.txtusuario = self.campo(tarjeta, "Usuario", 2)
        self.txtclave = self.campo(tarjeta, "Clave", 3, mostrar="*")
        ttk.Button(tarjeta, text="Ingresar", style="Accion.TButton",
                   command=self.ingresar).grid(row=4, column=0, columnspan=2, sticky="we",
                                               pady=(16, 4), padx=6)
        ttk.Button(tarjeta, text="Crear cuenta nueva",
                   command=lambda: VentanaRegistro(self.app)).grid(row=5, column=0, columnspan=2,
                                                                   sticky="we", padx=6)
        ttk.Label(tarjeta, text="Prueba: admin/admin123 | rosa/rosa123 | maria/maria123",
                  foreground="#8a7a6a").grid(row=6, column=0, columnspan=2, pady=(18, 0))
        self.txtusuario.focus()
        self.txtclave.bind("<Return>", lambda e: self.ingresar())

    def ingresar(self):
        try:
            usuario = self.app.sistema.iniciarsesion(self.txtusuario.get(), self.txtclave.get())
            self.app.abrirpanel(usuario)
        except ErrorValidacion as error:
            self.mostrarerror(error)


class VentanaRegistro(tk.Toplevel, FormularioMixin):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.title("Crear cuenta - RescateFood")
        self.configure(bg=FONDO, padx=20, pady=20)
        self.resizable(False, False)
        self.grab_set()
        ttk.Label(self, text="Crear cuenta", style="Titulo.TLabel").grid(row=0, column=0,
                                                                         columnspan=2, pady=(0, 10))
        self.cborol = self.campo(self, "Tipo de cuenta", 1, valores=["comprador", "comerciante"])
        self.cborol.set("comprador")
        self.cborol.bind("<<ComboboxSelected>>", self.cambiarrol)
        self.txtnombre = self.campo(self, "Nombres y apellidos", 2)
        self.txtdni = self.campo(self, "DNI (8 digitos)", 3)
        self.txttelefono = self.campo(self, "Celular (9 digitos)", 4)
        self.txtpuesto = self.campo(self, "Puesto en el mercado", 5)
        self.txtusuario = self.campo(self, "Usuario", 6)
        self.txtclave = self.campo(self, "Clave (min. 6)", 7, mostrar="*")
        self.txtpuesto.configure(state="disabled")
        ttk.Button(self, text="Registrarme", style="Accion.TButton",
                   command=self.registrar).grid(row=8, column=0, columnspan=2,
                                                sticky="we", pady=(14, 0), padx=6)

    def cambiarrol(self, evento=None):
        estado = "normal" if self.cborol.get() == "comerciante" else "disabled"
        self.txtpuesto.configure(state=estado)

    def registrar(self):
        try:
            self.app.sistema.registrarusuario(
                self.cborol.get(), self.txtnombre.get(), self.txtdni.get(),
                self.txttelefono.get(), self.txtusuario.get(), self.txtclave.get(),
                self.txtpuesto.get())
            self.mostrarinfo("CUENTA CREADA CORRECTAMENTE. YA PUEDE INICIAR SESION")
            self.destroy()
        except ErrorValidacion as error:
            self.mostrarerror(error)
