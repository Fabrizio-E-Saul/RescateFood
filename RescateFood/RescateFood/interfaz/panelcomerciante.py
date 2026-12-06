# -*- coding: utf-8 -*-
"""
Panel del comerciante.
"""

from datetime import date

from tkinter import ttk, messagebox

from config import CATEGORIAS, UNIDADES
from modelos.errores import ErrorValidacion
from modelos.producto import Producto
from modelos.utilidades import convertirnumero, convertirfecha, textofecha
from interfaz.panelbase import PanelBase
from interfaz.componentes import MarcoEstadisticas


class PanelComerciante(PanelBase):
    def construirpestanas(self):
        self.idseleccionado = None
        self.pestanaproductos()
        self.pestanareservas()
        self.pestanaresenas()
        self.estadisticas = MarcoEstadisticas(self.nuevapestana("Estadisticas"),
                                              self.sistema, self.usuario.idusuario)
        self.estadisticas.pack(fill="both", expand=True)

    def pestanaproductos(self):
        pestana = self.nuevapestana("Mis excedentes")
        form = ttk.LabelFrame(pestana, text="Registrar / editar excedente", padding=10)
        form.pack(side="left", fill="y")
        self.txtnombre = self.campo(form, "Producto", 0, 22)
        self.cbocategoria = self.campo(form, "Categoria", 1, 22, CATEGORIAS)
        self.cbounidad = self.campo(form, "Unidad", 2, 22, UNIDADES)
        self.txtcantidad = self.campo(form, "Cantidad sobrante", 3, 22)
        self.txtprecio = self.campo(form, "Precio original S/", 4, 22)
        self.txtvence = self.campo(form, "Vence (dd/mm/aaaa)", 5, 22)
        self.txthorario = self.campo(form, "Horario de recojo", 6, 22)
        self.txtdescuento = self.campo(form, "Descuento %", 7, 22)
        ttk.Button(form, text="Sugerir descuento segun vencimiento",
                   command=self.sugerirdescuento).grid(row=8, column=0, columnspan=2,
                                                       sticky="we", padx=6, pady=2)
        self.lblprecio = ttk.Label(form, text="Precio final: S/ -", style="Dato.TLabel")
        self.lblprecio.grid(row=9, column=0, columnspan=2, pady=4)
        for control in (self.txtprecio, self.txtdescuento):
            control.bind("<KeyRelease>", lambda e: self.calcularprecio())
        ttk.Button(form, text="Publicar oferta", style="Accion.TButton",
                   command=self.registrar).grid(row=10, column=0, columnspan=2, sticky="we",
                                                padx=6, pady=2)
        ttk.Button(form, text="Guardar cambios del seleccionado",
                   command=self.actualizar).grid(row=11, column=0, columnspan=2, sticky="we",
                                                 padx=6, pady=2)
        ttk.Button(form, text="Limpiar formulario",
                   command=self.limpiar).grid(row=12, column=0, columnspan=2, sticky="we",
                                              padx=6, pady=2)
        desecho = ttk.LabelFrame(form, text="Registrar desecho del seleccionado", padding=6)
        desecho.grid(row=13, column=0, columnspan=2, sticky="we", pady=(8, 0))
        self.txtdesecho = self.campo(desecho, "Cantidad", 0, 10)
        ttk.Button(desecho, text="Registrar desecho",
                   command=self.desechar).grid(row=1, column=0, columnspan=2, sticky="we", padx=6)

        derecha = ttk.Frame(pestana)
        derecha.pack(side="left", fill="both", expand=True, padx=(10, 0))
        columnas = ("ID", "Producto", "Categoria", "Stock", "Unidad", "P. original",
                    "Desc. %", "P. final", "Vence", "Recojo", "Vendido", "Desechado", "Estado")
        marco, self.tablaproductos = self.creartabla(
            derecha, columnas, (32, 110, 75, 50, 50, 62, 52, 58, 78, 88, 56, 64, 70), 20)
        marco.pack(fill="both", expand=True)
        self.tablaproductos.bind("<<TreeviewSelect>>", self.cargarseleccion)

    def pestanareservas(self):
        pestana = self.nuevapestana("Reservas y entregas")
        barra = ttk.Frame(pestana)
        barra.pack(fill="x", pady=(0, 8))
        ttk.Label(barra, text="Codigo de recojo que muestra el comprador:").pack(side="left")
        self.txtcodigo = ttk.Entry(barra, width=14, font=("Segoe UI", 12))
        self.txtcodigo.pack(side="left", padx=8)
        ttk.Button(barra, text="Confirmar entrega", style="Accion.TButton",
                   command=self.confirmarentrega).pack(side="left")
        columnas = ("Codigo", "Producto", "Comprador", "Celular", "Cantidad",
                    "P. unit.", "Total S/", "Estado", "Fecha reserva")
        marco, self.tablareservas = self.creartabla(
            pestana, columnas, (80, 130, 150, 90, 80, 70, 80, 90, 130), 20)
        marco.pack(fill="both", expand=True)

    def pestanaresenas(self):
        pestana = self.nuevapestana("Resenas recibidas")
        self.lblpromedio = ttk.Label(pestana, text="", style="Dato.TLabel")
        self.lblpromedio.pack(anchor="w", pady=(0, 8))
        columnas = ("Fecha", "Comprador", "Producto", "Estrellas", "Comentario", "Reporte")
        marco, self.tablaresenas = self.creartabla(pestana, columnas,
                                                   (120, 150, 130, 80, 330, 170), 20)
        marco.pack(fill="both", expand=True)

    # ---- acciones ----
    def leerformulario(self):
        return (self.txtnombre.get(), self.cbocategoria.get(), self.cbounidad.get(),
                self.txtcantidad.get(), self.txtprecio.get(), self.txtdescuento.get(),
                self.txtvence.get(), self.txthorario.get())

    def calcularprecio(self):
        try:
            precio = convertirnumero(self.txtprecio.get(), "")
            descuento = convertirnumero(self.txtdescuento.get() or 0, "")
            final = precio * (1 - descuento / 100)
            self.lblprecio.configure(text=f"Precio final: S/ {final:.2f}")
        except ErrorValidacion:
            self.lblprecio.configure(text="Precio final: S/ -")

    def sugerirdescuento(self):
        try:
            dias = (convertirfecha(self.txtvence.get()) - date.today()).days
            sugerido = Producto.sugerirdescuento(dias)
            self.txtdescuento.delete(0, "end")
            self.txtdescuento.insert(0, str(sugerido))
            self.calcularprecio()
            self.mostrarinfo(f"FALTAN {dias} DIA(S) PARA QUE VENZA.\nDESCUENTO SUGERIDO: {sugerido} %")
        except ErrorValidacion as error:
            self.mostrarerror(error)

    def registrar(self):
        try:
            datos = self.leerformulario()
            self.sistema.registrarproducto(self.usuario, *datos)
            self.mostrarinfo("OFERTA PUBLICADA EN EL CATALOGO")
            self.limpiar()
            self.refrescar()
        except ErrorValidacion as error:
            self.mostrarerror(error)

    def actualizar(self):
        try:
            if self.idseleccionado is None:
                raise ErrorValidacion("PRIMERO SELECCIONE UN PRODUCTO DE LA TABLA")
            self.sistema.actualizarproducto(self.usuario, self.idseleccionado,
                                            *self.leerformulario())
            self.mostrarinfo("PRODUCTO ACTUALIZADO")
            self.refrescar()
        except ErrorValidacion as error:
            self.mostrarerror(error)

    def desechar(self):
        try:
            if self.idseleccionado is None:
                raise ErrorValidacion("PRIMERO SELECCIONE UN PRODUCTO DE LA TABLA")
            if not messagebox.askyesno("RescateFood", "CONFIRMA QUE ESA CANTIDAD SE DESECHO?"):
                return
            self.sistema.registrardesecho(self.usuario, self.idseleccionado, self.txtdesecho.get())
            self.txtdesecho.delete(0, "end")
            self.mostrarinfo("DESECHO REGISTRADO")
            self.refrescar()
        except ErrorValidacion as error:
            self.mostrarerror(error)

    def cargarseleccion(self, evento=None):
        seleccion = self.tablaproductos.selection()
        if not seleccion:
            return
        valores = self.tablaproductos.item(seleccion[0], "values")
        producto = self.sistema.obtenerproducto(int(valores[0]))
        self.limpiar()
        self.idseleccionado = producto.idproducto
        self.txtnombre.insert(0, producto.nombre)
        self.cbocategoria.set(producto.categoria)
        self.cbounidad.set(producto.unidad)
        self.txtcantidad.insert(0, f"{producto.cantidad:g}")
        self.txtprecio.insert(0, f"{producto.preciooriginal:.2f}")
        self.txtvence.insert(0, textofecha(producto.fechavence))
        self.txthorario.insert(0, producto.horario)
        self.txtdescuento.insert(0, f"{producto.descuento:g}")
        self.calcularprecio()

    def limpiar(self):
        self.idseleccionado = None
        for control in (self.txtnombre, self.txtcantidad, self.txtprecio, self.txtvence,
                        self.txthorario, self.txtdescuento):
            control.delete(0, "end")
        self.cbocategoria.set("")
        self.cbounidad.set("")
        self.lblprecio.configure(text="Precio final: S/ -")

    def confirmarentrega(self):
        try:
            total = self.sistema.confirmarentrega(self.usuario, self.txtcodigo.get())
            self.txtcodigo.delete(0, "end")
            self.mostrarinfo(f"ENTREGA CONFIRMADA. MONTO A COBRAR: S/ {total:.2f}")
            self.refrescar()
        except ErrorValidacion as error:
            self.mostrarerror(error)

    def refrescar(self):
        productos = self.sistema.productoscomerciante(self.usuario.idusuario)
        filas = [(p.idproducto, p.nombre, p.categoria, f"{p.cantidad:g}", p.unidad,
                  f"{p.preciooriginal:.2f}", f"{p.descuento:g}", f"{p.preciofinal():.2f}",
                  textofecha(p.fechavence), p.horario, f"{p.vendido:g}", f"{p.desechado:g}",
                  p.estadovisible()) for p in productos]
        alertas = [p.estadovisible() in ("Vencido", "Retirado") or
                   (p.estadovisible() == "Disponible" and p.diasparavencer() <= 1)
                   for p in productos]
        self.llenartabla(self.tablaproductos, filas, alertas)
        reservas = self.sistema.reservascomerciante(self.usuario.idusuario)
        self.llenartabla(self.tablareservas, [
            (r["codigo"], r["producto"], r["comprador"], r["telefono"],
             f"{r['cantidad']:g} {r['unidad']}", f"{r['preciounitario']:.2f}",
             f"{r['cantidad'] * r['preciounitario']:.2f}", r["estado"].capitalize(),
             r["fechareserva"]) for r in reservas],
            [r["estado"] == "pendiente" for r in reservas])
        promedio, total = self.sistema.promediocomerciante(self.usuario.idusuario)
        self.lblpromedio.configure(
            text=f"Calificacion promedio: {promedio if promedio else '-'} / 5   ({total} resenas)")
        resenas = self.sistema.resenascomerciante(self.usuario.idusuario)
        self.llenartabla(self.tablaresenas, [
            (s["fecha"], s["comprador"], s["producto"], "*" * s["calificacion"], s["comentario"],
             s["motivo"] if s["esreporte"] else "-") for s in resenas],
            [bool(s["esreporte"]) for s in resenas])
        self.estadisticas.refrescar()
