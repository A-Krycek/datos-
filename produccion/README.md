# EcoRAEE Cloud

La carpeta contiene cuatro APIs FastAPI, el frontend estático, las funciones Lambda y las plantillas CloudFormation. Compose usa Nginx y PostgreSQL para reproducir el flujo local. AWS usa CloudFront, S3, ALB, ECS y RDS.

Para probar la etiqueta después del arranque, abre **Detalle y QR** en el inventario y descarga el PNG. En **Trazabilidad → Escanear QR → Leer una foto** elige ese PNG. Revisa que el código coincida y que el rol limite las acciones. El directorio `frontend/vanilla/vendor` contiene las bibliotecas y sus licencias. El navegador las carga desde el propio portal.

## Primera ejecución local

Abre PowerShell en esta carpeta. Instala Docker Compose v2 y Python 3. Para una base nueva, genera las claves una sola vez. Para recuperar una instalación anterior, conserva las credenciales de su volumen y copia las fotografías del contenedor antiguo antes de recrearlo.

```powershell
if (!(Test-Path .env)) {
    $dbKey = python -c "import secrets; print(secrets.token_hex(24))"
    $jwtKey = python -c "import secrets; print(secrets.token_hex(32))"
    (Get-Content .env.example) -replace '^POSTGRES_PASSWORD=.*$', "POSTGRES_PASSWORD=$dbKey" -replace '^SECRET_KEY=.*$', "SECRET_KEY=$jwtKey" | Set-Content -Encoding ascii .env
}
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps -a
```

## Checklist

1. Comprueba que migrate termina con código 0. Crea el primer administrador una vez y escribe su contraseña cuando se solicite.

```powershell
docker compose exec auth-service python -m microservices.shared.create_admin admin_ecoraee
foreach ($svc in 'auth','devices','evidences','network') {
    Invoke-RestMethod "http://127.0.0.1:8080/api/v1/$svc/health" | Select-Object service,status,database
}
Start-Process http://127.0.0.1:8080/app/
```

2. Inicia sesión, abre Dispositivos, registra un QR con foto y comprueba la vista previa.
3. Recrea el servicio y comprueba que puedes consultar el equipo y su foto. Repite la migración para verificar la idempotencia.

```powershell
docker compose up -d --no-deps --force-recreate --wait evidences-service gateway
docker compose run --rm --no-deps migrate
```

4. Detén con `docker compose down` para conservar los volúmenes. Puedes configurar otro puerto mediante GATEWAY_PORT en .env.

## AWS

Los scripts deploy_aws_parte3 de infrastructure/aws/scripts requieren Docker, AWS CLI, AWS SAM CLI, Python con boto3 y permisos AWS. La variante PowerShell requiere 7.4 o superior. Se publica una etiqueta de imagen por versión y se ejecuta una migración ECS antes de activar los cuatro servicios. Los scripts teardown retiran recursos y datos.

Antes de publicar, confirma los centros reales de acopio, el administrador inicial, los permisos IAM y TLS entre CloudFront y el ALB. Comprueba las cuatro reglas de ruta y la salud de cada grupo de destino.
