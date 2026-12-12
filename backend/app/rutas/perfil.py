from flask import Blueprint, current_app, g, jsonify, request

from .auth import login_requerido
from ..repositorios import ConexionBD, PerfilRepositorio
from ..servicios import PerfilServicio
from ..servicios.excepciones import (
    ConflictoError,
    NoEncontradoError,
    ValidacionError,
)

bp = Blueprint("perfil", __name__, url_prefix="/api/perfil")


def servicio_perfil() -> PerfilServicio:
    conexion = ConexionBD(current_app.config["DATABASE"])
    return PerfilServicio(PerfilRepositorio(conexion))


@bp.get("")
@login_requerido
def obtener_perfil():
    try:
        perfil = servicio_perfil().obtener(g.usuario.id)
    except NoEncontradoError as error:
        return jsonify(error=str(error)), 404
    return jsonify(perfil=perfil)


@bp.put("")
@login_requerido
def actualizar_perfil():
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify(error="Debes enviar los datos del perfil en formato JSON."), 400

    try:
        perfil = servicio_perfil().actualizar(g.usuario.id, datos)
    except ValidacionError as error:
        return jsonify(error=str(error)), 400
    except ConflictoError as error:
        return jsonify(error=str(error)), 409
    except NoEncontradoError as error:
        return jsonify(error=str(error)), 404

    return jsonify(mensaje="Perfil actualizado", perfil=perfil)
