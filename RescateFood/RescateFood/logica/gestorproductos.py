# -*- coding: utf-8 -*-
"""
Gestion de productos: excedentes, catalogo y desechos.
"""

from datetime import date

from modelos.errores import ErrorValidacion
from modelos.producto import Producto
from modelos.utilidades import convertirnumero, ahora


class GestorProductos:
    """Gestion de productos: excedentes, catalogo y desechos.
    Usa self.bd, que lo crea la clase Sistema."""

    def crearobjetoproducto(self, fila):
        return Producto(fila["idproducto"], fila["idcomerciante"], fila["nombre"],
                        fila["categoria"], fila["unidad"], fila["cantidad"],
                        fila["preciooriginal"], fila["descuento"], fila["fechavence"],
                        fila["horario"], fila["estado"], fila["vendido"], fila["desechado"])

    def obtenerproducto(self, idproducto):
        fila = self.bd.consultaruno("SELECT * FROM productos WHERE idproducto = ?", (idproducto,))
        if fila is None:
            raise ErrorValidacion("EL PRODUCTO NO EXISTE")
        return self.crearobjetoproducto(fila)

    def registrarproducto(self, comerciante, nombre, categoria, unidad, cantidad,
                          preciooriginal, descuento, fechavence, horario):
        producto = Producto(None, comerciante.idusuario, nombre, categoria, unidad,
                            cantidad, preciooriginal, descuento, fechavence, horario)
        if producto.cantidad <= 0:
            raise ErrorValidacion("LA CANTIDAD DEBE SER MAYOR A 0")
        if producto.diasparavencer() < 0:
            raise ErrorValidacion("NO SE PUEDE PUBLICAR UN PRODUCTO YA VENCIDO")
        if not str(horario).strip():
            raise ErrorValidacion("INGRESE EL HORARIO DE RECOJO")
        cursor = self.bd.ejecutar(
            "INSERT INTO productos (idcomerciante, nombre, categoria, unidad, cantidad, "
            "preciooriginal, descuento, fechavence, horario, fecharegistro) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (producto.idcomerciante, producto.nombre, producto.categoria, producto.unidad,
             producto.cantidad, producto.preciooriginal, producto.descuento,
             producto.fechavence.isoformat(), horario.strip(), ahora()))
        producto.idproducto = cursor.lastrowid
        return producto

    def actualizarproducto(self, comerciante, idproducto, nombre, categoria, unidad,
                           cantidad, preciooriginal, descuento, fechavence, horario):
        actual = self.obtenerproducto(idproducto)
        if actual.idcomerciante != comerciante.idusuario:
            raise ErrorValidacion("SOLO PUEDE EDITAR SUS PROPIOS PRODUCTOS")
        if actual.estado == "retirado":
            raise ErrorValidacion("EL PRODUCTO FUE RETIRADO Y NO SE PUEDE EDITAR")
        producto = Producto(idproducto, comerciante.idusuario, nombre, categoria, unidad,
                            cantidad, preciooriginal, descuento, fechavence, horario)
        self.bd.ejecutar(
            "UPDATE productos SET nombre=?, categoria=?, unidad=?, cantidad=?, preciooriginal=?, "
            "descuento=?, fechavence=?, horario=? WHERE idproducto=?",
            (producto.nombre, producto.categoria, producto.unidad, producto.cantidad,
             producto.preciooriginal, producto.descuento, producto.fechavence.isoformat(),
             horario.strip(), idproducto))
        return producto

    def productoscomerciante(self, idcomerciante):
        filas = self.bd.consultar(
            "SELECT * FROM productos WHERE idcomerciante = ? ORDER BY idproducto DESC",
            (idcomerciante,))
        return [self.crearobjetoproducto(f) for f in filas]

    def catalogo(self, texto="", categoria="Todas"):
        """Ofertas visibles: con stock, no vencidas, no retiradas y de
        comerciantes activos. Ordenadas por fecha de vencimiento."""
        sql = """SELECT p.*, u.nombre AS comerciante, u.puesto,
                 (SELECT ROUND(AVG(calificacion), 1) FROM resenas r
                  WHERE r.idcomerciante = u.idusuario) AS promedio
                 FROM productos p JOIN usuarios u ON u.idusuario = p.idcomerciante
                 WHERE p.estado = 'activo' AND u.estado = 'activo'
                 AND p.cantidad > 0 AND p.fechavence >= ?"""
        parametros = [date.today().isoformat()]
        if texto.strip():
            sql += " AND (p.nombre LIKE ? OR u.puesto LIKE ?)"
            parametros += [f"%{texto.strip()}%", f"%{texto.strip()}%"]
        if categoria and categoria != "Todas":
            sql += " AND p.categoria = ?"
            parametros.append(categoria)
        sql += " ORDER BY p.fechavence, p.descuento DESC"
        resultado = []
        for fila in self.bd.consultar(sql, parametros):
            resultado.append((self.crearobjetoproducto(fila), fila["comerciante"],
                              fila["puesto"], fila["promedio"]))
        return resultado

    def registrardesecho(self, comerciante, idproducto, cantidad):
        """Seguimiento del destino final: lo que no se vendio y se boto."""
        producto = self.obtenerproducto(idproducto)
        if producto.idcomerciante != comerciante.idusuario:
            raise ErrorValidacion("SOLO PUEDE REGISTRAR DESECHOS DE SUS PRODUCTOS")
        cantidad = convertirnumero(cantidad, "LA CANTIDAD")
        if cantidad <= 0:
            raise ErrorValidacion("LA CANTIDAD A DESECHAR DEBE SER MAYOR A 0")
        if cantidad > producto.cantidad:
            raise ErrorValidacion(f"SOLO QUEDAN {producto.cantidad:g} {producto.unidad} EN STOCK")
        self.bd.ejecutar(
            "UPDATE productos SET cantidad = cantidad - ?, desechado = desechado + ? "
            "WHERE idproducto = ?", (cantidad, cantidad, idproducto))
