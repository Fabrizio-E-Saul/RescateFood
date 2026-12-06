# -*- coding: utf-8 -*-
"""
Gestion de reservas: reservar, cancelar y confirmar entregas.
"""

from modelos.errores import ErrorValidacion
from modelos.reserva import Reserva
from modelos.utilidades import convertirnumero, ahora


class GestorReservas:
    """Gestion de reservas: reservar, cancelar y confirmar entregas.
    Usa self.bd, que lo crea la clase Sistema."""

    def reservar(self, comprador, idproducto, cantidad):
        cantidad = convertirnumero(cantidad, "LA CANTIDAD")
        if cantidad <= 0:
            raise ErrorValidacion("LA CANTIDAD A RESERVAR DEBE SER MAYOR A 0")
        producto = self.obtenerproducto(idproducto)
        if producto.estadovisible() != "Disponible":
            raise ErrorValidacion("EL PRODUCTO YA NO ESTA DISPONIBLE")
        if cantidad > producto.cantidad:
            raise ErrorValidacion(
                f"STOCK INSUFICIENTE: SOLO QUEDAN {producto.cantidad:g} {producto.unidad}")
        codigo = Reserva.generarcodigo()
        while self.bd.consultaruno("SELECT 1 FROM reservas WHERE codigo = ?", (codigo,)):
            codigo = Reserva.generarcodigo()
        reserva = Reserva(None, idproducto, comprador.idusuario, cantidad,
                          producto.preciofinal(), codigo, "pendiente", ahora())
        # Control de stock: se descuenta apenas se reserva
        self.bd.ejecutar("UPDATE productos SET cantidad = cantidad - ? WHERE idproducto = ?",
                         (cantidad, idproducto))
        cursor = self.bd.ejecutar(
            "INSERT INTO reservas (idproducto, idcomprador, cantidad, preciounitario, "
            "preciooriginal, codigo, estado, fechareserva) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (idproducto, comprador.idusuario, cantidad, reserva.preciounitario,
             producto.preciooriginal, codigo, "pendiente", reserva.fechareserva))
        reserva.idreserva = cursor.lastrowid
        return reserva

    def cancelarreserva(self, comprador, idreserva):
        fila = self.bd.consultaruno("SELECT * FROM reservas WHERE idreserva = ?", (idreserva,))
        if fila is None or fila["idcomprador"] != comprador.idusuario:
            raise ErrorValidacion("LA RESERVA NO EXISTE")
        if fila["estado"] != "pendiente":
            raise ErrorValidacion("SOLO SE PUEDEN CANCELAR RESERVAS PENDIENTES")
        # Se devuelve la cantidad al stock
        self.bd.ejecutar("UPDATE productos SET cantidad = cantidad + ? WHERE idproducto = ?",
                         (fila["cantidad"], fila["idproducto"]))
        self.bd.ejecutar("UPDATE reservas SET estado = 'cancelada' WHERE idreserva = ?",
                         (idreserva,))

    def confirmarentrega(self, comerciante, codigo):
        codigo = codigo.strip().upper()
        fila = self.bd.consultaruno(
            "SELECT r.* FROM reservas r JOIN productos p ON p.idproducto = r.idproducto "
            "WHERE r.codigo = ? AND p.idcomerciante = ?", (codigo, comerciante.idusuario))
        if fila is None:
            raise ErrorValidacion("CODIGO DE RECOJO NO ENCONTRADO EN SUS RESERVAS")
        if fila["estado"] != "pendiente":
            raise ErrorValidacion(f"ESA RESERVA YA ESTA {fila['estado'].upper()}")
        self.bd.ejecutar(
            "UPDATE reservas SET estado = 'entregada', fechaentrega = ? WHERE idreserva = ?",
            (ahora(), fila["idreserva"]))
        self.bd.ejecutar("UPDATE productos SET vendido = vendido + ? WHERE idproducto = ?",
                         (fila["cantidad"], fila["idproducto"]))
        return round(fila["cantidad"] * fila["preciounitario"], 2)

    def reservascomprador(self, idcomprador):
        return self.bd.consultar("""
            SELECT r.*, p.nombre AS producto, p.unidad, p.horario, u.nombre AS comerciante,
                   u.puesto, (SELECT 1 FROM resenas s WHERE s.idreserva = r.idreserva) AS calificada
            FROM reservas r JOIN productos p ON p.idproducto = r.idproducto
            JOIN usuarios u ON u.idusuario = p.idcomerciante
            WHERE r.idcomprador = ? ORDER BY r.idreserva DESC""", (idcomprador,))

    def reservascomerciante(self, idcomerciante):
        return self.bd.consultar("""
            SELECT r.*, p.nombre AS producto, p.unidad, u.nombre AS comprador, u.telefono
            FROM reservas r JOIN productos p ON p.idproducto = r.idproducto
            JOIN usuarios u ON u.idusuario = r.idcomprador
            WHERE p.idcomerciante = ? ORDER BY r.estado DESC, r.idreserva DESC""",
            (idcomerciante,))

    def ahorrocomprador(self, idcomprador):
        fila = self.bd.consultaruno(
            "SELECT COALESCE(SUM(cantidad * (preciooriginal - preciounitario)), 0) AS ahorro "
            "FROM reservas WHERE idcomprador = ? AND estado = 'entregada'", (idcomprador,))
        return round(fila["ahorro"], 2)
