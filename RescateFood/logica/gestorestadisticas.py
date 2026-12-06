# -*- coding: utf-8 -*-
"""
Estadisticas: cantidades vendidas y desechadas, valor recuperado.
"""


class GestorEstadisticas:
    """Estadisticas: cantidades vendidas y desechadas, valor recuperado.
    Usa self.bd, que lo crea la clase Sistema."""

    def estadisticas(self, idcomerciante=None):
        """Si idcomerciante es None, calcula las estadisticas de todo el mercado."""
        filtro = "" if idcomerciante is None else " AND p.idcomerciante = ?"
        parametros = () if idcomerciante is None else (idcomerciante,)
        productos = self.bd.consultar(f"""
            SELECT p.*, u.nombre AS comerciante,
              (SELECT COALESCE(SUM(r.cantidad * r.preciounitario), 0) FROM reservas r
               WHERE r.idproducto = p.idproducto AND r.estado = 'entregada') AS recuperado,
              (SELECT COALESCE(SUM(r.cantidad), 0) FROM reservas r
               WHERE r.idproducto = p.idproducto AND r.estado = 'pendiente') AS reservado
            FROM productos p JOIN usuarios u ON u.idusuario = p.idcomerciante
            WHERE 1 = 1 {filtro} ORDER BY p.nombre""", parametros)
        datos = {"vendido": 0, "desechado": 0, "disponible": 0, "reservado": 0,
                 "valorrecuperado": 0, "perdida": 0, "valororiginalvendido": 0, "productos": []}
        for p in productos:
            datos["vendido"] += p["vendido"]
            datos["desechado"] += p["desechado"]
            datos["disponible"] += p["cantidad"]
            datos["reservado"] += p["reservado"]
            datos["valorrecuperado"] += p["recuperado"]
            datos["perdida"] += p["desechado"] * p["preciooriginal"]
            datos["valororiginalvendido"] += p["vendido"] * p["preciooriginal"]
            cerrado = p["vendido"] + p["desechado"]
            tasa = (p["vendido"] / cerrado * 100) if cerrado > 0 else 0
            datos["productos"].append((p["nombre"], p["comerciante"], p["unidad"], p["vendido"],
                                       p["desechado"], p["cantidad"], round(p["recuperado"], 2),
                                       round(tasa, 1)))
        cerrado = datos["vendido"] + datos["desechado"]
        datos["tasa"] = round(datos["vendido"] / cerrado * 100, 1) if cerrado > 0 else 0
        datos["ahorrocompradores"] = round(datos["valororiginalvendido"] - datos["valorrecuperado"], 2)
        for clave in ("vendido", "desechado", "disponible", "reservado", "valorrecuperado", "perdida"):
            datos[clave] = round(datos[clave], 2)
        return datos
