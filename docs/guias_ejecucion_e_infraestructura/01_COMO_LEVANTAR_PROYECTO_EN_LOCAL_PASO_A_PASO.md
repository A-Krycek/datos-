# EcoRAEE Cloud · Arranque local desde la raíz del repositorio

Para presentar la integración de los cuatro servicios usar Docker Compose. Para revisar la Parte II usar el entorno virtual del monolito. Cada entorno mantiene sus propios datos y usuarios.

## Versión actual · PowerShell en Windows

Abrir una terminal en ECORAEE_PROYECTO_INTEGRADOR_5TO_SEMESTRE. Verificar que Docker esté iniciado y que el motor responda. Si ya existe un volumen con datos y falta su archivo de configuración, recuperar sus credenciales antes de continuar. Las claves del bloque siguiente son para una instalación nueva.

```powershell
Set-Location produccion
docker info --format '{{.ServerVersion}}'
docker compose version
if (!(Test-Path .env)) {
    $dbKey = python -c "import secrets; print(secrets.token_hex(24))"
    $jwtKey = python -c "import secrets; print(secrets.token_hex(32))"
    if (-not $dbKey -or -not $jwtKey) { throw 'Revisar Python' }
    (Get-Content .env.example) -replace '^POSTGRES_PASSWORD=.*$', "POSTGRES_PASSWORD=$dbKey" -replace '^SECRET_KEY=.*$', "SECRET_KEY=$jwtKey" | Set-Content -Encoding ascii .env
}
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps -a
```

Esperar postgres, gateway y cuatro servicios en estado healthy. La tarea migrate debe terminar con código 0. Si la primera ejecución necesita administrador, ejecutar una vez `docker compose exec auth-service python -m microservices.shared.create_admin admin_ecoraee`. Elegir contraseña personal de al menos 12 caracteres y como máximo 72 bytes.

La evaluación requiere una cuenta técnica independiente. En la primera instalación crea una desde la misma carpeta con `docker compose exec auth-service python -m microservices.shared.create_admin tecnico_ecoraee --role ROL_TECNICO`. Inicia sesión como administrador para registrar el equipo y subir la foto. Cambia a técnico para evaluar (para donación, elige encendido correcto y clase 1, y marca la autorización) y vuelve a administración para despachar, confirmar la recepción y cerrar. Consulta la [matriz de decisiones y pruebas](../ESTADO_MODULAR.md).

```powershell
foreach ($svc in 'auth','devices','evidences','network') {
    Invoke-RestMethod "http://127.0.0.1:8080/api/v1/$svc/health" |
        Select-Object service,status,database
}
Start-Process 'http://127.0.0.1:8080/app/'
```

Comprobar las cuatro identidades, healthy y connected. Si se configuró GATEWAY_PORT, ajustar la dirección. Seguir el [recorrido del formulario](../notebooklm/02_Recorrido_API_y_pantallas.md). Para detener desde produccion usar `docker compose stop`. Para volver a iniciar usar `docker compose up -d --wait`. Los volúmenes conservan datos y fotografías.

## Fallos frecuentes

- **Conexión rechazada.** Comprobar el motor Docker y ejecutar `docker compose ps -a`. Si migrate falla revisar `docker compose logs --tail 50 migrate postgres`. Si falla la entrada web revisar `docker compose logs --tail 50 gateway`.
- **No puedo entrar.** Distinguir la clave de la base de datos de la contraseña del usuario del portal. Comprobar el puerto y la identidad del entorno.
- **Falta un servicio.** Consultar el log del nombre correspondiente, por ejemplo `docker compose logs --tail 50 devices-service`. La documentación local de esa API está en http://127.0.0.1:8080/api/v1/devices/docs.

## Parte II · Entorno virtual histórico

Desde PowerShell en la raíz ejecutar [iniciar_local.ps1](../../iniciar_local.ps1) con `.\iniciar_local.ps1`. El script instala las dependencias en .venv, prepara la configuración y arranca FastAPI en desarrollo. Dejar la terminal abierta y entrar a http://127.0.0.1:8000/app/. Detener con Ctrl+C.

En una terminal que muestra /mnt/c estás en WSL. Para usar el entorno de Windows volver a PowerShell con `exit`. La ruta Scripts de Windows y el directorio bin de un entorno Linux pertenecen a intérpretes distintos.

## Comprobar una etiqueta

1. En una instalación existente reconstruye el gateway desde `produccion` con `docker compose up -d --build --no-deps gateway` si los cuatro servicios ya están sanos. Recarga el portal para obtener los scripts y la política de cámara.
2. Inicia sesión y abre **Detalle y QR** en el inventario. Guarda el PNG. Si acabas de registrar un equipo, comprueba que la ficha aparezca después de guardar su foto.
3. En **Trazabilidad → Escanear QR → Leer una foto** elige el PNG. Compara el código y el modelo. Prueba también la búsqueda por serie. La lectura de una imagen se hace en el navegador y no crea una nueva evidencia.
4. Para la cámara usa HTTPS o localhost con permiso. Un enlace a 127.0.0.1 apunta al dispositivo que lo abre. Para el ensayo con otro móvil, genera la etiqueta en la web publicada. Cada entorno acepta sus propios enlaces.
