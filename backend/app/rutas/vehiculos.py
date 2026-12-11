from flask import Blueprint, current_app, jsonify

from ..repositorios import ConexionBD, VehiculoRepositorio
from ..servicios import CatalogoServicio
from ..servicios.excepciones import NoEncontradoError

bp = Blueprint("vehiculos", __name__, url_prefix="/api/vehiculos")


def catalogo() -> CatalogoServicio:
    return CatalogoServicio(
        VehiculoRepositorio(ConexionBD(current_app.config["DATABASE"]))
    )


@bp.get("")
def listar_vehiculos():
    vehiculos = catalogo().listar_disponibles()
    return jsonify(vehiculos=[vehiculo.to_dict() for vehiculo in vehiculos])


@bp.get("/<int:vehiculo_id>")
def obtener_vehiculo(vehiculo_id: int):
    try:
        vehiculo = catalogo().obtener(vehiculo_id)
    except NoEncontradoError as error:
        return jsonify(error=str(error)), 404
    return jsonify(vehiculo=vehiculo.to_dict())
