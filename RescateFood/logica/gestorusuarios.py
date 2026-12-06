# -*- coding: utf-8 -*-
"""
Gestion de usuarios: registro, inicio de sesion y listado.
"""

from modelos.errores import ErrorValidacion
from modelos.usuario import Usuario, Comerciante, Comprador, Administrador
from modelos.utilidades import ahora


class GestorUsuarios:
    """Gestion de usuarios: registro, inicio de sesion y listado.
    Usa self.bd, que lo crea la clase Sistema."""

    CLASESPORROL = {"comerciante": Comerciante, "comprador": Comprador,
                    "administrador": Administrador}

    def crearobjetousuario(self, fila):
        """Polimorfismo: segun el rol se crea el objeto de la clase hija."""
        clase = self.CLASESPORROL[fila["rol"]]
        if clase is Comerciante:
            return Comerciante(fila["idusuario"], fila["nombre"], fila["dni"],
                               fila["telefono"], fila["usuario"], fila["puesto"],
                               fila["estado"], fila["advertencias"])
        return clase(fila["idusuario"], fila["nombre"], fila["dni"], fila["telefono"],
                     fila["usuario"], fila["estado"], fila["advertencias"])

    def registrarusuario(self, rol, nombre, dni, telefono, usuario, clave, puesto=""):
        usuario = usuario.strip().lower()
        if rol not in ("comerciante", "comprador"):
            raise ErrorValidacion("SOLO SE PUEDEN REGISTRAR COMERCIANTES O COMPRADORES")
        if len(usuario) < 3 or " " in usuario:
            raise ErrorValidacion("EL USUARIO DEBE TENER AL MENOS 3 CARACTERES Y SIN ESPACIOS")
        if len(clave) < 6:
            raise ErrorValidacion("LA CLAVE DEBE TENER AL MENOS 6 CARACTERES")
        # Se crea el objeto para que valide sus propios datos
        if rol == "comerciante":
            nuevo = Comerciante(None, nombre, dni, telefono, usuario, puesto)
        else:
            nuevo = Comprador(None, nombre, dni, telefono, usuario)
        if self.bd.consultaruno("SELECT 1 FROM usuarios WHERE dni = ?", (nuevo.dni,)):
            raise ErrorValidacion("YA EXISTE UN USUARIO REGISTRADO CON ESE DNI")
        if self.bd.consultaruno("SELECT 1 FROM usuarios WHERE usuario = ?", (usuario,)):
            raise ErrorValidacion("ESE NOMBRE DE USUARIO YA ESTA EN USO")
        cursor = self.bd.ejecutar(
            "INSERT INTO usuarios (nombre, dni, telefono, usuario, clave, rol, puesto, fecharegistro) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (nuevo.nombre, nuevo.dni, nuevo.telefono, usuario, Usuario.cifrarclave(clave),
             rol, getattr(nuevo, "puesto", ""), ahora()))
        nuevo.idusuario = cursor.lastrowid
        return nuevo

    def iniciarsesion(self, usuario, clave):
        fila = self.bd.consultaruno("SELECT * FROM usuarios WHERE usuario = ?",
                                    (usuario.strip().lower(),))
        if fila is None or fila["clave"] != Usuario.cifrarclave(clave):
            raise ErrorValidacion("USUARIO O CLAVE INCORRECTOS")
        if fila["estado"] == "suspendido":
            raise ErrorValidacion("SU CUENTA ESTA SUSPENDIDA. COMUNIQUESE CON EL ADMINISTRADOR")
        if fila["estado"] == "retirado":
            raise ErrorValidacion("SU CUENTA FUE RETIRADA DEL SISTEMA")
        return self.crearobjetousuario(fila)

    def listarusuarios(self):
        return self.bd.consultar("""
            SELECT u.*, (SELECT ROUND(AVG(calificacion), 1) FROM resenas r
                         WHERE r.idcomerciante = u.idusuario) AS promedio
            FROM usuarios u ORDER BY u.rol, u.nombre""")
