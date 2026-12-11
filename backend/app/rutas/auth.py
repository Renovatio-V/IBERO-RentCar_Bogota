from functools import wraps

from flask import Blueprint, current_app, g, jsonify, request, session

from ..repositorios import ConexionBD, UsuarioRepositorio
from ..servicios import AutenticacionServicio
from ..servicios.excepciones import AutenticacionError

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def login_requerido(vista):
    @wraps(vista)
    def envoltura(*args, **kwargs):
        if not g.usuario:
            return jsonify(error="Debes iniciar sesión para continuar."), 401
        return vista(*args, **kwargs)

    return envoltura


@bp.post("/login")
def login():
    datos = request.get_json(silent=True) or request.form
    servicio = AutenticacionServicio(
        UsuarioRepositorio(ConexionBD(current_app.config["DATABASE"]))
    )
    try:
        usuario = servicio.autenticar(
            datos.get("email", ""), datos.get("contrasena", "")
        )
    except AutenticacionError as error:
        return jsonify(error=str(error)), 401

    session.clear()
    session["usuario_id"] = usuario.id
    session.permanent = bool(datos.get("recordarme", False))
    return jsonify(mensaje="Sesión iniciada", usuario=usuario.to_dict())


@bp.post("/logout")
def logout():
    session.clear()
    return jsonify(mensaje="Sesión cerrada")


@bp.get("/me")
@login_requerido
def usuario_actual():
    return jsonify(usuario=g.usuario.to_dict())
