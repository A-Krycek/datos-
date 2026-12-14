# Guía de publicación AWS por estudiante · Grupo 8

**Para la defensa de nube**, contrasta los pasos de despliegue con [las observaciones del portal y el caso CP-14](../notebooklm/08_Pruebas_y_brechas.md). El auditor consulta informes. Para registrar un destino se requiere administración o logística.

**Usar junto a la [guía general de implementación](02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md).** Esa guía contiene el único lanzamiento completo, los controles de cuenta y la recuperación ante errores. Aquí cada integrante encuentra sus accesos, tareas y criterios de entrega.

La aplicación objetivo usa cuatro microservicios en ECS Fargate, RDS PostgreSQL, frontend estático en S3 servido por CloudFront y funciones Lambda declaradas con SAM/CloudFormation. Esta guía corresponde a la carpeta produccion del repositorio A-Krycek/datos-.

| Estudiante | Responsable | Parte que prepara y entrega |
| --- | --- | --- |
| 1 | Matias Nicolas Herrera Cueva | Modelo PostgreSQL, migraciones e integridad y algoritmo de network-service |
| 2 | Ihair Geordano Llamuca López | Infraestructura, IAM, backend, integración de las cuatro imágenes y Lambda |
| 3 | Daniel Fernando Pazmiño Mera | Frontend estático, publicación S3/CloudFront y prueba desde el navegador |

La asignación se tomó del documento [Responsabilidades por integrante](../equipo_y_contexto/RESPONSABILIDADES_POR_INTEGRANTE_GRUPO_8.md). Las referencias a EC2 y PM2 de ese documento describen la etapa histórica. Los comandos siguientes usan la arquitectura actual.

## 1. Preparación común

Cada integrante necesita Git y su propia sesión AWS autorizada para el rol correspondiente. Docker es necesario para construir servicios. Ihair necesita además Python 3.12, boto3, AWS CLI v2, AWS SAM CLI y PowerShell 7.4 o superior. Los ejemplos PowerShell se ejecutan en una terminal pwsh.

Usar PowerShell 7.4 o superior en Windows. Cada integrante abre su propia sesión. En una copia nueva, clonar y entrar a produccion.

```powershell
git clone https://github.com/A-Krycek/datos-.git
Set-Location datos-
git switch main
git pull --ff-only
Set-Location produccion
git rev-parse HEAD
```

En una copia existente, comprobar `git status` antes de actualizarla. Desde la raíz entrar con `Set-Location produccion`. Todos deben preparar la versión a partir del mismo commit aprobado.

Configura las siguientes variables en cada terminal. Los valores de región y entorno son los valores predeterminados del proyecto y deben coincidir con el entorno acordado.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$Region = "us-east-1"
$env:AWS_REGION = $Region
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

Validar siempre con `aws sts get-caller-identity` después de seleccionar la sesión. Verificar con Ihair que la cuenta coincide. Si usan perfiles con credenciales temporales de laboratorio seguir las indicaciones de su administrador.

### Reparto de accesos

La [plantilla 05](../../produccion/infrastructure/aws/cloudformation/05_roles_equipo.yaml) se administra por separado con `--capabilities CAPABILITY_NAMED_IAM` (recibe `EnvironmentName`, por defecto `dev`, para aislar nombres por entorno). **No crea usuarios ni grupos IAM nuevos**, preservando las identidades previas existentes en la cuenta AWS; en su lugar crea un rol con el nombre de cada integrante y **Customer Managed Policies** dedicadas (más la **AWS Managed Policy** `CloudWatchReadOnlyAccess` para diagnóstico). Indicar ARN de usuario o rol IAM existente para cada integrante, bucket web, `DistributionId` físico de `FrontendDistribution`, grupo de logs y `DatabaseResourceId` / `DatabaseUser` de la cuenta SQL personal. Comprobar que cada integrante pueda asumir su rol y que se rechace una acción fuera de su área (verificando además el registro en **AWS CloudTrail → Event history**).

| Persona | Rol y Política en `05_roles_equipo.yaml` | Preparación adicional |
|---|---|---|
| Matias | `EcoRAEE-Data-Matias-{env}` + Customer Managed Policy `EcoRAEE-Data-Matias-Policy-{env}` (`rds-db:connect` acotado) | Preparar conectividad, autenticación IAM y privilegios SQL, o usar la cuenta SQL personal autorizada. |
| Ihair | `EcoRAEE-Backend-Ihair-{env}` + Customer Managed Policy `EcoRAEE-Backend-Ihair-Policy-{env}` (logs) + AWS Managed Policy `CloudWatchReadOnlyAccess` | Para desplegar infraestructura completa requiere una sesión/rol de publicación independiente. |
| Daniel | `EcoRAEE-Frontend-Daniel-{env}` + Customer Managed Policy `EcoRAEE-Frontend-Daniel-Policy-{env}` (`s3:PutObject/GetObject/ListBucket` y `cloudfront:CreateInvalidation/GetInvalidation`) | Comprobar que `DistributionId` corresponda al sitio de ese entorno. |

Los roles de tarea de los cuatro contenedores son identidades de ejecución. Cada estudiante conserva su identidad personal. Para el flujo integrado, la sesión de publicación de Ihair también necesita sincronizar el bucket web.

## 2. Orden del primer despliegue

1. Matias aprueba las migraciones y los catálogos requeridos para la primera operación.
2. Ihair crea la infraestructura base, despliega SAM, construye las cuatro imágenes, ejecuta la migración en una tarea ECS y activa los servicios.
3. Ihair y Matias aprovisionan el administrador inicial y los centros y lotes reales.
4. Ihair verifica el disparador S3 del paso 6 de la guía general y entrega a Daniel la URL CloudFront, los nombres de ambos buckets, la URL de API Gateway y el identificador de distribución.
5. Daniel verifica la interfaz que ya publicó el script y prueba el registro de un equipo con su fotografía.
6. Los tres registran commit, etiqueta de imagen, cuenta, región y resultados en la bitácora del equipo.

El script integrado publica las cuatro imágenes con una etiqueta común. Una actualización de network-service se entrega mediante Git y se incorpora a esa publicación coordinada. Ejecutar los tres despliegues de infraestructura simultáneamente puede actualizar el mismo stack con versiones distintas.

## 3. Estudiante 1 · Matias · Datos y algoritmo

### Preparar y probar la entrega

Trabaja en microservices/shared/migrations, microservices/shared/database.py y microservices/network-service. Los documentos y scripts de SQL Server están en archivo_academico/database, fuera de la carpeta de publicación.

Preparar primero el [entorno local](../../produccion/README.md) con las claves del volumen correspondiente. Desde produccion ejecutar los siguientes comandos.

```powershell
docker compose up -d --build --wait
docker compose run --rm --no-deps migrate
docker compose exec -T postgres psql -U ecoraee_admin -d ecoraee_db -c "SELECT * FROM schema_migrations ORDER BY version"
docker compose exec -T postgres psql -U ecoraee_admin -d ecoraee_db -c "SELECT conrelid::regclass, conname, convalidated FROM pg_constraint WHERE contype = 'f'"
```

Estos ejemplos usan el usuario y base predeterminados de .env.example. Sustitúyelos si el entorno local tiene otros nombres.

La migración v002 crea diez relaciones verificadas en PostgreSQL. La v004 añade ocho más. Con v005 se debe volver a ejecutar la provisión de permisos SQL para que los servicios puedan verificar la sesión y autenticación pueda guardar el perfil. Revisar la [secuencia de actualización](../historial/CORRECCIONES_WEB_V005.md). Si detecta referencias huérfanas, muestra las claves y revierte la transacción. Revisa esas filas antes de volver a ejecutarla. Una migración ya aplicada conserva su número de versión; un cambio posterior necesita una nueva versión registrada en el ejecutor de migraciones.

El esquema de ejecución contiene menos entidades que el modelo académico de SQL Server. Antes de declarar 3FN completa, contrasta los catálogos de modelo, condición, clasificación y destino con las dependencias funcionales aprobadas. La versión v003 crea arista_red. El servicio lee las rutas activas y devuelve 503 si faltan. Comprueba si el resultado procede del grafo esperado antes de presentar la prueba como evidencia de integración con RDS.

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
SELECT codigo_origen, codigo_destino, capacidad_max_kg, limite_contingencia_kg, es_ejemplo FROM arista_red WHERE activa = 1;
```

El stack habilita autenticación IAM en RDS, pero el usuario SQL, su permiso rds_iam y la conexión privada requieren preparación adicional si se elige ese método. El rol `DataRole` (`EcoRAEE-Data-Matias-{env}`) de `05_roles_equipo.yaml` concede `rds-db:connect` a un usuario concreto; los privilegios dentro de PostgreSQL se asignan por separado. [Configuración de autenticación IAM](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.Enabling.html), [usuarios PostgreSQL para IAM](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.DBAccounts.html).

### Preparar el grafo para CP-09

En producción, incluida la infraestructura de ensayo AWS, v003 crea la tabla sin insertar rutas. En una base vacía de laboratorio autorizada, Matias puede ejecutar el contenido de `produccion/microservices/shared/migrations/campus_ejemplo.sql` desde su cliente SQL. El script marca nueve rutas de ejemplo. Para uso real cargar las capacidades aprobadas, con conexión desde SUPER_FUENTE hasta SUPER_SUMIDERO. La unidad es kg por semana. El límite opcional de contingencia solo puede reducir el flujo disponible.

Comparar una consulta de la API con las filas y repetir después de cambiar una capacidad de prueba. La ficha 04 documenta el control local de 3100 a 2500. Conservar la evidencia del entorno RDS por separado.

### Primera carga y prueba de persistencia

RDS admite el grupo de seguridad de tareas. Para trabajar con psql, el administrador debe proporcionar una estación privada autorizada, con ruta y reglas de red válidas. La conexión anterior usa contraseña personal. Para autenticación IAM se usa un token temporal y el usuario configurado para ese fin. [Conexión a PostgreSQL con IAM](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.Connecting.AWSCLI.PostgreSQL.html).

Comprobar versiones 1 a 5, diez relaciones de la migración v002 validadas más las ocho referencias de v004 en PostgreSQL y los estados disponibles. Si falta un centro en un **laboratorio dev recién preparado**, usar estos datos sintéticos con permiso de inserción. Para un centro real usar su catálogo aprobado. La cláusula de conflicto conserva la fila anterior, por lo que se debe revisar su estado.

```sql
SELECT id_estado, codigo FROM estado_dispositivo ORDER BY id_estado;
INSERT INTO centro_acopio
  (codigo_centro, nombre, direccion, capacidad_max_unidades, capacidad_max_kg, activo)
VALUES ('LAB-G8', 'Centro de prueba G8', 'Sede simulada', 50, 250, 1)
ON CONFLICT (codigo_centro) DO NOTHING;
SELECT id_centro, codigo_centro, activo FROM centro_acopio WHERE activo = 1;
```

Para traslados preparar dos centros activos y una arista activa. Asignar a cada centro el código aprobado de su extremo en centro_acopio.nodo_logistico si difiere de codigo_centro. El ejemplo anterior de un solo centro permite el alta. Comprueba primero el [procedimiento de custodia](../ESTADO_MODULAR.md).

Entregar a Daniel el nombre del centro activo. El dispositivo admite lote opcional. Para demostrar lotes crear uno desde el portal con un rol autorizado. Tras el registro en navegador, ejecutar en psql con el mismo QR.

```sql
\prompt 'QR del equipo de prueba: ' qr
SELECT d.codigo_qr, d.id_centro_actual, d.activo, e.s3_key, e.hash_sha256
FROM dispositivo d LEFT JOIN evidencia e USING (id_dispositivo)
WHERE d.codigo_qr = :'qr';
SELECT h.numero_secuencia, s.codigo
FROM historial_estado h JOIN dispositivo d USING (id_dispositivo)
JOIN estado_dispositivo s USING (id_estado)
WHERE d.codigo_qr = :'qr' ORDER BY h.numero_secuencia;
SELECT event_type, delivery_mode FROM auditoria_eventos WHERE codigo_qr = :'qr';
```

Si delivery_mode muestra local_fallback, avisar a Ihair y reconciliar el evento con DynamoDB. Entrega a Ihair el resultado de las migraciones, la comprobación de relaciones y la validación del flujo máximo para los escenarios previstos.

## 4. Estudiante 2 · Ihair · Infraestructura, APIs y Lambda

### Permisos y preparación

Revisa la identidad y región. Necesitas permisos sobre los stacks del proyecto y sus recursos EC2/VPC, RDS, ECR, ECS, S3, CloudFront, Secrets Manager, CloudWatch, SQS, SNS, DynamoDB, API Gateway y Lambda. La creación de roles requiere permisos IAM específicos y el lanzamiento de tareas necesita iam:PassRole restringido a los roles de ejecución y tarea utilizados.

`05_roles_equipo.yaml` define permisos acotados de operación por integrante (no de aprovisionamiento completo): `EcoRAEE-Backend-Ihair-{env}` solo permite leer eventos de un grupo de logs y consultar métricas/alarmas de CloudWatch en modo lectura (`CloudWatchReadOnlyAccess`), por lo que no basta para ejecutar el despliegue completo de CloudFormation/SAM. `EcoRAEE-Frontend-Daniel-{env}` permite publicar en el bucket del frontend e invalidar la distribución `DistributionId` configurada, sin acceso a RDS, Secrets Manager ni evidencias. Revisa con el administrador las políticas concretas y los ARN de esta cuenta antes del primer despliegue.

Durante la validación, abre **AWS CloudTrail → Event history** en la región de despliegue para evidenciar los eventos reales de `AssumeRole`, acceso a S3/RDS y creación/actualización de servicios en ECS y Lambda.

Instala boto3 en un entorno fuera de produccion y actívalo. Verifica las herramientas:

```powershell
python -c "import boto3; print(boto3.__version__)"
docker info
sam --version
aws sts get-caller-identity
```

Antes de una publicación real, resuelve la configuración TLS del tramo CloudFront–ALB. La plantilla actual declara HTTP en ese tramo. Comprueba también disponibilidad de la versión RDS y las cuotas en la región elegida.

### Ejecutar la publicación coordinada

Ejecutar los pasos 1 a 5 de la [guía general](02_COMO_LEVANTAR_INFRAESTRUCTURA_AWS_DESDE_CERO.md). El paso 3 publica los cuatro servicios y la web. El paso 4 recupera las salidas del entorno y el paso 5 valida por separado las cuatro rutas. Para cambios solo en la interfaz, pasar directamente a Daniel.

Si falla CloudFormation, consulta sus eventos. Si falla la tarea de migración, consulta el log de auth-service y corrige la causa antes de repetir la publicación.

```powershell
aws cloudformation describe-stack-events --stack-name $EcsStack --region $Region --max-items 20
aws cloudformation describe-stacks --stack-name $EcsStack --region $Region --query "Stacks[0].Outputs" --output table
aws cloudformation describe-stacks --stack-name $SamStack --region $Region --query "Stacks[0].Outputs" --output table
aws logs tail "/ecs/ecoraee/$EnvironmentName/auth-service" --since 15m --region $Region
```

### Crear el administrador y preparar los datos iniciales

En AWS, ENVIRONMENT=production evita los datos de ejemplo locales. Matias debe preparar los centros reales antes del registro de equipos. El módulo microservices.shared.create_admin requiere una terminal interactiva dentro de un contenedor con acceso a RDS.

Para usar ECS Exec, el administrador debe habilitarlo, conceder los permisos SSM al rol de tarea y comprobar la conectividad requerida. La plantilla actual no configura ECS Exec. En la máquina del operador se requiere el complemento Session Manager. Verificar en ECS la opción executeCommand habilitada y el agente ExecuteCommandAgent en RUNNING en la tarea nueva. Confirmar primero con Matias que el usuario todavía no existe mediante `SELECT count(*) FROM usuario WHERE username = 'admin_ecoraee';` y ejecutar la creación solo si devuelve cero.

```powershell
$Cluster = "ecoraee-cluster-$EnvironmentName"
$TaskArn = Read-Host "ARN de tarea auth-service con ECS Exec habilitado"
aws ecs execute-command --cluster $Cluster --task $TaskArn --container auth-service --interactive --command "python -m microservices.shared.create_admin admin_ecoraee" --region $Region
```

El módulo pide la contraseña dos veces, con mínimo 12 caracteres y máximo 72 bytes. Si falta ECS Exec, el administrador puede ejecutar el mismo módulo desde un entorno interactivo del proyecto con acceso privado y configuración de producción dirigida a esa misma base. Verificar PGHOST y ecoraee_db antes de crear el usuario. Con la configuración local por defecto se crearía en otra base. Comprueba la preparación descrita en la documentación oficial antes de usar ese comando. [Requisitos de ECS Exec](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-exec.html).

Para el dictamen crear además un técnico con `python -m microservices.shared.create_admin tecnico_ecoraee --role ROL_TECNICO` en el entorno autorizado. En la alternativa siguiente, repetir el bloque cambiando sys.argv por `["create_admin", "tecnico_ecoraee", "--role", "ROL_TECNICO"]`. El administrador carece del permiso de evaluación.

### Alternativa sin ECS Exec desde una estación privada

Usar solo si el administrador habilitó la conexión privada a RDS, el certificado de confianza de RDS y un usuario SQL personal con permiso para crear al administrador. Ejecutar desde produccion, con Python 3.12 y las dependencias de auth-service instaladas en un entorno virtual. Este bloque usa directamente el módulo del proyecto y solicita la contraseña SQL en el proceso de Python. A continuación, el módulo solicita dos veces la nueva contraseña de la aplicación.

```powershell
python -m pip install -r microservices/auth-service/requirements.txt
$Bootstrap = @'
import getpass
import os
import secrets
import sys
from pathlib import Path
from urllib.parse import quote

host = input("RDSEndpoint del stack: ").strip()
user = input("Usuario PostgreSQL personal: ").strip()
ca = Path(input("Ruta del certificado CA de RDS: ").strip()).resolve(strict=True)
if not host.endswith(".rds.amazonaws.com") or not user or not ca.is_file():
    raise SystemExit("Revisar endpoint, usuario y certificado")
password = getpass.getpass("Contraseña PostgreSQL: ")
os.environ["DATABASE_URL"] = (
    f"postgresql://{quote(user, safe='')}:{quote(password, safe='')}@{host}:5432/"
    f"ecoraee_db?sslmode=verify-full&sslrootcert={quote(str(ca), safe='')}"
)
os.environ["ENVIRONMENT"] = "production"
os.environ["SECRET_KEY"] = secrets.token_hex(32)
from microservices.shared.create_admin import main

sys.argv = ["create_admin", "admin_ecoraee"]
main()
'@
python -c $Bootstrap
```

La clave temporal satisface la configuración del proceso de alta, que solo calcula el hash de la contraseña e inserta el usuario. El servicio de autenticación firma las sesiones con su propia clave de Secrets Manager. Verificar que el conteo del administrador sea uno y probar el ingreso desde CloudFront. Si ya existía la cuenta, recuperar el acceso con el responsable en lugar de repetir el alta.

### Verificar y entregar a los compañeros

Completar el paso 6 de la guía general y enviar a Daniel los cinco valores del paso 4. Confirmar con Matias la disponibilidad del centro y registrar el identificador de la tarea de migración. Después del registro de Daniel, revisar SQS, DynamoDB, la Lambda de validación y CloudWatch siguiendo el paso 7.

## 5. Estudiante 3 · Daniel · Frontend en S3 y CloudFront

Trabaja en produccion/frontend/vanilla. Es HTML, CSS y JavaScript estático. Recibe de Ihair los cinco valores siguientes y usa el perfil AWS con acceso al bucket de frontend y a la distribución asignada.

```powershell
$FrontendBucket = Read-Host "Nombre del bucket de frontend"
$FrontendUrl = (Read-Host "URL HTTPS de CloudFront").TrimEnd("/")
$ServerlessUrl = (Read-Host "ServerlessApiUrl de las salidas SAM").TrimEnd("/")
$EvidenceBucket = Read-Host "EvidenciasBucketName de las salidas principales"
$DistributionId = Read-Host "Identificador de distribución CloudFront"
```

### Si Ihair ya ejecutó el despliegue completo

Comprobar los valores públicos servidos y la página de inicio. El nombre del bucket de evidencias aparece en la configuración del cliente. El acceso de Daniel se limita al bucket web.

```powershell
$WebConfig = (Invoke-WebRequest "$FrontendUrl/config.js").Content
foreach ($value in $FrontendUrl,$ServerlessUrl,$EvidenceBucket) {
    if (-not $value -or -not $WebConfig.Contains($value)) { throw 'Revisar config.js y la caché' }
}
Start-Process $FrontendUrl
```

Si la configuración corresponde al entorno, continuar con la prueba en navegador. Si el objeto S3 es correcto y la copia servida es antigua, pasar directamente a la invalidación.

### Solo para una actualización web independiente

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

Verificar la cuenta y el destino del ensayo, especialmente que el bucket sea el del frontend. Publicar el contenido aprobado.

```powershell
aws s3 sync $PublishDir "s3://$FrontendBucket/" --region $Region
```

### Invalidación de la distribución

Ejecuta este bloque quien tenga permisos en la distribución. Si cambiaron imágenes, incluir sus rutas. Al terminar, repetir la lectura de config.js.

```powershell
$InvalidationId = aws cloudfront create-invalidation --distribution-id $DistributionId --paths "/" "/index.html" "/config.js" "/app.js" "/styles.css" "/qr.js" "/vendor/qr-codec.min.js" --query Invalidation.Id --output text
aws cloudfront wait invalidation-completed --distribution-id $DistributionId --id $InvalidationId
Start-Process $FrontendUrl
```

### Prueba en navegador

La raíz CloudFront carga index.html desde S3; la ruta /app/ corresponde al gateway local. Inicia sesión, registra un QR nuevo, adjunta una fotografía y comprueba vista previa, respuesta de guardado y consulta posterior. Actualiza el navegador tras terminar la invalidación. Si aparece AccessDenied en la invalidación, Ihair debe conceder cloudfront:CreateInvalidation sobre esa distribución o ejecutar esa operación con su propio rol.

Conserva el directorio temporal y la referencia del commit hasta terminar la aceptación. Para revertir una publicación web, publica el contenido de la versión aprobada anterior con las mismas URL del entorno y vuelve a invalidar los archivos cambiados. [Sincronización S3](https://docs.aws.amazon.com/cli/latest/reference/s3/sync.html), [invalidaciones CloudFront](https://docs.aws.amazon.com/cli/latest/reference/cloudfront/create-invalidation.html).

### Prueba conjunta de las etiquetas

- **Daniel** verifica que la publicación incluya `qr.js`, `vendor/qr-codec.min.js` y las dos licencias. Genera dos PNG desde CloudFront. En un móvil abre uno con la cámara y el otro desde **Trazabilidad → Escanear QR → Leer una foto**. Compara los identificadores. Descarta enlaces de localhost para esta demostración.
- **Ihair** comprueba que la distribución entregue los scripts de esa versión y que HTTPS permita la cámara al propio sitio. Verifica que se pida sesión al abrir un enlace en una ventana privada y que el auditor solo consulte. Registra los límites efectivos de ECS. Un mínimo y un máximo de 1 impiden aumentar réplicas aunque la CPU supere el objetivo de 70 %.
- **Matias** contrasta el código de la ficha con `dispositivo.codigo_qr`, el historial y la evidencia. El archivo seleccionado para leer el QR debe dejar intacto el número de fotos guardadas. Comprueba la fecha de cierre según el día de Ecuador continental.

Anota el dominio, la versión, el resultado y el rol. Evita incluir datos personales, claves o tokens en la captura.

## 6. Evidencia que entrega cada integrante

| Responsable | Evidencia mínima |
| --- | --- |
| Matias | Versiones de migración aplicadas, relaciones validadas y resultado de optimización con origen del grafo identificado |
| Ihair | Estado de stacks, cuatro servicios y grupos ALB saludables, etiqueta de imágenes y prueba de Lambda |
| Daniel | URL CloudFront, commit publicado, registro desde navegador, vista previa y consulta de la fotografía guardada |

Anota la cuenta, región, entorno y fecha junto a cada evidencia. Los secretos se mantienen en los mecanismos de acceso asignados por AWS. Los scripts teardown eliminan recursos y datos y se reservan para el cierre autorizado del entorno.

### Bitácora para copiar por publicación

| Campo | Resultado del equipo |
|---|---|
| Fecha, hora, responsable, entorno, cuenta enmascarada y región | `2026-12-14 15:10 (-05:00)` · Equipo Grupo 8 · `dev` · cuenta `1885****0842` · `us-east-1` (detalle en [auditoría 2026-12-14](../historial/AUDITORIA_NUBE_Y_DESPLIEGUE_2026-12-14.md)) |
| Commit e ImageTag, stacks y revisión anterior | Base `08bcea2` + PR #23 (`a6c5dca`) · `ImageTag=release-20261213222500-10684` · `ecoraee-ecs-parte3`, `ecoraee-serverless-parte3` y `ecoraee-roles-equipo` en `UPDATE_COMPLETE` (sin reemplazos en RDS/S3/ECS) |
| Migración, centro y origen del grafo | Endpoints `/api/v1/{auth,devices,evidences,network}/health` con `"database":"connected"` (pendiente validar filas específicas de catálogo/red en `psql` durante defensa) |
| Cuatro destinos ALB y cuatro conexiones a RDS | 4 servicios ECS Fargate (`auth`, `devices`, `evidences`, `network`) con `Desired=1 / Running=1`, revisión `:2` activa y conexión `healthy` a RDS |
| URL CloudFront, QR ficticio y consulta posterior | `https://d1h1oapukkaurm.cloudfront.net` · `qr.js` y `vendor/qr-codec.min.js` publicados en S3 (`2026-12-14`); recorrido interactivo en navegador pendiente para la defensa en vivo |
| Foto en S3, evento en DynamoDB y registro de Lambda | S3 `EvidenciasTieringAndCleanup` activo · DynamoDB `ecoraee-audit-events-dev` con PITR `ENABLED` (`35` días) y `37` eventos (`EVIDENCE_UPLOADED` + `EVIDENCE_VERIFIED`) · SQS/DLQ con `0` mensajes |
| CP-14 · Daniel identifica las peticiones, Matias comprueba evaluacion_tecnica y destino_final e Ihair contrasta FINAL_DESTINATION_RECORDED con el informe del mismo QR | `FINAL_DESTINATION_RECORDED` verificado en DynamoDB para `QR-UIDA-PC-001`, `QR-UIDA-PC-009`, `QR-UIDA-MO-004` y `QR-UIDA-SW-003`; comprobación en vivo del informe `CERRADO_CERTIFICADO` durante la defensa |
| Error observado, corrección y nueva prueba | Se cerraron brechas de rúbrica: S3 Lifecycle, DynamoDB PITR, 4 alarmas CloudWatch conectadas a SNS, 4 widgets en Dashboard y roles IAM nombrados por integrante (`EcoRAEE-*-dev`) sin tocar usuarios/grupos previos |
| Evidencias guardadas, decisión de cierre y responsable de costos | Entorno activo en `dev` para la defensa; `teardown_aws_parte3` reservado para después de la evaluación (responsable: Ihair / equipo) |

Para grabar, usar el [guion del equipo](../arquitectura_cloud_parte3/02_GUIA_DESPLIEGUE_Y_DEMO_VIDEO.md). Mantener contraseñas, tokens, enlaces firmados y datos personales fuera de la grabación.

