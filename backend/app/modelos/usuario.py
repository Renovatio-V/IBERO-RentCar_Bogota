from dataclasses import dataclass, field

from werkzeug.security import check_password_hash, generate_password_hash

from .entidad import Entidad
from .enums import RolUsuario
from ..servicios.excepciones import ValidacionError


@dataclass
class Usuario(Entidad):
    nombre: str = ""
    email: str = ""
    contrasena_hash: str = field(default="", repr=False)
    rol: RolUsuario = RolUsuario.CLIENTE
    documento: str = ""
    telefono: str = ""

    def __post_init__(self) -> None:
        super().__post_init__()
        self.email = self.email.strip().lower()

    def establecer_contrasena(self, contrasena: str) -> None:
        if len(contrasena) < 8:
            raise ValidacionError("La contraseña debe tener al menos 8 caracteres.")
        self.contrasena_hash = generate_password_hash(contrasena)

    def verificar_contrasena(self, contrasena: str) -> bool:
        return bool(self.contrasena_hash) and check_password_hash(
            self.contrasena_hash, contrasena
        )

    def validar(self) -> None:
        if not self.nombre.strip():
            raise ValidacionError("El nombre del usuario es obligatorio.")
        if "@" not in self.email or not self.email:
            raise ValidacionError("El correo electrónico no es válido.")
        if not self.contrasena_hash:
            raise ValidacionError("El usuario debe tener una contraseña segura.")

    @property
    def iniciales(self) -> str:
        return "".join(parte[0] for parte in self.nombre.split()[:2]).upper()

    def to_dict(self) -> dict:
        datos = super().to_dict()
        datos.pop("contrasena_hash", None)
        datos["iniciales"] = self.iniciales
        return datos


@dataclass
class Cliente(Usuario):
    nivel_acceso: str = "ORO"
    rol: RolUsuario = RolUsuario.CLIENTE


@dataclass
class Administrador(Usuario):
    nivel_acceso: str = "TOTAL"
    rol: RolUsuario = RolUsuario.ADMINISTRADOR
