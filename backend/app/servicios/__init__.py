__all__ = ["AutenticacionServicio", "CatalogoServicio", "ReservaServicio"]


def __getattr__(nombre):
    """Importación diferida para evitar ciclos con las entidades del dominio."""
    if nombre == "AutenticacionServicio":
        from .autenticacion_servicio import AutenticacionServicio
        return AutenticacionServicio
    if nombre == "CatalogoServicio":
        from .catalogo_servicio import CatalogoServicio
        return CatalogoServicio
    if nombre == "ReservaServicio":
        from .reserva_servicio import ReservaServicio
        return ReservaServicio
    raise AttributeError(nombre)
