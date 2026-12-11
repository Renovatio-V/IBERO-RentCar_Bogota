# RENTCAR — Backend POO

Backend local en **Python, Flask y SQLite** para el prototipo RENTCAR. 

## Alcance implementado

- Programación orientada a objetos: `Entidad`, `Vehiculo`, `Usuario`, `Cliente`, `Administrador`, `Reserva` y `Pago`.
- Herencia, encapsulación de reglas, enums y excepciones de dominio.
- Repositorios y conexión SQLite sin ORM.
- Datos de ejemplo idempotentes: cuatro vehículos, dos usuarios, reservas y pagos históricos.
- Contraseñas cifradas con hash y sesiones Flask.
- Catálogo leído desde SQLite.
- Las imágenes demostrativas están en `frontend/img`; SQLite guarda sus rutas relativas al frontend (`img/<archivo>`). El backend no sirve los archivos de imagen.
- Creación y consulta de reservas del usuario autenticado.
- Validación de fechas y traslapes dentro de una transacción `BEGIN IMMEDIATE`.
- Cálculo del total en el servidor: tarifa diaria × días + 8 % de servicio + entrega.
- CORS para los puertos locales de desarrollo del frontend.

## Estructura

```text
app/
├── modelos/          # Entidades y enums del dominio
├── repositorios/     # SQLite, repositorios y datos de ejemplo
├── rutas/            # Endpoints JSON de autenticación, vehículos y reservas
└── servicios/        # Reglas de autenticación, catálogo y reservas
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

La API queda en `http://127.0.0.1:5000`. Al iniciar por primera vez se crea `datos/rentcar.db` automáticamente. El comando no inicia ni modifica el frontend.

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
| GET | `/api/vehiculos` | No | Vehículos disponibles |
| GET | `/api/vehiculos/<id>` | No | Detalle de un vehículo |
| GET | `/api/reservas` | Sí | Reservas del cliente autenticado |
| POST | `/api/reservas` | Sí | Reserva creada |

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

Respuestas relevantes:

- `201`: reserva creada y persistida.
- `400`: datos o fechas inválidos.
- `401`: credenciales incorrectas o sesión ausente.
- `404`: vehículo inexistente o no disponible.
- `409`: el vehículo tiene un traslape con otra reserva activa.

El frontend nunca debe enviar el total: el backend lo calcula. Para una Duster durante tres días, el total es **$624.400 con domicilio** y **$599.400 en sede**.

## Pruebas

```bash
.venv\Scripts\python -m unittest discover -s tests -v
```

Las pruebas usan una base SQLite temporal por caso. Verifican herencia y roles, hash de contraseñas, cálculos, fechas, login, catálogo, creación de reservas, traslapes, persistencia y datos semilla idempotentes.
