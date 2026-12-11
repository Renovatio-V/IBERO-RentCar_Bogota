from abc import ABC, abstractmethod
from dataclasses import dataclass, fields
from datetime import datetime
from enum import Enum
from typing import Any, Optional


@dataclass(kw_only=True)
class Entidad(ABC):
    """Base común de las entidades persistentes del dominio."""

    id: Optional[int] = None
    fecha_creacion: str = ""

    def __post_init__(self) -> None:
        if not self.fecha_creacion:
            self.fecha_creacion = datetime.now().isoformat(timespec="seconds")

    @abstractmethod
    def validar(self) -> None:
        """Valida las reglas propias de la entidad."""

    def to_dict(self) -> dict[str, Any]:
        resultado: dict[str, Any] = {}
        for campo in fields(self):
            valor = getattr(self, campo.name)
            if isinstance(valor, Enum):
                valor = valor.value
            elif hasattr(valor, "isoformat"):
                valor = valor.isoformat()
            resultado[campo.name] = valor
        return resultado
