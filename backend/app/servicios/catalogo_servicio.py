from ..modelos import Vehiculo
from ..repositorios import VehiculoRepositorio
from .excepciones import NoEncontradoError


class CatalogoServicio:
    def __init__(self, vehiculos: VehiculoRepositorio):
        self.vehiculos = vehiculos

    def listar_disponibles(self) -> list[Vehiculo]:
        return self.vehiculos.listar_disponibles()

    def obtener(self, vehiculo_id: int) -> Vehiculo:
        vehiculo = self.vehiculos.obtener_por_id(vehiculo_id)
        if not vehiculo:
            raise NoEncontradoError("El vehículo solicitado no existe.")
        return vehiculo
