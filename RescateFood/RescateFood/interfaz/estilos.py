# -*- coding: utf-8 -*-
"""
Estilos visuales (ttk) con la paleta del proyecto.
"""

from tkinter import ttk

from config import COLOR2, COLOR3, COLOR4, COLOR5, FONDO


def configurarestilos(raiz):
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    raiz.configure(bg=FONDO)
    estilo.configure(".", background=FONDO, font=("Segoe UI", 10))
    estilo.configure("TFrame", background=FONDO)
    estilo.configure("TLabel", background=FONDO)
    estilo.configure("TLabelframe", background=FONDO)
    estilo.configure("TLabelframe.Label", background=FONDO, foreground=COLOR5,
                     font=("Segoe UI", 10, "bold"))
    estilo.configure("Titulo.TLabel", font=("Segoe UI", 20, "bold"), foreground=COLOR5)
    estilo.configure("Subtitulo.TLabel", font=("Segoe UI", 11), foreground="#5a4a3a")
    estilo.configure("Dato.TLabel", font=("Segoe UI", 15, "bold"), foreground=COLOR5)
    estilo.configure("TButton", padding=(10, 5))
    estilo.configure("Accion.TButton", background=COLOR4, foreground="white",
                     font=("Segoe UI", 10, "bold"))
    estilo.map("Accion.TButton", background=[("active", COLOR5)])
    estilo.configure("TNotebook", background=FONDO)
    estilo.configure("TNotebook.Tab", padding=(14, 6), font=("Segoe UI", 10, "bold"))
    estilo.map("TNotebook.Tab", background=[("selected", COLOR2)])
    estilo.configure("Treeview", rowheight=26, font=("Segoe UI", 10))
    estilo.configure("Treeview.Heading", background=COLOR3, foreground="white",
                     font=("Segoe UI", 10, "bold"))
    estilo.map("Treeview.Heading", background=[("active", COLOR4)])
    estilo.map("Treeview", background=[("selected", COLOR4)])
