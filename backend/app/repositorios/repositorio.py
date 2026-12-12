import sqlite3
from abc import ABC, abstractmethod
from datetime import date, datetime
from typing import Generic, Optional, TypeVar

from .conexion import ConexionBD
from ..modelos import (
    Administrador,
    Cliente,
    EstadoPago,
    EstadoReserva,
    EstadoVehiculo,
    MetodoPago,
    Pago,
    Reserva,
    RolUsuario,
    Tarjeta,
    Usuario,
    Vehiculo,
)
from ..servicios.excepciones import ConflictoError, DisponibilidadError

T = TypeVar("T")


class Repositorio(ABC, Generic[T]):
    tabla = ""

    def __init__(self, conexion: ConexionBD):
        self.conexion = conexion

    @abstractmethod
    def _mapear(self, fila) -> T:
        pass

    def obtener_por_id(self, entidad_id: int) -> Optional[T]:
        with self.conexion.obtener_conexion() as conexion:
            fila = conexion.execute(
                f"SELECT * FROM {self.tabla} WHERE id = ?", (entidad_id,)
            ).fetchone()
        return self._mapear(fila) if fila else None

    def listar(self) -> list[T]:
        with self.conexion.obtener_conexion() as conexion:
            filas = conexion.execute(
                f"SELECT * FROM {self.tabla} ORDER BY id"
            ).fetchall()
        return [self._mapear(fila) for fila in filas]


class VehiculoRepositorio(Repositorio[Vehiculo]):
    tabla = "vehiculo"

    def _mapear(self, fila) -> Vehiculo:
        datos = dict(fila)
        datos["estado"] = EstadoVehiculo(datos["estado"])
        return Vehiculo(**datos)

    def crear(self, vehiculo: Vehiculo) -> Vehiculo:
        vehiculo.validar()
        with self.conexion.obtener_conexion() as conexion:
            cursor = conexion.execute(
                """INSERT INTO vehiculo(
                    slug, placa, marca, modelo, categoria, color, tarifa_dia,
                    estado, imagen_url, anio, transmision, puestos, kilometraje,
                    combustible, calificacion, numero_viajes, fecha_creacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    vehiculo.slug, vehiculo.placa, vehiculo.marca, vehiculo.modelo,
                    vehiculo.categoria, vehiculo.color, vehiculo.tarifa_dia,
                    vehiculo.estado.value, vehiculo.imagen_url, vehiculo.anio,
                    vehiculo.transmision, vehiculo.puestos, vehiculo.kilometraje,
                    vehiculo.combustible, vehiculo.calificacion,
                    vehiculo.numero_viajes, vehiculo.fecha_creacion,
                ),
            )
            vehiculo.id = cursor.lastrowid
        return vehiculo

    def obtener_por_slug(self, slug: str) -> Optional[Vehiculo]:
        with self.conexion.obtener_conexion() as conexion:
            fila = conexion.execute(
                "SELECT * FROM vehiculo WHERE slug = ?", (slug,)
            ).fetchone()
        return self._mapear(fila) if fila else None

    def listar_disponibles(self) -> list[Vehiculo]:
        with self.conexion.obtener_conexion() as conexion:
            filas = conexion.execute(
                "SELECT * FROM vehiculo WHERE estado = ? ORDER BY id",
                (EstadoVehiculo.DISPONIBLE.value,),
            ).fetchall()
        return [self._mapear(fila) for fila in filas]


class UsuarioRepositorio(Repositorio[Usuario]):
    tabla = "usuario"

    def _mapear(self, fila) -> Usuario:
        datos = dict(fila)
        datos["rol"] = RolUsuario(datos["rol"])
        clase = Administrador if datos["rol"] == RolUsuario.ADMINISTRADOR else Cliente
        return clase(**datos)

    def crear(self, usuario: Usuario) -> Usuario:
        usuario.validar()
        with self.conexion.obtener_conexion() as conexion:
            cursor = conexion.execute(
                """INSERT INTO usuario(
                    nombre, email, contrasena_hash, rol, documento, telefono,
                    nivel_acceso, fecha_creacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    usuario.nombre, usuario.email, usuario.contrasena_hash,
                    usuario.rol.value, usuario.documento, usuario.telefono,
                    usuario.nivel_acceso, usuario.fecha_creacion,
                ),
            )
            usuario.id = cursor.lastrowid
        return usuario

    def obtener_por_email(self, email: str) -> Optional[Usuario]:
        with self.conexion.obtener_conexion() as conexion:
            fila = conexion.execute(
                "SELECT * FROM usuario WHERE email = ?", (email.strip().lower(),)
            ).fetchone()
        return self._mapear(fila) if fila else None


class PerfilRepositorio:
    def __init__(self, conexion: ConexionBD):
        self.conexion = conexion

    @staticmethod
    def _consulta_perfil():
        return """SELECT u.nombre, u.email, u.telefono, u.documento,
            COALESCE(p.tipo_documento, '') AS tipo_documento,
            COALESCE(p.ciudad, '') AS ciudad
            FROM usuario u
            LEFT JOIN perfil_usuario p ON p.usuario_id = u.id
            WHERE u.id = ?"""

    def obtener_por_usuario_id(self, usuario_id: int) -> Optional[dict]:
        with self.conexion.obtener_conexion() as conexion:
            fila = conexion.execute(
                self._consulta_perfil(), (usuario_id,)
            ).fetchone()
        return dict(fila) if fila else None

    def inicializar_si_no_existe(
        self, usuario_id: int, tipo_documento: str = "", ciudad: str = ""
    ) -> None:
        with self.conexion.obtener_conexion() as conexion:
            conexion.execute(
                """INSERT OR IGNORE INTO perfil_usuario(
                    usuario_id, tipo_documento, ciudad, fecha_actualizacion
                ) VALUES (?, ?, ?, ?)""",
                (
                    usuario_id, tipo_documento, ciudad,
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )

    def actualizar(self, usuario_id: int, datos: dict) -> Optional[dict]:
        try:
            with self.conexion.obtener_conexion() as conexion:
                cursor = conexion.execute(
                    """UPDATE usuario
                    SET nombre = ?, email = ?, documento = ?, telefono = ?
                    WHERE id = ?""",
                    (
                        datos["nombre"], datos["email"], datos["documento"],
                        datos["telefono"], usuario_id,
                    ),
                )
                if cursor.rowcount == 0:
                    return None

                conexion.execute(
                    """INSERT INTO perfil_usuario(
                        usuario_id, tipo_documento, ciudad, fecha_actualizacion
                    ) VALUES (?, ?, ?, ?)
                    ON CONFLICT(usuario_id) DO UPDATE SET
                        tipo_documento = excluded.tipo_documento,
                        ciudad = excluded.ciudad,
                        fecha_actualizacion = excluded.fecha_actualizacion""",
                    (
                        usuario_id, datos["tipo_documento"], datos["ciudad"],
                        datetime.now().isoformat(timespec="seconds"),
                    ),
                )
                fila = conexion.execute(
                    self._consulta_perfil(), (usuario_id,)
                ).fetchone()
        except sqlite3.IntegrityError as error:
            raise ConflictoError(
                "Ese correo electrónico ya está asociado a otra cuenta."
            ) from error
        return dict(fila) if fila else None


class ReservaRepositorio(Repositorio[Reserva]):
    tabla = "reserva"
    ESTADOS_ACTIVOS = (
        EstadoReserva.PENDIENTE.value,
        EstadoReserva.CONFIRMADA.value,
        EstadoReserva.EN_CURSO.value,
    )

    def _mapear(self, fila) -> Reserva:
        datos = dict(fila)
        datos["fecha_inicio"] = date.fromisoformat(datos["fecha_inicio"])
        datos["fecha_devolucion"] = date.fromisoformat(datos["fecha_devolucion"])
        datos["estado"] = EstadoReserva(datos["estado"])
        return Reserva(**datos)

    def crear(self, reserva: Reserva) -> Reserva:
        reserva.validar()
        with self.conexion.obtener_conexion() as conexion:
            conexion.execute("BEGIN IMMEDIATE")
            traslape = conexion.execute(
                """SELECT COUNT(*) AS total FROM reserva
                WHERE vehiculo_id = ?
                  AND estado IN (?, ?, ?)
                  AND fecha_inicio < ?
                  AND fecha_devolucion > ?""",
                (
                    reserva.vehiculo_id, *self.ESTADOS_ACTIVOS,
                    reserva.fecha_devolucion.isoformat(),
                    reserva.fecha_inicio.isoformat(),
                ),
            ).fetchone()["total"]
            if traslape:
                raise DisponibilidadError(
                    "El vehículo ya está reservado para esas fechas. Elige otras fechas."
                )
            reserva_cliente_traslapada = conexion.execute(
                """SELECT 1 FROM reserva
                WHERE cliente_id = ?
                  AND estado IN (?, ?, ?)
                  AND fecha_inicio < ?
                  AND fecha_devolucion > ?
                LIMIT 1""",
                (
                    reserva.cliente_id, *self.ESTADOS_ACTIVOS,
                    reserva.fecha_devolucion.isoformat(),
                    reserva.fecha_inicio.isoformat(),
                ),
            ).fetchone()
            if reserva_cliente_traslapada:
                raise DisponibilidadError(
                    "Ya tienes una reserva activa que se cruza con esas fechas. "
                    "Elige un periodo futuro que no se cruce."
                )
            cursor = conexion.execute(
                """INSERT INTO reserva(
                    cliente_id, vehiculo_id, fecha_inicio, fecha_devolucion,
                    entrega, estado, total_estimado, fecha_creacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    reserva.cliente_id, reserva.vehiculo_id,
                    reserva.fecha_inicio.isoformat(),
                    reserva.fecha_devolucion.isoformat(), reserva.entrega,
                    reserva.estado.value, reserva.total_estimado,
                    reserva.fecha_creacion,
                ),
            )
            reserva.id = cursor.lastrowid
        return reserva

    def listar_por_cliente(self, cliente_id: int) -> list[Reserva]:
        with self.conexion.obtener_conexion() as conexion:
            filas = conexion.execute(
                """SELECT * FROM reserva WHERE cliente_id = ?
                ORDER BY fecha_inicio DESC, id DESC""",
                (cliente_id,),
            ).fetchall()
        return [self._mapear(fila) for fila in filas]

    def activar_confirmadas_vigentes(
        self, cliente_id: int, fecha_actual: date
    ) -> None:
        fecha = fecha_actual.isoformat()
        with self.conexion.obtener_conexion() as conexion:
            conexion.execute(
                """UPDATE reserva SET estado = ?
                WHERE cliente_id = ?
                  AND estado = ?
                  AND fecha_inicio <= ?
                  AND fecha_devolucion > ?""",
                (
                    EstadoReserva.EN_CURSO.value,
                    cliente_id,
                    EstadoReserva.CONFIRMADA.value,
                    fecha,
                    fecha,
                ),
            )

    def finalizar_en_curso(
        self, reserva_id: int, cliente_id: int
    ) -> Optional[Reserva]:
        with self.conexion.obtener_conexion() as conexion:
            cursor = conexion.execute(
                """UPDATE reserva SET estado = ?
                WHERE id = ? AND cliente_id = ? AND estado = ?""",
                (
                    EstadoReserva.COMPLETADA.value, reserva_id, cliente_id,
                    EstadoReserva.EN_CURSO.value,
                ),
            )
            if cursor.rowcount == 0:
                return None
            fila = conexion.execute(
                "SELECT * FROM reserva WHERE id = ?", (reserva_id,)
            ).fetchone()
        return self._mapear(fila) if fila else None

    def cancelar_proxima(
        self, reserva_id: int, cliente_id: int
    ) -> Optional[Reserva]:
        with self.conexion.obtener_conexion() as conexion:
            cursor = conexion.execute(
                """UPDATE reserva SET estado = ?
                WHERE id = ? AND cliente_id = ? AND estado IN (?, ?)""",
                (
                    EstadoReserva.CANCELADA.value, reserva_id, cliente_id,
                    EstadoReserva.PENDIENTE.value,
                    EstadoReserva.CONFIRMADA.value,
                ),
            )
            if cursor.rowcount == 0:
                return None
            fila = conexion.execute(
                "SELECT * FROM reserva WHERE id = ?", (reserva_id,)
            ).fetchone()
        return self._mapear(fila) if fila else None


class PagoRepositorio(Repositorio[Pago]):
    tabla = "pago"

    def _mapear(self, fila) -> Pago:
        datos = dict(fila)
        datos["fecha"] = datetime.fromisoformat(datos["fecha"])
        datos["metodo"] = MetodoPago(datos["metodo"])
        datos["estado"] = EstadoPago(datos["estado"])
        return Pago(**datos)

    def crear(self, pago: Pago) -> Pago:
        pago.validar()
        with self.conexion.obtener_conexion() as conexion:
            cursor = conexion.execute(
                """INSERT INTO pago(
                    reserva_id, valor, fecha, metodo, estado, marca_tarjeta,
                    ultimos_cuatro, fecha_creacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    pago.reserva_id, pago.valor, pago.fecha.isoformat(),
                    pago.metodo.value, pago.estado.value, pago.marca_tarjeta,
                    pago.ultimos_cuatro, pago.fecha_creacion,
                ),
            )
            pago.id = cursor.lastrowid
        return pago

    def listar_movimientos_por_cliente(self, cliente_id: int) -> list[dict]:
        with self.conexion.obtener_conexion() as conexion:
            filas = conexion.execute(
                """SELECT p.id, p.reserva_id, p.valor, p.fecha, p.metodo,
                    p.estado, COALESCE(p.marca_tarjeta, '') AS marca_tarjeta,
                    COALESCE(p.ultimos_cuatro, '') AS ultimos_cuatro,
                    v.marca AS vehiculo_marca, v.modelo AS vehiculo_modelo
                    FROM pago p
                    JOIN reserva r ON r.id = p.reserva_id
                    JOIN vehiculo v ON v.id = r.vehiculo_id
                    WHERE r.cliente_id = ?
                    ORDER BY p.fecha DESC, p.id DESC""",
                (cliente_id,),
            ).fetchall()
        return [
            {
                **dict(fila),
                "valor": int(fila["valor"]),
            }
            for fila in filas
        ]


class TarjetaRepositorio:
    MAXIMO_POR_USUARIO = 3

    def __init__(self, conexion: ConexionBD):
        self.conexion = conexion

    @staticmethod
    def _mapear(fila) -> Tarjeta:
        datos = dict(fila)
        datos["principal"] = bool(datos["principal"])
        return Tarjeta(**datos)

    def listar_por_usuario(self, usuario_id: int) -> list[Tarjeta]:
        with self.conexion.obtener_conexion() as conexion:
            filas = conexion.execute(
                """SELECT * FROM tarjeta WHERE usuario_id = ?
                ORDER BY principal DESC, id""",
                (usuario_id,),
            ).fetchall()
        return [self._mapear(fila) for fila in filas]

    def crear(self, tarjeta: Tarjeta) -> Tarjeta:
        tarjeta.validar()
        with self.conexion.obtener_conexion() as conexion:
            conexion.execute("BEGIN IMMEDIATE")
            cantidad = conexion.execute(
                "SELECT COUNT(*) AS total FROM tarjeta WHERE usuario_id = ?",
                (tarjeta.usuario_id,),
            ).fetchone()["total"]
            if cantidad >= self.MAXIMO_POR_USUARIO:
                raise ConflictoError(
                    "Cada usuario puede guardar un máximo de tres tarjetas."
                )

            tarjeta.principal = cantidad == 0
            cursor = conexion.execute(
                """INSERT INTO tarjeta(
                    usuario_id, titular, marca, ultimos_cuatro,
                    mes_vencimiento, anio_vencimiento, principal, fecha_creacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    tarjeta.usuario_id, tarjeta.titular, tarjeta.marca,
                    tarjeta.ultimos_cuatro, tarjeta.mes_vencimiento,
                    tarjeta.anio_vencimiento, int(tarjeta.principal),
                    tarjeta.fecha_creacion,
                ),
            )
            tarjeta.id = cursor.lastrowid
        return tarjeta

    def eliminar(self, usuario_id: int, tarjeta_id: int) -> bool:
        with self.conexion.obtener_conexion() as conexion:
            conexion.execute("BEGIN IMMEDIATE")
            fila = conexion.execute(
                """SELECT principal FROM tarjeta
                WHERE id = ? AND usuario_id = ?""",
                (tarjeta_id, usuario_id),
            ).fetchone()
            if not fila:
                return False

            conexion.execute(
                "DELETE FROM tarjeta WHERE id = ? AND usuario_id = ?",
                (tarjeta_id, usuario_id),
            )
            if fila["principal"]:
                conexion.execute(
                    """UPDATE tarjeta SET principal = 1
                    WHERE id = (
                        SELECT id FROM tarjeta WHERE usuario_id = ?
                        ORDER BY id LIMIT 1
                    )""",
                    (usuario_id,),
                )
        return True
