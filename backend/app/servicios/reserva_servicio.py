from datetime import date

from ..modelos import EstadoReserva, Reserva, RolUsuario
from ..repositorios import ReservaRepositorio, UsuarioRepositorio, VehiculoRepositorio
from .excepciones import ConflictoError, NoEncontradoError, ValidacionError


class ReservaServicio:
    def __init__(
        self,
        reservas: ReservaRepositorio,
        vehiculos: VehiculoRepositorio,
        usuarios: UsuarioRepositorio,
    ):
        self.reservas = reservas
        self.vehiculos = vehiculos
        self.usuarios = usuarios

    @staticmethod
    def _fecha(valor, etiqueta: str) -> date:
        if isinstance(valor, date):
            return valor
        try:
            return date.fromisoformat(str(valor))
        except ValueError as error:
            raise ValidacionError(f"La {etiqueta} no tiene un formato válido.") from error

    def crear(
        self,
        cliente_id: int,
        vehiculo_id: int,
        fecha_inicio,
        fecha_devolucion,
        entrega: str = "DOMICILIO",
    ) -> Reserva:
        inicio = self._fecha(fecha_inicio, "fecha de recogida")
        fin = self._fecha(fecha_devolucion, "fecha de devolución")
        if inicio < date.today():
            raise ValidacionError("La fecha de recogida no puede estar en el pasado.")
        if fin <= inicio:
            raise ValidacionError("La devolución debe ser posterior a la recogida.")
        if entrega not in {"DOMICILIO", "SEDE"}:
            raise ValidacionError("El tipo de entrega no es válido.")

        cliente = self.usuarios.obtener_por_id(cliente_id)
        if not cliente or cliente.rol != RolUsuario.CLIENTE:
            raise NoEncontradoError("El cliente no existe o no puede crear reservas.")
        vehiculo = self.vehiculos.obtener_por_id(vehiculo_id)
        if not vehiculo or not vehiculo.disponible:
            raise NoEncontradoError("El vehículo no está disponible para reservar.")

        reserva = Reserva(
            cliente_id=cliente_id, vehiculo_id=vehiculo_id,
            fecha_inicio=inicio, fecha_devolucion=fin,
            entrega=entrega, estado=EstadoReserva.CONFIRMADA,
        )
        reserva.calcular_total(vehiculo)
        return self.reservas.crear(reserva)

    def listar_por_cliente(self, cliente_id: int) -> list[Reserva]:
        self.reservas.activar_confirmadas_vigentes(cliente_id, date.today())
        return self.reservas.listar_por_cliente(cliente_id)

    def finalizar(self, cliente_id: int, reserva_id: int) -> Reserva:
        reserva = self.reservas.obtener_por_id(reserva_id)
        if not reserva or reserva.cliente_id != cliente_id:
            raise NoEncontradoError("No se encontró la reserva.")
        if reserva.estado != EstadoReserva.EN_CURSO:
            raise ConflictoError("Solo puedes finalizar un alquiler que está en curso.")

        finalizada = self.reservas.finalizar_en_curso(reserva_id, cliente_id)
        if not finalizada:
            raise ConflictoError("El alquiler ya no está en curso.")
        return finalizada

    def cancelar(self, cliente_id: int, reserva_id: int) -> Reserva:
        reserva = self.reservas.obtener_por_id(reserva_id)
        if not reserva or reserva.cliente_id != cliente_id:
            raise NoEncontradoError("No se encontró la reserva.")
        if reserva.estado not in {
            EstadoReserva.PENDIENTE,
            EstadoReserva.CONFIRMADA,
        }:
            raise ConflictoError(
                "Solo puedes cancelar una reserva pendiente o confirmada."
            )

        cancelada = self.reservas.cancelar_proxima(reserva_id, cliente_id)
        if not cancelada:
            raise ConflictoError("La reserva ya no se puede cancelar.")
        return cancelada
