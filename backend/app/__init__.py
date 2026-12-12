import os
from datetime import timedelta
from pathlib import Path

from flask import Flask, g, jsonify, request, session

from .repositorios import ConexionBD, UsuarioRepositorio
from .repositorios.datos_semilla import cargar_datos_ejemplo


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__, static_folder=None)
    raiz = Path(app.root_path).parent
    app.config.from_mapping(
        SECRET_KEY=os.environ.get(
            "RENTCAR_SECRET_KEY", "rentcar-desarrollo-local-cambiar-en-produccion"
        ),
        DATABASE=str(raiz / "datos" / "rentcar.db"),
        PERMANENT_SESSION_LIFETIME=timedelta(days=7),
        SESSION_COOKIE_SAMESITE="Lax",
        CORS_ORIGINS=[
            "http://localhost:5199", "http://127.0.0.1:5199",
            "http://localhost:5500", "http://127.0.0.1:5500",
            "http://localhost:7100", "http://127.0.0.1:7100",
        ],
    )
    if config:
        app.config.update(config)

    conexion = ConexionBD(app.config["DATABASE"])
    conexion.inicializar()
    if app.config.get("CARGAR_DATOS_EJEMPLO", True):
        cargar_datos_ejemplo(conexion)

    from .rutas.auth import bp as auth_bp
    from .rutas.billetera import bp as billetera_bp
    from .rutas.perfil import bp as perfil_bp
    from .rutas.reservas import bp as reservas_bp
    from .rutas.vehiculos import bp as vehiculos_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(billetera_bp)
    app.register_blueprint(perfil_bp)
    app.register_blueprint(vehiculos_bp)
    app.register_blueprint(reservas_bp)

    @app.before_request
    def cargar_usuario():
        g.usuario = None
        usuario_id = session.get("usuario_id")
        if usuario_id:
            g.usuario = UsuarioRepositorio(
                ConexionBD(app.config["DATABASE"])
            ).obtener_por_id(usuario_id)
            if not g.usuario:
                session.clear()

    @app.after_request
    def permitir_front_local(respuesta):
        origen = request.headers.get("Origin")
        if origen in app.config["CORS_ORIGINS"]:
            respuesta.headers["Access-Control-Allow-Origin"] = origen
            respuesta.headers["Access-Control-Allow-Credentials"] = "true"
            respuesta.headers["Access-Control-Allow-Methods"] = (
                "GET, POST, PUT, DELETE, OPTIONS"
            )
            respuesta.headers["Access-Control-Allow-Headers"] = "Content-Type"
            respuesta.headers.add("Vary", "Origin")
        return respuesta

    @app.get("/")
    def informacion():
        return jsonify(
            nombre="RENTCAR API", version="1.0",
            estado="activa", documentacion="/api/estado",
        )

    @app.get("/api/estado")
    def estado():
        return jsonify(estado="ok", base_de_datos="SQLite")

    return app
