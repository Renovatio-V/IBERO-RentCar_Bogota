import re
from dataclasses import dataclass
from datetime import date

from .entidad import Entidad
from ..servicios.excepciones import ValidacionError


@dataclass
class Tarjeta(Entidad):
    usuario_id: int = 0
    titular: str = ""
    marca: str = ""
    ultimos_cuatro: str = ""
    mes_vencimiento: int = 0
    anio_vencimiento: int = 0
    principal: bool = False

    def validar(self) -> None:
        if self.usuario_id <= 0:
            raise ValidacionError("La tarjeta debe estar asociada a un usuario.")
        if not self.titular.strip():
            raise ValidacionError("El nombre del titular es obligatorio.")
        if self.marca not in {
            "Visa", "Mastercard", "American Express", "Discover", "Diners Club",
        }:
            raise ValidacionError("La marca de tarjeta no es válida.")
        if not re.fullmatch(r"[0-9]{4}", self.ultimos_cuatro):
            raise ValidacionError("Solo se pueden guardar los últimos cuatro dígitos.")
        if not 1 <= self.mes_vencimiento <= 12:
            raise ValidacionError("El mes de vencimiento no es válido.")
        hoy = date.today()
        if (self.anio_vencimiento, self.mes_vencimiento) < (hoy.year, hoy.month):
            raise ValidacionError("La tarjeta está vencida.")
