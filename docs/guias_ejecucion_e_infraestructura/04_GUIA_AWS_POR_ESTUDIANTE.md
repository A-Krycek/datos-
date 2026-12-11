# Guía de publicación AWS por estudiante · Grupo 8

Fecha de revisión del código y los procedimientos: 11 de diciembre de 2026.

La aplicación objetivo usa cuatro microservicios en ECS Fargate, RDS PostgreSQL, frontend estático en S3 servido por CloudFront y funciones Lambda declaradas con SAM/CloudFormation. Esta guía corresponde a la carpeta produccion del repositorio A-Krycek/datos-.

| Estudiante | Responsable | Parte que prepara y entrega |
| --- | --- | --- |
| 1 | Matias Nicolas Herrera Cueva | Modelo PostgreSQL, migraciones e integridad y algoritmo de network-service |
| 2 | Ihair Geordano Llamuca López | Infraestructura, IAM, backend, integración de las cuatro imágenes y Lambda |
| 3 | Daniel Fernando Pazmiño Mera | Frontend estático, publicación S3/CloudFront y prueba desde el navegador |

La asignación se tomó del documento [Responsabilidades por integrante](../equipo_y_contexto/RESPONSABILIDADES_POR_INTEGRANTE_GRUPO_8.md). Las referencias a EC2 y PM2 de ese documento describen la etapa histórica. Los comandos siguientes usan la arquitectura actual.

## 1. Preparación común

Cada integrante necesita Git y su propia sesión AWS autorizada para el rol correspondiente. Docker es necesario para construir servicios. Ihair necesita además Python 3.12, boto3, AWS CLI v2, AWS SAM CLI y PowerShell 7.4 o superior. Los ejemplos PowerShell se ejecutan en una terminal pwsh.

En una copia nueva:

```powershell
git clone https://github.com/A-Krycek/datos-.git
Set-Location datos-
git switch main
git pull --ff-only
Set-Location produccion
aws --version
aws sts get-caller-identity
```

En una copia existente, entra al repositorio y comprueba git status antes de actualizarlo. Todos deben preparar la versión a partir del mismo commit aprobado.

Configura las siguientes variables en cada terminal. Los valores de región y entorno son los valores predeterminados del proyecto y deben coincidir con el entorno acordado.

```powershell
$Region = "us-east-1"
$EnvironmentName = "dev"
$EcsStack = "ecoraee-ecs-parte3"
$SamStack = "ecoraee-serverless-parte3"
$env:AWS_DEFAULT_REGION = $Region
$env:AWS_PAGER = ""
```

Si el equipo usa perfiles, selecciona el perfil personal antes de verificar la identidad. Por ejemplo, con un perfil ya creado mediante IAM Identity Center:

```powershell
$env:AWS_PROFILE = "ecoraee-personal"
aws sso login --profile $env:AWS_PROFILE
aws sts get-caller-identity
```

El perfil y el método de acceso deben ser los asignados por el administrador de la cuenta.

## 2. Orden del primer despliegue

1. Matias aprueba las migraciones y los catálogos requeridos para la primera operación.
2. Ihair crea la infraestructura base, despliega SAM, construye las cuatro imágenes, ejecuta la migración en una tarea ECS y activa los servicios.
3. Ihair y Matias aprovisionan el administrador inicial y los centros y lotes reales.
4. Ihair entrega a Daniel la URL CloudFront, el bucket del frontend, la URL de API Gateway y el identificador de distribución.
5. Daniel publica la interfaz y prueba el registro de un equipo con su fotografía.
6. Los tres registran commit, etiqueta de imagen, cuenta, región y resultados en la bitácora del equipo.

El script integrado publica las cuatro imágenes con una etiqueta común. Una actualización de network-service se entrega mediante Git y se incorpora a esa publicación coordinada. Ejecutar los tres despliegues de infraestructura simultáneamente puede actualizar el mismo stack con versiones distintas.

## 3. Estudiante 1 · Matias · Datos y algoritmo

### Preparar y probar la entrega

Trabaja en microservices/shared/migrations, microservices/shared/database.py y microservices/network-service. Los documentos y scripts de SQL Server están en archivo_academico/database, fuera de la carpeta de publicación.

Desde produccion:

```powershell
docker compose up -d --build --wait
docker compose run --rm --no-deps migrate
docker compose exec -T postgres psql -U ecoraee_admin -d ecoraee_db -c "SELECT * FROM schema_migrations ORDER BY version"
docker compose exec -T postgres psql -U ecoraee_admin -d ecoraee_db -c "SELECT conrelid::regclass, conname, convalidated FROM pg_constraint WHERE contype = 'f'"
```

Estos ejemplos usan el usuario y base predeterminados de .env.example. Sustitúyelos si el entorno local tiene otros nombres.

La migración PostgreSQL actual crea diez relaciones verificadas. Si detecta referencias huérfanas, muestra las claves y revierte la transacción. Revisa esas filas antes de volver a ejecutarla. Una migración ya aplicada conserva su número de versión; un cambio posterior necesita una nueva versión registrada en el ejecutor de migraciones.

El esquema de ejecución contiene menos entidades que el modelo académico de SQL Server. Antes de declarar 3FN completa, contrasta los catálogos de modelo, condición, clasificación y destino con las dependencias funcionales aprobadas. El servicio de red utiliza un grafo de respaldo si la consulta de arista_red falla. Comprueba si el resultado procede del grafo esperado antes de presentar la prueba como evidencia de integración con RDS.

### Entregar para AWS

Haz commit de las migraciones, el algoritmo y sus verificaciones en una rama de trabajo y abre una solicitud de integración. Ihair incorpora el commit aprobado a la publicación conjunta. La migración AWS se ejecuta desde la imagen auth-service mediante infrastructure/aws/scripts/migrate_ecs.py, antes de activar los servicios.

Para consultar RDS, Matias necesita un usuario PostgreSQL con los permisos SQL acordados y conectividad privada autorizada, como una VPN o un túnel previamente configurado. Una sesión AWS en el portátil por sí sola no proporciona esa conexión. En una terminal con psql y conectividad disponible:

```powershell
$RdsHost = Read-Host "Endpoint privado RDS entregado por Ihair"
$DatabaseUser = Read-Host "Usuario PostgreSQL personal"
psql "host=$RdsHost port=5432 dbname=ecoraee_db user=$DatabaseUser sslmode=require" -W
```

Con una sesión autenticada, comprueba:

```sql
SELECT version FROM schema_migrations ORDER BY version;
SELECT conrelid::regclass AS tabla, conname, convalidated
FROM pg_constraint WHERE contype = 'f' ORDER BY tabla, conname;
SELECT count(*) FROM centro_acopio;
SELECT count(*) FROM lote;
```

El stack habilita autenticación IAM en RDS, pero el usuario SQL, su permiso rds_iam y la conexión privada requieren preparación adicional si se elige ese método. El rol DataRole de 05_roles_equipo.yaml concede rds-db:connect a un usuario concreto; los privilegios dentro de PostgreSQL se asignan por separado. [Configuración de autenticación IAM](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.Enabling.html), [usuarios PostgreSQL para IAM](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.DBAccounts.html).

Entrega a Ihair el resultado de las migraciones, la comprobación de relaciones y la validación del flujo máximo para los escenarios previstos.

## 4. Estudiante 2 · Ihair · Infraestructura, APIs y Lambda

### Permisos y preparación

Revisa la identidad y región. Necesitas permisos sobre los stacks del proyecto y sus recursos EC2/VPC, RDS, ECR, ECS, S3, CloudFront, Secrets Manager, CloudWatch, SQS, SNS, DynamoDB, API Gateway y Lambda. La creación de roles requiere permisos IAM específicos y el lanzamiento de tareas necesita iam:PassRole restringido a los roles de ejecución y tarea utilizados.

05_roles_equipo.yaml es una plantilla parcial. BackendRole solo permite leer eventos de un grupo de logs y no basta para ejecutar el despliegue completo. FrontendRole permite publicar en un bucket, pero no incluye invalidaciones CloudFront. Revisa con el administrador las políticas concretas y los ARN de esta cuenta antes del primer despliegue.

Instala boto3 en un entorno fuera de produccion y actívalo. Verifica las herramientas:

```powershell
python -c "import boto3; print(boto3.__version__)"
docker info
sam --version
aws sts get-caller-identity
```

Antes de una publicación real, resuelve la configuración TLS del tramo CloudFront–ALB. La plantilla actual declara HTTP en ese tramo. Comprueba también disponibilidad de la versión RDS y las cuotas en la región elegida.

### Ejecutar la publicación coordinada

Desde produccion, en PowerShell 7.4 o superior:

```powershell
./infrastructure/aws/scripts/deploy_aws_parte3.ps1 -EnvironmentName $EnvironmentName -AwsRegion $Region -EcsStackName $EcsStack -SamStackName $SamStack
```

El script crea el stack principal si aún no existe, despliega SAM, publica cuatro imágenes con etiqueta única, ejecuta la migración sobre RDS mediante una tarea puntual y espera que termine con código 0. Después actualiza el stack para activar ECS y copia el frontend a S3. En actualizaciones de un stack existente, revisa por separado cualquier cambio de infraestructura requerido antes de correr la migración.

Si falla CloudFormation, consulta sus eventos. Si falla la tarea de migración, consulta el log de auth-service y corrige la causa antes de repetir la publicación.

```powershell
aws cloudformation describe-stack-events --stack-name $EcsStack --region $Region --max-items 20
aws cloudformation describe-stacks --stack-name $EcsStack --region $Region --query "Stacks[0].Outputs" --output table
aws cloudformation describe-stacks --stack-name $SamStack --region $Region --query "Stacks[0].Outputs" --output table
aws logs tail "/ecs/ecoraee/$EnvironmentName/auth-service" --since 15m --region $Region
```

### Crear el administrador y preparar los datos iniciales

En AWS, ENVIRONMENT=production evita los datos de ejemplo locales. Matias debe preparar los centros reales antes del registro de equipos. El módulo microservices.shared.create_admin requiere una terminal interactiva dentro de un contenedor con acceso a RDS.

Para usar ECS Exec, el administrador debe habilitarlo, conceder los permisos SSM al rol de tarea y comprobar la conectividad requerida. La plantilla actual no configura ECS Exec. Una vez que esa preparación esté completada y la tarea nueva esté en ejecución:

```powershell
$Cluster = "ecoraee-cluster-$EnvironmentName"
$TaskArn = Read-Host "ARN de tarea auth-service con ECS Exec habilitado"
aws ecs execute-command --cluster $Cluster --task $TaskArn --container auth-service --interactive --command "python -m microservices.shared.create_admin admin_ecoraee" --region $Region
```

Introduce la contraseña únicamente en la pregunta interactiva. Comprueba la preparación descrita en la documentación oficial antes de usar ese comando. [Requisitos de ECS Exec](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-exec.html).

### Verificar y entregar a los compañeros

Comprueba en ECS que las cuatro tareas están estables y en los grupos de destino ALB que cada servicio está saludable. Obtén las salidas y entrega a Daniel los valores públicos y el bucket exacto.

```powershell
$Outputs = (aws cloudformation describe-stacks --stack-name $EcsStack --region $Region | ConvertFrom-Json).Stacks[0].Outputs
$FrontendUrl = ($Outputs | Where-Object OutputKey -eq "FrontendWebsiteUrl").OutputValue
foreach ($service in "auth","devices","evidences","network") {
    Invoke-RestMethod "$FrontendUrl/api/v1/$service/health" | Select-Object service,status,database
}
```

En Lambda, confirma que el alta de un equipo genera auditoría y que el reporte puede consultarse. El template SAM define EvidenceValidatorFunction, pero la asociación de notificaciones del bucket debe comprobarse y configurarse para que una carga real invoque esa función. Su mera existencia no demuestra la ejecución automática.

## 5. Estudiante 3 · Daniel · Frontend en S3 y CloudFront

Trabaja en produccion/frontend/vanilla. Es HTML, CSS y JavaScript estático. Recibe de Ihair los cinco valores siguientes y usa el perfil AWS con acceso al bucket de frontend y a la distribución asignada.

```powershell
$FrontendBucket = Read-Host "Nombre del bucket de frontend"
$FrontendUrl = (Read-Host "URL HTTPS de CloudFront").TrimEnd("/")
$ServerlessUrl = (Read-Host "ServerlessApiUrl de las salidas SAM").TrimEnd("/")
$EvidenceBucket = Read-Host "EvidenciasBucketName de las salidas principales"
$DistributionId = Read-Host "Identificador de distribución CloudFront"
```

El bucket de frontend es privado con acceso mediante CloudFront. Publica el contenido de vanilla en la raíz del bucket. Genera config.js en una copia temporal para conservar la configuración local de desarrollo.

```powershell
$PublishDir = Join-Path ([IO.Path]::GetTempPath()) ("ecoraee-web-" + [guid]::NewGuid().ToString("N"))
Copy-Item frontend/vanilla $PublishDir -Recurse
$RuntimeConfig = @{
    apiBaseUrl = $FrontendUrl
    serverlessBaseUrl = $ServerlessUrl
    bucketName = $EvidenceBucket
    architectureMode = "hybrid-microservices-serverless"
} | ConvertTo-Json
[IO.File]::WriteAllText((Join-Path $PublishDir "config.js"), "window.ECORAEE_CONFIG = Object.freeze($RuntimeConfig);", [Text.UTF8Encoding]::new($false))
aws s3 sync $PublishDir "s3://$FrontendBucket/" --region $Region --dryrun
```

Revisa la lista del ensayo y ejecuta la publicación:

```powershell
aws s3 sync $PublishDir "s3://$FrontendBucket/" --region $Region
aws cloudfront create-invalidation --distribution-id $DistributionId --paths "/index.html" "/config.js" "/app.js" "/styles.css"
Start-Process $FrontendUrl
```

La raíz CloudFront carga index.html desde S3; la ruta /app/ corresponde al gateway local. Inicia sesión, registra un QR nuevo, adjunta una fotografía y comprueba vista previa, respuesta de guardado y consulta posterior. Actualiza el navegador tras terminar la invalidación. Si aparece AccessDenied en la invalidación, Ihair debe conceder cloudfront:CreateInvalidation sobre esa distribución o ejecutar esa operación con su propio rol.

Conserva el directorio temporal y la referencia del commit hasta terminar la aceptación. Para revertir una publicación web, publica el contenido de la versión aprobada anterior con las mismas URL del entorno y vuelve a invalidar los archivos cambiados. [Sincronización S3](https://docs.aws.amazon.com/cli/latest/reference/s3/sync.html), [invalidaciones CloudFront](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/create-invalidation.html).

## 6. Evidencia que entrega cada integrante

| Responsable | Evidencia mínima |
| --- | --- |
| Matias | Versiones de migración aplicadas, relaciones validadas y resultado de optimización con origen del grafo identificado |
| Ihair | Estado de stacks, cuatro servicios y grupos ALB saludables, etiqueta de imágenes y prueba de Lambda |
| Daniel | URL CloudFront, commit publicado, registro desde navegador, vista previa y consulta de la fotografía guardada |

Anota la cuenta, región, entorno y fecha junto a cada evidencia. Los secretos se mantienen en los mecanismos de acceso asignados por AWS. Los scripts teardown eliminan recursos y datos y se reservan para el cierre autorizado del entorno.

Esta guía se contrastó con el código y documentación oficial. Los comandos de publicación requieren validación en la cuenta AWS del equipo.

