from flask import Blueprint, current_app, g, jsonify, request

from .auth import login_requerido
from ..repositorios import ConexionBD, PagoRepositorio, TarjetaRepositorio
from ..servicios import TarjetaServicio
from ..servicios.excepciones import (
    ConflictoError,
    NoEncontradoError,
    ValidacionError,
)

bp = Blueprint("billetera", __name__, url_prefix="/api")


def repositorio_tarjetas() -> TarjetaRepositorio:
    return TarjetaRepositorio(ConexionBD(current_app.config["DATABASE"]))


@bp.get("/tarjetas")
@login_requerido
def listar_tarjetas():
    tarjetas = TarjetaServicio(repositorio_tarjetas()).listar(g.usuario.id)
    return jsonify(tarjetas=[tarjeta.to_dict() for tarjeta in tarjetas])


@bp.post("/tarjetas")
@login_requerido
def agregar_tarjeta():
    datos = request.get_json(silent=True)
    try:
        tarjeta = TarjetaServicio(repositorio_tarjetas()).agregar(
            g.usuario.id, datos
        )
    except ValidacionError as error:
        return jsonify(error=str(error)), 400
    except ConflictoError as error:
        return jsonify(error=str(error)), 409

    return jsonify(mensaje="Tarjeta guardada", tarjeta=tarjeta.to_dict()), 201


@bp.delete("/tarjetas/<int:tarjeta_id>")
@login_requerido
def eliminar_tarjeta(tarjeta_id: int):
    try:
        TarjetaServicio(repositorio_tarjetas()).eliminar(g.usuario.id, tarjeta_id)
    except NoEncontradoError as error:
        return jsonify(error=str(error)), 404
    return jsonify(mensaje="Tarjeta eliminada")


@bp.get("/movimientos")
@login_requerido
def listar_movimientos():
    pagos = PagoRepositorio(
        ConexionBD(current_app.config["DATABASE"])
    ).listar_movimientos_por_cliente(g.usuario.id)
    return jsonify(movimientos=pagos)
