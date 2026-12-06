# -*- coding: utf-8 -*-
"""
Panel del administrador: reportes, usuarios, medidas y estadisticas.
"""

from tkinter import ttk

from modelos.errores import ErrorValidacion
from interfaz.panelbase import PanelBase
from interfaz.componentes import MarcoEstadisticas


class PanelAdministrador(PanelBase):
    def construirpestanas(self):
        self.pestanareportes()
        self.pestanausuarios()
        self.pestanamedidas()
        self.estadisticas = MarcoEstadisticas(self.nuevapestana("Estadisticas del mercado"),
                                              self.sistema, None)
        self.estadisticas.pack(fill="both", expand=True)

    def barramedidas(self, padre, comando):
        barra = ttk.Frame(padre)
        barra.pack(fill="x", pady=(8, 0))
        ttk.Label(barra, text="Motivo:").pack(side="left")
        motivo = ttk.Entry(barra, width=40)
        motivo.pack(side="left", padx=6)
        for texto, tipo in (("Advertencia", "advertencia"), ("Suspender", "suspension"),
                            ("Retirar", "retiro")):
            ttk.Button(barra, text=texto, command=lambda t=tipo: comando(t)).pack(side="left", padx=3)
        return barra, motivo

    def pestanareportes(self):
        pestana = self.nuevapestana("Reportes pendientes")
        ttk.Label(pestana, text="Revise cada reporte y decida la medida correctiva",
                  style="Subtitulo.TLabel").pack(anchor="w", pady=(0, 8))
        columnas = ("ID", "Fecha", "Comprador", "Comerciante", "Puesto", "Producto",
                    "Estrellas", "Motivo", "Comentario", "Advert.")
        marco, self.tablareportes = self.creartabla(
            pestana, columnas, (35, 115, 120, 120, 110, 100, 65, 140, 200, 55), 16)
        marco.pack(fill="both", expand=True)
        barra, self.txtmotivoreporte = self.barramedidas(pestana, self.medidareporte)
        ttk.Button(barra, text="Descartar reporte", command=self.descartar).pack(side="left", padx=3)

    def pestanausuarios(self):
        pestana = self.nuevapestana("Usuarios")
        columnas = ("ID", "Nombre", "DNI", "Celular", "Rol", "Puesto", "Estado",
                    "Advertencias", "Calif.", "Usuario")
        marco, self.tablausuarios = self.creartabla(
            pestana, columnas, (35, 170, 80, 85, 100, 130, 85, 85, 55, 80), 18)
        marco.pack(fill="both", expand=True)
        barra, self.txtmotivousuario = self.barramedidas(pestana, self.medidausuario)
        ttk.Button(barra, text="Reactivar", command=lambda: self.medidausuario("reactivacion")).pack(
            side="left", padx=3)

    def pestanamedidas(self):
        pestana = self.nuevapestana("Historial de medidas")
        columnas = ("Fecha", "Usuario", "Rol", "Medida", "Motivo")
        marco, self.tablamedidas = self.creartabla(pestana, columnas, (130, 180, 100, 110, 420), 20)
        marco.pack(fill="both", expand=True)

    def medidareporte(self, tipo):
        try:
            valores = self.filaseleccionada(self.tablareportes)
            idresena = int(valores[0])
            fila = next(r for r in self.sistema.reportes() if r["idresena"] == idresena)
            motivo = self.txtmotivoreporte.get() or f"Reporte: {valores[7]}"
            mensaje = self.sistema.aplicarmedida(self.usuario, fila["idcomerciante"], tipo,
                                                 motivo, idresena)
            self.txtmotivoreporte.delete(0, "end")
            self.mostrarinfo(mensaje)
            self.refrescar()
        except ErrorValidacion as error:
            self.mostrarerror(error)

    def medidausuario(self, tipo):
        try:
            valores = self.filaseleccionada(self.tablausuarios)
            mensaje = self.sistema.aplicarmedida(self.usuario, int(valores[0]), tipo,
                                                 self.txtmotivousuario.get())
            self.txtmotivousuario.delete(0, "end")
            self.mostrarinfo(mensaje)
            self.refrescar()
        except ErrorValidacion as error:
            self.mostrarerror(error)

    def descartar(self):
        try:
            valores = self.filaseleccionada(self.tablareportes)
            self.sistema.descartarreporte(int(valores[0]))
            self.mostrarinfo("REPORTE DESCARTADO")
            self.refrescar()
        except ErrorValidacion as error:
            self.mostrarerror(error)

    def refrescar(self):
        reportes = self.sistema.reportes()
        self.llenartabla(self.tablareportes, [
            (r["idresena"], r["fecha"], r["comprador"], r["comerciante"], r["puesto"],
             r["producto"], r["calificacion"], r["motivo"], r["comentario"], r["advertencias"])
            for r in reportes])
        usuarios = self.sistema.listarusuarios()
        self.llenartabla(self.tablausuarios, [
            (u["idusuario"], u["nombre"], u["dni"], u["telefono"], u["rol"].capitalize(),
             u["puesto"] or "-", u["estado"].capitalize(), u["advertencias"],
             u["promedio"] if u["promedio"] else "-", u["usuario"]) for u in usuarios],
            [u["estado"] != "activo" for u in usuarios])
        self.llenartabla(self.tablamedidas, [
            (m["fecha"], m["usuario"], m["rol"].capitalize(), m["tipo"].capitalize(), m["motivo"])
            for m in self.sistema.historialmedidas()])
        self.estadisticas.refrescar()
