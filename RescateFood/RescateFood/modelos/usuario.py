# -*- coding: utf-8 -*-
"""
Clase abstracta Usuario y sus clases hijas (herencia y polimorfismo).
"""

import hashlib
from abc import ABC, abstractmethod

from modelos.errores import ErrorValidacion


class Usuario(ABC):
    """Clase abstracta: no se puede instanciar directamente.
    Agrupa lo comun a comerciantes, compradores y administradores."""

    def __init__(self, idusuario, nombre, dni, telefono, usuario,
                 estado="activo", advertencias=0):
        self.idusuario = idusuario
        self.nombre = nombre
        self.dni = dni
        self.telefono = telefono
        self.usuario = usuario
        self.estado = estado
        self.advertencias = advertencias

    # ---- Encapsulamiento: atributos privados con validacion ----
    @property
    def nombre(self):
        return self.__nombre

    @nombre.setter
    def nombre(self, valor):
        valor = str(valor).strip()
        if len(valor) < 3:
            raise ErrorValidacion("EL NOMBRE DEBE TENER AL MENOS 3 CARACTERES")
        self.__nombre = valor

    @property
    def dni(self):
        return self.__dni

    @dni.setter
    def dni(self, valor):
        valor = str(valor).strip()
        if not valor.isdigit():
            raise ErrorValidacion("ERROR: DNI NO VALIDO, SOLO SE ACEPTAN NUMEROS")
        if len(valor) != 8:
            raise ErrorValidacion("EL DNI DEBE TENER 8 DIGITOS")
        self.__dni = valor

    @property
    def telefono(self):
        return self.__telefono

    @telefono.setter
    def telefono(self, valor):
        valor = str(valor).strip()
        if len(valor) != 9 or not valor.isdigit() or not valor.startswith("9"):
            raise ErrorValidacion("EL CELULAR DEBE TENER 9 DIGITOS Y EMPEZAR CON 9")
        self.__telefono = valor

    @staticmethod
    def cifrarclave(clave):
        """Las claves nunca se guardan en texto plano."""
        return hashlib.sha256(clave.encode("utf-8")).hexdigest()

    def estaactivo(self):
        return self.estado == "activo"

    # ---- Abstraccion + polimorfismo: cada hijo lo implementa a su modo ----
    @abstractmethod
    def rol(self):
        pass

    @abstractmethod
    def descripcion(self):
        pass


class Comerciante(Usuario):
    """Herencia: un comerciante ES un usuario y ademas tiene un puesto."""

    def __init__(self, idusuario, nombre, dni, telefono, usuario,
                 puesto, estado="activo", advertencias=0):
        super().__init__(idusuario, nombre, dni, telefono, usuario, estado, advertencias)
        self.puesto = puesto

    @property
    def puesto(self):
        return self.__puesto

    @puesto.setter
    def puesto(self, valor):
        valor = str(valor).strip()
        if len(valor) < 2:
            raise ErrorValidacion("INGRESE EL NUMERO O NOMBRE DEL PUESTO")
        self.__puesto = valor

    def rol(self):
        return "comerciante"

    def descripcion(self):
        return f"Comerciante | {self.puesto}"


class Comprador(Usuario):
    def rol(self):
        return "comprador"

    def descripcion(self):
        return "Comprador"


class Administrador(Usuario):
    def rol(self):
        return "administrador"

    def descripcion(self):
        return "Administrador del sistema"
