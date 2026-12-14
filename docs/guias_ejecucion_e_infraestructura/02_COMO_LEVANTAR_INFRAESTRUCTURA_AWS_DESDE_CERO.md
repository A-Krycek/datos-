# EcoRAEE Cloud · Guía general de implementación en AWS

**Para la defensa de nube**, contrasta los pasos de despliegue con [las observaciones del portal y el caso CP-14](../notebooklm/08_Pruebas_y_brechas.md). El auditor consulta informes. Para registrar un destino se requiere administración o logística.

**Objetivo de la entrega del Grupo 8.** Abrir la web pública, registrar un equipo y seguir el mismo código QR hasta su destino, con foto recuperable y auditoría comprobable. La carpeta de trabajo es [produccion](../../produccion/). La [guía por integrante](04_GUIA_AWS_POR_ESTUDIANTE.md) contiene las tareas de Matias, Ihair y Daniel. Para la grabación usen el [guion de 9 min 30 s](../arquitectura_cloud_parte3/02_GUIA_DESPLIEGUE_Y_DEMO_VIDEO.md).

| Situación | Por dónde empezar |
|---|---|
| Primera publicación | Los tres completan el paso 1. Ihair coordina 2 a 5. Matias y Daniel intervienen en 6 y 7. |
| Ya hay recursos | Recuperar cuenta, región, nombres de stacks y versión anterior. Revisar el paso 2 antes de actualizar. |
| Solo cambió la interfaz | Daniel sigue la publicación web de la guía 04. |
| Falló un paso | Consultar el diagnóstico del paso 8 antes de reintentar. |

## 1. Entender qué se despliega y preparar la copia

Un **stack** es un conjunto de recursos administrado por CloudFormation. El principal contiene la red, los servicios, la base y la web. El segundo se despliega con AWS SAM (Serverless Application Model) y contiene la mensajería, funciones y API de informes. Los nombres de los scripts conservan «parte3» aunque la actividad se titule Proyecto Integrador IV.

```mermaid
flowchart TD
    U[Navegador] --> CF[CloudFront]
    CF -->|Web| WEB[S3 privado del frontend]
    CF -->|/api/*| ALB[Balanceador ALB]
    ALB --> A[auth 8001]
    ALB --> D[devices 8002]
    ALB --> E[evidences 8003]
    ALB --> N[network 8004]
    A & D & E & N --> DB[(RDS PostgreSQL privado)]
    D -->|Expediente| E & N
    E -->|Verifica equipo| D
    E --> F[S3 privado de evidencias]
    D & E --> Q[SQS]
    Q --> L[Lambda de auditoría]
    L --> T[(DynamoDB)]
    L --> S[SNS para eventos críticos]
    F -->|ObjectCreated| V[Lambda de validación]
    V --> T
    D -->|Informe firmado| G[API Gateway]
    G --> L & C[Lambda de informes]
    C --> T & F
```

El balanceador distribuye por ruta entre cuatro servicios de contenedores ECS Fargate. Cada imagen se almacena en Amazon ECR. Los servicios comparten PostgreSQL. Cloud Map permite localizar los servicios internos. El diagrama resume la plantilla y sirve de referencia para actualizar el Lucidchart de la entrega.

**Terminal para Windows.** Abrir PowerShell 7.4 o posterior con `pwsh` en la raíz del repositorio. Ejecutar cada bloque en orden, en la misma terminal. El indicador `PS` identifica PowerShell. Si se entró a Ubuntu con `wsl`, volver con `exit`. La alternativa Linux está al final del paso 3. Cada equipo usa una sola publicación.

```powershell
if ($PSVersionTable.PSVersion -lt [version]'7.4') { throw 'Abrir PowerShell 7.4 o posterior' }
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$Repo = git rev-parse --show-toplevel
Set-Location (Join-Path $Repo 'produccion')
$Commit = git rev-parse HEAD
$Commit
git status --short
```

Comparen el identificador del commit con la revisión aprobada. Si aparecen cambios pendientes, revisen cuáles entrarían en las imágenes o en la web. El script construye desde los archivos del disco. Para una copia nueva usar antes `git clone https://github.com/A-Krycek/datos-.git` y `Set-Location datos-`.

**Prueba local.** Seguir el [arranque con Compose](../../produccion/README.md) para generar el archivo local de configuración si falta. Conservar las claves existentes si hay un volumen anterior. Desde `produccion`, comprobar que la migración finaliza con código 0 y las cuatro rutas responden. El comando de la Parte II en el puerto 8000 ejecuta otra versión.

```powershell
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps -a
foreach ($service in 'auth','devices','evidences','network') {
    Invoke-RestMethod "http://127.0.0.1:8080/api/v1/$service/health" |
        Select-Object service,status,database
}
```

## 2. Preparar la cuenta y comprobar condiciones de despliegue

Ihair necesita Git, Docker con contenedores Linux, Python 3.12 con boto3, [AWS CLI v2](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) y [SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html). Para usar un entorno virtual Windows ya creado en la raíz y con boto3 instalado, agregar su carpeta Scripts al PATH de esta terminal con `$env:Path = (Join-Path $Repo '.venv/Scripts') + ';' + $env:Path`. Si falta boto3, instalarlo en ese entorno con `python -m pip install boto3`.

```powershell
Get-Command git,docker,python,aws,sam
docker info --format '{{.OSType}}'
python -c "import sys,boto3; print(sys.executable, sys.version, boto3.__version__)"
aws --version
sam --version
$Region = 'us-east-1'
$EnvironmentName = 'dev'
$EcsStack = 'ecoraee-ecs-parte3'
$SamStack = 'ecoraee-serverless-parte3'
$env:AWS_REGION = $Region
$env:AWS_DEFAULT_REGION = $Region
$env:AWS_PAGER = ''
```

Cada integrante usa su propia sesión. Si la institución utiliza IAM Identity Center, configurar una vez con `aws configure sso`, definir `$env:AWS_PROFILE` con el perfil asignado y ejecutar `aws sso login --profile $env:AWS_PROFILE`. En un laboratorio con sesión temporal seguir el método proporcionado por el docente. Mantener las credenciales fuera de Git, config.js, videos y capturas. [Acceso mediante Identity Center](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html).

```powershell
$Identity = aws sts get-caller-identity --output json | ConvertFrom-Json
$Identity | Select-Object Account,Arn
$ExpectedAccount = Read-Host 'ID de 12 dígitos de la cuenta acordada'
if ($Identity.Account -ne $ExpectedAccount) { throw 'Revisar perfil y cuenta' }
$Template = 'infrastructure/aws/cloudformation/04_cloudformation_microservices_ecs.yaml'
aws cloudformation validate-template --template-body "file://$Template" --region $Region
sam validate --template-file serverless/template.yaml --region $Region
aws cloudformation list-stacks --region $Region --query "StackSummaries[?StackName=='$EcsStack' || StackName=='$SamStack'].[StackName,StackStatus]" --output table
$Options = aws rds describe-orderable-db-instance-options --engine postgres --engine-version 16.16 --db-instance-class db.t3.micro --region $Region --query "OrderableDBInstanceOptions[?StorageType=='gp3' && Vpc]" --output json | ConvertFrom-Json
if (-not $Options) { throw 'Revisar versión PostgreSQL, clase y almacenamiento en la plantilla antes de crear RDS' }
```

La consulta comprueba la combinación fijada en la [plantilla principal](../../produccion/infrastructure/aws/cloudformation/04_cloudformation_microservices_ecs.yaml) (PostgreSQL `16.16` y `BackupRetentionPeriod: 1` en esta plantilla de laboratorio. Revisa la elegibilidad y las necesidades de recuperación de la cuenta antes de implementar). Si la región ya no la ofrece, seleccionar una versión compatible con el equipo, actualizar la plantilla y repetir la validación. Para RDS existente revisar primero la versión instalada y el plan de actualización. [Opciones de RDS](https://docs.aws.amazon.com/cli/latest/reference/rds/describe-orderable-db-instance-options.html).

**Antes de publicar, resolver estos puntos con quien administra la cuenta.**

- **Cuenta y costo.** Confirmar región, cuotas de red, disponibilidad de Fargate, permisos para crear roles y presupuesto del laboratorio. Fijar responsable y hora de cierre. ALB, tareas, direcciones públicas, RDS, almacenamiento y registros pueden generar cargos.
- **Entorno existente.** En CloudFormation revisar parámetros, eventos y salidas de ambos stacks. Confirmar EnvironmentName y guardar ImageTag, commit web y copia recuperable de la base. Esperar cualquier operación en curso. Para otro entorno, usar nombres de stacks distintos y revisar colisiones de nombres físicos. Cambiar solo el parámetro de entorno sobre el mismo stack podría reemplazar recursos.
- **Protección de datos.** Usa datos sintéticos. El script consulta la lista administrada de CloudFront. Verifica permisos para ec2:DescribeManagedPrefixLists, iam:PassRole, iam:GetRole y la cuota de reglas del grupo de seguridad. Revisa las notificaciones S3 existentes antes de aplicar la plantilla para conservar las que ya estén en uso. SAM exige IAM. Cada servicio usa un usuario SQL diferente.
- **Origen HTTPS.** Antes del paso 3, para staging y prod configura `$env:ECO_ORIGIN_DOMAIN` con un nombre DNS propio sin esquema y `$env:ECO_ORIGIN_CERTIFICATE_ARN` con el certificado ACM emitido en la región del ALB que cubre ese nombre. En Bash exporta ambas variables. En cuanto se cree el ALB apunta ese nombre a ALBDnsName mediante alias o CNAME y verifica su resolución antes de probar CloudFront. Solo dev admite omitir ambas variables, lo que deja el tramo al origen en HTTP. No uses esa opción para datos sensibles.
- **Primer acceso.** Acordar acceso privado para preparar centros, rutas y usuarios de aplicación. La plantilla 05 de roles del equipo se administra aparte.

### Capacidad que se va a desplegar

La plantilla 04 registra cuatro objetivos de escalado, uno por servicio ECS. La política persigue un 70 % de utilización media de CPU. Con `MinServiceCapacity=1` y `MaxServiceCapacity=1` el rango queda fijo. Antes de ampliar el máximo, estima el costo de tareas y conexiones adicionales, comprueba que el mínimo sea menor o igual que el máximo y verifica los parámetros reales del stack. Para el laboratorio se mantiene el valor de la plantilla.

## 3. Publicar una vez desde produccion

**Este bloque crea o actualiza recursos facturables.** Revisar los cambios previstos antes de ejecutarlo. El [script de PowerShell](../../produccion/infrastructure/aws/scripts/deploy_aws_parte3.ps1) aplica cambios automáticamente, incluida la copia del sitio. Ihair ejecuta el bloque y conserva el registro de la etiqueta `release-…`.

```powershell
$Deploy = @{
    EnvironmentName = $EnvironmentName
    AwsRegion = $Region
    EcsStackName = $EcsStack
    SamStackName = $SamStack
}
# Opcional para avisos SNS, confirmar luego la suscripción recibida por correo.
# $Deploy.AlertEmail = Read-Host 'Correo del equipo'
& ./infrastructure/aws/scripts/deploy_aws_parte3.ps1 @Deploy
```

| Etapa | Resultado que permite avanzar |
|---|---|
| Infraestructura | Si falta el stack, crea la base con DeployServices=false. Si existe, usa sus recursos actuales para la migración. Revisar antes los cambios que necesite la migración en red, roles o secretos. |
| SAM | Compila tres funciones y obtiene la URL de API Gateway y la cola SQS. |
| ECR | Construye y publica las cuatro imágenes con la misma etiqueta. |
| Migración | [migrate_ecs.py](../../produccion/infrastructure/aws/scripts/migrate_ecs.py) usa la imagen de autenticación en una tarea puntual. Se espera STOPPED con exitCode 0. |
| ECS | Actualiza la infraestructura con DeployServices=true, la etiqueta, la cola y el origen web permitido. |
| Web | Crea config.js en una copia temporal y sincroniza la raíz del bucket web. La invalidación de caché se gestiona aparte. |

**Alternativa para Ubuntu o WSL.** Usar una sesión Linux con sus propias herramientas y perfil autenticado. Desde `produccion`, tras las mismas verificaciones de cuenta, región y plantilla, elegir este bloque en lugar del lanzamiento PowerShell. Los pasos de consulta posteriores están escritos para PowerShell y requieren recuperar sus variables y sesión.

```bash
set -euo pipefail
export AWS_REGION=us-east-1
aws sts get-caller-identity
python3 -c 'import boto3'
docker info --format '{{.OSType}}'
sam --version
bash infrastructure/aws/scripts/deploy_aws_parte3.sh dev us-east-1 ecoraee-ecs-parte3 ecoraee-serverless-parte3
```

## 4. Recuperar las salidas y verificar la versión

En la misma sesión, desde `produccion`. Para retomar al día siguiente, recuperar las variables de los pasos 1 y 2 y la identidad. Este bloque consulta los recursos existentes.

```powershell
$Core = (aws cloudformation describe-stacks --stack-name $EcsStack --region $Region --output json | ConvertFrom-Json).Stacks[0]
$Sam = (aws cloudformation describe-stacks --stack-name $SamStack --region $Region --output json | ConvertFrom-Json).Stacks[0]
foreach ($stack in $Core,$Sam) {
    $stack | Select-Object StackName,StackStatus
    if ($stack.StackStatus -notin 'CREATE_COMPLETE','UPDATE_COMPLETE') { throw 'Revisar eventos del stack' }
    if (($stack.Parameters | Where-Object ParameterKey -eq EnvironmentName).ParameterValue -ne $EnvironmentName) { throw 'Entorno incorrecto' }
}
$Values = @{}
foreach ($item in ($Core.Outputs + $Sam.Outputs)) { $Values[$item.OutputKey] = $item.OutputValue }
$FrontendUrl = $Values.FrontendWebsiteUrl
$EvidenceBucket = $Values.EvidenciasBucketName
$ServerlessUrl = $Values.ServerlessApiUrl
$Cluster = $Values.ECSClusterName
$RdsHost = $Values.RDSEndpoint
$Tag = ($Core.Parameters | Where-Object ParameterKey -eq ImageTag).ParameterValue
function Get-EcoPhysicalId([string]$LogicalId) {
    aws cloudformation describe-stack-resource --stack-name $EcsStack --logical-resource-id $LogicalId --query StackResourceDetail.PhysicalResourceId --region $Region --output text
}
$FrontendBucket = Get-EcoPhysicalId FrontendS3Bucket
$DistributionId = Get-EcoPhysicalId FrontendDistribution
[pscustomobject]@{FrontendUrl=$FrontendUrl; FrontendBucket=$FrontendBucket; DistributionId=$DistributionId; ServerlessUrl=$ServerlessUrl; EvidenceBucket=$EvidenceBucket; Tag=$Tag} | Format-List
```

Enviar los cinco valores de web a Daniel y el endpoint privado de RDS a Matias por el canal del equipo. Comparar la etiqueta con la del registro de construcción. Para cada repositorio, este bloque devuelve el identificador de la imagen publicada.

```powershell
$Services = 'auth-service','devices-service','evidences-service','network-service'
foreach ($svc in $Services) {
    aws ecr describe-images --repository-name "ecoraee-$svc-$EnvironmentName" --image-ids "imageTag=$Tag" --region $Region --query 'imageDetails[0].[repositoryName,imageDigest]' --output text
}
aws ecs wait services-stable --cluster $Cluster --services $Services --region $Region
aws ecs describe-services --cluster $Cluster --services $Services --region $Region --query 'services[*].[serviceName,desiredCount,runningCount,pendingCount,taskDefinition]' --output table
```

## 5. Probar los cuatro destinos del balanceador

En ECS se esperan cuatro servicios, cada uno con una tarea deseada, una en ejecución y cero pendientes. El ALB responde 403 si la petición llega al listener sin una regla válida. Prueba cada prefijo vía CloudFront. El chequeo interno del grupo de destino usa /health directamente en la tarea.

```powershell
foreach ($name in 'Auth','Devices','Evidences','Network') {
    $group = Get-EcoPhysicalId "${name}TargetGroup"
    $states = aws elbv2 describe-target-health --target-group-arn $group --region $Region --query 'TargetHealthDescriptions[].TargetHealth.State' --output json | ConvertFrom-Json
    if ($states -notcontains 'healthy') { throw "Sin destino sano para $name" }
    $path = $name.ToLowerInvariant()
    $health = Invoke-RestMethod "$FrontendUrl/api/v1/$path/health" -TimeoutSec 20
    $health | Select-Object service,status,database
    if ($health.service -ne "$path-service" -or $health.status -ne 'healthy' -or $health.database -ne 'connected') {
        throw "Revisar el servicio $path y su conexión a RDS"
    }
}
```

## 6. Completar el primer arranque

1. **Ihair y Matias.** Seguir la [guía de datos y acceso inicial](04_GUIA_AWS_POR_ESTUDIANTE.md). Confirmar migraciones 1 a 5, administrador y técnico distintos, dos centros activos y ruta que los conecte. El entorno de las tareas es production incluso cuando el nombre de la infraestructura es dev. Los datos locales de prueba se omiten.
2. **Ihair.** Comprobar que el segundo despliegue de la plantilla 04 recibió ValidatorArn y ReportApiId de SAM. El bucket debe tener una notificación de creación con prefijo `evidencias/` hacia EvidenceValidatorFunctionArn. SAM restringe la invocación de S3 al bucket y cuenta. Si falta, revisar eventos del stack y salidas antes de agregar manualmente disparadores duplicados. [Eventos de S3 y Lambda](https://docs.aws.amazon.com/lambda/latest/dg/with-s3.html).
3. **Daniel.** Abrir la raíz de CloudFront. Verificar la configuración servida y, si la versión está en caché, seguir la invalidación en la guía 04. El servidor local usa /app/ y la web de AWS usa /.

```powershell
aws s3api get-bucket-notification-configuration --bucket $EvidenceBucket --region $Region --query LambdaFunctionConfigurations
aws lambda get-policy --function-name $Values.EvidenceValidatorFunctionArn --region $Region --query Policy --output text
aws lambda list-event-source-mappings --event-source-arn $Values.RAEEEventsQueueArn --region $Region --query 'EventSourceMappings[*].[FunctionArn,State]' --output table
```

Buscar el prefijo y la función correctos en S3, el permiso de invocación y el consumidor SQS de auditoría en estado Enabled. Confirmar con una carga **posterior** a la configuración. La función comprueba extensión, tamaño y coincidencia del SHA-256 recalculado con el metadato. Para comprobar los bytes, comparar el hash del archivo descargado con el original. [Código del validador](../../produccion/serverless/functions/evidence_validator/handler.py).

## 7. Aceptación antes de grabar

| Prueba | Evidencia de éxito |
|---|---|
| Web e identidad | Abrir CloudFront en ventana privada, iniciar sesión y comprobar que el formulario ofrece centros activos. |
| Registro y persistencia | Crear un QR ficticio único con foto, actualizar un dato, recargar y volver a abrirlo. Matias confirma la fila en RDS. |
| Integración | En la consulta autenticada de `/api/v1/devices/{qr}/full-dossier`, revisar que service_status indica ok para evidencias y red. Recuperar la imagen guardada. |
| Custodia | Evaluar como técnico en POST /api/v1/devices/evaluations. Como administrador despachar, recibir y cerrar mediante /api/v1/devices/final-destination. Volver a entrar y verificar dictamen, centro, fecha, receptor y certificado del mismo QR. |
| Eventos | Buscar el mismo QR en la tabla indicada por AuditEventsTableName. Comprobar un evento de dispositivo y EVIDENCE_VERIFIED para la foto. Un informe con fotos podría existir aunque falte el evento de auditoría. |
| Operación | En CloudWatch consultar el panel EcoRAEE-Cloud-Parte3-dev, CPU y memoria de ECS, errores del ALB, CPU de RDS y mensajes pendientes en la cola de fallos. Registrar hora, intervalo y lectura. |

En el expediente, con permisos de administración, logística o auditoría, comprueba en la pestaña Red la respuesta de GET /api/v1/devices/reports/{qr}. El servicio firma la consulta a API Gateway con su rol. Exige el mismo QR, foto y CERRADO_CERTIFICADO tras procesar FINAL_DESTINATION_RECORDED. Para la consulta directa de auditoría se necesita una identidad con execute-api:Invoke sobre esa ruta y solicitud firmada con SigV4. Una solicitud anónima debe fallar. Oculta tokens y respuestas sensibles.

```powershell
aws logs tail "/ecs/ecoraee/$EnvironmentName/devices-service" --since 15m --region $Region
aws logs tail "/aws/lambda/ecoraee-evidence-validator-$EnvironmentName" --since 15m --region $Region
```

### Aceptación de la etiqueta física

Verifica que CloudFront entregue `/qr.js` y `/vendor/qr-codec.min.js` con contenido JavaScript. Una página HTML de error con estado 200 también puede impedir la lectura. Publica la carpeta web completa, conserva el config.js del entorno e invalida las rutas de la guía por estudiante. Comprueba desde el dominio HTTPS que la política de respuesta permita cámara en el propio sitio.

Descarga dos etiquetas de equipos de ensayo y escanéalas con otro móvil. Comprueba dominio, código, inicio de sesión y permisos del auditor. Repite con una foto si se deniega la cámara. Registra versión, hora y resultado. La verificación local no acredita el despliegue de esa versión.

## 8. Diagnóstico y recuperación

```powershell
foreach ($stackName in $EcsStack,$SamStack) {
    aws cloudformation describe-stack-events --stack-name $stackName --region $Region --query "StackEvents[?contains(ResourceStatus,'FAILED')].[Timestamp,LogicalResourceId,ResourceStatusReason]" --output table
}
aws logs tail "/ecs/ecoraee/$EnvironmentName/auth-service" --since 30m --region $Region
```

| Síntoma | Qué revisar antes de continuar |
|---|---|
| Herramienta desconocida o error de ruta | Revisar pwsh, la salida de Get-Command y la carpeta actual. Después de un fallo en sam build o deploy, volver a produccion con Set-Location. |
| AccessDenied o sesión vencida | Confirmar identidad con STS y acción denegada. El rol de diagnóstico del equipo solo lee registros. Para desplegar se necesita una sesión de publicación con permisos específicos. |
| CREATE_FAILED o ROLLBACK_COMPLETE | Localizar el primer error causal en Eventos, por ejemplo versión de RDS, cuota o recurso existente. Un stack en ROLLBACK_COMPLETE requiere resolver su recuperación antes de otra publicación. |
| Migración detenida con error | Ver en ECS las tareas detenidas, motivo, código de salida y logs de auth-service. Corregir referencias huérfanas con Matias. Verificar la versión aplicada antes del reintento. |
| Fargate no estabiliza | Revisar eventos de servicio, imagen y arquitectura de CPU, acceso a secretos, salida de red y puerto del destino. Las tareas usan subredes públicas con IP asignada. RDS acepta tráfico del grupo de tareas. |
| Web 403 o antigua | Revisar raíz, index.html, política de acceso de CloudFront al bucket privado y caché. Un fallo del origen API requiere revisar las reglas del ALB. |
| Falta auditoría o validación | Buscar local_fallback en los registros, permisos sqs:SendMessage, cola de fallos y eventos S3. Para HeadObject sobre un objeto normal se requiere s3:GetObject. Revisar la entrada s3:HeadObject de la plantilla SAM si la validación de políticas la rechaza. [Permisos de HeadObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadObject.html). |

**Reversión.** Documentar la etapa alcanzada. Para cambios web, repetir el procedimiento de Daniel con el commit anterior. Para ECS, comprobar compatibilidad con el esquema ya migrado y disponibilidad de la etiqueta anterior en los cuatro repositorios. En CloudFormation actualizar el stack principal conservando plantilla y parámetros compatibles, cambiar ImageTag a la versión anterior y revisar el conjunto de cambios antes de aplicar. Verificar de nuevo el paso 5. Una reversión de ECS deja independientes la base, los archivos publicados y el stack SAM. Revisar cada uno por separado.

**Cierre autorizado.** Guardar evidencias y respaldos acordados antes de retirar recursos. Los scripts teardown vacían buckets, borran imágenes y solicitan eliminar stacks. Revisar versiones y marcadores del bucket de evidencias, imágenes, snapshots, recursos de SAM y roles creados aparte. Comprobar en CloudFormation si hay DELETE_FAILED y revisar recursos facturables en la cuenta. El mensaje final del script por sí solo resulta insuficiente para confirmar el cierre.

La guía describe el repositorio. Registrar la ejecución en la bitácora de la guía 04 para acreditar el resultado de cada entorno.
