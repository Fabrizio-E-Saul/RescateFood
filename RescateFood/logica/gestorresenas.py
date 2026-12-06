# -*- coding: utf-8 -*-
"""
Gestion de resenas, calificaciones y reportes de compradores.
"""

from modelos.errores import ErrorValidacion
from modelos.resena import Resena
from modelos.utilidades import ahora


class GestorResenas:
    """Gestion de resenas, calificaciones y reportes de compradores.
    Usa self.bd, que lo crea la clase Sistema."""

    def registrarresena(self, comprador, idreserva, calificacion, comentario="",
                        esreporte=False, motivo=""):
        fila = self.bd.consultaruno(
            "SELECT r.*, p.idcomerciante FROM reservas r "
            "JOIN productos p ON p.idproducto = r.idproducto WHERE r.idreserva = ?", (idreserva,))
        if fila is None or fila["idcomprador"] != comprador.idusuario:
            raise ErrorValidacion("LA RESERVA NO EXISTE")
        if fila["estado"] != "entregada":
            raise ErrorValidacion("SOLO PUEDE CALIFICAR PEDIDOS YA ENTREGADOS")
        if self.bd.consultaruno("SELECT 1 FROM resenas WHERE idreserva = ?", (idreserva,)):
            raise ErrorValidacion("ESTE PEDIDO YA FUE CALIFICADO")
        resena = Resena(idreserva, calificacion, comentario, esreporte, motivo)
        resena.validar()
        self.bd.ejecutar(
            "INSERT INTO resenas (idreserva, idcomprador, idcomerciante, calificacion, comentario, "
            "esreporte, motivo, estadoreporte, fecha) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (idreserva, comprador.idusuario, fila["idcomerciante"], resena.calificacion,
             resena.comentario, 1 if esreporte else 0, motivo if esreporte else "",
             "pendiente" if esreporte else "", ahora()))
        return resena

    def resenascomerciante(self, idcomerciante):
        return self.bd.consultar("""
            SELECT s.*, u.nombre AS comprador, p.nombre AS producto
            FROM resenas s JOIN usuarios u ON u.idusuario = s.idcomprador
            JOIN reservas r ON r.idreserva = s.idreserva
            JOIN productos p ON p.idproducto = r.idproducto
            WHERE s.idcomerciante = ? ORDER BY s.idresena DESC""", (idcomerciante,))

    def promediocomerciante(self, idcomerciante):
        fila = self.bd.consultaruno(
            "SELECT ROUND(AVG(calificacion), 1) AS p, COUNT(*) AS n FROM resenas "
            "WHERE idcomerciante = ?", (idcomerciante,))
        return fila["p"], fila["n"]

    def reportes(self, solopendientes=True):
        sql = """SELECT s.*, c.nombre AS comprador, m.nombre AS comerciante, m.puesto,
                 m.estado AS estadocomerciante, m.advertencias, p.nombre AS producto
                 FROM resenas s JOIN usuarios c ON c.idusuario = s.idcomprador
                 JOIN usuarios m ON m.idusuario = s.idcomerciante
                 JOIN reservas r ON r.idreserva = s.idreserva
                 JOIN productos p ON p.idproducto = r.idproducto
                 WHERE s.esreporte = 1"""
        if solopendientes:
            sql += " AND s.estadoreporte = 'pendiente'"
        return self.bd.consultar(sql + " ORDER BY s.idresena DESC")
