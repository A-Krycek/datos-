# ADR-004: Despliegue en Amazon EC2 y Gestión de Procesos con PM2

**Estado:** Aprobado  
**Fecha:** 23 de Noviembre de 2026  
**Decisores:** Equipo EcoRAEE Cloud  

---

## 1. Contexto y Problema
En el servidor de producción AWS EC2 (`ip-172-31-12-142`, Ubuntu 24.04 LTS), el backend se ejecutaba como un proceso manual en background mediante `uvicorn` desde el entorno virtual `venv`. Ante un reinicio de la instancia, caída por excepción o desconexión SSH, el servicio quedaba fuera de línea sin monitoreo ni autorrecuperación automática.

## 2. Decisión
* Se instaló **PM2** globalmente vía Node.js/npm en la instancia EC2.
* Se configuró el proceso de Uvicorn bajo el identificador `ecoraee` apuntando al entorno virtual:
  ```bash
  pm2 start ./venv/bin/uvicorn --name "ecoraee" -- app.main:app --host 0.0.0.0 --port 8000
  ```
* Se activó la persistencia ante reinicios del sistema operativo con `pm2 save` y `pm2 startup`.
* Se estableció un flujo estándar simplificado de despliegue continuo mediante `git pull origin main && pm2 restart ecoraee`.

## 3. Consecuencias
* Alta disponibilidad y autorrecuperación automática del backend sin intervención manual.
* Acceso inmediato a métricas de CPU/memoria (`pm2 status`) y centralización de logs (`pm2 logs ecoraee`).
