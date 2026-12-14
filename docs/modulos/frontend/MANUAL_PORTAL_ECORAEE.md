# EcoRAEE Cloud — Manual Completo del Portal Web (Uso, Arquitectura y Publicación)

Este manual cubre tanto **cómo usar el portal web paso a paso** (Parte 1) como **cómo está construida la página, cómo modificarla, probarla en local y publicarla en AWS S3 + CloudFront** (Parte 2).

---

## Parte 1 · Manual de Uso del Portal Web (Operación Paso a Paso)

### 1.1 Acceso e inicio de sesión
- **URL pública en AWS:** `https://d1h1oapukkaurm.cloudfront.net/`
- **URL local (Docker Compose):** `http://127.0.0.1:8080/app/`
- Al entrar sin autenticar, el usuario aparece como **`Visitante` (`ROL_VISITANTE`)** sin permisos de operación.
- Para autenticarse:
  1. Verifica en la esquina superior derecha que el indicador muestre **`Autenticación en línea`** (verde).
  2. Haz clic en **`Cambiar sesión`**, ingresa usuario y contraseña y pulsa iniciar sesión.
- **Comportamiento de la sesión:**
  - **Al actualizar la página (`F5` / recargar):** la sesión **se mantiene** mediante `sessionStorage` (`ecoraee_session_token`), validando el token contra `GET /api/v1/auth/me` y recargando los datos desde la base de datos.
  - **Al cerrar la pestaña o ventana del navegador:** la sesión **se cierra automáticamente** (`sessionStorage` se limpia).
  - **Al pulsar `Salir` o cambiar la contraseña:** se revoca el token en `POST /api/v1/auth/logout`, se limpia `sessionStorage` y se recarga el portal como visitante.

### 1.2 Roles y permisos (Principio de Mínimo Privilegio / RBAC)

| Rol | Qué puede hacer en el portal | Restricciones clave |
|---|---|---|
| **`ROL_ADMIN`** | Gestión integral: registrar equipos y lotes, editar, dar de baja lógica, trasladar centros, registrar destino final, borrar evidencias y consultar todo. | **RN-02:** No puede emitir dictámenes técnicos de taller (`403`). |
| **`ROL_OPERADOR`** | Registrar lotes y dispositivos con foto obligatoria, editar fichas y subir evidencias. | No traslada entre centros, no cierra destinos finales ni da de baja. |
| **`ROL_TECNICO`** | Evaluar equipos en **Taller y Evaluación Técnica** (`ENCENDIDO`, clasificación, piezas) y adjuntar evidencias. | No registra equipos nuevos, no traslada ni cierra destinos finales. |
| **`ROL_LOGISTICA`** | Ejecutar traslados entre centros (**Logística y Traslados**) y registrar cierres (**Destino Final y Certificación**). | No evalúa equipos en taller ni elimina registros. |
| **`ROL_AUDITOR`** | Solo lectura: consultar Dashboard, catálogo, trazabilidad, etiquetas QR, red Edmonds-Karp e informes de cumplimiento. | **SEC-03:** No puede crear, editar, evaluar, trasladar ni cerrar equipos. |
| **`ROL_VISITANTE`** | Vista previa sin sesión autenticada. | Cualquier operación con la API exige iniciar sesión. |

### 1.3 Recorrido por las 10 vistas y ciclo completo de un equipo RAEE

1. **Dashboard Ejecutivo (`view-dashboard`)**
   - Muestra los indicadores principales: **Total RAEE Captado (kg)**, **Equipos Gestionados**, **Tasa de Reutilización (%)**, **Tasa de reciclaje (%)**, **Capacidad Logística Semanal** y gráficos de distribución por categoría y fase del ciclo de vida.
   - Botón **`Actualizar Métricas`** para refrescar datos desde la API y **`Nuevo Dispositivo`** (habilitado solo para `ROL_ADMIN` y `ROL_OPERADOR`).

2. **Lotes de Recepción (`view-batches`)**
   - Permite crear lotes asociados a un centro de acopio y filtrar el catálogo por lote. Los códigos de lote rechazan espacios en blanco.

3. **Catálogo de Dispositivos — CRUD (`view-devices`)**
   - **Alta de dispositivo:** exige modelo, condición, centro inicial, peso (`0.05` a `300` kg) y **fotografía o PDF obligatorio** (JPG, PNG, WebP o PDF hasta `5 MiB`, con vista previa previa al envío). El formulario crea primero el registro y luego sube la evidencia a `evidences-service` (S3 privado en AWS). Si falla la subida de foto, se puede reintentar sin duplicar el dispositivo.
   - **Filtros y exportación:** búsqueda por texto, estado, categoría, centro o lote; exportación CSV protegida contra inyección de fórmulas (`escapeCsvCell`).
   - **Edición y baja lógica:** la edición controla concurrencia mediante número de revisión (`409` si cambió en otra sesión); la baja lógica (`ROL_ADMIN`) exige motivo obligatorio sin espacios vacíos y pasa el equipo a `BAJA_TECNICA`.
   - **Etiqueta QR (`Detalle y QR`):** abre el modal con la etiqueta generada localmente por [`qr.js`](../../../produccion/frontend/vanilla/qr.js) (`#qr=<CODIGO_QR>`), permitiendo **descargar PNG** o **imprimir**.

4. **Taller y Evaluación Técnica (`view-technical`)**
   - Exclusivo de **`ROL_TECNICO`**. Selecciona el QR del equipo, registra si enciende, la clasificación (`REUTILIZABLE`, `REPARABLE`, `RECICLABLE` o `NO_RECUPERABLE`), piezas evaluadas y autorización expresa de donación (**RN-04**: un equipo no recuperable o que no enciende no puede marcarse como donable).

5. **Logística y Traslados (`view-logistics`)**
   - Disponible para **`ROL_ADMIN`** y **`ROL_LOGISTICA`**. Registra manifiestos de movimiento entre centros activos conservando el historial persistente de custodia en PostgreSQL.

6. **Destino Final y Certificación (`view-destination`)**
   - Disponible para **`ROL_ADMIN`** y **`ROL_LOGISTICA`**. Registra el receptor, número de acta/certificado, tipo de destino y observaciones con validación de fecha en zona horaria `America/Guayaquil`.
   - Antes de cerrar, el backend valida el último dictamen técnico (**RN-04**) y que exista al menos una evidencia legible con huella SHA-256 verificada; al confirmar emite el evento `FINAL_DESTINATION_RECORDED` hacia **Amazon SQS**.

7. **Trazabilidad Ininterrumpida (`view-traceability`)**
   - Permite rastrear por código QR, número de serie o usando **`Escanear QR`** (cámara en HTTPS/localhost o leyendo una imagen PNG/JPG/WebP descargada).
   - Muestra la línea de tiempo completa (`historial_estado`), el dictamen, el destino, la **galería de evidencias** (servida mediante **Presigned URLs** temporales de 15 minutos en S3) y el **Informe de Cumplimiento Serverless** (`CERRADO_CERTIFICADO` cuando DynamoDB contiene `FINAL_DESTINATION_RECORDED`, o `EN_SEGUIMIENTO` mientras falte el evento de cierre).

8. **Optimización de Red — Edmonds-Karp (`view-network`)**
   - Consulta `network-service` y compara el flujo máximo semanal en escenario **`BASE`** (hasta `3,100 kg/sem` en el ejemplo de campus) y **`CONTINGENCIA`** (hasta `2,000 kg/sem`), junto con las aristas activas y cuellos de botella (corte mínimo).

9. **Inclusión y Casos de Prueba (`view-accessibility`)**
   - Resume los controles de accesibilidad (navegación por teclado, contraste institucional, etiquetas ARIA) y la matriz de casos de prueba de referencia (`CP-01` a `CP-15`).

10. **Mi Perfil / Mis Datos (`view-profile`)**
    - Permite actualizar nombres, apellidos, correo, teléfono y dirección (`POST /api/v1/auth/me`) y cambiar la contraseña (`POST /api/v1/auth/password`, mínimo 12 caracteres y máximo 72 bytes), invalidando las sesiones anteriores.

### 1.4 Solución rápida de problemas comunes
- **No ves un cambio recién publicado en CloudFront:** pulsa `Ctrl + F5` (recarga forzada) para limpiar la caché del navegador tras completar la invalidación.
- **La cámara del lector QR no abre:** el navegador exige contexto seguro (`HTTPS` o `localhost`). En móviles o sin permiso de cámara, usa **Leer una foto** y selecciona la imagen PNG de la etiqueta.
- **Error `403`, `409` o `422`:** `403` indica restricción de rol (p. ej. un administrador intentando evaluar); `409` indica conflicto de estado, regla de negocio (`RN-04`) o edición concurrente; `422` indica campos inválidos o motivo vacío.

---

## Parte 2 · Manual Técnico: Cómo Está Hecha y Cómo Modificar / Publicar la Página

### 2.1 Estructura de archivos (`produccion/frontend/vanilla/`)

| Archivo | Función dentro del portal |
|---|---|
| [`index.html`](../../../produccion/frontend/vanilla/index.html) | Estructura semántica de las 10 vistas (`<section id="view-*" class="content-view">`), barra lateral, encabezado y modales (`modalLogin`, formularios CRUD, detalle, escáner QR, certificado imprimible). |
| [`styles.css`](../../../produccion/frontend/vanilla/styles.css) | Sistema visual con identidad institucional **UIDE** (Vino Tinto `#920049` y Dorado `#E8A701`), diseño responsivo móvil/escritorio, tarjetas KPI, galería `.evidence-card` y estilos `@media print` para etiquetas/actas. |
| [`config.js`](../../../produccion/frontend/vanilla/config.js) | Configuración externa inmutable (`window.ECORAEE_CONFIG = Object.freeze({...})`) con `apiBaseUrl`, `serverlessBaseUrl`, `bucketName` y `architectureMode`. En local queda vacío para usar el mismo origen; en AWS el despliegue genera la versión del entorno sin tocar `app.js`. |
| [`app.js`](../../../produccion/frontend/vanilla/app.js) | Lógica completa de la SPA en JavaScript ES6+ sin compilación (*zero-build*): resolución de URL (`resolveApiBaseUrl()`), cliente HTTP `ApiService`, persistencia de sesión en `sessionStorage` (`restoreSessionOnReload()`), control RBAC (`applyLeastPrivilege()`), sanitización XSS (`escapeHtml()`, `escapeCsvCell()`, `safeExternalUrl()`) y renderizado de vistas. |
| [`qr.js`](../../../produccion/frontend/vanilla/qr.js) | Módulo `DeviceQR`: genera etiquetas QR en `<canvas>` con enlace `#qr=<CODIGO_QR>`, descarga PNG, impresión y lectura por cámara o archivo de imagen con protección de origen exacto. |
| `vendor/qr-codec.min.js` | Empaquetado local de las librerías `qrcode-generator` y `jsQR` (con sus licencias `LICENSE-qrcode-generator.txt` y `LICENSE-jsQR.txt`) para no depender de CDNs externos. |
| `assets/` | Logos institucionales (`uide_icon.png`, `uide_logo.jpg`). |

### 2.2 Cómo funciona internamente la SPA sin frameworks
1. **Resolución de API (`resolveApiBaseUrl()`):** si el sitio corre en `:8080` o `:8000`, consume `/api/v1` en el mismo origen; en AWS lee `window.ECORAEE_CONFIG.apiBaseUrl` (CloudFront `/api/v1/*` → ALB → ECS Fargate).
2. **Navegación sin recargas (`navigateTo(viewId)`):** todos los botones `.nav-item[data-view]` alternan la clase `.active` sobre `#view-<viewId>` y ejecutan la función de renderizado correspondiente (`renderDashboard()`, `renderDevicesTable()`, etc.).
3. **Seguridad en el navegador:**
   - Todo texto dinámico insertado en HTML pasa por `escapeHtml()` o usa `textContent` / `replaceChildren()` para evitar XSS.
   - Los enlaces de evidencias se validan con `safeExternalUrl()` (`https:`, `http:`, `blob:`).
   - El JWT se conserva solo en `sessionStorage` (nunca en `localStorage`) y únicamente se restaura en recargas (`isPageReload()`), cerrándose al cerrar la ventana o al navegar desde cero.

### 2.3 Cómo probar cambios localmente
Desde la raíz del repositorio en PowerShell:

```powershell
# 1. Validar sintaxis JavaScript antes de subir o probar
node --check produccion/frontend/vanilla/app.js
node --check produccion/frontend/vanilla/qr.js

# 2. Levantar el entorno completo con Docker Compose (gateway Nginx en :8080)
Set-Location produccion
docker compose up -d --build --wait
```

Luego abre `http://127.0.0.1:8080/app/` en el navegador. *(En Compose, Nginx sirve directamente `produccion/frontend/vanilla/` en `/app/` y redirige `/api/v1/*` a los 4 microservicios).*

### 2.4 Cómo publicar cambios a AWS (S3 privado + CloudFront OAC)

El bucket S3 del frontend (`ecoraee-frontend-spa-<env>-<ACCOUNT_ID>`) es **privado** y solo es accesible a través de **Amazon CloudFront**.

#### Opción A — Actualizar un único archivo editado (por ejemplo `app.js` o `styles.css`, sin pisar `config.js`)
```powershell
$Bucket = "ecoraee-frontend-spa-dev-<ACCOUNT_ID>"
$DistId = "<CLOUDFRONT_DISTRIBUTION_ID>"

aws s3 cp "produccion/frontend/vanilla/app.js" "s3://$Bucket/app.js" `
  --region us-east-1 `
  --content-type "application/javascript; charset=utf-8"

$InvId = (aws cloudfront create-invalidation --distribution-id $DistId --paths "/app.js" --query "Invalidation.Id" --output text).Trim()
aws cloudfront wait invalidation-completed --distribution-id $DistId --id $InvId
```

#### Opción B — Publicar toda la carpeta `vanilla/` regenerando `config.js` en una copia temporal
Sigue el procedimiento completo documentado en [`04_GUIA_AWS_POR_ESTUDIANTE.md`](../../guias_ejecucion_e_infraestructura/04_GUIA_AWS_POR_ESTUDIANTE.md) (sección de Daniel): copia `produccion/frontend/vanilla/` a una carpeta temporal, escribe el `config.js` con las salidas del stack (`FrontendUrl`, `ServerlessUrl`, `EvidenceBucket`), ejecuta `aws s3 sync` hacia el bucket del frontend e invalida `"/"`, `"/index.html"`, `"/config.js"`, `"/app.js"`, `"/styles.css"`, `"/qr.js"` y `"/vendor/qr-codec.min.js"`.
