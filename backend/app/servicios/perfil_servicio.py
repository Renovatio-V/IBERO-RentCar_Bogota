import re

from ..repositorios import PerfilRepositorio
from .excepciones import NoEncontradoError, ValidacionError


class PerfilServicio:
    TIPOS_DOCUMENTO = {"CC", "CE", "PASAPORTE"}
    LONGITUDES_MAXIMAS = {
        "nombre": 120,
        "email": 254,
        "telefono": 30,
        "documento": 32,
        "ciudad": 100,
    }

    def __init__(self, perfiles: PerfilRepositorio):
        self.perfiles = perfiles

    def obtener(self, usuario_id: int) -> dict:
        perfil = self.perfiles.obtener_por_usuario_id(usuario_id)
        if perfil is None:
            raise NoEncontradoError("No se encontró el usuario.")
        return perfil

    def actualizar(self, usuario_id: int, datos: dict) -> dict:
        if not isinstance(datos, dict):
            raise ValidacionError("Debes enviar los datos del perfil en formato JSON.")

        perfil = {}
        for campo, longitud_maxima in self.LONGITUDES_MAXIMAS.items():
            valor = datos.get(campo)
            if not isinstance(valor, str):
                raise ValidacionError(f"El campo {campo} es obligatorio.")
            valor = valor.strip()
            if not valor:
                raise ValidacionError(f"El campo {campo} es obligatorio.")
            if len(valor) > longitud_maxima:
                raise ValidacionError(
                    f"El campo {campo} supera el máximo de {longitud_maxima} caracteres."
                )
            perfil[campo] = valor

        perfil["email"] = perfil["email"].lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", perfil["email"]):
            raise ValidacionError("El correo electrónico no es válido.")

        tipo_documento = datos.get("tipo_documento")
        if (
            not isinstance(tipo_documento, str)
            or tipo_documento not in self.TIPOS_DOCUMENTO
        ):
            raise ValidacionError("Selecciona un tipo de documento válido.")
        perfil["tipo_documento"] = tipo_documento

        actualizado = self.perfiles.actualizar(usuario_id, perfil)
        if actualizado is None:
            raise NoEncontradoError("No se encontró el usuario.")
        return actualizado
