# -*- coding: utf-8 -*-
"""
Panel del comprador y ventana para calificar un pedido.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from config import CATEGORIAS, MOTIVOSREPORTE, COLOR5, FONDO
from modelos.errores import ErrorValidacion
from modelos.utilidades import textofecha
from interfaz.panelbase import PanelBase
from interfaz.componentes import FormularioMixin


class PanelComprador(PanelBase):
    def construirpestanas(self):
        self.pestanacatalogo()
        self.pestanareservas()

    def pestanacatalogo(self):
        pestana = self.nuevapestana("Catalogo de ofertas")
        filtros = ttk.Frame(pestana)
        filtros.pack(fill="x", pady=(0, 8))
        ttk.Label(filtros, text="Buscar producto o puesto:").pack(side="left")
        self.txtbuscar = ttk.Entry(filtros, width=24)
        self.txtbuscar.pack(side="left", padx=6)
        self.txtbuscar.bind("<KeyRelease>", lambda e: self.refrescar())
        ttk.Label(filtros, text="Categoria:").pack(side="left", padx=(10, 0))
        self.cbofiltro = ttk.Combobox(filtros, values=["Todas"] + CATEGORIAS,
                                      state="readonly", width=14)
        self.cbofiltro.set("Todas")
        self.cbofiltro.pack(side="left", padx=6)
        self.cbofiltro.bind("<<ComboboxSelected>>", lambda e: self.refrescar())
        columnas = ("ID", "Producto", "Puesto", "Comerciante", "Disponible", "P. original",
                    "Desc. %", "P. final", "Vence", "Recojo", "Calif.")
        marco, self.tablacatalogo = self.creartabla(
            pestana, columnas, (35, 130, 130, 140, 85, 75, 60, 70, 85, 100, 55), 18)
        marco.pack(fill="both", expand=True)
        acciones = ttk.Frame(pestana)
        acciones.pack(fill="x", pady=(8, 0))
        ttk.Label(acciones, text="Cantidad a reservar:").pack(side="left")
        self.txtcantidad = ttk.Entry(acciones, width=10)
        self.txtcantidad.pack(side="left", padx=6)
        ttk.Button(acciones, text="Reservar producto seleccionado", style="Accion.TButton",
                   command=self.reservar).pack(side="left", padx=6)
        ttk.Label(acciones, text="En rojo: vence hoy o manana", foreground=COLOR5).pack(side="right")

    def pestanareservas(self):
        pestana = self.nuevapestana("Mis reservas")
        self.lblahorro = ttk.Label(pestana, text="", style="Dato.TLabel")
        self.lblahorro.pack(anchor="w", pady=(0, 8))
        columnas = ("ID", "Codigo de recojo", "Producto", "Puesto", "Cantidad", "Total S/",
                    "Recojo", "Estado", "Fecha", "Calificado")
        marco, self.tablareservas = self.creartabla(
            pestana, columnas, (35, 110, 130, 130, 80, 75, 100, 85, 120, 75), 18)
        marco.pack(fill="both", expand=True)
        acciones = ttk.Frame(pestana)
        acciones.pack(fill="x", pady=(8, 0))
        ttk.Button(acciones, text="Cancelar reserva",
                   command=self.cancelar).pack(side="left")
        ttk.Button(acciones, text="Calificar / reportar pedido", style="Accion.TButton",
                   command=self.calificar).pack(side="left", padx=8)

    def reservar(self):
        try:
            valores = self.filaseleccionada(self.tablacatalogo)
            reserva = self.sistema.reservar(self.usuario, int(valores[0]), self.txtcantidad.get())
            self.txtcantidad.delete(0, "end")
            self.mostrarinfo(f"RESERVA REGISTRADA\n\nCODIGO DE RECOJO: {reserva.codigo}\n"
                             f"TOTAL A PAGAR: S/ {reserva.total():.2f}\nHORARIO: {valores[9]}\n\n"
                             "MUESTRE ESTE CODIGO AL COMERCIANTE")
            self.refrescar()
        except ErrorValidacion as error:
            self.mostrarerror(error)

    def cancelar(self):
        try:
            valores = self.filaseleccionada(self.tablareservas)
            if messagebox.askyesno("RescateFood", "DESEA CANCELAR ESTA RESERVA?"):
                self.sistema.cancelarreserva(self.usuario, int(valores[0]))
                self.mostrarinfo("RESERVA CANCELADA. LA CANTIDAD VOLVIO AL STOCK")
                self.refrescar()
        except ErrorValidacion as error:
            self.mostrarerror(error)

    def calificar(self):
        try:
            valores = self.filaseleccionada(self.tablareservas)
            if valores[7] != "Entregada":
                raise ErrorValidacion("SOLO PUEDE CALIFICAR PEDIDOS YA ENTREGADOS")
            if valores[9] == "Si":
                raise ErrorValidacion("ESTE PEDIDO YA FUE CALIFICADO")
            VentanaResena(self, int(valores[0]), valores[2])
        except ErrorValidacion as error:
            self.mostrarerror(error)

    def refrescar(self):
        ofertas = self.sistema.catalogo(self.txtbuscar.get(), self.cbofiltro.get())
        self.llenartabla(self.tablacatalogo, [
            (p.idproducto, p.nombre, puesto, comerciante, f"{p.cantidad:g} {p.unidad}",
             f"{p.preciooriginal:.2f}", f"{p.descuento:g}", f"{p.preciofinal():.2f}",
             textofecha(p.fechavence), p.horario, promedio if promedio else "-")
            for p, comerciante, puesto, promedio in ofertas],
            [p.diasparavencer() <= 1 for p, _, _, _ in ofertas])
        reservas = self.sistema.reservascomprador(self.usuario.idusuario)
        self.llenartabla(self.tablareservas, [
            (r["idreserva"], r["codigo"], r["producto"], r["puesto"],
             f"{r['cantidad']:g} {r['unidad']}", f"{r['cantidad'] * r['preciounitario']:.2f}",
             r["horario"], r["estado"].capitalize(), r["fechareserva"],
             "Si" if r["calificada"] else "No") for r in reservas],
            [r["estado"] == "pendiente" for r in reservas])
        self.lblahorro.configure(
            text=f"Has ahorrado S/ {self.sistema.ahorrocomprador(self.usuario.idusuario):.2f} "
                 "rescatando alimentos")


class VentanaResena(tk.Toplevel, FormularioMixin):
    def __init__(self, panel, idreserva, producto):
        super().__init__(panel)
        self.panel = panel
        self.idreserva = idreserva
        self.title("Calificar pedido")
        self.configure(bg=FONDO, padx=20, pady=20)
        self.resizable(False, False)
        self.grab_set()
        ttk.Label(self, text=f"Pedido: {producto}", style="Dato.TLabel").grid(
            row=0, column=0, columnspan=2, pady=(0, 10))
        self.cbocalificacion = self.campo(self, "Estrellas (1 a 5)", 1,
                                          valores=["5", "4", "3", "2", "1"])
        self.cbocalificacion.set("5")
        ttk.Label(self, text="Comentario").grid(row=2, column=0, sticky="nw", padx=6, pady=4)
        self.txtcomentario = tk.Text(self, width=34, height=4, font=("Segoe UI", 10))
        self.txtcomentario.grid(row=2, column=1, padx=6, pady=4)
        self.varreporte = tk.BooleanVar(value=False)
        ttk.Checkbutton(self, text="Reportar un problema al administrador",
                        variable=self.varreporte, command=self.activarmotivo).grid(
            row=3, column=0, columnspan=2, sticky="w", padx=6, pady=4)
        self.cbomotivo = self.campo(self, "Motivo", 4, valores=MOTIVOSREPORTE)
        self.cbomotivo.configure(state="disabled")
        ttk.Button(self, text="Enviar", style="Accion.TButton", command=self.enviar).grid(
            row=5, column=0, columnspan=2, sticky="we", padx=6, pady=(12, 0))

    def activarmotivo(self):
        self.cbomotivo.configure(state="readonly" if self.varreporte.get() else "disabled")

    def enviar(self):
        try:
            self.panel.sistema.registrarresena(
                self.panel.usuario, self.idreserva, self.cbocalificacion.get(),
                self.txtcomentario.get("1.0", "end"), self.varreporte.get(), self.cbomotivo.get())
            self.mostrarinfo("GRACIAS POR SU CALIFICACION")
            self.destroy()
            self.panel.refrescar()
        except ErrorValidacion as error:
            self.mostrarerror(error)
