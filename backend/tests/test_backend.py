import sqlite3
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from app import create_app
from app.modelos import (
    Administrador,
    Cliente,
    EstadoReserva,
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
from app.servicios.excepciones import (
    ConflictoError,
    DisponibilidadError,
    ValidacionError,
)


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

    def datos_tarjeta(self, ultimos_cuatro="4242"):
        hoy = date.today()
        return {
            "titular": "Camila Torres",
            "marca": "Visa",
            "ultimos_cuatro": ultimos_cuatro,
            "mes_vencimiento": hoy.month,
            "anio_vencimiento": hoy.year + 1,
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

    def test_no_permite_reservas_del_cliente_que_se_cruzan_entre_vehiculos(self):
        inicio = date.today() + timedelta(days=1)
        fin = inicio + timedelta(days=1)
        otro_vehiculo = self.vehiculos.obtener_por_slug("cx30")

        with self.assertRaises(DisponibilidadError):
            self.servicio.crear(
                self.cliente.id, otro_vehiculo.id, inicio, fin,
            )

    def test_permite_reserva_futura_despues_del_alquiler_en_curso(self):
        otro_vehiculo = self.vehiculos.obtener_por_slug("cx30")
        reserva = self.servicio.crear(
            self.cliente.id, otro_vehiculo.id, self.inicio, self.fin,
        )
        self.assertIsNotNone(reserva.id)

    def test_reserva_confirmada_pasa_a_en_curso_al_llegar_su_fecha(self):
        cliente = Cliente(nombre="Cliente de prueba", email="cliente@prueba.co")
        cliente.establecer_contrasena("prueba123")
        self.usuarios.crear(cliente)

        hoy = date.today()
        manana = hoy + timedelta(days=1)
        pasado = manana + timedelta(days=1)
        cx30 = self.vehiculos.obtener_por_slug("cx30")
        onix = self.vehiculos.obtener_por_slug("onix")
        actual = self.servicio.crear(cliente.id, cx30.id, hoy, manana)
        futura = self.servicio.crear(cliente.id, onix.id, manana, pasado)
        self.assertEqual(actual.estado, EstadoReserva.CONFIRMADA)

        reservas = self.servicio.listar_por_cliente(cliente.id)
        estados = {reserva.id: reserva.estado for reserva in reservas}
        self.assertEqual(estados[actual.id], EstadoReserva.EN_CURSO)
        self.assertEqual(estados[futura.id], EstadoReserva.CONFIRMADA)

        finalizada = self.servicio.finalizar(cliente.id, actual.id)
        self.assertEqual(finalizada.estado, EstadoReserva.COMPLETADA)

    def test_finalizar_solo_cierra_reserva_en_curso_del_cliente(self):
        actual = next(
            reserva for reserva in self.reservas.listar_por_cliente(self.cliente.id)
            if reserva.estado.value == "EN_CURSO"
        )
        finalizada = self.servicio.finalizar(self.cliente.id, actual.id)
        self.assertEqual(finalizada.estado.value, "COMPLETADA")

        with self.assertRaises(ConflictoError):
            self.servicio.finalizar(self.cliente.id, actual.id)

    def test_permite_cancelar_reserva_pendiente(self):
        reserva = Reserva(
            cliente_id=self.cliente.id,
            vehiculo_id=self.vehiculo.id,
            fecha_inicio=self.inicio,
            fecha_devolucion=self.fin,
            entrega="SEDE",
            estado=EstadoReserva.PENDIENTE,
        )
        reserva.calcular_total(self.vehiculo)
        self.reservas.crear(reserva)

        cancelada = self.servicio.cancelar(self.cliente.id, reserva.id)
        self.assertEqual(cancelada.estado, EstadoReserva.CANCELADA)

    def test_permite_cancelar_reserva_pendiente(self):
        reserva = Reserva(
            cliente_id=self.cliente.id,
            vehiculo_id=self.vehiculo.id,
            fecha_inicio=self.inicio,
            fecha_devolucion=self.fin,
            entrega="SEDE",
            estado=EstadoReserva.PENDIENTE,
        )
        reserva.calcular_total(self.vehiculo)
        self.reservas.crear(reserva)

        cancelada = self.servicio.cancelar(self.cliente.id, reserva.id)
        self.assertEqual(cancelada.estado, EstadoReserva.CANCELADA)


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

    def test_perfil_exige_sesion_y_devuelve_datos_de_cuenta(self):
        sin_sesion = self.client.get("/api/perfil")
        self.assertEqual(sin_sesion.status_code, 401)

        self.login()
        respuesta = self.client.get("/api/perfil")
        self.assertEqual(respuesta.status_code, 200)
        perfil = respuesta.get_json()["perfil"]
        self.assertEqual(perfil["nombre"], "Camila Torres")
        self.assertEqual(perfil["email"], "camila@email.com")
        self.assertEqual(perfil["tipo_documento"], "CC")
        self.assertEqual(perfil["ciudad"], "Bogotá, Colombia")

    def test_perfil_actualiza_y_persiste_informacion(self):
        self.login()
        datos = {
            "nombre": "Camila Torres Actualizada",
            "email": "camila.actualizada@email.com",
            "telefono": "+57 310 555 0182",
            "tipo_documento": "PASAPORTE",
            "documento": "PA1234567",
            "ciudad": "Medellín, Colombia",
        }

        actualizacion = self.client.put("/api/perfil", json=datos)
        self.assertEqual(actualizacion.status_code, 200)
        self.assertEqual(actualizacion.get_json()["perfil"], datos)

        recarga = self.client.get("/api/perfil")
        self.assertEqual(recarga.status_code, 200)
        self.assertEqual(recarga.get_json()["perfil"], datos)
        usuario = self.client.get("/api/auth/me").get_json()["usuario"]
        self.assertEqual(usuario["nombre"], datos["nombre"])
        self.assertEqual(usuario["email"], datos["email"])
        self.assertEqual(usuario["documento"], datos["documento"])
        self.assertEqual(usuario["telefono"], datos["telefono"])

    def test_perfil_rechaza_datos_invalidos_y_correo_duplicado(self):
        self.login()
        datos = {
            "nombre": " ",
            "email": "camila@email.com",
            "telefono": "3001234567",
            "tipo_documento": "CC",
            "documento": "1023456789",
            "ciudad": "Bogotá",
        }
        invalido = self.client.put("/api/perfil", json=datos)
        self.assertEqual(invalido.status_code, 400)

        datos["nombre"] = "Camila Torres"
        datos["email"] = "admin@rentcar.co"
        duplicado = self.client.put("/api/perfil", json=datos)
        self.assertEqual(duplicado.status_code, 409)
        self.assertIn("correo", duplicado.get_json()["error"])

        perfil = self.client.get("/api/perfil").get_json()["perfil"]
        self.assertEqual(perfil["email"], "camila@email.com")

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

    def test_api_rechaza_cruce_con_reserva_activa_del_cliente(self):
        self.login()
        datos = self.datos_reserva()
        datos["vehiculo_id"] = self.vehiculos.obtener_por_slug("cx30").id
        datos["fecha_inicio"] = (date.today() + timedelta(days=1)).isoformat()
        datos["fecha_devolucion"] = (date.today() + timedelta(days=2)).isoformat()

        respuesta = self.client.post("/api/reservas", json=datos)
        self.assertEqual(respuesta.status_code, 409)
        self.assertIn("reserva activa", respuesta.get_json()["error"])

    def test_api_finaliza_alquiler_y_permite_siguiente_reserva(self):
        self.login()
        reservas = self.client.get("/api/reservas").get_json()["reservas"]
        actual = next(
            reserva for reserva in reservas if reserva["estado"] == "EN_CURSO"
        )

        finalizacion = self.client.post(
            f"/api/reservas/{actual['id']}/finalizar"
        )
        self.assertEqual(finalizacion.status_code, 200)
        self.assertEqual(finalizacion.get_json()["reserva"]["estado"], "COMPLETADA")

        no_duplicar = self.client.post(
            f"/api/reservas/{actual['id']}/finalizar"
        )
        self.assertEqual(no_duplicar.status_code, 409)

        siguiente = self.datos_reserva()
        siguiente["vehiculo_id"] = self.vehiculos.obtener_por_slug("cx30").id
        siguiente["fecha_inicio"] = (date.today() + timedelta(days=1)).isoformat()
        siguiente["fecha_devolucion"] = (
            date.today() + timedelta(days=2)
        ).isoformat()
        creada = self.client.post("/api/reservas", json=siguiente)
        self.assertEqual(creada.status_code, 201)

    def test_api_cancela_reserva_propia_y_libera_fechas(self):
        self.login()
        datos = self.datos_reserva()
        creada = self.client.post("/api/reservas", json=datos)
        self.assertEqual(creada.status_code, 201)
        reserva_id = creada.get_json()["reserva"]["id"]

        cancelacion = self.client.post(
            f"/api/reservas/{reserva_id}/cancelar"
        )
        self.assertEqual(cancelacion.status_code, 200)
        self.assertEqual(
            cancelacion.get_json()["reserva"]["estado"], "CANCELADA"
        )
        duplicada = self.client.post(
            f"/api/reservas/{reserva_id}/cancelar"
        )
        self.assertEqual(duplicada.status_code, 409)

        recargada = self.client.get("/api/reservas").get_json()["reservas"]
        guardada = next(reserva for reserva in recargada if reserva["id"] == reserva_id)
        self.assertEqual(guardada["estado"], "CANCELADA")
        reutilizada = self.client.post("/api/reservas", json=datos)
        self.assertEqual(reutilizada.status_code, 201)

    def test_cancelacion_exige_sesion_propiedad_y_estado_futuro(self):
        sin_sesion = self.client.post("/api/reservas/1/cancelar")
        self.assertEqual(sin_sesion.status_code, 401)

        self.login()
        creada = self.client.post(
            "/api/reservas", json=self.datos_reserva()
        ).get_json()["reserva"]
        self.client.post("/api/auth/logout")
        self.login(email="admin@rentcar.co", contrasena="admin2026")
        ajena = self.client.post(
            f"/api/reservas/{creada['id']}/cancelar"
        )
        self.assertEqual(ajena.status_code, 404)

        self.client.post("/api/auth/logout")
        self.login()
        reservas = self.client.get("/api/reservas").get_json()["reservas"]
        actual = next(reserva for reserva in reservas if reserva["estado"] == "EN_CURSO")
        completada = next(
            reserva for reserva in reservas if reserva["estado"] == "COMPLETADA"
        )
        for reserva in (actual, completada):
            with self.subTest(estado=reserva["estado"]):
                respuesta = self.client.post(
                    f"/api/reservas/{reserva['id']}/cancelar"
                )
                self.assertEqual(respuesta.status_code, 409)

    def test_api_cancela_reserva_propia_y_libera_fechas(self):
        self.login()
        datos = self.datos_reserva()
        creada = self.client.post("/api/reservas", json=datos)
        self.assertEqual(creada.status_code, 201)
        reserva_id = creada.get_json()["reserva"]["id"]

        cancelacion = self.client.post(
            f"/api/reservas/{reserva_id}/cancelar"
        )
        self.assertEqual(cancelacion.status_code, 200)
        self.assertEqual(
            cancelacion.get_json()["reserva"]["estado"], "CANCELADA"
        )

        recargada = self.client.get("/api/reservas").get_json()["reservas"]
        guardada = next(reserva for reserva in recargada if reserva["id"] == reserva_id)
        self.assertEqual(guardada["estado"], "CANCELADA")
        reutilizada = self.client.post("/api/reservas", json=datos)
        self.assertEqual(reutilizada.status_code, 201)

    def test_cancelacion_exige_sesion_propiedad_y_estado_futuro(self):
        sin_sesion = self.client.post("/api/reservas/1/cancelar")
        self.assertEqual(sin_sesion.status_code, 401)

        self.login()
        creada = self.client.post(
            "/api/reservas", json=self.datos_reserva()
        ).get_json()["reserva"]
        self.client.post("/api/auth/logout")
        self.login(email="admin@rentcar.co", contrasena="admin2026")
        ajena = self.client.post(
            f"/api/reservas/{creada['id']}/cancelar"
        )
        self.assertEqual(ajena.status_code, 404)

        self.client.post("/api/auth/logout")
        self.login()
        reservas = self.client.get("/api/reservas").get_json()["reservas"]
        actual = next(reserva for reserva in reservas if reserva["estado"] == "EN_CURSO")
        completada = next(
            reserva for reserva in reservas if reserva["estado"] == "COMPLETADA"
        )
        for reserva in (actual, completada):
            with self.subTest(estado=reserva["estado"]):
                respuesta = self.client.post(
                    f"/api/reservas/{reserva['id']}/cancelar"
                )
                self.assertEqual(respuesta.status_code, 409)

    def test_api_no_permite_finalizar_reserva_de_otro_usuario(self):
        self.login()
        reservas = self.client.get("/api/reservas").get_json()["reservas"]
        actual = next(
            reserva for reserva in reservas if reserva["estado"] == "EN_CURSO"
        )
        self.client.post("/api/auth/logout")
        self.login(email="admin@rentcar.co", contrasena="admin2026")

        respuesta = self.client.post(
            f"/api/reservas/{actual['id']}/finalizar"
        )
        self.assertEqual(respuesta.status_code, 404)

    def test_tarjetas_exigen_sesion_y_persisten_solo_metadatos(self):
        sin_sesion = self.client.get("/api/tarjetas")
        self.assertEqual(sin_sesion.status_code, 401)

        self.login()
        iniciales = self.client.get("/api/tarjetas")
        self.assertEqual(iniciales.status_code, 200)
        self.assertEqual(iniciales.get_json()["tarjetas"], [])

        creada = self.client.post(
            "/api/tarjetas", json=self.datos_tarjeta()
        )
        self.assertEqual(creada.status_code, 201)
        tarjeta = creada.get_json()["tarjeta"]
        self.assertEqual(tarjeta["marca"], "Visa")
        self.assertEqual(tarjeta["ultimos_cuatro"], "4242")
        self.assertTrue(tarjeta["principal"])
        self.assertNotIn("numero", tarjeta)
        self.assertNotIn("cvv", tarjeta)

        recargada = self.client.get("/api/tarjetas").get_json()["tarjetas"]
        self.assertEqual(len(recargada), 1)
        self.assertEqual(recargada[0]["id"], tarjeta["id"])

        with self.conexion.obtener_conexion() as conexion:
            columnas = {
                fila["name"]
                for fila in conexion.execute("PRAGMA table_info(tarjeta)")
            }
        self.assertNotIn("numero", columnas)
        self.assertNotIn("numero_completo", columnas)
        self.assertNotIn("cvv", columnas)

    def test_maximo_tres_tarjetas_y_promocion_al_eliminar_principal(self):
        self.login()
        tarjetas = []
        for digitos in ("1111", "2222", "3333"):
            respuesta = self.client.post(
                "/api/tarjetas", json=self.datos_tarjeta(digitos)
            )
            self.assertEqual(respuesta.status_code, 201)
            tarjetas.append(respuesta.get_json()["tarjeta"])

        cuarta = self.client.post(
            "/api/tarjetas", json=self.datos_tarjeta("4444")
        )
        self.assertEqual(cuarta.status_code, 409)

        eliminada = self.client.delete(f"/api/tarjetas/{tarjetas[0]['id']}")
        self.assertEqual(eliminada.status_code, 200)
        recargadas = self.client.get("/api/tarjetas").get_json()["tarjetas"]
        self.assertEqual(len(recargadas), 2)
        self.assertTrue(recargadas[0]["principal"])
        self.assertEqual(recargadas[0]["id"], tarjetas[1]["id"])

    def test_tarjetas_son_privadas_por_usuario_y_validan_vencimiento(self):
        self.login(email="admin@rentcar.co", contrasena="admin2026")
        creada = self.client.post(
            "/api/tarjetas", json=self.datos_tarjeta("5555")
        )
        self.assertEqual(creada.status_code, 201)
        id_admin = creada.get_json()["tarjeta"]["id"]

        self.client.post("/api/auth/logout")
        self.login()
        self.assertEqual(
            self.client.get("/api/tarjetas").get_json()["tarjetas"], []
        )
        ajena = self.client.delete(f"/api/tarjetas/{id_admin}")
        self.assertEqual(ajena.status_code, 404)

        vencida = self.datos_tarjeta()
        vencida["anio_vencimiento"] = date.today().year - 1
        respuesta = self.client.post("/api/tarjetas", json=vencida)
        self.assertEqual(respuesta.status_code, 400)

    def test_api_rechaza_numero_completo_y_cvv(self):
        self.login()
        datos = self.datos_tarjeta()
        datos["numero_completo"] = "4111111111111111"
        datos["cvv"] = "123"
        respuesta = self.client.post("/api/tarjetas", json=datos)
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(self.client.get("/api/tarjetas").get_json()["tarjetas"], [])

    def test_preflight_cors_permite_delete(self):
        respuesta = self.client.options(
            "/api/tarjetas/1",
            headers={
                "Origin": "http://127.0.0.1:5199",
                "Access-Control-Request-Method": "DELETE",
            },
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("DELETE", respuesta.headers["Access-Control-Allow-Methods"])

    def test_movimientos_incluyen_marca_fecha_y_vehiculo(self):
        self.login()
        sin_sesion = self.client.post("/api/auth/logout")
        self.assertEqual(sin_sesion.status_code, 200)
        protegido = self.client.get("/api/movimientos")
        self.assertEqual(protegido.status_code, 401)

        self.login()
        respuesta = self.client.get("/api/movimientos")
        self.assertEqual(respuesta.status_code, 200)
        movimientos = respuesta.get_json()["movimientos"]
        self.assertEqual(len(movimientos), 2)
        for movimiento in movimientos:
            self.assertEqual(movimiento["marca_tarjeta"], "Visa")
            self.assertEqual(movimiento["ultimos_cuatro"], "4242")
            self.assertTrue(movimiento["fecha"])
            self.assertTrue(movimiento["vehiculo_marca"])
            self.assertTrue(movimiento["vehiculo_modelo"])

        self.client.post("/api/auth/logout")
        self.login(email="admin@rentcar.co", contrasena="admin2026")
        movimientos_admin = self.client.get("/api/movimientos")
        self.assertEqual(movimientos_admin.status_code, 200)
        self.assertEqual(movimientos_admin.get_json()["movimientos"], [])

    def test_datos_semilla_son_idempotentes(self):
        create_app({"TESTING": True, "DATABASE": self.ruta_bd})
        self.assertEqual(len(self.vehiculos.listar()), 4)
        self.assertEqual(len(self.usuarios.listar()), 2)


class MigracionTest(unittest.TestCase):
    def test_agrega_metadatos_a_pagos_existentes_sin_perder_registros(self):
        with tempfile.TemporaryDirectory() as temporal:
            ruta_bd = str(Path(temporal) / "anterior.db")
            conexion_anterior = sqlite3.connect(ruta_bd)
            conexion_anterior.execute(
                """CREATE TABLE pago (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    reserva_id INTEGER NOT NULL UNIQUE,
                    valor INTEGER NOT NULL,
                    fecha TEXT NOT NULL,
                    metodo TEXT NOT NULL,
                    estado TEXT NOT NULL,
                    fecha_creacion TEXT NOT NULL
                )"""
            )
            conexion_anterior.execute(
                """INSERT INTO pago(
                    reserva_id, valor, fecha, metodo, estado, fecha_creacion
                ) VALUES (7, 100000, '2025-01-02T10:00:00', 'TARJETA',
                    'APROBADO', '2025-01-02T10:00:00')"""
            )
            conexion_anterior.commit()
            conexion_anterior.close()

            ConexionBD(ruta_bd).inicializar()
            with ConexionBD(ruta_bd).obtener_conexion() as conexion:
                fila = conexion.execute(
                    "SELECT * FROM pago WHERE reserva_id = 7"
                ).fetchone()

            self.assertEqual(fila["valor"], 100000)
            self.assertEqual(fila["marca_tarjeta"], "Visa")
            self.assertEqual(fila["ultimos_cuatro"], "4242")


if __name__ == "__main__":
    unittest.main()
