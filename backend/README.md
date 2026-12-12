# RENTCAR — Backend POO

Backend local en **Python, Flask y SQLite** para el prototipo RENTCAR. 

## Alcance implementado

- Programación orientada a objetos: `Entidad`, `Vehiculo`, `Usuario`, `Cliente`, `Administrador`, `Reserva`, `Pago`, `PerfilRepositorio` y `PerfilServicio`.
- Herencia, encapsulación de reglas, enums y excepciones de dominio.
- Repositorios y conexión SQLite sin ORM.
- Consulta y actualización autenticadas de los datos personales del perfil.
- Gestión autenticada de hasta tres tarjetas por usuario; solo se persisten titular, marca, últimos cuatro dígitos y vencimiento.
- Consulta autenticada de movimientos históricos asociados a reserva, fecha, marca de tarjeta y vehículo.
- Datos de ejemplo idempotentes: cuatro vehículos, dos usuarios, reservas y pagos históricos.
- Contraseñas cifradas con hash y sesiones Flask.
- Catálogo leído desde SQLite.
- Las imágenes demostrativas están en `frontend/img`; SQLite guarda sus rutas relativas al frontend (`img/<archivo>`). El backend no sirve los archivos de imagen.
- Creación y consulta de reservas del usuario autenticado.
- Activación automática de reservas confirmadas al llegar su fecha de inicio.
- Validación de traslapes del vehículo y del cliente dentro de una transacción `BEGIN IMMEDIATE`.
- Finalización autenticada de alquileres en curso al registrar su devolución.
- Cálculo del total en el servidor: tarifa diaria × días + 8 % de servicio + entrega.
- CORS para los puertos locales de desarrollo del frontend.

## Estructura

```text
app/
├── modelos/          # Entidades y enums del dominio
├── repositorios/     # SQLite, repositorios y datos de ejemplo
├── rutas/            # Endpoints JSON de autenticación, billetera, perfil, vehículos y reservas
└── servicios/        # Reglas de autenticación, tarjetas, perfil, catálogo y reservas
datos/                # Base de datos local, ignorada por Git
tests/                # Pruebas unitarias y de API
run.py                # Punto de entrada
requirements.txt
```

## Ejecutar en Windows

Desde esta carpeta:

```bash
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python run.py
```

La API queda en `http://127.0.0.1:5000`. Al iniciar por primera vez se crea `datos/rentcar.db` automáticamente. En bases existentes, el arranque crea las tablas que falten sin borrar los registros guardados. El comando no inicia ni modifica el frontend.

Para desarrollo se puede definir una clave propia con la variable de entorno `RENTCAR_SECRET_KEY`.

## Cuentas de demostración

| Rol | Correo | Contraseña |
|---|---|---|
| Cliente | `camila@email.com` | `rentcar2025` |
| Administrador | `admin@rentcar.co` | `admin2026` |

## API

| Método | Ruta | Sesión | Respuesta principal |
|---|---|---|---|
| GET | `/api/estado` | No | Estado del servicio |
| POST | `/api/auth/login` | No | Usuario autenticado y cookie de sesión |
| POST | `/api/auth/logout` | No | Cierre de sesión |
| GET | `/api/auth/me` | Sí | Usuario actual |
| GET | `/api/tarjetas` | Sí | Tarjetas guardadas del usuario actual |
| POST | `/api/tarjetas` | Sí | Guarda metadatos de una tarjeta; máximo tres por usuario |
| DELETE | `/api/tarjetas/<id>` | Sí | Elimina una tarjeta propia |
| GET | `/api/movimientos` | Sí | Movimientos del usuario con fecha, marca de tarjeta y vehículo |
| GET | `/api/perfil` | Sí | Datos personales del usuario actual |
| PUT | `/api/perfil` | Sí | Actualiza los datos personales del usuario actual |
| GET | `/api/vehiculos` | No | Vehículos disponibles |
| GET | `/api/vehiculos/<id>` | No | Detalle de un vehículo |
| GET | `/api/reservas` | Sí | Reservas del cliente autenticado; activa las confirmadas que comienzan hoy |
| POST | `/api/reservas` | Sí | Reserva creada |
| POST | `/api/reservas/<id>/cancelar` | Sí | Cancela una reserva propia pendiente o confirmada |
| POST | `/api/reservas/<id>/finalizar` | Sí | Finaliza un alquiler en curso del cliente |

### Perfil

`GET /api/perfil` responde con `perfil` y los campos `nombre`, `email`, `telefono`, `tipo_documento`, `documento` y `ciudad`. Para actualizar, envía todos los campos en JSON mediante `PUT /api/perfil`:

```json
{
  "nombre": "Camila Torres",
  "email": "camila@email.com",
  "telefono": "300 123 4567",
  "tipo_documento": "CC",
  "documento": "1023456789",
  "ciudad": "Bogotá, Colombia"
}
```

`tipo_documento` admite `CC`, `CE` o `PASAPORTE`. Los campos de cuenta y contacto se actualizan en `usuario`; `perfil_usuario` almacena el tipo de documento y la ciudad. El correo no puede pertenecer a otra cuenta. Se requiere sesión; el API responde `400` ante datos inválidos y `409` si el correo está duplicado.

### Billetera

`GET /api/tarjetas` devuelve tarjetas guardadas. `POST /api/tarjetas` acepta `titular`, `marca`, `ultimos_cuatro`, `mes_vencimiento` y `anio_vencimiento`; la primera tarjeta queda como principal. El límite de tres se valida en una transacción por usuario y la API responde `409` al superarlo. `DELETE /api/tarjetas/<id>` elimina una tarjeta propia y promueve otra a principal si corresponde.

La tabla `tarjeta` no contiene campos para el número completo ni el CVV. El frontend usa el número únicamente para reconocer la marca y obtener los últimos cuatro dígitos; esos metadatos son lo único que se envía al backend. Las tarjetas guardadas son referencias de billetera, no métodos utilizables para cobrar.

`GET /api/movimientos` devuelve los registros de `pago` asociados a reservas del usuario. La fecha y la marca/últimos cuatro dígitos se guardan en el pago; la marca y el modelo del vehículo se obtienen mediante la relación entre pago, reserva y vehículo. Los pagos semilla son históricos de demostración y no representan transacciones reales. Crear una reserva no crea un cobro ni un movimiento de pago.

### Login

```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "camila@email.com",
  "contrasena": "rentcar2025",
  "recordarme": true
}
```

### Crear reserva

```http
POST /api/reservas
Content-Type: application/json

{
  "vehiculo_id": 1,
  "fecha_inicio": "2027-01-15",
  "fecha_devolucion": "2027-01-18",
  "entrega": "DOMICILIO"
}
```

`entrega` admite `DOMICILIO` o `SEDE`. Las fechas usan formato ISO `AAAA-MM-DD`; la devolución debe ser posterior al inicio y este no puede estar en el pasado.
El rango no puede cruzarse con otra reserva activa del mismo cliente, aunque sea para otro vehículo, ni con una reserva activa del mismo vehículo. El modelo actual valida fechas por día; no registra horas de recogida o devolución.

Para registrar la entrega del auto al propietario, el usuario autenticado puede ejecutar `POST /api/reservas/<id>/finalizar`. Solo se permite si la reserva le pertenece y está `EN_CURSO`; queda en estado `COMPLETADA`, sin procesar pagos.

Al consultar `GET /api/reservas`, las reservas `CONFIRMADA` cuya fecha de inicio ya llegó y cuya fecha de devolución aún no llega pasan a `EN_CURSO`. Las reservas `PENDIENTE`, futuras, completadas o canceladas no se activan.

Para cancelar una reserva futura, ejecuta `POST /api/reservas/<id>/cancelar` sin cuerpo. Solo el propietario puede cancelar reservas `PENDIENTE` o `CONFIRMADA`; la respuesta deja la reserva en estado `CANCELADA`. Las reservas canceladas dejan de bloquear la disponibilidad. El endpoint no acepta alquileres en curso ni completados y no procesa cobros o reembolsos.

Respuestas relevantes:

- `201`: reserva creada y persistida.
- `400`: datos o fechas inválidos.
- `401`: credenciales incorrectas o sesión ausente.
- `404`: vehículo inexistente o no disponible.
- `409`: el vehículo o el cliente tiene un traslape con otra reserva activa; o la reserva ya no está en curso para finalizarla.

El frontend nunca debe enviar el total: el backend lo calcula. Para una Duster durante tres días, el total es **$624.400 con domicilio** y **$599.400 en sede**.

## Pruebas

```bash
.venv\Scripts\python -m unittest discover -s tests -v
```

Las pruebas usan una base SQLite temporal por caso. Verifican herencia y roles, hash de contraseñas, cálculos, fechas, login, perfil, catálogo, reservas y traslapes, persistencia de tarjetas, límite y privacidad por usuario, metadatos de movimientos, CORS para `DELETE`, migración de pagos existentes y datos semilla idempotentes.
