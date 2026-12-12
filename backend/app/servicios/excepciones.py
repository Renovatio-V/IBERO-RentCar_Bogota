class RentCarError(Exception):
    """Error controlado de la aplicación."""


class ValidacionError(RentCarError):
    pass


class DisponibilidadError(RentCarError):
    pass


class AutenticacionError(RentCarError):
    pass


class NoEncontradoError(RentCarError):
    pass


class ConflictoError(RentCarError):
    pass
