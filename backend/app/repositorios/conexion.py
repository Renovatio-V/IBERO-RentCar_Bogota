import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path


class ConexionBD:
    """Singleton por ruta; cada operación recibe una conexión SQLite propia."""

    _instancias: dict[str, "ConexionBD"] = {}
    _bloqueo = threading.Lock()

    def __new__(cls, ruta: str):
        ruta_normalizada = str(Path(ruta).resolve())
        with cls._bloqueo:
            if ruta_normalizada not in cls._instancias:
                instancia = super().__new__(cls)
                instancia.ruta = ruta_normalizada
                cls._instancias[ruta_normalizada] = instancia
            return cls._instancias[ruta_normalizada]

    @contextmanager
    def obtener_conexion(self):
        """Confirma o revierte la transacción y siempre cierra la conexión."""
        Path(self.ruta).parent.mkdir(parents=True, exist_ok=True)
        conexion = sqlite3.connect(self.ruta, timeout=10)
        conexion.row_factory = sqlite3.Row
        conexion.execute("PRAGMA foreign_keys = ON")
        try:
            with conexion:
                yield conexion
        finally:
            conexion.close()

    def inicializar(self) -> None:
        with self.obtener_conexion() as conexion:
            conexion.executescript(
                """
                CREATE TABLE IF NOT EXISTS vehiculo (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    slug TEXT NOT NULL UNIQUE,
                    placa TEXT NOT NULL UNIQUE,
                    marca TEXT NOT NULL,
                    modelo TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    color TEXT NOT NULL,
                    tarifa_dia INTEGER NOT NULL CHECK(tarifa_dia > 0),
                    estado TEXT NOT NULL,
                    imagen_url TEXT NOT NULL,
                    anio INTEGER NOT NULL,
                    transmision TEXT NOT NULL,
                    puestos INTEGER NOT NULL,
                    kilometraje TEXT NOT NULL,
                    combustible TEXT NOT NULL,
                    calificacion REAL NOT NULL,
                    numero_viajes INTEGER NOT NULL DEFAULT 0,
                    fecha_creacion TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS usuario (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    contrasena_hash TEXT NOT NULL,
                    rol TEXT NOT NULL,
                    documento TEXT,
                    telefono TEXT,
                    nivel_acceso TEXT NOT NULL,
                    fecha_creacion TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS perfil_usuario (
                    usuario_id INTEGER PRIMARY KEY,
                    tipo_documento TEXT NOT NULL DEFAULT '',
                    ciudad TEXT NOT NULL DEFAULT '',
                    fecha_actualizacion TEXT NOT NULL,
                    FOREIGN KEY(usuario_id) REFERENCES usuario(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS tarjeta (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    usuario_id INTEGER NOT NULL,
                    titular TEXT NOT NULL,
                    marca TEXT NOT NULL,
                    ultimos_cuatro TEXT NOT NULL
                        CHECK(length(ultimos_cuatro) = 4),
                    mes_vencimiento INTEGER NOT NULL
                        CHECK(mes_vencimiento BETWEEN 1 AND 12),
                    anio_vencimiento INTEGER NOT NULL,
                    principal INTEGER NOT NULL DEFAULT 0
                        CHECK(principal IN (0, 1)),
                    fecha_creacion TEXT NOT NULL,
                    FOREIGN KEY(usuario_id) REFERENCES usuario(id) ON DELETE CASCADE
                );

                CREATE UNIQUE INDEX IF NOT EXISTS idx_tarjeta_usuario_principal
                ON tarjeta(usuario_id) WHERE principal = 1;

                CREATE TABLE IF NOT EXISTS reserva (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cliente_id INTEGER NOT NULL,
                    vehiculo_id INTEGER NOT NULL,
                    fecha_inicio TEXT NOT NULL,
                    fecha_devolucion TEXT NOT NULL,
                    entrega TEXT NOT NULL,
                    estado TEXT NOT NULL,
                    total_estimado INTEGER NOT NULL,
                    fecha_creacion TEXT NOT NULL,
                    FOREIGN KEY(cliente_id) REFERENCES usuario(id),
                    FOREIGN KEY(vehiculo_id) REFERENCES vehiculo(id)
                );

                CREATE TABLE IF NOT EXISTS pago (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    reserva_id INTEGER NOT NULL UNIQUE,
                    valor INTEGER NOT NULL,
                    fecha TEXT NOT NULL,
                    metodo TEXT NOT NULL,
                    estado TEXT NOT NULL,
                    marca_tarjeta TEXT,
                    ultimos_cuatro TEXT,
                    fecha_creacion TEXT NOT NULL,
                    FOREIGN KEY(reserva_id) REFERENCES reserva(id)
                );

                CREATE INDEX IF NOT EXISTS idx_reserva_vehiculo_fechas
                ON reserva(vehiculo_id, fecha_inicio, fecha_devolucion);
                """
            )

            columnas_pago = {
                fila["name"]
                for fila in conexion.execute("PRAGMA table_info(pago)").fetchall()
            }
            if "marca_tarjeta" not in columnas_pago:
                conexion.execute("ALTER TABLE pago ADD COLUMN marca_tarjeta TEXT")
                conexion.execute(
                    """UPDATE pago SET marca_tarjeta = 'Visa'
                    WHERE metodo = 'TARJETA'"""
                )
            if "ultimos_cuatro" not in columnas_pago:
                conexion.execute("ALTER TABLE pago ADD COLUMN ultimos_cuatro TEXT")
                conexion.execute(
                    """UPDATE pago SET ultimos_cuatro = '4242'
                    WHERE metodo = 'TARJETA'"""
                )
