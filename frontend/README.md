# EcoRAEE Cloud — Frontend SPA

Interfaz web ligera tipo Single Page Application (SPA) desarrollada con HTML5, CSS3 y JavaScript moderno sin frameworks pesados, diseñada para cumplir con los requerimientos del Proyecto Integrador.

## Características Principales
* **Identidad Institucional UIDE:** Paleta oficial Vino Tinto (`#920049`) y Dorado (`#E8A701`).
* **Desplazamiento Fluido:** Scroll vertical accesible en todas las vistas del dashboard.
* **Registro con Evidencia Fotográfica:** Captura de imágenes obligatoria vinculada a Amazon S3.
* **Detección de Contenido Mixto:** Aviso preventivo cuando el frontend se sirve en HTTPS y la API en HTTP.
* **Optimización de Red:** Visualización del flujo máximo y corte mínimo (algoritmo Edmonds-Karp).

## Despliegue en Amazon S3
1. Subir los archivos `index.html`, `styles.css`, `app.js` y el directorio `assets/` al bucket S3 configurado como sitio web estático.
2. Acceder mediante el endpoint HTTP de S3 Website para mantener compatibilidad con la API en EC2.
