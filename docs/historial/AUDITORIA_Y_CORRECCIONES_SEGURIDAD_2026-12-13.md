# EcoRAEE Cloud · Auditoría de Seguridad y Correcciones Post-v005

13 de diciembre de 2026 · Base: `upstream/main` (`7b9b732` / v005) · [Correcciones v005 previas](CORRECCIONES_WEB_V005.md)

Tras verificar los 30 hallazgos funcionales de [PRUEBAS_WEB_2026-12-13.md](PRUEBAS_WEB_2026-12-13.md) en la versión v005, se realizó una auditoría funcional y de seguridad independiente sobre los microservicios, el gateway Nginx, la capa Serverless, CloudFormation y el frontend SPA, corrigiendo 12 hallazgos adicionales de seguridad/validación (`SEC-01` a `SEC-12`) y 3 detalles menores de interfaz (`WEB-22`, `WEB-24`, `WEB-27`).

## Resumen de cambios aplicados

| ID | Área | Cambio realizado |
|---|---|---|
| **SEC-01** | Evidencias PDF | `evidences-service` valida estructura real de PDF (`%PDF-`, `%%EOF`) y rechaza contenido activo (`/JavaScript`, `/JS`, `/Launch`, `/OpenAction`, `/AA`) con HTTP `422`. La descarga local responde con `Content-Security-Policy: default-src 'none'; sandbox` y `Content-Disposition: attachment` para PDFs (también en URLs prefirmadas de S3). |
| **SEC-02** | Gateway Nginx | `nginx.conf` desactiva `server_tokens`, añade `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy` y `Content-Security-Policy` compatible con la SPA. |
| **SEC-03** | Segregación de funciones (SoD) | `ROL_AUDITOR` pasa a solo lectura: se retira de `POST /api/v1/devices/final-destination`, `GET /api/v1/evidences/check-photo/{id}` y `DELETE /api/v1/evidences/{id}`, y se actualiza `canClose()` en el frontend. El borrado de evidencias queda restringido a `ROL_ADMIN`. |
| **SEC-04** | Baja lógica | `DELETE /api/v1/devices/{identifier}` usa el esquema `BajaDispositivoRequest` con `str_strip_whitespace=True`, rechazando motivos vacíos o de solo espacios con HTTP `422`. |
| **SEC-05** | Fuerza bruta en login | `auth-service` limita los intentos fallidos por `(IP, usuario)` (5 intentos / 60 s por defecto, HTTP `429` + `Retry-After`) y `nginx.conf` aplica `limit_req_zone` sobre `/api/v1/auth/login`. |
| **SEC-06** | Cierre de sesión real | Se añade `POST /api/v1/auth/logout` que incrementa `version_sesion` e invalida inmediatamente los JWT previos; el frontend lo invoca al pulsar «Salir» y al cambiar de usuario. |
| **SEC-07** | Validación de rangos y longitudes | `DispositivoCreate` y `DispositivoUpdate` validan `id_modelo >= 1`, `1 <= id_condicion <= 4`, `id_lote >= 1`, `id_centro_inicial >= 1`, `specs <= 500` y `observaciones <= 2000`. |
| **SEC-08** | Llamadas internas por QR | `evidences-service` valida el formato básico del QR y codifica con `quote(..., safe="")` al consultar `devices-service`; `devices-service` hace lo propio al consultar `evidences-service`. |
| **SEC-09** | Exportación CSV segura | `exportDevicesCsv()` en `app.js` usa `escapeCsvCell()` para neutralizar fórmulas (`=`, `+`, `-`, `@`, `\t`, `\r` — CWE-1236), escapar comillas (`""`) sin corrupción HTML y revocar el `blob:` URL. |
| **SEC-10** | Docs en producción y CORS Lambda | `docs_url` y `openapi_url` se desactivan automáticamente cuando `ENVIRONMENT=production`. Las Lambdas `compliance_certificate` y `traceability_audit` ya no emiten `Access-Control-Allow-Origin: *` si falta `CORS_ALLOW_ORIGIN`. |
| **SEC-11** | Security Group ECS | `04_cloudformation_microservices_ecs.yaml` reemplaza la regla amplia `10.0.0.0/16` en `ECSTasksSecurityGroup` por un recurso `AWS::EC2::SecurityGroupIngress` auto-referenciado entre tareas ECS. |
| **SEC-12** | Borrado seguro en disco local | `eliminar_evidencia` en `evidences-service` comprueba `target.resolve().is_relative_to(root)` antes de borrar archivos locales. |
| **WEB-22 / 24 / 27** | Pulido final de UI | `applyLeastPrivilege()` deshabilita también `#btnDashNewDevice` sin permisos de registro; las tarjetas de perfil y casos de prueba soportan activación por teclado (`Enter`/Espacio + `tabindex="0"`); `populateBatchSelectors()` asigna texto plano sin doble escape `&amp;`. |

## Archivos modificados

- Backend y esquemas: [schemas.py](../../produccion/microservices/shared/schemas.py), [auth-service/app/main.py](../../produccion/microservices/auth-service/app/main.py), [devices-service/app/main.py](../../produccion/microservices/devices-service/app/main.py), [evidences-service/app/main.py](../../produccion/microservices/evidences-service/app/main.py), [network-service/app/main.py](../../produccion/microservices/network-service/app/main.py)
- Gateway e infraestructura: [nginx.conf](../../produccion/microservices/gateway/nginx.conf), [04_cloudformation_microservices_ecs.yaml](../../produccion/infrastructure/aws/cloudformation/04_cloudformation_microservices_ecs.yaml), [compliance_certificate/handler.py](../../produccion/serverless/functions/compliance_certificate/handler.py), [traceability_audit/handler.py](../../produccion/serverless/functions/traceability_audit/handler.py)
- Frontend SPA: [app.js](../../produccion/frontend/vanilla/app.js), [index.html](../../produccion/frontend/vanilla/index.html)
- Pruebas automatizadas: [test_microservices_integration.py](../../tests/microservices/test_microservices_integration.py), [test_serverless_handlers.py](../../tests/serverless/test_serverless_handlers.py)

## Verificación

1. Análisis estático y suite automatizada tras las ediciones:
   - `node --check produccion/frontend/vanilla/app.js`
   - `ruff check produccion tests`
   - `pytest -v` (incluye pruebas nuevas para `SEC-01`, `SEC-03`, `SEC-04`, `SEC-05`, `SEC-06`, `SEC-07` y `SEC-10`)
2. Pruebas en vivo sobre los cuatro microservicios y el frontend en `http://127.0.0.1:8080/app/` (API + navegador Chrome).
3. En un entorno con Docker activo, reconstruir el stack completo (`docker compose up -d --build --wait` desde `produccion/`) para aplicar las nuevas cabeceras y rate limiting de Nginx junto con los microservicios actualizados.
