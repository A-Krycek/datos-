param(
    [string]$EnvironmentName = "dev",
    [string]$AwsRegion = "us-east-1",
    [string]$EcsStackName = "ecoraee-ecs-parte3",
    [string]$SamStackName = "ecoraee-serverless-parte3"
)

$ErrorActionPreference = "Continue"

Write-Host "=== EcoRAEE Cloud - Limpieza de Recursos AWS (Control de Costos) ===" -ForegroundColor Yellow

$AccountId = (aws sts get-caller-identity --query Account --output text).Trim()
if ($AccountId) {
    $EvidencesBucket = "ecoraee-evidencias-storage-$EnvironmentName-$AccountId"
    $FrontendBucket = "ecoraee-frontend-spa-$EnvironmentName-$AccountId"

    Write-Host "Vaciando buckets S3..."
    aws s3 rm "s3://$EvidencesBucket" --recursive --region $AwsRegion
    aws s3 rm "s3://$FrontendBucket" --recursive --region $AwsRegion

    $Services = @("auth-service", "devices-service", "evidences-service", "network-service")
    foreach ($Svc in $Services) {
        $Repo = "ecoraee-$Svc-$EnvironmentName"
        Write-Host "Limpiando imagenes ECR de $Repo..."
        $Images = aws ecr list-images --repository-name $Repo --region $AwsRegion --query 'imageIds[*]' --output json
        if ($Images -and $Images.Trim() -ne "[]") {
            aws ecr batch-delete-image --repository-name $Repo --region $AwsRegion --image-ids $Images | Out-Null
        }
    }
}

Write-Host "Eliminando stack Serverless SAM ($SamStackName)..."
aws cloudformation delete-stack --stack-name $SamStackName --region $AwsRegion
aws cloudformation wait stack-delete-complete --stack-name $SamStackName --region $AwsRegion

Write-Host "Eliminando stack ECS/RDS/ALB ($EcsStackName)..."
aws cloudformation delete-stack --stack-name $EcsStackName --region $AwsRegion
aws cloudformation wait stack-delete-complete --stack-name $EcsStackName --region $AwsRegion

Write-Host "Limpieza de AWS completada." -ForegroundColor Green
