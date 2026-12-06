# RescateFood

Programa de escritorio para gestionar y aprovechar los excedentes alimentarios
del Mercado Mayorista de Huancayo (ODS 12, meta 12.3).

Python 3.10+ | Programacion Orientada a Objetos | Tkinter | SQLite

## Como ejecutar

1. Instalar Python 3.10 o superior (en Windows ya trae Tkinter y SQLite).
2. Abrir una terminal en esta carpeta (la que tiene `main.py`).
3. Ejecutar:

```
python main.py
```

La primera vez se crea `rescatefood.db` con datos de prueba.
Para empezar de cero, borrar `rescatefood.db`.

| Usuario | Clave    | Rol           |
|---------|----------|---------------|
| admin   | admin123 | Administrador |
| rosa    | rosa123  | Comerciante   |
| juan    | juan123  | Comerciante   |
| maria   | maria123 | Comprador     |
| pedro   | pedro123 | Comprador     |

## Estructura del proyecto

```
RescateFood/
|-- main.py                     Punto de entrada: abre la ventana principal
|-- config.py                   Rutas, listas fijas, reglas y colores
|-- modelos/                    CLASES DEL NEGOCIO
|   |-- errores.py              ErrorValidacion (excepcion propia)
|   |-- utilidades.py           Conversion y validacion de numeros y fechas
|   |-- usuario.py              Usuario (abstracta), Comerciante, Comprador, Administrador
|   |-- producto.py             Producto y algoritmo de descuento
|   |-- reserva.py              Reserva y codigo de recojo
|   |-- resena.py               Resena (calificacion y reporte)
|-- datos/                      PERSISTENCIA
|   |-- basedatos.py            BaseDatos (SQLite)
|   |-- datosdemo.py            Datos de prueba
|-- logica/                     REGLAS DEL NEGOCIO (sin Tkinter)
|   |-- gestorusuarios.py       Registro, login, listado
|   |-- gestorproductos.py      Excedentes, catalogo, desechos
|   |-- gestorreservas.py       Reservar, cancelar, confirmar entrega
|   |-- gestorresenas.py        Resenas y reportes
|   |-- gestormedidas.py        Advertencia, suspension, retiro
|   |-- gestorestadisticas.py   Vendido, desechado, valor recuperado
|   |-- sistema.py              Sistema: une todos los gestores
|-- interfaz/                   VENTANAS (Tkinter)
    |-- app.py                  App: cambia entre login y paneles
    |-- estilos.py              Colores y estilos ttk
    |-- componentes.py          FormularioMixin, GraficoBarras, MarcoEstadisticas
    |-- login.py                VentanaLogin, VentanaRegistro
    |-- panelbase.py            PanelBase (abstracta)
    |-- panelcomerciante.py     PanelComerciante
    |-- panelcomprador.py       PanelComprador, VentanaResena
    |-- paneladministrador.py   PanelAdministrador
```

Las capas dependen solo hacia abajo:
`interfaz -> logica -> datos / modelos -> config`.
La logica no conoce a la interfaz, por eso se puede probar sin abrir ventanas.

## Pilares de la POO

- Abstraccion: `Usuario` y `PanelBase` heredan de `ABC` y tienen metodos abstractos.
- Encapsulamiento: atributos privados (`__dni`, `__precio`...) con `@property` que validan.
- Herencia: 3 tipos de usuario heredan de `Usuario`; 3 paneles heredan de `PanelBase`;
  `Sistema` hereda de los 6 gestores (herencia multiple).
- Polimorfismo: `descripcion()`, `construirpestanas()` y `refrescar()` cambian segun la clase.
- Composicion: `Sistema` tiene una `BaseDatos`; `App` tiene un `Sistema`.
