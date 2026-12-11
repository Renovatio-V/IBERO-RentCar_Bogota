from dataclasses import dataclass, field
from datetime import date, timedelta

from .entidad import Entidad
from .enums import EstadoReserva
from .vehiculo import Vehiculo
from ..servicios.excepciones import ValidacionError


@dataclass
class Reserva(Entidad):
    TARIFA_SERVICIO = 0.08
    COSTO_DOMICILIO = 25000

    cliente_id: int = 0
    vehiculo_id: int = 0
    fecha_inicio: date = field(default_factory=date.today)
    fecha_devolucion: date = field(default_factory=lambda: date.today() + timedelta(days=1))
    entrega: str = "DOMICILIO"
    estado: EstadoReserva = EstadoReserva.CONFIRMADA
    total_estimado: int = 0

    @property
    def dias(self) -> int:
        return (self.fecha_devolucion - self.fecha_inicio).days

    def calcular_total(self, vehiculo: Vehiculo) -> int:
        if self.dias <= 0:
            raise ValidacionError("La devolución debe ser posterior a la recogida.")
        base = vehiculo.tarifa_dia * self.dias
        servicio = round(base * self.TARIFA_SERVICIO)
        entrega = self.COSTO_DOMICILIO if self.entrega == "DOMICILIO" else 0
        self.total_estimado = base + servicio + entrega
        return self.total_estimado

    def validar(self) -> None:
        if self.cliente_id <= 0 or self.vehiculo_id <= 0:
            raise ValidacionError("La reserva necesita un cliente y un vehículo.")
        if self.dias <= 0:
            raise ValidacionError("La devolución debe ser posterior a la recogida.")
        if self.entrega not in {"DOMICILIO", "SEDE"}:
            raise ValidacionError("El tipo de entrega no es válido.")
        if self.total_estimado < 0:
            raise ValidacionError("El total de la reserva no puede ser negativo.")
