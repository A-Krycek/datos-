# ADR-005: Frontend SPA Vanilla, Identidad UIDE y Mitigación de Contenido Mixto

**Estado:** Aprobado  
**Fecha:** Noviembre 2026  
**Decisores:** Equipo EcoRAEE Cloud  

---

## 1. Contexto y Problema
El frontend debía ser liviano, rápido de desplegar tanto en Amazon S3 como en EC2 (`/app`), incorporar la identidad corporativa de la Universidad Internacional del Ecuador (UIDE) y garantizar un desplazamiento vertical fluido sin bloquear el viewport. Además, al publicar el frontend en un bucket S3 protegido con SSL (`https://`) y conectar con el backend en EC2 (`http://`), los navegadores modernos aplican bloqueo por seguridad de **Contenido Mixto (Mixed Content)**.

## 2. Decisión
* **Tecnología:** Se adoptó una arquitectura **Single Page Application (SPA) Vanilla** pura (HTML5, CSS3, JavaScript ES6+) sin dependencias pesadas de empaquetado, facilitando el alojamiento estático en Amazon S3 o montado en Uvicorn.
* **Diseño e Identidad:** Se aplicó la paleta oficial UIDE:
  * Vino Tinto Primario: `#920049`
  * Oro Oficial: `#E8A701`
  * Vino Oscuro de Fondo: `#240012`
  * Superficies Claras: `#F8FAFC`
* **Ergonomía de Scroll:** Se eliminaron las restricciones de `overflow: hidden; max-height: 100vh;` en `body` y contenedores, permitiendo un desplazamiento suave (`scroll-behavior: smooth; overflow-y: auto;`) con barra lateral `sticky` y scrollbars accesibles.
* **Mitigación de Contenido Mixto:** Se incorporó un detector proactivo en `app.js` (`checkHealth`) que identifica si la página corre en HTTPS pero el backend en HTTP, alertando amigablemente al usuario y ofreciendo redirección con un clic al endpoint HTTP de S3 Website (`http://ecoraee-frontend-uide.s3-website.us-east-2.amazonaws.com`).

## 3. Consecuencias
* Rendimiento ultrarrápido (carga en < 200 ms).
* Cero dependencias complejas de Node/Webpack en el cliente.
* Experiencia de usuario institucional coherente y usable en pantallas de escritorio y dispositivos móviles.
