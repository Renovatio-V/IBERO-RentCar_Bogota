# RENTCAR Bogotá

RENTCAR Bogotá es un prototipo de una plataforma para explorar y alquilar vehículos en Bogotá. El proyecto incluye una interfaz web y un backend local que demuestra la gestión del catálogo, usuarios y reservas.

## Componentes

- **`frontend/`**: sitio adaptable hecho con HTML, CSS y JavaScript. Permite explorar vehículos, filtrar el catálogo, ver galerías de fotos y recorrer pantallas de reservas, viajes, perfil y billetera. Sus datos y acciones son demostrativos y no procesa pagos.
- **`backend/`**: API REST en Python, Flask y SQLite. Incluye autenticación con sesiones, catálogo, creación y consulta de reservas, validación de disponibilidad y cálculo de tarifas en el servidor. Consulta su README para endpoints, cuentas de demostración y detalles de ejecución.

El backend y el frontend se ejecutan por separado; el prototipo visual no requiere instalar dependencias. Consulta el README de cada carpeta para información específica.

## Inicio rápido

Para ver la interfaz, abre `frontend/index.html` en un navegador.

Para ejecutar la API en Windows, desde `backend/`:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python run.py
```

La API estará disponible en `http://127.0.0.1:5000`. Para ejecutar sus pruebas:

```powershell
.venv\Scripts\python -m unittest discover -s tests -v
```

## Demo en línea

[Visitar RENTCAR Bogotá](https://renovatio-v.github.io/IBERO-RentCar_Bogota/)
