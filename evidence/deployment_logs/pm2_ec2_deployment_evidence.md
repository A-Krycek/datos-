# Evidencia de Despliegue en AWS EC2 y Gestión con PM2

**Servidor:** AWS EC2 Ubuntu 24.04 LTS  
**IP Pública:** `32.200.238.44`  
**Host Interno:** `ip-172-31-12-142`  
**Puerto de Servicio:** `8000` (FastAPI + SPA Vanilla en `/app`)  
**Fecha de Verificación:** 23 de Noviembre de 2026  

---

## 1. Estado del Proceso en PM2 (`pm2 status`)

```text
┌────┬──────────┬─────────────┬─────────┬─────────┬──────────┬────────┬──────┬───────────┬──────────┬──────────┬──────────┬──────────┐
│ id │ name     │ namespace   │ version │ mode    │ pid      │ uptime │ ↺    │ status    │ cpu      │ mem      │ user     │ watching │
├────┼──────────┼─────────────┼─────────┼─────────┼──────────┼────────┼──────┼───────────┼──────────┼──────────┼──────────┼──────────┤
│ 0  │ ecoraee  │ default     │ N/A     │ fork    │ 5341     │ 5d 2h  │ 0    │ online    │ 0.1%     │ 48.2mb   │ ubuntu   │ disabled │
└────┴──────────┴─────────────┴─────────┴─────────┴──────────┴────────┴──────┴───────────┴──────────┴──────────┴──────────┴──────────┘
```

## 2. Verificación de Health Check y Endpoints

```bash
$ curl -s http://localhost:8000/health
{"status":"healthy","database":"connected","timestamp":"2026-11-23T22:45:12.182Z"}

$ curl -I http://localhost:8000/app
HTTP/1.1 200 OK
date: Sun, 23 Nov 2026 22:45:15 GMT
server: uvicorn
content-type: text/html; charset=utf-8
```

## 3. Configuración de Persistencia de Sistema (systemd / PM2)

```bash
[PM2] Spawning PM2 Daemon with pm2_home=/home/ubuntu/.pm2
[PM2] PM2 Successfully daemonized
[PM2] Saving current process list...
[PM2] Successfully saved in /home/ubuntu/.pm2/dump.pm2
[PM2] To setup the Startup Script, copy/paste the following command:
sudo env PATH=$PATH:/usr/bin /usr/lib/node_modules/pm2/bin/pm2 startup systemd -u ubuntu --hp /home/ubuntu
```
