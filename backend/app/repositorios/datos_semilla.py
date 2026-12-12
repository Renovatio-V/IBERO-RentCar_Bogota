from datetime import date, timedelta

from .conexion import ConexionBD
from .repositorio import (
    PagoRepositorio,
    PerfilRepositorio,
    ReservaRepositorio,
    UsuarioRepositorio,
    VehiculoRepositorio,
)
from ..modelos import (
    Administrador,
    Cliente,
    EstadoPago,
    EstadoReserva,
    MetodoPago,
    Pago,
    Reserva,
    Vehiculo,
)


VEHICULOS = [
    dict(slug="duster", placa="RCB101", marca="Renault", modelo="Duster", categoria="SUV", color="Gris", tarifa_dia=185000, imagen_url="img/renault-duster.jpg", anio=2024, transmision="Automático", puestos=5, kilometraje="Ilimitados", calificacion=4.9, numero_viajes=64),
    dict(slug="cx30", placa="RCB102", marca="Mazda", modelo="CX-30", categoria="SUV", color="Plata", tarifa_dia=230000, imagen_url="img/mazda-cx30.jpg", anio=2024, transmision="Automático", puestos=5, kilometraje="250 km/día", calificacion=4.8, numero_viajes=47),
    dict(slug="onix", placa="RCB103", marca="Chevrolet", modelo="Onix", categoria="Compacto", color="Negro", tarifa_dia=145000, imagen_url="img/chevrolet-onix.jpg", anio=2023, transmision="Mecánico", puestos=5, kilometraje="200 km/día", calificacion=4.7, numero_viajes=81),
    dict(slug="mini", placa="RCB104", marca="MINI", modelo="Cooper", categoria="Premium", color="Blanco", tarifa_dia=275000, imagen_url="img/mini-cooper.jpg", anio=2024, transmision="Automático", puestos=4, kilometraje="200 km/día", calificacion=4.9, numero_viajes=32),
]


def cargar_datos_ejemplo(conexion: ConexionBD) -> None:
    vehiculos = VehiculoRepositorio(conexion)
    usuarios = UsuarioRepositorio(conexion)
    reservas = ReservaRepositorio(conexion)
    pagos = PagoRepositorio(conexion)
    perfiles = PerfilRepositorio(conexion)

    if not vehiculos.listar():
        for datos in VEHICULOS:
            vehiculos.crear(Vehiculo(**datos))

    if not usuarios.listar():
        camila = Cliente(
            nombre="Camila Torres", email="camila@email.com",
            documento="1023456789", telefono="300 123 4567",
        )
        camila.establecer_contrasena("rentcar2025")
        usuarios.crear(camila)
        admin = Administrador(nombre="Administrador RENTCAR", email="admin@rentcar.co")
        admin.establecer_contrasena("admin2026")
        usuarios.crear(admin)

    for usuario in usuarios.listar():
        if usuario.email == "camila@email.com":
            perfiles.inicializar_si_no_existe(
                usuario.id, "CC", "Bogotá, Colombia"
            )
        else:
            perfiles.inicializar_si_no_existe(usuario.id)

    if not reservas.listar():
        camila = usuarios.obtener_por_email("camila@email.com")
        hoy = date.today()
        ejemplos = [
            ("duster", hoy - timedelta(days=1), hoy + timedelta(days=2), EstadoReserva.EN_CURSO),
            ("cx30", date(2025, 5, 12), date(2025, 5, 15), EstadoReserva.COMPLETADA),
            ("onix", date(2025, 4, 24), date(2025, 4, 26), EstadoReserva.COMPLETADA),
        ]
        for slug, inicio, fin, estado in ejemplos:
            vehiculo = vehiculos.obtener_por_slug(slug)
            reserva = Reserva(
                cliente_id=camila.id, vehiculo_id=vehiculo.id,
                fecha_inicio=inicio, fecha_devolucion=fin,
                entrega="DOMICILIO", estado=estado,
            )
            reserva.calcular_total(vehiculo)
            reservas.crear(reserva)
            if estado == EstadoReserva.COMPLETADA:
                pago = Pago(
                    reserva_id=reserva.id, valor=reserva.total_estimado,
                    metodo=MetodoPago.TARJETA, estado=EstadoPago.APROBADO,
                    marca_tarjeta="Visa", ultimos_cuatro="4242",
                )
                pagos.crear(pago)
