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
    Usuario,
    Vehiculo,
)
from ..servicios.excepciones import DisponibilidadError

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
                    reserva_id, valor, fecha, metodo, estado, fecha_creacion
                ) VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    pago.reserva_id, pago.valor, pago.fecha.isoformat(),
                    pago.metodo.value, pago.estado.value, pago.fecha_creacion,
                ),
            )
            pago.id = cursor.lastrowid
        return pago
