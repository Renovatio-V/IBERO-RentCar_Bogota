from dataclasses import dataclass, field
from datetime import datetime

from .entidad import Entidad
from .enums import EstadoPago, MetodoPago
from ..servicios.excepciones import ValidacionError


@dataclass
class Pago(Entidad):
    reserva_id: int = 0
    valor: int = 0
    fecha: datetime = field(default_factory=datetime.now)
    metodo: MetodoPago = MetodoPago.TARJETA
    estado: EstadoPago = EstadoPago.PENDIENTE
    marca_tarjeta: str = ""
    ultimos_cuatro: str = ""

    def validar(self) -> None:
        if self.reserva_id <= 0:
            raise ValidacionError("El pago debe estar asociado a una reserva.")
        if self.valor <= 0:
            raise ValidacionError("El valor del pago debe ser mayor que cero.")

    def aprobar(self) -> None:
        self.estado = EstadoPago.APROBADO
