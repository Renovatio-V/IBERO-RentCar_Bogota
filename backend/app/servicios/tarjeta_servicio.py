import re

from ..modelos import Tarjeta
from ..repositorios import TarjetaRepositorio
from .excepciones import NoEncontradoError, ValidacionError


class TarjetaServicio:
    CAMPOS_SENSIBLES = {
        "numero",
        "numero_completo",
        "numero_tarjeta",
        "pan",
        "card_number",
        "card-number",
        "cardnumber",
        "cvv",
        "cvc",
        "security_code",
        "codigo_seguridad",
    }
    MARCAS = {
        "Visa",
        "Mastercard",
        "American Express",
        "Discover",
        "Diners Club",
    }

    def __init__(self, tarjetas: TarjetaRepositorio):
        self.tarjetas = tarjetas

    def listar(self, usuario_id: int) -> list[Tarjeta]:
        return self.tarjetas.listar_por_usuario(usuario_id)

    def agregar(self, usuario_id: int, datos: dict) -> Tarjeta:
        if not isinstance(datos, dict):
            raise ValidacionError("Debes enviar los datos de la tarjeta en formato JSON.")
        if any(
            str(campo).casefold() in self.CAMPOS_SENSIBLES
            for campo in datos
        ):
            raise ValidacionError(
                "No envíes el número completo ni el código de seguridad de la tarjeta."
            )

        titular = datos.get("titular")
        if not isinstance(titular, str) or not titular.strip():
            raise ValidacionError("El nombre del titular es obligatorio.")
        if len(titular.strip()) > 100:
            raise ValidacionError("El nombre del titular no puede superar 100 caracteres.")

        marca = datos.get("marca")
        if not isinstance(marca, str):
            raise ValidacionError("Selecciona una marca de tarjeta válida.")
        marca = next(
            (opcion for opcion in self.MARCAS if opcion.casefold() == marca.strip().casefold()),
            None,
        )
        if marca is None:
            raise ValidacionError("La marca de tarjeta no es válida.")

        ultimos_cuatro = datos.get("ultimos_cuatro")
        if (
            not isinstance(ultimos_cuatro, str)
            or not re.fullmatch(r"[0-9]{4}", ultimos_cuatro)
        ):
            raise ValidacionError("Solo se pueden guardar los últimos cuatro dígitos.")

        mes = self._entero(datos.get("mes_vencimiento"), "mes_vencimiento")
        anio = self._entero(datos.get("anio_vencimiento"), "anio_vencimiento")
        tarjeta = Tarjeta(
            usuario_id=usuario_id,
            titular=titular.strip().upper(),
            marca=marca,
            ultimos_cuatro=ultimos_cuatro,
            mes_vencimiento=mes,
            anio_vencimiento=anio,
        )
        tarjeta.validar()
        return self.tarjetas.crear(tarjeta)

    def eliminar(self, usuario_id: int, tarjeta_id: int) -> None:
        if not self.tarjetas.eliminar(usuario_id, tarjeta_id):
            raise NoEncontradoError("No se encontró esa tarjeta en tu cuenta.")

    @staticmethod
    def _entero(valor, campo: str) -> int:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValidacionError(f"El campo {campo} debe ser un número entero.")
        return valor
