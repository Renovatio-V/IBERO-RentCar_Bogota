__all__ = [
    "AutenticacionServicio", "CatalogoServicio", "PerfilServicio",
    "ReservaServicio", "TarjetaServicio",
]


def __getattr__(nombre):
    """Importación diferida para evitar ciclos con las entidades del dominio."""
    if nombre == "AutenticacionServicio":
        from .autenticacion_servicio import AutenticacionServicio
        return AutenticacionServicio
    if nombre == "CatalogoServicio":
        from .catalogo_servicio import CatalogoServicio
        return CatalogoServicio
    if nombre == "PerfilServicio":
        from .perfil_servicio import PerfilServicio
        return PerfilServicio
    if nombre == "ReservaServicio":
        from .reserva_servicio import ReservaServicio
        return ReservaServicio
    if nombre == "TarjetaServicio":
        from .tarjeta_servicio import TarjetaServicio
        return TarjetaServicio
    raise AttributeError(nombre)
