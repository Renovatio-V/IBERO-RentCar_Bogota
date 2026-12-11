from dataclasses import dataclass

from .entidad import Entidad
from .enums import EstadoVehiculo
from ..servicios.excepciones import ValidacionError


@dataclass
class Vehiculo(Entidad):
    slug: str = ""
    placa: str = ""
    marca: str = ""
    modelo: str = ""
    categoria: str = ""
    color: str = ""
    tarifa_dia: int = 0
    estado: EstadoVehiculo = EstadoVehiculo.DISPONIBLE
    imagen_url: str = ""
    anio: int = 2024
    transmision: str = "Automático"
    puestos: int = 5
    kilometraje: str = "200 km/día"
    combustible: str = "Gasolina"
    calificacion: float = 5.0
    numero_viajes: int = 0

    @property
    def nombre(self) -> str:
        return f"{self.marca} {self.modelo}".strip()

    @property
    def disponible(self) -> bool:
        return self.estado == EstadoVehiculo.DISPONIBLE

    def validar(self) -> None:
        if not all((self.slug, self.placa, self.marca, self.modelo)):
            raise ValidacionError("El vehículo debe tener slug, placa, marca y modelo.")
        if self.tarifa_dia <= 0:
            raise ValidacionError("La tarifa diaria debe ser mayor que cero.")
        if not 1 <= self.puestos <= 9:
            raise ValidacionError("El número de puestos no es válido.")
        if not 0 <= self.calificacion <= 5:
            raise ValidacionError("La calificación debe estar entre 0 y 5.")

    def to_dict(self) -> dict:
        datos = super().to_dict()
        datos["nombre"] = self.nombre
        return datos
