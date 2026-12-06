# -*- coding: utf-8 -*-
"""
Medidas correctivas del administrador: advertencia, suspension, retiro.
"""

from config import ADVERTENCIASPARASUSPENDER
from modelos.errores import ErrorValidacion
from modelos.usuario import Administrador
from modelos.utilidades import ahora


class GestorMedidas:
    """Medidas correctivas del administrador: advertencia, suspension, retiro.
    Usa self.bd, que lo crea la clase Sistema."""

    def aplicarmedida(self, administrador, idusuario, tipo, motivo, idresena=None):
        """tipo: advertencia | suspension | retiro | reactivacion"""
        if not isinstance(administrador, Administrador):
            raise ErrorValidacion("SOLO EL ADMINISTRADOR PUEDE APLICAR MEDIDAS")
        fila = self.bd.consultaruno("SELECT * FROM usuarios WHERE idusuario = ?", (idusuario,))
        if fila is None or fila["rol"] == "administrador":
            raise ErrorValidacion("SELECCIONE UN COMERCIANTE O COMPRADOR VALIDO")
        if not motivo.strip():
            raise ErrorValidacion("INGRESE EL MOTIVO DE LA MEDIDA")
        mensaje = ""
        if tipo == "advertencia":
            advertencias = fila["advertencias"] + 1
            self.bd.ejecutar("UPDATE usuarios SET advertencias = ? WHERE idusuario = ?",
                             (advertencias, idusuario))
            mensaje = f"ADVERTENCIA REGISTRADA ({advertencias}/{ADVERTENCIASPARASUSPENDER})"
            # Regla: al acumular 3 advertencias la cuenta se suspende sola
            if advertencias >= ADVERTENCIASPARASUSPENDER and fila["estado"] == "activo":
                self.bd.ejecutar("UPDATE usuarios SET estado = 'suspendido' WHERE idusuario = ?",
                                 (idusuario,))
                self.registrarmedida(idusuario, administrador.idusuario, "suspension",
                                     "Suspension automatica por acumular advertencias")
                mensaje += ". LA CUENTA FUE SUSPENDIDA AUTOMATICAMENTE"
        elif tipo == "suspension":
            self.bd.ejecutar("UPDATE usuarios SET estado = 'suspendido' WHERE idusuario = ?",
                             (idusuario,))
            mensaje = "CUENTA SUSPENDIDA"
        elif tipo == "retiro":
            self.bd.ejecutar("UPDATE usuarios SET estado = 'retirado' WHERE idusuario = ?",
                             (idusuario,))
            self.bd.ejecutar("UPDATE productos SET estado = 'retirado' WHERE idcomerciante = ?",
                             (idusuario,))
            mensaje = "USUARIO RETIRADO DEL SISTEMA"
        elif tipo == "reactivacion":
            self.bd.ejecutar(
                "UPDATE usuarios SET estado = 'activo', advertencias = 0 WHERE idusuario = ?",
                (idusuario,))
            self.bd.ejecutar(
                "UPDATE productos SET estado = 'activo' WHERE idcomerciante = ? AND estado = 'retirado'",
                (idusuario,))
            mensaje = "CUENTA REACTIVADA"
        else:
            raise ErrorValidacion("TIPO DE MEDIDA NO VALIDO")
        self.registrarmedida(idusuario, administrador.idusuario, tipo, motivo.strip())
        if idresena is not None:
            self.bd.ejecutar("UPDATE resenas SET estadoreporte = 'atendido' WHERE idresena = ?",
                             (idresena,))
        return mensaje

    def registrarmedida(self, idusuario, idadmin, tipo, motivo):
        self.bd.ejecutar(
            "INSERT INTO medidas (idusuario, idadmin, tipo, motivo, fecha) VALUES (?, ?, ?, ?, ?)",
            (idusuario, idadmin, tipo, motivo, ahora()))

    def descartarreporte(self, idresena):
        self.bd.ejecutar("UPDATE resenas SET estadoreporte = 'descartado' WHERE idresena = ?",
                         (idresena,))

    def historialmedidas(self):
        return self.bd.consultar("""
            SELECT m.*, u.nombre AS usuario, u.rol FROM medidas m
            JOIN usuarios u ON u.idusuario = m.idusuario ORDER BY m.idmedida DESC""")
