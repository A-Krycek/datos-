# EcoRAEE Cloud — Frontend SPA

Interfaz web ligera tipo Single Page Application (SPA) desarrollada con HTML5, CSS3 y JavaScript moderno sin frameworks pesados, diseñada para cumplir con los requerimientos del Proyecto Integrador.

## Características Principales
* **Identidad Institucional UIDE:** Paleta oficial Vino Tinto (`#920049`) y Dorado (`#E8A701`).
* **Desplazamiento Fluido:** Scroll vertical accesible en todas las vistas del dashboard.
* **Registro con Evidencia Fotográfica:** Captura de imágenes obligatoria vinculada a Amazon S3.
* **Detección de Contenido Mixto:** Aviso preventivo cuando el frontend se sirve en HTTPS y la API en HTTP.
* **Optimización de Red:** Visualización del flujo máximo y corte mínimo (algoritmo Edmonds-Karp).

## Despliegue en Amazon S3 o Local
1. Para pruebas locales integradas, el backend monta automáticamente el frontend en `http://localhost:8000/app` (ver [`01_COMO_LEVANTAR_PROYECTO_EN_LOCAL_PASO_A_PASO.md`](../docs/guias_ejecucion_e_infraestructura/01_COMO_LEVANTAR_PROYECTO_EN_LOCAL_PASO_A_PASO.md)).
2. Para despliegue en AWS S3 / CloudFront HTTPS, configura `frontend/vanilla/config.js` y sigue [`02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md`](../docs/guias_ejecucion_e_infraestructura/02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md).
