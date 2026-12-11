param(
    [string]$EnvironmentName = "dev",
    [string]$AwsRegion = "us-east-1",
    [string]$EcsStackName = "ecoraee-ecs-parte3",
    [string]$SamStackName = "ecoraee-serverless-parte3",
    [string]$AlertEmail = ""
)

$ErrorActionPreference = "Stop"

Write-Host "=== EcoRAEE Cloud Parte III - Despliegue Hibrido en AWS ===" -ForegroundColor Cyan

$AccountId = (aws sts get-caller-identity --query Account --output text).Trim()
if (-not $AccountId) { throw "No se pudo obtener AWS Account ID. Ejecuta 'aws configure' primero." }

Write-Host "Cuenta AWS: $AccountId | Region: $AwsRegion | Entorno: $EnvironmentName" -ForegroundColor Green

# 1. Crear infraestructura base + repositorios ECR (DeployServices=false)
aws cloudformation deploy `
    --region $AwsRegion `
    --stack-name $EcsStackName `
    --template-file "infrastructure/aws_cloud/04_cloudformation_microservices_ecs.yaml" `
    --capabilities CAPABILITY_NAMED_IAM `
    --parameter-overrides EnvironmentName=$EnvironmentName DeployServices=false

$EvidencesBucket = (aws cloudformation describe-stacks --region $AwsRegion --stack-name $EcsStackName --query "Stacks[0].Outputs[?OutputKey=='EvidenciasBucketName'].OutputValue" --output text).Trim()
$FrontendUrl = (aws cloudformation describe-stacks --region $AwsRegion --stack-name $EcsStackName --query "Stacks[0].Outputs[?OutputKey=='FrontendWebsiteUrl'].OutputValue" --output text).Trim()

# 2. Desplegar capa Serverless con AWS SAM
Push-Location "serverless"
sam build
$SamParams = "EnvironmentName=$EnvironmentName EvidencesBucketName=$EvidencesBucket FrontendOrigin=$FrontendUrl"
if ($AlertEmail) { $SamParams = "$SamParams AlertEmail=$AlertEmail" }
sam deploy --no-confirm-changeset --no-fail-on-empty-changeset --region $AwsRegion --stack-name $SamStackName --capabilities CAPABILITY_IAM --parameter-overrides $SamParams
Pop-Location

$QueueUrl = (aws cloudformation describe-stacks --region $AwsRegion --stack-name $SamStackName --query "Stacks[0].Outputs[?OutputKey=='RAEEEventsQueueUrl'].OutputValue" --output text).Trim()
$QueueArn = (aws cloudformation describe-stacks --region $AwsRegion --stack-name $SamStackName --query "Stacks[0].Outputs[?OutputKey=='RAEEEventsQueueArn'].OutputValue" --output text).Trim()
$ServerlessApi = (aws cloudformation describe-stacks --region $AwsRegion --stack-name $SamStackName --query "Stacks[0].Outputs[?OutputKey=='ServerlessApiUrl'].OutputValue" --output text).Trim()

# 3. Login ECR y Push de las 4 imagenes Docker
$EcrRegistry = "$AccountId.dkr.ecr.$AwsRegion.amazonaws.com"
aws ecr get-login-password --region $AwsRegion | docker login --username AWS --password-stdin $EcrRegistry

$Services = @("auth-service", "devices-service", "evidences-service", "network-service")
foreach ($Svc in $Services) {
    $RepoUri = "$EcrRegistry/ecoraee-$Svc-${EnvironmentName}:latest"
    Write-Host "Construyendo y subiendo $RepoUri..." -ForegroundColor Yellow
    docker build -f "microservices/$Svc/Dockerfile" -t $RepoUri "microservices"
    docker push $RepoUri
}

# 4. Activar servicios ECS Fargate conectados a SQS y Frontend
aws cloudformation deploy `
    --region $AwsRegion `
    --stack-name $EcsStackName `
    --template-file "infrastructure/aws_cloud/04_cloudformation_microservices_ecs.yaml" `
    --capabilities CAPABILITY_NAMED_IAM `
    --parameter-overrides EnvironmentName=$EnvironmentName DeployServices=true SQSQueueUrl=$QueueUrl SQSQueueArn=$QueueArn CorsOrigins=$FrontendUrl

$AlbUrl = (aws cloudformation describe-stacks --region $AwsRegion --stack-name $EcsStackName --query "Stacks[0].Outputs[?OutputKey=='ALBDnsName'].OutputValue" --output text).Trim()
$FrontendBucket = "ecoraee-frontend-spa-$EnvironmentName-$AccountId"

# 5. Generar config.js de produccion y subir frontend SPA a S3
$ConfigContent = @"
window.ECORAEE_CONFIG = Object.freeze({
    apiBaseUrl: "$FrontendUrl",
    serverlessBaseUrl: "$ServerlessApi",
    bucketName: "$EvidencesBucket",
    architectureMode: "hybrid-microservices-serverless"
});
"@
Set-Content -Path "frontend/vanilla/config.js" -Value $ConfigContent -Encoding UTF8
aws s3 sync "frontend/vanilla" "s3://$FrontendBucket/" --region $AwsRegion

Write-Host "=== DESPLIEGUE COMPLETADO ===" -ForegroundColor Green
Write-Host "Frontend URL: $FrontendUrl"
Write-Host "ALB Microservicios URL: $AlbUrl"
Write-Host "API Gateway Serverless URL: $ServerlessApi"
Write-Host "Bucket Evidencias S3: $EvidencesBucket"
