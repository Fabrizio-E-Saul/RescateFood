# -*- coding: utf-8 -*-
"""
Datos de prueba que se cargan la primera vez que se abre el programa.
"""

from datetime import date, timedelta

from modelos.usuario import Usuario
from modelos.utilidades import textofecha, ahora


def cargardatosdemo(sistema):
    sistema.bd.ejecutar(
        "INSERT INTO usuarios (nombre, dni, telefono, usuario, clave, rol, fecharegistro) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        ("Administrador RescateFood", "40000001", "964000001", "admin",
         Usuario.cifrarclave("admin123"), "administrador", ahora()))
    rosa = sistema.registrarusuario("comerciante", "Rosa Quispe Huaman", "70123456",
                                 "964111222", "rosa", "rosa123", "Nave A - Puesto 12")
    juan = sistema.registrarusuario("comerciante", "Juan Rojas Canto", "71234567",
                                 "965222333", "juan", "juan123", "Nave C - Puesto 5")
    maria = sistema.registrarusuario("comprador", "Maria Lopez Rivera", "72345678",
                                  "966333444", "maria", "maria123")
    pedro = sistema.registrarusuario("comprador", "Pedro Salazar Poma", "73456789",
                                  "967444555", "pedro", "pedro123")
    hoy = date.today()
    def dentro(dias):
        return textofecha(hoy + timedelta(days=dias))
    papa = sistema.registrarproducto(rosa, "Papa amarilla", "Tuberculos", "kg", 40, 3.50, 30,
                                  dentro(3), "17:00 - 19:00")
    tomate = sistema.registrarproducto(rosa, "Tomate italiano", "Verduras", "kg", 25, 2.80, 50,
                                    dentro(1), "16:00 - 18:00")
    sistema.registrarproducto(rosa, "Platano de isla", "Frutas", "kg", 18, 4.00, 30,
                           dentro(2), "17:00 - 19:00")
    pan = sistema.registrarproducto(juan, "Pan de yema", "Panaderia", "unidad", 60, 0.50, 50,
                                 dentro(1), "18:00 - 20:00")
    sistema.registrarproducto(juan, "Queso fresco", "Lacteos", "kg", 6, 18.00, 20,
                           dentro(5), "15:00 - 18:00")
    sistema.registrarproducto(juan, "Zanahoria", "Verduras", "atado", 15, 2.00, 20,
                           dentro(6), "15:00 - 18:00")
    # Historial de ejemplo para que las estadisticas no salgan vacias
    r1 = sistema.reservar(maria, tomate.idproducto, 5)
    sistema.confirmarentrega(rosa, r1.codigo)
    sistema.registrarresena(maria, r1.idreserva, 5, "Tomates en buen estado y buena atencion")
    r2 = sistema.reservar(pedro, pan.idproducto, 10)
    sistema.confirmarentrega(juan, r2.codigo)
    sistema.registrarresena(pedro, r2.idreserva, 2, "Varios panes estaban duros", True,
                         "Producto en mal estado")
    sistema.reservar(maria, papa.idproducto, 3)
    sistema.registrardesecho(rosa, tomate.idproducto, 4)
