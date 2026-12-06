# -*- coding: utf-8 -*-
"""
Clase BaseDatos: encapsula todo el acceso a SQLite.
"""

import sqlite3

from config import RUTABD


class BaseDatos:
    """Encapsula todo el acceso a SQLite."""

    def __init__(self, ruta=RUTABD):
        self.conexion = sqlite3.connect(ruta)
        self.conexion.row_factory = sqlite3.Row
        self.conexion.execute("PRAGMA foreign_keys = ON")
        self.creartablas()

    def creartablas(self):
        self.conexion.executescript("""
        CREATE TABLE IF NOT EXISTS usuarios (
            idusuario     INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre        TEXT NOT NULL,
            dni           TEXT NOT NULL UNIQUE,
            telefono      TEXT NOT NULL,
            usuario       TEXT NOT NULL UNIQUE,
            clave         TEXT NOT NULL,
            rol           TEXT NOT NULL,
            puesto        TEXT DEFAULT '',
            estado        TEXT DEFAULT 'activo',
            advertencias  INTEGER DEFAULT 0,
            fecharegistro TEXT
        );
        CREATE TABLE IF NOT EXISTS productos (
            idproducto     INTEGER PRIMARY KEY AUTOINCREMENT,
            idcomerciante  INTEGER NOT NULL REFERENCES usuarios(idusuario),
            nombre         TEXT NOT NULL,
            categoria      TEXT NOT NULL,
            unidad         TEXT NOT NULL,
            cantidad       REAL NOT NULL,
            preciooriginal REAL NOT NULL,
            descuento      REAL NOT NULL,
            fechavence     TEXT NOT NULL,
            horario        TEXT,
            estado         TEXT DEFAULT 'activo',
            vendido        REAL DEFAULT 0,
            desechado      REAL DEFAULT 0,
            fecharegistro  TEXT
        );
        CREATE TABLE IF NOT EXISTS reservas (
            idreserva      INTEGER PRIMARY KEY AUTOINCREMENT,
            idproducto     INTEGER NOT NULL REFERENCES productos(idproducto),
            idcomprador    INTEGER NOT NULL REFERENCES usuarios(idusuario),
            cantidad       REAL NOT NULL,
            preciounitario REAL NOT NULL,
            preciooriginal REAL NOT NULL,
            codigo         TEXT NOT NULL UNIQUE,
            estado         TEXT DEFAULT 'pendiente',
            fechareserva   TEXT,
            fechaentrega   TEXT
        );
        CREATE TABLE IF NOT EXISTS resenas (
            idresena      INTEGER PRIMARY KEY AUTOINCREMENT,
            idreserva     INTEGER NOT NULL UNIQUE REFERENCES reservas(idreserva),
            idcomprador   INTEGER NOT NULL REFERENCES usuarios(idusuario),
            idcomerciante INTEGER NOT NULL REFERENCES usuarios(idusuario),
            calificacion  INTEGER NOT NULL,
            comentario    TEXT,
            esreporte     INTEGER DEFAULT 0,
            motivo        TEXT,
            estadoreporte TEXT DEFAULT '',
            fecha         TEXT
        );
        CREATE TABLE IF NOT EXISTS medidas (
            idmedida      INTEGER PRIMARY KEY AUTOINCREMENT,
            idusuario     INTEGER NOT NULL REFERENCES usuarios(idusuario),
            idadmin       INTEGER NOT NULL REFERENCES usuarios(idusuario),
            tipo          TEXT NOT NULL,
            motivo        TEXT,
            fecha         TEXT
        );
        """)
        self.conexion.commit()

    def ejecutar(self, sql, parametros=()):
        cursor = self.conexion.execute(sql, parametros)
        self.conexion.commit()
        return cursor

    def consultar(self, sql, parametros=()):
        return self.conexion.execute(sql, parametros).fetchall()

    def consultaruno(self, sql, parametros=()):
        return self.conexion.execute(sql, parametros).fetchone()

    def cerrar(self):
        self.conexion.close()
