# -*- coding: utf-8 -*-
"""
Componentes reutilizables: FormularioMixin, GraficoBarras y MarcoEstadisticas.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from config import COLOR2, COLOR3, COLOR5
from modelos.errores import ErrorValidacion


class FormularioMixin:
    """Metodos reutilizables para crear campos y tablas."""

    def campo(self, padre, texto, fila, ancho=28, valores=None, mostrar=None, columna=0):
        ttk.Label(padre, text=texto).grid(row=fila, column=columna, sticky="w", padx=6, pady=3)
        if valores is not None:
            control = ttk.Combobox(padre, values=valores, width=ancho - 3, state="readonly")
        else:
            control = ttk.Entry(padre, width=ancho, show=mostrar or "")
        control.grid(row=fila, column=columna + 1, sticky="we", padx=6, pady=3)
        return control

    def creartabla(self, padre, columnas, anchos, alto=12):
        marco = ttk.Frame(padre)
        tabla = ttk.Treeview(marco, columns=columnas, show="headings", height=alto,
                             selectmode="browse")
        for col, ancho in zip(columnas, anchos):
            tabla.heading(col, text=col)
            tabla.column(col, width=ancho, anchor="center", stretch=True)
        barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        tabla.tag_configure("par", background="#FFF3D6")
        tabla.tag_configure("alerta", foreground=COLOR5)
        return marco, tabla

    @staticmethod
    def llenartabla(tabla, filas, alertas=None):
        tabla.delete(*tabla.get_children())
        for i, fila in enumerate(filas):
            etiquetas = ["par"] if i % 2 == 0 else []
            if alertas and alertas[i]:
                etiquetas.append("alerta")
            tabla.insert("", "end", iid=str(i), values=fila, tags=etiquetas)

    @staticmethod
    def filaseleccionada(tabla):
        seleccion = tabla.selection()
        if not seleccion:
            raise ErrorValidacion("PRIMERO SELECCIONE UNA FILA DE LA TABLA")
        return tabla.item(seleccion[0], "values")

    @staticmethod
    def mostrarerror(error):
        messagebox.showerror("RescateFood", str(error))

    @staticmethod
    def mostrarinfo(texto):
        messagebox.showinfo("RescateFood", texto)


class GraficoBarras(tk.Canvas):
    """Grafico de barras dibujado a mano con Canvas (no necesita librerias)."""

    def __init__(self, padre, ancho=420, alto=230):
        super().__init__(padre, width=ancho, height=alto, bg="white",
                         highlightthickness=1, highlightbackground=COLOR2)
        self.ancho = ancho
        self.alto = alto

    def dibujar(self, titulo, datos):
        """datos: lista de tuplas (etiqueta, valor, color)"""
        self.delete("all")
        self.create_text(self.ancho / 2, 16, text=titulo, font=("Segoe UI", 10, "bold"),
                         fill=COLOR5)
        maximo = max([v for _, v, _ in datos] + [1])
        base = self.alto - 34
        altura = base - 50
        espacio = self.ancho / len(datos)
        for i, (etiqueta, valor, color) in enumerate(datos):
            x1 = i * espacio + espacio * 0.22
            x2 = (i + 1) * espacio - espacio * 0.22
            y1 = base - (valor / maximo) * altura
            self.create_rectangle(x1, y1, x2, base, fill=color, outline="")
            self.create_text((x1 + x2) / 2, y1 - 10, text=f"{valor:.2f}",
                             font=("Segoe UI", 9, "bold"))
            self.create_text((x1 + x2) / 2, base + 14, text=etiqueta, font=("Segoe UI", 9))
        self.create_line(10, base, self.ancho - 10, base, fill="#999999")


class MarcoEstadisticas(ttk.Frame, FormularioMixin):
    """Se reutiliza en el panel del comerciante (sus datos) y del
    administrador (todo el mercado): composicion."""

    def __init__(self, padre, sistema, idcomerciante=None):
        super().__init__(padre, padding=10)
        self.sistema = sistema
        self.idcomerciante = idcomerciante
        tarjetas = ttk.Frame(self)
        tarjetas.pack(fill="x")
        self.etiquetas = {}
        nombres = [("vendido", "Cantidad vendida"), ("desechado", "Cantidad desechada"),
                   ("tasa", "Tasa de aprovechamiento"), ("valorrecuperado", "Valor recuperado"),
                   ("perdida", "Perdida por desecho"), ("ahorrocompradores", "Ahorro de compradores")]
        for i, (clave, texto) in enumerate(nombres):
            caja = ttk.LabelFrame(tarjetas, text=texto, padding=(10, 4))
            caja.grid(row=0, column=i, padx=4, sticky="we")
            tarjetas.columnconfigure(i, weight=1)
            self.etiquetas[clave] = ttk.Label(caja, text="-", style="Dato.TLabel")
            self.etiquetas[clave].pack()
        centro = ttk.Frame(self)
        centro.pack(fill="both", expand=True, pady=10)
        graficos = ttk.Frame(centro)
        graficos.pack(side="left", fill="y")
        self.grafico1 = GraficoBarras(graficos, 400, 200)
        self.grafico1.pack(pady=(0, 8))
        self.grafico2 = GraficoBarras(graficos, 400, 200)
        self.grafico2.pack()
        columnas = ("Producto", "Comerciante", "Unidad", "Vendido", "Desechado",
                    "Stock", "S/ recuperado", "% aprov.")
        marco, self.tabla = self.creartabla(centro, columnas,
                                            (130, 130, 60, 70, 75, 60, 95, 70), 16)
        marco.pack(side="left", fill="both", expand=True, padx=(10, 0))
        ttk.Label(self, text="Nota: las cantidades se suman en la unidad registrada de cada "
                             "producto (kg, unidad, atado...). Revise la tabla para el detalle.",
                  foreground="#8a7a6a").pack(anchor="w")

    def refrescar(self):
        datos = self.sistema.estadisticas(self.idcomerciante)
        self.etiquetas["vendido"].configure(text=f"{datos['vendido']:.2f}")
        self.etiquetas["desechado"].configure(text=f"{datos['desechado']:.2f}")
        self.etiquetas["tasa"].configure(text=f"{datos['tasa']:.1f} %")
        self.etiquetas["valorrecuperado"].configure(text=f"S/ {datos['valorrecuperado']:.2f}")
        self.etiquetas["perdida"].configure(text=f"S/ {datos['perdida']:.2f}")
        self.etiquetas["ahorrocompradores"].configure(text=f"S/ {datos['ahorrocompradores']:.2f}")
        self.grafico1.dibujar("Destino de los excedentes (cantidad)", [
            ("Vendido", datos["vendido"], "#4E9F3D"),
            ("Reservado", datos["reservado"], COLOR2),
            ("En stock", datos["disponible"], COLOR3),
            ("Desechado", datos["desechado"], COLOR5)])
        self.grafico2.dibujar("Impacto economico (S/)", [
            ("Recuperado", datos["valorrecuperado"], "#4E9F3D"),
            ("Perdido", datos["perdida"], COLOR5),
            ("Ahorro compr.", datos["ahorrocompradores"], COLOR3)])
        filas = [(n, c, u, f"{v:.2f}", f"{d:.2f}", f"{s:.2f}", f"{r:.2f}", f"{t:.1f}")
                 for n, c, u, v, d, s, r, t in datos["productos"]]
        self.llenartabla(self.tabla, filas)
