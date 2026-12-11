from datetime import date

from ..modelos import EstadoReserva, Reserva, RolUsuario
from ..repositorios import ReservaRepositorio, UsuarioRepositorio, VehiculoRepositorio
from .excepciones import NoEncontradoError, ValidacionError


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
        return self.reservas.listar_por_cliente(cliente_id)
