# RENTCAR Bogotá

Prototipo web de una experiencia de alquiler de vehículos en Bogotá. Incluye páginas para explorar carros, consultar viajes, ver una billetera y revisar un perfil.

## Sitio publicado

[Visitar RENTCAR Bogotá en GitHub Pages](https://renovatio-v.github.io/IBERO-RentCar_Bogota/)

## Funcionalidades

- Inicio con vehículos recomendados y formulario de búsqueda.
- Catálogo con filtros por tipo, marca y color.
- Modal de reserva con fechas, opciones de entrega y cálculo estimado; la API valida y guarda la reserva.
- Perfil conectado para consultar y actualizar datos personales.
- “Mis viajes” consulta las reservas, muestra el resumen de próximos viajes y permite cancelar reservas pendientes o confirmadas; también permite registrar la devolución de un alquiler en curso.
- Páginas de inicio de sesión, viajes, billetera y perfil. La billetera consulta tarjetas y movimientos en el backend.
- Diseño adaptable a distintos tamaños de pantalla.

El inicio de sesión, el perfil, el catálogo, las reservas y la gestión de tarjetas/movimientos requieren el backend Flask local descrito en el README principal. La billetera guarda únicamente metadatos de tarjeta (no número completo ni CVV); los movimientos son históricos de demostración. Notificaciones, estadísticas del perfil y pagos siguen siendo demostrativos; no se procesan pagos reales.

## Cómo verlo localmente

Desde la carpeta `frontend/`, ejecuta `py -m http.server 5199 --bind 127.0.0.1` y abre `http://127.0.0.1:5199/index.html`. Para usar las funciones conectadas también debes iniciar el backend; consulta las instrucciones del README principal.

## Tecnologías

- HTML
- CSS
- JavaScript (sin frameworks ni dependencias de instalación)

## Estructura del proyecto

```text
.
├── index.html       # Inicio de sesión y página de entrada
├── dashboard.html   # Dashboard principal
├── explorar.html    # Catálogo y filtros
├── viajes.html      # Mis viajes
├── billetera.html   # Billetera
├── perfil.html      # Perfil
├── login.html       # Inicio de sesión
├── css/
│   └── styles.css   # Estilos y diseño adaptable
└── js/
    ├── api.js       # Cliente HTTP para la API local
    └── main.js      # Interacciones y conexión de pantallas
```

## Créditos de imágenes

Las fotos de las galerías muestran los mismos modelos indicados en el catálogo. Se obtuvieron de Wikimedia Commons y se distribuyen bajo las licencias indicadas:

- Renault Duster / Dacia Duster III: fotos [1X7A2015](https://commons.wikimedia.org/wiki/File:Dacia_Duster_III_GIMS_2024_1X7A2015.jpg), [1X7A2016](https://commons.wikimedia.org/wiki/File:Dacia_Duster_III_GIMS_2024_1X7A2016.jpg) y [1X7A2248](https://commons.wikimedia.org/wiki/File:Dacia_Duster_III_GIMS_2024_1X7A2248.jpg), por Alexander Migl, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- Mazda CX-30: fotos [2024](https://commons.wikimedia.org/wiki/File:2024_Mazda_CX-30_Select_in_Platinum_Quartz,_front_left.jpg), [frontal](https://commons.wikimedia.org/wiki/File:2021_Mazda_CX-30_SKYACTIV-G_front.jpg) y [trasera](https://commons.wikimedia.org/wiki/File:2021_Mazda_CX-30_SKYACTIV-G_rear.jpg), por Mr.choppers y LuvsMG481, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- Chevrolet Onix: fotos [2023](https://commons.wikimedia.org/wiki/File:2023_Chevrolet_Onix_1.2_Ecotec_MT.jpg), [2022 LT](https://commons.wikimedia.org/wiki/File:2022_Chevrolet_Onix_1.2_LT_hatchback.jpg) y [2022 1.2](https://commons.wikimedia.org/wiki/File:2022_Chevrolet_Onix_1.2.jpg), por Just a Man y Maxi-Napo-99, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- MINI Cooper: fotos [2024](https://commons.wikimedia.org/wiki/File:2024_Mini_Cooper_S.jpg), [2024 trasera](https://commons.wikimedia.org/wiki/File:2024_Mini_Cooper_S_2.jpg) y [F66](https://commons.wikimedia.org/wiki/File:Mini_Hatch_(F66)_IMG_8785.jpg), por Calreyn88 y Alexander-93, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
