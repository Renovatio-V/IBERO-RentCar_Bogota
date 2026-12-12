# Manual de usuario — RENTCAR Bogotá

Guía para utilizar el prototipo RENTCAR Bogotá. No se requieren conocimientos de programación para consultar las pantallas, pero las funciones conectadas necesitan que el frontend y el backend estén iniciados.

## 1. ¿Qué permite hacer?

Con una cuenta de demostración puedes iniciar sesión, explorar vehículos, aplicar filtros, consultar detalles y galería, crear una reserva y revisar “Mis viajes”.

La aplicación es un prototipo: permite actualizar los datos personales, guardar reservas y administrar hasta tres referencias de tarjeta por cuenta en la base de datos local del backend. La billetera también consulta movimientos históricos de demostración. No almacena el número completo de las tarjetas ni el CVV y no procesa pagos reales. Las notificaciones y las estadísticas del perfil son demostrativas.

## 2. Requisitos para acceder

- Un navegador web moderno. Navegadores oficialmente compatibles: **Pendiente de verificar**.
- El frontend y el backend locales iniciados, o ayuda de la persona que administra la demostración.
- Para la demostración, usa la cuenta de cliente indicada en este manual.

La página pública de GitHub Pages puede mostrar archivos estáticos, pero no ejecuta el backend Flask. Para iniciar sesión y usar las funciones conectadas, se necesita el backend local.

## 3. Cómo abrir la aplicación

Si recibiste el proyecto descargado, inicia los dos componentes en terminales PowerShell separadas. Para la primera configuración, desde la raíz del proyecto:

**Terminal 1 — backend:**

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

**Terminal 2 — frontend:**

```powershell
cd frontend
py -m http.server 5199 --bind 127.0.0.1
```

Abre `http://127.0.0.1:5199/index.html`. Si la configuración ya está hecha, basta con iniciar el backend y el servidor del frontend en sus terminales. Mantén ambas terminales abiertas mientras usas la aplicación.

Si aparece un error de conexión, verifica que los dos servidores sigan ejecutándose y que estés usando la dirección local indicada.

## 4. Iniciar sesión

En la pantalla de entrada escribe:

- Correo: `camila@email.com`
- Contraseña: `rentcar2025`

La pantalla puede mostrar estos datos precargados para la demostración. Presiona **Ingresar**. Si las credenciales son correctas, se abre el dashboard; si no, aparece un mensaje dentro del formulario.

**Crear una cuenta y recuperar una contraseña: No implementado.** Los botones se muestran, pero no realizan esas operaciones.

[INSERTAR CAPTURA: pantalla de inicio de sesión]

Debe mostrar el formulario real de `index.html` con los campos de correo, contraseña y el área donde aparece un error de autenticación.

## 5. Consultar vehículos

En el dashboard puedes ver hasta tres vehículos recomendados. Para abrir el catálogo, selecciona **Explorar** o **Ver todos**.

En el catálogo puedes filtrar por:

1. **Tipo**
2. **Marca**
3. **Color**

El contador muestra cuántos resultados coinciden. Usa **Limpiar filtros** para volver a ver el catálogo completo.

El panel visual de ubicación y fechas y el botón **Buscar carros** no consultan disponibilidad. Para reservar, abre directamente el detalle del vehículo.
El aviso **Próximo viaje** del dashboard es demostrativo; consulta **Mis viajes** para ver las reservas registradas.

[INSERTAR CAPTURA: catálogo con filtros]

Debe mostrar las tarjetas de vehículos, los filtros de tipo/marca/color y el contador de resultados.

### Ver detalles y fotos

Selecciona una tarjeta o su botón **Ver vehículo** para abrir los detalles. Usa las miniaturas para cambiar la foto principal; selecciona la foto principal para abrirla ampliada. La información adicional de algunas especificaciones proviene de datos de demostración.

[INSERTAR CAPTURA: detalle de vehículo y galería]

Debe mostrar el modal real de un vehículo, sus fotos y las miniaturas que permiten recorrer la galería.

## 6. Crear una reserva

1. Abre el detalle del vehículo y selecciona **Alquilar vehículo**.
2. Elige la fecha de recogida. No puede ser anterior a hoy.
3. Elige una fecha de devolución posterior a la recogida.
4. Selecciona dónde recibir el vehículo:
   - **En mi ubicación actual (`DOMICILIO`)**: agrega $25.000 COP de entrega al cálculo.
   - **Recoger en sede (`SEDE`)**: no agrega costo de entrega.
5. Revisa el costo mostrado, que está marcado como **estimado**.
6. Presiona **Confirmar alquiler** y espera el resultado del servidor.

El backend calcula el total final y verifica que el vehículo esté disponible. La reserva solo se confirma cuando el servidor responde correctamente. Si las fechas se cruzan con otra reserva activa, el modal permanece abierto y muestra un mensaje para elegir otras fechas.
Tampoco se permite que tu cuenta tenga dos reservas activas que se crucen, aunque sean vehículos diferentes. Puedes reservar un rango futuro después de la fecha de devolución actual siempre que no se cruce con otro viaje activo.

El modal de reserva no procesa pagos. No ingreses datos de tarjetas en pantallas de demostración.

[INSERTAR CAPTURA: formulario de reserva]

Debe mostrar el selector de fechas, las dos opciones de entrega, el total estimado y el botón de confirmación.

## 7. Consultar “Mis viajes”

Abre **Mis viajes** para consultar las reservas asociadas a tu cuenta:

- **En curso**: alquileres con estado `EN_CURSO`. Una reserva confirmada pasa automáticamente a este estado al llegar su fecha de inicio y mientras no haya llegado su fecha de devolución.
- **Próximos viajes**: reservas `PENDIENTE` o `CONFIRMADA`.
- **Viajes anteriores**: reservas `COMPLETADA`.

Las tarjetas muestran el vehículo, fechas, tipo de entrega, estado y total. Selecciona una tarjeta de **Próximos viajes** para abrir su resumen; desde ahí puedes cancelar una reserva pendiente o confirmada. El resumen de los viajes completados no incluye la opción de cancelar. Una reserva recién creada aparecerá en próximos viajes al volver a cargar la página.

El alquiler **En curso** aparece destacado antes de próximos viajes e historial. Después de entregar el vehículo al propietario, selecciona **Registrar devolución** y confirma la acción en el aviso del navegador. La reserva pasará a viajes anteriores y podrás solicitar otra reserva para un rango válido; esto no realiza cobros ni devuelve dinero.

[INSERTAR CAPTURA: página Mis viajes]

Debe mostrar las secciones reales de viajes en curso, próximos y anteriores, con datos de demostración o una reserva creada durante la prueba.

## 8. Mensajes y validaciones

| Mensaje o situación | Qué hacer |
|---|---|
| Correo o contraseña incorrectos | Comprueba los datos de la cuenta de demostración. |
| No se puede conectar con RENTCAR | Verifica que backend y frontend estén iniciados en sus puertos locales. |
| Fechas inválidas | Selecciona una recogida de hoy o futura y una devolución posterior. |
| El vehículo o tu cuenta ya tiene una reserva activa en esas fechas | Selecciona otro intervalo sin cruces. El backend valida los traslapes antes de guardar. |
| Sesión expirada | Vuelve al inicio de sesión y autentícate otra vez. |
| No hay vehículos que coincidan con los filtros | Cambia o limpia los filtros. |
| No se puede cargar la billetera | Comprueba la conexión al backend y selecciona **Reintentar**. |
| Llegaste al límite de tarjetas | Elimina una tarjeta guardada antes de agregar otra; se permiten máximo tres por cuenta. |
| No se puede cancelar esta reserva | Solo se pueden cancelar reservas pendientes o confirmadas que pertenezcan a tu cuenta. |

## 9. Actualizar el perfil

En **Mi perfil**, presiona **Editar perfil**, modifica nombre, correo, teléfono, tipo y número de documento o ciudad, y selecciona **Guardar cambios**. La pantalla carga los valores guardados cada vez que la abres y los vuelve a mostrar al recargar la página. El correo actualizado será el que uses para iniciar sesión. Si el correo ya pertenece a otra cuenta o algún campo no es válido, aparecerá un error y los datos no se guardarán.

Los datos de cuenta y contacto se almacenan en la base de datos local del backend. No compartas información personal real en una instalación pública de demostración.

[INSERTAR CAPTURA: perfil y formulario de edición]

Debe mostrar los datos cargados de la cuenta y el formulario real de edición con los campos que se pueden guardar.

## 10. Usar la billetera

Abre **Billetera** para consultar los métodos guardados y los movimientos asociados a tu cuenta. Esta pantalla requiere conexión con el backend y una sesión iniciada.

### Agregar una tarjeta

1. Selecciona **Agregar tarjeta**.
2. Escribe el nombre del titular, el número de la tarjeta y su vencimiento.
3. Selecciona **Guardar tarjeta**. La pantalla reconoce una marca admitida y guarda únicamente el titular, marca, últimos cuatro dígitos y vencimiento.
4. La primera tarjeta guardada queda marcada como principal. Puedes guardar hasta tres tarjetas por cuenta. Como no hay cobros reales, usa datos de demostración y no ingreses una tarjeta real.

El número se usa solo en el navegador para reconocer la marca y obtener los últimos cuatro dígitos; no se envía al backend ni se almacena. No se solicita CVV. Estas referencias no se pueden usar para cobrar.

### Eliminar una tarjeta y consultar movimientos

Selecciona el ícono de eliminar de una tarjeta y confirma la acción. Si eliminas la principal y quedan otras, una de ellas pasa a ser principal. Los movimientos históricos se conservan.

La sección **Movimientos** muestra pagos de demostración registrados para reservas anteriores, con fecha, marca de tarjeta y vehículo. Crear una reserva no genera un pago ni un movimiento nuevo. Si la billetera no puede conectarse, aparece un mensaje y puedes seleccionar **Reintentar**.

[INSERTAR CAPTURA: billetera con tarjetas y movimientos]

Debe mostrar las tarjetas guardadas (sin número completo), la opción de agregar/eliminar, el máximo indicado y los movimientos históricos devueltos por la API; no agregues una captura con datos personales reales.

## 11. Limitaciones actuales

- Registro de cuentas, recuperación de contraseña y cambio de contraseña: **No implementado**.
- No se pueden cancelar alquileres en curso o completados. El botón de devolución solo registra la reserva como completada; no realiza inspecciones ni cargos.
- Cobros, pagos y reembolsos reales: **No implementado**. Las referencias de tarjeta guardadas solo contienen metadatos y los movimientos actuales son pagos históricos de demostración.
- Las reservas usan fechas sin horas; la validación de traslapes tiene precisión de días.
- Búsqueda de disponibilidad por ubicación y fechas desde el panel visual: **No implementado**.
- Las estadísticas, notificaciones, nivel y algunos datos visuales del perfil son de demostración.
- GitHub Pages no ejecuta el backend. La interfaz publicada no se conecta a un backend remoto configurado.

## 12. Preguntas frecuentes

### ¿Puedo registrarme desde la pantalla?

No. El botón aparece, pero el registro no está implementado. Usa la cuenta de demostración.

### ¿Qué hago si olvidé la contraseña?

La recuperación de contraseña no está implementada. Para la demostración, utiliza las credenciales indicadas en la sección de inicio de sesión.

### ¿Puedo cancelar un próximo viaje?

Sí. Abre la tarjeta de un próximo viaje y selecciona **Cancelar reserva** en el resumen. Solo puedes cancelar una reserva pendiente o confirmada de tu cuenta. No se realizan cobros ni reembolsos.

### ¿Se realizará un cobro al confirmar?

No. El total mostrado antes de confirmar es una estimación; el backend calcula y guarda el total de la reserva. No hay integración de pagos.

### ¿La billetera guarda mis tarjetas?

Guarda hasta tres referencias por cuenta con titular, marca, últimos cuatro dígitos y vencimiento. No envía ni almacena el número completo o CVV, y no permite realizar cobros.

### ¿Se generan movimientos al crear una reserva?

No. La lista muestra únicamente movimientos históricos de demostración que ya están guardados en la base de datos.

### ¿Se guardan mis cambios de perfil?

Sí. Los datos personales se guardan en la base local del backend. Las estadísticas y nivel del perfil siguen siendo demostrativos.

### ¿Puedo marcar un alquiler como devuelto?

Sí. En “Mis viajes”, abre el alquiler actual, selecciona **Registrar devolución** y confirma después de entregar el vehículo. El sistema cambia su estado a completado; no realiza un pago ni una inspección.

### ¿Por qué GitHub Pages muestra la página, pero no puedo iniciar sesión?

GitHub Pages aloja archivos estáticos; no ejecuta la API Flask. Además, el frontend actual apunta a `http://127.0.0.1:5000/api`, que se refiere al propio equipo del navegador. Inicia el backend local para usar las funciones conectadas.
