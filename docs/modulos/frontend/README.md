# EcoRAEE Cloud — Frontend SPA

Interfaz web ligera tipo Single Page Application (SPA) desarrollada con HTML5, CSS3 y JavaScript moderno sin frameworks pesados, diseñada para cumplir con los requerimientos del Proyecto Integrador.

## Características Principales
* **Identidad Institucional UIDE:** Paleta oficial Vino Tinto (`#920049`) y Dorado (`#E8A701`).
* **Desplazamiento Fluido:** Scroll vertical accesible en todas las vistas del dashboard.
* **Registro con Evidencia Fotográfica:** El formulario exige una foto y permite previsualizarla. Compose guarda los archivos en un volumen local. El despliegue AWS usa S3 privado.
* **Detección de Contenido Mixto:** Aviso preventivo cuando el frontend se sirve en HTTPS y la API en HTTP.
* **Optimización de Red:** Visualización del flujo máximo y corte mínimo (algoritmo Edmonds-Karp).

## Manual completo del portal
* Consulta [`MANUAL_PORTAL_ECORAEE.md`](./MANUAL_PORTAL_ECORAEE.md) para ver el **manual de uso paso a paso** (roles, ciclo de vida RAEE, etiquetas QR, sesión) y la **guía técnica** de cómo está construida, cómo probar y cómo publicar la página en AWS S3 + CloudFront.

## Despliegue en Amazon S3 o Local
1. Para los cuatro servicios con Compose, abre `http://127.0.0.1:8080/app/`. El puerto 8000 corresponde al monolito de la Parte II (ver [`01_COMO_LEVANTAR_PROYECTO_EN_LOCAL_PASO_A_PASO.md`](../../guias_ejecucion_e_infraestructura/01_COMO_LEVANTAR_PROYECTO_EN_LOCAL_PASO_A_PASO.md)).
2. En AWS, abre la raíz de CloudFront. El script de publicación genera `config.js` en una copia de `produccion/frontend/vanilla/`. Consulta [`02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md`](../../guias_ejecucion_e_infraestructura/02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md).
