# RENTCAR Bogotá

RENTCAR Bogotá es un prototipo para explorar vehículos y gestionar reservas de alquiler en Bogotá. Incluye una interfaz web estática y una API local en Flask con SQLite.

## Componentes

- **Frontend (`frontend/`)**: catálogo con filtros y galerías, autenticación, reservas y consulta de viajes. Las imágenes de demostración se guardan únicamente en `frontend/img/`; SQLite almacena sus rutas relativas (`img/<archivo>`).
- **Backend (`backend/`)**: API REST con sesiones, perfil personal, catálogo, reservas, cancelación de próximos viajes, referencias de tarjetas y consulta de movimientos históricos de demostración. Calcula tarifas, valida disponibilidad y permite registrar la devolución de un alquiler en curso.

## Documentación

- [Manual técnico](docs/manual-tecnico.md)
- [Manual de usuario](docs/manual-usuario.md)

## Inicio rápido

Desde la raíz del repositorio, inicia cada componente en una terminal PowerShell separada:

```powershell
# Terminal 1: backend
cd backend
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

```powershell
# Terminal 2: frontend
cd frontend
py -m http.server 5199 --bind 127.0.0.1
```

Abre `http://127.0.0.1:5199/index.html`.

## Ejecución local en Windows

Ejecuta cada componente en una terminal separada.

### Backend

Desde la raíz del repositorio:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

La API estará en `http://127.0.0.1:5000` y creará `backend/datos/rentcar.db` al iniciar.

### Frontend

Desde otra terminal, en la raíz del repositorio:

```powershell
cd frontend
py -m http.server 5199 --bind 127.0.0.1
```

Abre `http://127.0.0.1:5199/index.html`. El frontend local usa la API en `http://127.0.0.1:5000/api`.

### Pruebas del backend

Desde la carpeta `backend/`:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Cuentas de demostración

- Cliente: `camila@email.com` / `rentcar2025`
- Administrador: `admin@rentcar.co` / `admin2026`

El perfil permite consultar y actualizar datos personales. La billetera guarda metadatos de hasta tres tarjetas por usuario y muestra movimientos históricos de demostración; no almacena números completos ni CVV y no procesa pagos reales.

## GitHub Pages

[Ver el frontend en GitHub Pages](https://renovatio-v.github.io/IBERO-RentCar_Bogota/). GitHub Pages puede alojar el frontend estático, pero no puede ejecutar el backend Flask ni SQLite. Por eso, las funciones que dependen de la API local requieren iniciar el backend por separado; la publicación estática no proporciona un backend Flask.

Consulta los README de [`frontend/`](frontend/README.md) y [`backend/`](backend/README.md) para más detalles.
