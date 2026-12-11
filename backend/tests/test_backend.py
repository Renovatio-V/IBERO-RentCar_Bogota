import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from app import create_app
from app.modelos import (
    Administrador,
    Cliente,
    Reserva,
    RolUsuario,
    Vehiculo,
)
from app.repositorios import (
    ConexionBD,
    ReservaRepositorio,
    UsuarioRepositorio,
    VehiculoRepositorio,
)
from app.servicios import ReservaServicio
from app.servicios.excepciones import DisponibilidadError, ValidacionError


class BackendBase(unittest.TestCase):
    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.ruta_bd = str(Path(self.temporal.name) / "prueba.db")
        self.app = create_app({
            "TESTING": True,
            "DATABASE": self.ruta_bd,
            "SECRET_KEY": "pruebas",
        })
        self.client = self.app.test_client()
        self.conexion = ConexionBD(self.ruta_bd)
        self.vehiculos = VehiculoRepositorio(self.conexion)
        self.usuarios = UsuarioRepositorio(self.conexion)
        self.reservas = ReservaRepositorio(self.conexion)
        self.servicio = ReservaServicio(
            self.reservas, self.vehiculos, self.usuarios
        )
        self.cliente = self.usuarios.obtener_por_email("camila@email.com")
        self.vehiculo = self.vehiculos.obtener_por_slug("duster")
        self.inicio = date.today() + timedelta(days=30)
        self.fin = self.inicio + timedelta(days=3)

    def tearDown(self):
        self.temporal.cleanup()

    def login(self, email="camila@email.com", contrasena="rentcar2025"):
        return self.client.post(
            "/api/auth/login",
            json={"email": email, "contrasena": contrasena},
        )

    def datos_reserva(self):
        return {
            "vehiculo_id": self.vehiculo.id,
            "fecha_inicio": self.inicio.isoformat(),
            "fecha_devolucion": self.fin.isoformat(),
            "entrega": "DOMICILIO",
        }


class ModelosTest(BackendBase):
    def test_herencia_y_roles_de_usuarios(self):
        self.assertIsInstance(self.cliente, Cliente)
        self.assertEqual(self.cliente.rol, RolUsuario.CLIENTE)
        admin = self.usuarios.obtener_por_email("admin@rentcar.co")
        self.assertIsInstance(admin, Administrador)
        self.assertEqual(admin.rol, RolUsuario.ADMINISTRADOR)

    def test_total_duster_tres_dias_con_domicilio(self):
        reserva = Reserva(
            cliente_id=self.cliente.id, vehiculo_id=self.vehiculo.id,
            fecha_inicio=self.inicio, fecha_devolucion=self.fin,
            entrega="DOMICILIO",
        )
        self.assertEqual(reserva.calcular_total(self.vehiculo), 624400)

    def test_total_duster_tres_dias_en_sede(self):
        reserva = Reserva(
            cliente_id=self.cliente.id, vehiculo_id=self.vehiculo.id,
            fecha_inicio=self.inicio, fecha_devolucion=self.fin,
            entrega="SEDE",
        )
        self.assertEqual(reserva.calcular_total(self.vehiculo), 599400)

    def test_contrasena_no_se_serializa(self):
        self.assertNotIn("contrasena_hash", self.cliente.to_dict())
        self.assertTrue(self.cliente.verificar_contrasena("rentcar2025"))
        self.assertFalse(self.cliente.verificar_contrasena("incorrecta"))


class ReservaServicioTest(BackendBase):
    def test_rechaza_fecha_en_pasado(self):
        with self.assertRaises(ValidacionError):
            self.servicio.crear(
                self.cliente.id, self.vehiculo.id,
                date.today() - timedelta(days=1), date.today() + timedelta(days=1),
            )

    def test_rechaza_rango_invalido(self):
        with self.assertRaises(ValidacionError):
            self.servicio.crear(
                self.cliente.id, self.vehiculo.id, self.inicio, self.inicio,
            )

    def test_crea_reserva_y_rechaza_traslape(self):
        creada = self.servicio.crear(
            self.cliente.id, self.vehiculo.id, self.inicio, self.fin,
        )
        self.assertIsNotNone(creada.id)
        self.assertEqual(creada.total_estimado, 624400)
        with self.assertRaises(DisponibilidadError):
            self.servicio.crear(
                self.cliente.id, self.vehiculo.id,
                self.inicio + timedelta(days=1), self.fin + timedelta(days=1),
            )

    def test_permite_reserva_justo_al_final_de_otra(self):
        self.servicio.crear(
            self.cliente.id, self.vehiculo.id, self.inicio, self.fin,
        )
        siguiente = self.servicio.crear(
            self.cliente.id, self.vehiculo.id,
            self.fin, self.fin + timedelta(days=2),
        )
        self.assertIsNotNone(siguiente.id)


class ApiTest(BackendBase):
    def test_login_correcto_e_incorrecto(self):
        incorrecto = self.login(contrasena="mala-clave")
        self.assertEqual(incorrecto.status_code, 401)
        correcto = self.login()
        self.assertEqual(correcto.status_code, 200)
        self.assertEqual(correcto.get_json()["usuario"]["email"], "camila@email.com")
        self.assertNotIn("contrasena_hash", correcto.get_json()["usuario"])

    def test_catalogo_se_lee_desde_sqlite(self):
        respuesta = self.client.get("/api/vehiculos")
        self.assertEqual(respuesta.status_code, 200)
        vehiculos = respuesta.get_json()["vehiculos"]
        self.assertEqual(len(vehiculos), 4)
        self.assertEqual(vehiculos[0]["slug"], "duster")
        self.assertEqual(vehiculos[0]["tarifa_dia"], 185000)

    def test_catalogo_usa_rutas_de_imagen_relativas_al_frontend(self):
        respuesta = self.client.get("/api/vehiculos")
        self.assertEqual(respuesta.status_code, 200)
        vehiculos = respuesta.get_json()["vehiculos"]
        for vehiculo in vehiculos:
            with self.subTest(vehiculo=vehiculo["slug"]):
                self.assertTrue(vehiculo["imagen_url"].startswith("img/"))
                self.assertNotIn("assets/", vehiculo["imagen_url"])

    def test_reserva_exige_sesion(self):
        respuesta = self.client.post("/api/reservas", json=self.datos_reserva())
        self.assertEqual(respuesta.status_code, 401)

    def test_api_crea_reserva_y_devuelve_409_en_traslape(self):
        self.login()
        primera = self.client.post("/api/reservas", json=self.datos_reserva())
        self.assertEqual(primera.status_code, 201)
        self.assertEqual(primera.get_json()["reserva"]["total_estimado"], 624400)
        segunda = self.client.post("/api/reservas", json=self.datos_reserva())
        self.assertEqual(segunda.status_code, 409)
        self.assertIn("fechas", segunda.get_json()["error"])
        listado = self.client.get("/api/reservas").get_json()["reservas"]
        self.assertEqual(len(listado), 4)

    def test_api_valida_fechas(self):
        self.login()
        datos = self.datos_reserva()
        datos["fecha_devolucion"] = datos["fecha_inicio"]
        respuesta = self.client.post("/api/reservas", json=datos)
        self.assertEqual(respuesta.status_code, 400)

    def test_datos_semilla_son_idempotentes(self):
        create_app({"TESTING": True, "DATABASE": self.ruta_bd})
        self.assertEqual(len(self.vehiculos.listar()), 4)
        self.assertEqual(len(self.usuarios.listar()), 2)


if __name__ == "__main__":
    unittest.main()
