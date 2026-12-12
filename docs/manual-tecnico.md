# Manual técnico — RENTCAR Bogotá

Guía para desarrolladores y docentes. Describe el comportamiento que está presente en el repositorio; no implica que la aplicación sea un sistema de alquiler o pagos listo para producción.

## 1. Descripción y alcance

RENTCAR Bogotá es un prototipo web con una interfaz estática y una API local. El flujo conectado actualmente permite:

- Iniciar y cerrar sesión con el backend.
- Consultar vehículos disponibles y sus tarifas.
- Filtrar el catálogo en el navegador por categoría, marca y color.
- Crear una reserva autenticada y consultar las reservas de esa cuenta.
- Mostrar reservas en curso, próximas y completadas; consultar el resumen y cancelar reservas próximas en “Mis viajes”.

El backend persiste vehículos, usuarios, perfiles, reservas, referencias de tarjetas y pagos de demostración en SQLite. La cancelación de reservas futuras, la administración de tarjetas y la consulta de movimientos están conectadas; el pago real, el registro de usuarios y la recuperación de contraseñas **no están implementados**. Las estadísticas del perfil son demostrativas; los datos personales sí se consultan y actualizan mediante la API.

La billetera permite guardar y eliminar hasta tres referencias de tarjeta por usuario y consultar movimientos históricos. Guarda solo titular, marca, últimos cuatro dígitos y vencimiento; **no** almacena el número completo ni el CVV. No existe procesamiento de pagos.

## 2. Tecnologías y versiones

| Componente | Tecnología | Versión o alcance comprobable |
|---|---|---|
| Backend | Python | No hay versión fijada; el código usa sintaxis que requiere Python 3.10 o posterior. |
| API | Flask | `Flask>=3.0,<4.0`, según `backend/requirements.txt`; no hay versión exacta fijada. |
| Persistencia | SQLite | Módulo `sqlite3` de la biblioteca estándar de Python; la versión no está fijada por el repositorio. |
| Hash de contraseñas | Werkzeug | `werkzeug.security`, dependencia de Flask; versión directa no fijada. |
| Frontend | HTML, CSS y JavaScript | Sin framework, gestor de paquetes ni paso de compilación en el repositorio. |
| Pruebas backend | `unittest` | Incluido en Python; no se observa un framework de pruebas externo. |

Compatibilidad con navegadores concretos: **Pendiente de verificar**. El frontend requiere un navegador con soporte para `fetch`, `async`/`await` y `Intl.DateTimeFormat`.

## 3. Estructura del repositorio

```text
.
├── docs/
│   ├── manual-tecnico.md
│   └── manual-usuario.md
├── backend/
│   ├── app/
│   │   ├── modelos/       # Entidades, enums y reglas del dominio
│   │   ├── repositorios/  # SQLite, repositorios y datos semilla
│   │   ├── rutas/         # Blueprints y endpoints Flask
│   │   └── servicios/     # Autenticación, billetera, perfil, catálogo y reservas
│   ├── tests/             # Pruebas de modelos, servicios y API
│   ├── datos/             # SQLite local; se crea al iniciar
│   ├── requirements.txt
│   └── run.py
└── frontend/
    ├── img/               # Imágenes estáticas del demo
    ├── js/api.js          # Cliente HTTP reutilizable
    ├── js/main.js         # Interacciones y conexión de pantallas
    ├── css/styles.css
    └── *.html             # index, login, dashboard, catálogo, viajes, etc.
```

La carpeta `backend/datos/` y la base de datos se generan localmente. Las reglas de `.gitignore` excluyen `.venv/`, `__pycache__/` y `backend/datos/*.db`.

## 4. Arquitectura y comunicación

```text
Páginas HTML
  └── frontend/js/main.js
        └── frontend/js/api.js (fetch, JSON, credentials: include)
              └── Flask: app/__init__.py
                    ├── rutas/auth.py
                    ├── rutas/perfil.py
                    ├── rutas/vehiculos.py
                    └── rutas/reservas.py
                          └── servicios/
                                └── repositorios/
                                      └── ConexionBD → SQLite
```

- `create_app()` crea y configura la aplicación, inicializa el esquema, carga datos de ejemplo y registra los blueprints.
- Las rutas reciben solicitudes HTTP y traducen errores de dominio a respuestas JSON y códigos HTTP.
- Los servicios coordinan validaciones y repositorios.
- Los repositorios ejecutan consultas SQL parametrizadas y convierten filas a entidades.
- `ConexionBD` abre conexiones SQLite por operación y administra el contexto transaccional.
- Las imágenes no se sirven desde Flask: las entrega el servidor estático del frontend.

El cliente de [frontend/js/api.js](../frontend/js/api.js) fija la base en `http://127.0.0.1:5000/api`, envía cookies de sesión con `credentials: "include"` y traduce las respuestas de error a excepciones JavaScript.

## 5. Requisitos e instalación desde una clonación limpia

Requisitos observables:

- Windows y PowerShell para los comandos de esta guía.
- Git.
- Python 3.10 o posterior y el lanzador `py`.
- Acceso a Internet durante la instalación de Flask.
- Un navegador web.

Clona el repositorio:

```powershell
git clone https://github.com/Renovatio-V/IBERO-RentCar_Bogota.git
cd IBERO-RentCar_Bogota
```

No se requiere Node.js, `npm` ni dependencias de frontend.

## 6. Configuración

La única variable de entorno de aplicación identificada es:

| Variable | Uso | Valor si no se define |
|---|---|---|
| `RENTCAR_SECRET_KEY` | Firma de la sesión Flask. | Clave fija de desarrollo definida en `backend/app/__init__.py`; no es adecuada para producción. |

Para establecer una clave propia en PowerShell antes de iniciar el backend:

```powershell
$env:RENTCAR_SECRET_KEY = "reemplazar-por-una-clave-local-segura"
```

La ruta de la base de datos no se configura mediante variable de entorno: por defecto es `backend/datos/rentcar.db`. El código permite sobrescribir `DATABASE` al crear la aplicación, principalmente para pruebas.

El backend permite CORS para `localhost` y `127.0.0.1` en los puertos `5199`, `5500` y `7100`. La guía usa `5199`. La API está limitada a `127.0.0.1:5000`; `run.py` activa `debug=True`, por lo que este servidor es para desarrollo local, no para producción.

## 7. Inicialización de SQLite y datos de demostración

Al ejecutar `create_app()`:

1. `ConexionBD.inicializar()` crea las tablas `vehiculo`, `usuario`, `perfil_usuario`, `tarjeta`, `reserva` y `pago`, además de los índices de búsqueda de traslapes y tarjeta principal.
   En una tabla `pago` anterior, agrega las columnas `marca_tarjeta` y `ultimos_cuatro` sin eliminar las columnas o filas existentes; los pagos históricos de tarjeta se clasifican como Visa terminada en 4242, coherente con los datos de demostración anteriores.
2. `cargar_datos_ejemplo()` está activado por defecto.
3. Los datos semilla de vehículos, usuarios, reservas y pagos se insertan cuando su tabla está vacía. Para cada usuario, el perfil de demostración se crea solo si todavía no existe; no sobrescribe perfiles guardados.

El semillado contiene cuatro vehículos, dos cuentas y reservas de ejemplo: una reserva en curso de una Duster y dos reservas completadas. También crea pagos históricos para las reservas completadas. Esos pagos no representan transacciones reales. Las fechas de la reserva en curso se calculan con relación al día de inicialización; las fechas de los ejemplos completados están fijadas en el código.

No se precarga ninguna tarjeta en `tarjeta`; cada cuenta comienza sin tarjetas guardadas. Los datos Visa/4242 que aparecen en los pagos históricos son metadatos de demostración, no una tarjeta guardada ni un cargo real.

`perfil_usuario` es una tabla uno-a-uno con `usuario`. Los campos de cuenta (`nombre`, `email`, `telefono`, `documento`) siguen en `usuario`; la tabla nueva almacena `tipo_documento`, `ciudad` y `fecha_actualizacion`. Al iniciar una base existente, `CREATE TABLE IF NOT EXISTS` añade la tabla sin eliminar los datos previos.

La ruta de imágenes de cada vehículo es relativa al frontend, por ejemplo `img/renault-duster.jpg`. Los archivos están en `frontend/img/`; no se copian al backend.

## 8. Ejecución local

### Backend

En una terminal PowerShell, desde la raíz:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

La API escucha en `http://127.0.0.1:5000`. La comprobación de estado es `http://127.0.0.1:5000/api/estado`.

### Frontend

En una segunda terminal, desde la raíz:

```powershell
cd frontend
py -m http.server 5199 --bind 127.0.0.1
```

Abre `http://127.0.0.1:5199/index.html`. No abras el HTML directamente con `file://`: el cliente necesita comunicarse con la API local.

### Pruebas backend

Desde `backend/`, después de instalar los requisitos:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Las pruebas usan bases SQLite temporales. El repositorio incluye pruebas para modelos, hash de contraseñas, cálculo de tarifas, fechas, autenticación, rutas de imágenes, lectura y actualización del perfil, persistencia, creación/finalización de reservas y traslapes. No se observan pruebas automatizadas del frontend. Este manual no afirma un resultado de ejecución de pruebas.

## 9. Cuentas de demostración

Las cuentas se crean en `backend/app/repositorios/datos_semilla.py`:

| Rol | Correo | Contraseña | Alcance |
|---|---|---|---|
| Cliente | `camila@email.com` | `rentcar2025` | Inicio de sesión y reservas del demo. |
| Administrador | `admin@rentcar.co` | `admin2026` | Entidad de rol administrador; no hay una interfaz ni endpoints administrativos implementados. |

## 10. Clases y conceptos POO presentes

El inventario detallado está también en [backend/README.md](../backend/README.md). Clases y conceptos principales:

- **Abstracción:** `Entidad` y `Repositorio[T]` son clases abstractas; declaran métodos que sus subclases implementan.
- **Herencia:** `Vehiculo`, `Usuario`, `Reserva` y `Pago` heredan de `Entidad`; `Cliente` y `Administrador` heredan de `Usuario`. Los repositorios de entidades heredan de `Repositorio[T]`; `PerfilRepositorio` administra la relación de perfil directamente.
- **Encapsulamiento de reglas:** entidades y servicios exponen métodos como `validar()`, `establecer_contrasena()`, `calcular_total()` y `ReservaServicio.crear()` para concentrar reglas de dominio.
- **Polimorfismo:** repositorios concretos implementan `_mapear()` con tipos distintos; `UsuarioRepositorio` reconstruye `Cliente` o `Administrador` según el rol guardado.
- **Enums y excepciones:** `EstadoReserva`, `EstadoVehiculo`, `EstadoPago`, `RolUsuario` y `MetodoPago` limitan valores de dominio. `ValidacionError`, `DisponibilidadError`, `AutenticacionError` y `NoEncontradoError` heredan de `RentCarError`.

Clases principales: `ConexionBD`; `Repositorio`, `VehiculoRepositorio`, `UsuarioRepositorio`, `PerfilRepositorio`, `ReservaRepositorio`, `PagoRepositorio` y `TarjetaRepositorio`; `AutenticacionServicio`, `PerfilServicio`, `CatalogoServicio`, `ReservaServicio` y `TarjetaServicio`; y las entidades `Vehiculo`, `Usuario`, `Cliente`, `Administrador`, `Reserva`, `Pago` y `Tarjeta`.

## 11. Endpoints implementados

Los endpoints se definen en `backend/app/__init__.py` y `backend/app/rutas/`. Las respuestas son JSON.

| Método | Ruta | Sesión | Entrada | Respuesta correcta |
|---|---|---|---|---|
| `GET` | `/` | No | Ninguna. | Información de la API: nombre, versión, estado y ruta de documentación. |
| `GET` | `/api/estado` | No | Ninguna. | Estado del servicio y tipo de base de datos. |
| `POST` | `/api/auth/login` | No | JSON o formulario: `email`, `contrasena`; `recordarme` opcional. | `200`: `mensaje` y `usuario`; credenciales incorrectas: `401` y `error`. |
| `POST` | `/api/auth/logout` | No | Ninguna. | `200`: mensaje de cierre y sesión limpiada. |
| `GET` | `/api/auth/me` | Sí | Cookie de sesión. | `200`: `usuario`; sin sesión: `401`. |
| `GET` | `/api/tarjetas` | Sí | Cookie de sesión. | `200`: `tarjetas` del usuario actual; sin sesión: `401`. |
| `POST` | `/api/tarjetas` | Sí | JSON de metadatos de tarjeta. | `201`: tarjeta guardada; `400` datos inválidos; `409` límite de tres. |
| `DELETE` | `/api/tarjetas/<id>` | Sí | ID entero propio en la ruta. | `200`: eliminada; `404` inexistente o perteneciente a otra cuenta. |
| `GET` | `/api/movimientos` | Sí | Cookie de sesión. | `200`: `movimientos` de pago asociados a reservas del usuario. |
| `GET` | `/api/perfil` | Sí | Cookie de sesión. | `200`: `perfil` del usuario actual; sin sesión: `401`. |
| `PUT` | `/api/perfil` | Sí | JSON: nombre, email, teléfono, tipo y número de documento, ciudad. | `200`: perfil actualizado; `400` inválido; `409` email duplicado. |
| `GET` | `/api/vehiculos` | No | Ninguna. | `200`: `vehiculos` disponibles. |
| `GET` | `/api/vehiculos/<id>` | No | ID entero en la ruta. | `200`: `vehiculo`; ID inexistente: `404`. |
| `GET` | `/api/reservas` | Sí | Cookie de sesión. | `200`: `reservas` del cliente; activa las confirmadas vigentes; sin sesión: `401`. |
| `POST` | `/api/reservas` | Sí | JSON descrito abajo. | `201`: `mensaje` y `reserva`; errores `400`, `401`, `404` o `409`. |
| `POST` | `/api/reservas/<id>/cancelar` | Sí | ID propio en la ruta; sin cuerpo. | `200`: reserva `CANCELADA`; `404` inexistente/ajena; `409` si no está pendiente o confirmada. |
| `POST` | `/api/reservas/<id>/finalizar` | Sí | ID de reserva en la ruta. | `200`: reserva `COMPLETADA`; `404` ajena/inexistente; `409` no está en curso. |

El cuerpo de `PUT /api/perfil` requiere todos los campos:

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

`tipo_documento` admite `CC`, `CE` o `PASAPORTE`. El cambio de correo también cambia el correo usado para iniciar sesión. El backend rechaza datos inválidos y correos asociados a otra cuenta.

### Tarjetas y movimientos

`POST /api/tarjetas` acepta solo metadatos, nunca el PAN completo ni CVV:

```json
{
  "titular": "Camila Torres",
  "marca": "Visa",
  "ultimos_cuatro": "4242",
  "mes_vencimiento": 9,
  "anio_vencimiento": 2028
}
```

Marcas permitidas: `Visa`, `Mastercard`, `American Express`, `Discover` y `Diners Club`. La tarjeta vence en formato mes/año, que debe ser actual o futuro. El backend aplica el máximo de tres dentro de una transacción `BEGIN IMMEDIATE`; la primera queda como principal. Al eliminar la principal, se promueve una tarjeta restante si existe. Las tarjetas y movimientos son privados por sesión.

`GET /api/movimientos` devuelve, por cada pago, `id`, `reserva_id`, `valor`, `fecha`, `metodo`, `estado`, `marca_tarjeta`, `ultimos_cuatro`, `vehiculo_marca` y `vehiculo_modelo`. La marca/modelo se consultan mediante `pago → reserva → vehiculo`, sin duplicar los datos del vehículo en `pago`. No hay endpoint para registrar cobros; reservar un vehículo no crea un pago.

Ejemplo de creación de reserva:

```json
{
  "vehiculo_id": 1,
  "fecha_inicio": "AAAA-MM-DD",
  "fecha_devolucion": "AAAA-MM-DD",
  "entrega": "DOMICILIO"
}
```

`entrega` admite `DOMICILIO` o `SEDE` y, si se omite, el backend usa `DOMICILIO`. El total no se recibe en la solicitud: se calcula en el servidor. Las reservas se serializan con `codigo` (por ejemplo, `RC-0001`).

### Códigos de error de reservas

- `400`: ID o datos inválidos, fechas incorrectas o entrega no admitida.
- `401`: falta la sesión.
- `404`: cliente o vehículo inexistente/no disponible; o reserva inexistente/no perteneciente al usuario al finalizar.
- `409`: el vehículo o el cliente tiene una reserva activa que se cruza con las fechas; o la reserva no está en curso para finalizarla.

## 12. Flujos principales

### Autenticación

1. `POST /api/auth/login` valida correo y contraseña mediante `AutenticacionServicio`.
2. `Usuario.verificar_contrasena()` compara el texto recibido con el hash guardado; el hash no se serializa al cliente.
3. Si es correcto, Flask guarda `usuario_id` en la sesión. El frontend incluye la cookie en las solicitudes.
4. Las páginas marcadas `data-requires-auth` consultan `GET /api/auth/me`; ante `401` vuelven a `index.html`.
5. El logout ejecuta `POST /api/auth/logout` y limpia la sesión.

No hay endpoints ni formularios funcionales de registro o recuperación de contraseña.

### Perfil personal

1. `perfil.html` consulta `GET /api/perfil` y presenta los datos personales guardados.
2. El formulario envía todos sus campos a `PUT /api/perfil`.
3. La ruta exige sesión; `PerfilServicio` valida campos y formatos.
4. `PerfilRepositorio` actualiza `usuario` y hace upsert de tipo de documento y ciudad en `perfil_usuario` dentro de una única transacción.
5. Si el correo ya pertenece a otra cuenta, la transacción se revierte y la API responde `409`. La página mantiene el formulario abierto y muestra el error.

### Catálogo

1. `GET /api/vehiculos` obtiene vehículos disponibles desde `VehiculoRepositorio`.
2. El frontend construye las tarjetas con nombre, tarifa, categoría, marca, color e imagen de la respuesta.
3. Los filtros se aplican localmente sobre las tarjetas ya cargadas.
4. El detalle se completa con el objeto `CARS` de `frontend/js/main.js`, indexado por slug; las fotos adicionales de galería son locales en `frontend/img/`.
5. El dashboard limita las recomendaciones a los tres primeros vehículos de la respuesta.

El panel visual de ubicación/fechas y el botón “Buscar carros” no están conectados a una consulta de disponibilidad. No se deben interpretar como un buscador de fechas funcional.

### Creación de reservas

1. El usuario abre el detalle de un vehículo y entra al formulario de alquiler.
2. La interfaz impide fechas anteriores al día actual y exige devolución posterior a la recogida.
3. El frontend envía solamente ID de vehículo, fechas y entrega (`DOMICILIO` o `SEDE`).
4. `ReservaServicio` valida el rango, la existencia del cliente, la disponibilidad del vehículo y la opción de entrega; calcula el total.
5. `ReservaRepositorio` comprueba, en una transacción `BEGIN IMMEDIATE`, que no se cruce con una reserva activa del vehículo ni con otra reserva activa del mismo cliente, y luego inserta la reserva.
6. La interfaz muestra éxito y cierra el modal solo ante `201`. Errores `400` y `409` se muestran en el modal; `401` ofrece regresar a iniciar sesión.

El cálculo es tarifa diaria × días, más 8 % de servicio y, para `DOMICILIO`, $25.000 COP. `SEDE` no agrega costo de entrega. Es un total de reserva, no un cobro.

Al listar las reservas del usuario, las reservas `CONFIRMADA` con `fecha_inicio <= hoy < fecha_devolucion` cambian a `EN_CURSO`. Así, una reserva confirmada que comienza hoy se muestra como alquiler actual. `PENDIENTE` no se activa automáticamente.

En “Mis viajes”, `POST /api/reservas/<id>/finalizar` registra la devolución marcando `EN_CURSO` como `COMPLETADA`. Solo funciona para una reserva en curso del usuario autenticado; no gestiona inspección, cargos, reembolsos ni pagos.

### Consulta y cancelación de próximos viajes

1. `viajes.html` asocia cada reserva con su vehículo mediante `vehiculo_id` y convierte las tarjetas `PENDIENTE` o `CONFIRMADA` en elementos interactivos accesibles por clic, Enter o barra espaciadora.
2. Al abrir una tarjeta, el modal de resumen muestra vehículo, código, fechas, tipo de entrega, estado y total. Solo los próximos viajes muestran **Cancelar reserva**; los completados conservan su resumen sin esa acción.
3. La acción solicita confirmación y envía `POST /api/reservas/<id>/cancelar`. La API exige sesión y verifica propiedad y estado.
4. `ReservaRepositorio` cambia el estado de forma condicional solo si sigue `PENDIENTE` o `CONFIRMADA`. Las reservas `CANCELADA` quedan persistidas y ya no bloquean fechas.
5. Si la operación tiene éxito, la tarjeta desaparece de próximos viajes y se informa el resultado. Ante `404` o `409`, el modal permanece abierto y muestra el error; `401` devuelve al inicio de sesión.

La cancelación no calcula reembolsos ni procesa pagos. Un alquiler `EN_CURSO` debe cerrarse mediante el registro de devolución, no se puede cancelar desde próximos viajes.

### Billetera

1. `billetera.html` carga en paralelo `GET /api/tarjetas` y `GET /api/movimientos`, enviando cookies de sesión.
2. Al agregar, el navegador reconoce la marca y los últimos cuatro dígitos localmente. Solo envía titular, marca, últimos cuatro y vencimiento a `POST /api/tarjetas`; no incluye el número completo ni CVV.
3. La eliminación solicita confirmación y ejecuta `DELETE /api/tarjetas/<id>`. Ambas operaciones actualizan la vista con la respuesta persistida.
4. Los movimientos se leen de `pago`, acotados por el cliente de la reserva. Se enriquecen con marca/modelo desde `vehiculo`.
5. Si la carga falla, la pantalla informa el error y ofrece reintentar. El límite de tres también se valida en backend; la interfaz lo refleja al alcanzar ese número.

## 13. Disponibilidad y traslapes

Se consideran activas las reservas `PENDIENTE`, `CONFIRMADA` y `EN_CURSO`. Hay traslape cuando la reserva existente comienza antes de la devolución nueva y termina después del inicio nuevo. Esta regla se aplica tanto al vehículo como al cliente, para evitar que un usuario reserve dos vehículos simultáneos. Por tanto, reservar a partir de la fecha exacta de devolución anterior se permite. Las reservas `COMPLETADA` y `CANCELADA` no bloquean fechas.

La reserva debe empezar en la fecha actual o posterior y la devolución debe ser posterior al inicio. El sistema guarda fechas, no horas; la disponibilidad se compara por rangos de días. La devolución de un alquiler en curso se registra como completación. Solo se pueden cancelar reservas `PENDIENTE` o `CONFIRMADA`; `EN_CURSO` y `COMPLETADA` no se pueden cancelar. Una cancelación no genera un reembolso.

## 14. Imágenes y persistencia

- Los archivos de imagen del demo están únicamente en `frontend/img/`.
- `imagen_url` en SQLite contiene rutas relativas como `img/mini-cooper.jpg`; Flask no sirve estos archivos.
- El frontend carga la imagen principal desde la API y conserva galerías adicionales locales por slug.
- La base persistente local está en `backend/datos/rentcar.db`; `.gitignore` excluye `backend/datos/*.db`.
- Los campos de cuenta y contacto se guardan en `usuario`; tipo de documento y ciudad en `perfil_usuario`, relacionado por `usuario_id`.
- `tarjeta` guarda usuario, titular, marca, últimos cuatro dígitos, vencimiento, indicador de principal y fecha de creación. No tiene columnas para PAN completo ni CVV.
- `pago` conserva la fecha, valor, estado, marca y últimos cuatro dígitos del medio asociado. El vehículo se relaciona mediante la reserva.
- No se encontró ORM ni una herramienta de migraciones. `ConexionBD.inicializar()` usa `CREATE TABLE IF NOT EXISTS`.

## 15. Limitaciones y problemas conocidos

- El backend se ejecuta en modo `debug=True`, con clave de desarrollo si no se establece `RENTCAR_SECRET_KEY`; no es configuración de producción.
- El cliente apunta a `127.0.0.1:5000`. GitHub Pages solo aloja archivos estáticos y no ejecuta Flask ni SQLite; no hay una URL de backend desplegada configurada.
- La ficha de detalles combina valores locales de demostración (por ejemplo, parte de las especificaciones) con catálogo de API.
- El panel de búsqueda del dashboard/catálogo no consulta disponibilidad. El aviso “Próximo viaje” del dashboard también es estático y no debe usarse como estado de una reserva.
- La administración de referencias de tarjeta y consulta de movimientos está conectada, pero no se autorizan cargos. Los pagos semilla son demostrativos; no se generan movimientos al crear una reserva.
- Notificaciones y estadísticas del perfil: demostrativas.
- Registro, recuperación de contraseña, pagos/reembolsos reales y cobro con tarjetas guardadas: **No implementado**.
- Despliegue productivo, navegadores oficialmente soportados, política de copias de seguridad y migraciones de esquema: **Pendiente de verificar**.

## 16. Referencias de implementación

- Fábrica Flask, configuración y sesiones: [backend/app/__init__.py](../backend/app/__init__.py).
- Ejecución local: [backend/run.py](../backend/run.py).
- Modelos y enums: [backend/app/modelos/](../backend/app/modelos/).
- SQLite y repositorios: [backend/app/repositorios/](../backend/app/repositorios/).
- Tarjeta y su servicio: [backend/app/modelos/tarjeta.py](../backend/app/modelos/tarjeta.py), [backend/app/servicios/tarjeta_servicio.py](../backend/app/servicios/tarjeta_servicio.py) y [backend/app/repositorios/repositorio.py](../backend/app/repositorios/repositorio.py).
- Rutas autenticadas de billetera: [backend/app/rutas/billetera.py](../backend/app/rutas/billetera.py).
- Semillado: [backend/app/repositorios/datos_semilla.py](../backend/app/repositorios/datos_semilla.py).
- Servicios y excepciones: [backend/app/servicios/](../backend/app/servicios/).
- Endpoints: [backend/app/rutas/](../backend/app/rutas/).
- Perfil personal: [backend/app/rutas/perfil.py](../backend/app/rutas/perfil.py), [backend/app/servicios/perfil_servicio.py](../backend/app/servicios/perfil_servicio.py) y el repositorio en [backend/app/repositorios/repositorio.py](../backend/app/repositorios/repositorio.py).
- Pruebas: [backend/tests/test_backend.py](../backend/tests/test_backend.py).
- Cliente y comportamiento frontend: [frontend/js/api.js](../frontend/js/api.js) y [frontend/js/main.js](../frontend/js/main.js).
- Inventario de clases: [backend/README.md](../backend/README.md).
