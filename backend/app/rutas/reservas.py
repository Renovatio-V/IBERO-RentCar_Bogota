from flask import Blueprint, current_app, g, jsonify, request

from .auth import login_requerido
from ..repositorios import (
    ConexionBD,
    ReservaRepositorio,
    UsuarioRepositorio,
    VehiculoRepositorio,
)
from ..servicios import ReservaServicio
from ..servicios.excepciones import (
    DisponibilidadError,
    NoEncontradoError,
    ValidacionError,
)

bp = Blueprint("reservas", __name__, url_prefix="/api/reservas")


def servicio_reservas() -> ReservaServicio:
    conexion = ConexionBD(current_app.config["DATABASE"])
    return ReservaServicio(
        ReservaRepositorio(conexion), VehiculoRepositorio(conexion),
        UsuarioRepositorio(conexion),
    )


def serializar(reserva):
    resultado = reserva.to_dict()
    resultado["codigo"] = f"RC-{reserva.id:04d}"
    return resultado


@bp.get("")
@login_requerido
def listar_reservas():
    reservas = servicio_reservas().listar_por_cliente(g.usuario.id)
    return jsonify(reservas=[serializar(reserva) for reserva in reservas])


@bp.post("")
@login_requerido
def crear_reserva():
    datos = request.get_json(silent=True) or {}
    try:
        vehiculo_id = int(datos.get("vehiculo_id", 0))
    except (TypeError, ValueError):
        return jsonify(error="El vehículo indicado no es válido."), 400

    try:
        reserva = servicio_reservas().crear(
            cliente_id=g.usuario.id,
            vehiculo_id=vehiculo_id,
            fecha_inicio=datos.get("fecha_inicio"),
            fecha_devolucion=datos.get("fecha_devolucion"),
            entrega=datos.get("entrega", "DOMICILIO"),
        )
    except DisponibilidadError as error:
        return jsonify(error=str(error)), 409
    except ValidacionError as error:
        return jsonify(error=str(error)), 400
    except NoEncontradoError as error:
        return jsonify(error=str(error)), 404

    return jsonify(mensaje="Reserva confirmada", reserva=serializar(reserva)), 201
