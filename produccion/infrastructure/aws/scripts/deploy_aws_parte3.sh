#!/usr/bin/env bash
set -euo pipefail

ENVIRONMENT_NAME="${1:-dev}"
AWS_REGION="${2:-us-east-1}"
ECS_STACK="${3:-ecoraee-ecs-parte3}"
SAM_STACK="${4:-ecoraee-serverless-parte3}"

cd "$(dirname "$0")/../../.."
IMAGE_TAG="release-$(date -u +%Y%m%d%H%M%S)-$RANDOM"
ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text)"
echo "Cuenta AWS: ${ACCOUNT_ID} | Region: ${AWS_REGION} | Entorno: ${ENVIRONMENT_NAME}"

prefix_id=$(aws ec2 describe-managed-prefix-lists --region "$AWS_REGION" --filters "Name=prefix-list-name,Values=com.amazonaws.global.cloudfront.origin-facing" --query 'PrefixLists[0].PrefixListId' --output text)
[[ "$prefix_id" == pl-* ]] || { echo "CloudFront prefix list not found" >&2; exit 1; }
origin_params=("CloudFrontPrefixList=$prefix_id")
if [[ -n "${ECO_ORIGIN_DOMAIN:-}" && -n "${ECO_ORIGIN_CERTIFICATE_ARN:-}" ]]; then
  origin_params+=("OriginDomain=$ECO_ORIGIN_DOMAIN" "OriginCertificateArn=$ECO_ORIGIN_CERTIFICATE_ARN")
elif [[ "$ENVIRONMENT_NAME" != dev || -n "${ECO_ORIGIN_DOMAIN:-}${ECO_ORIGIN_CERTIFICATE_ARN:-}" ]]; then
  echo "Configure ECO_ORIGIN_DOMAIN and ECO_ORIGIN_CERTIFICATE_ARN" >&2
  exit 1
fi

if ! aws cloudformation describe-stacks --region "${AWS_REGION}" --stack-name "${ECS_STACK}" >/dev/null 2>stack-check.tmp; then
  grep -q "does not exist" stack-check.tmp || { cat stack-check.tmp >&2; exit 1; }
aws cloudformation deploy \
  --region "${AWS_REGION}" \
  --stack-name "${ECS_STACK}" \
  --template-file "infrastructure/aws/cloudformation/04_cloudformation_microservices_ecs.yaml" \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides "EnvironmentName=${ENVIRONMENT_NAME}" "DeployServices=false" "${origin_params[@]}"
fi
rm -f stack-check.tmp

EVIDENCES_BUCKET="$(aws cloudformation describe-stacks --region "${AWS_REGION}" --stack-name "${ECS_STACK}" --query "Stacks[0].Outputs[?OutputKey=='EvidenciasBucketName'].OutputValue" --output text)"
FRONTEND_URL="$(aws cloudformation describe-stacks --region "${AWS_REGION}" --stack-name "${ECS_STACK}" --query "Stacks[0].Outputs[?OutputKey=='FrontendWebsiteUrl'].OutputValue" --output text)"

(
  cd serverless
  sam build
  sam deploy --resolve-s3 --no-confirm-changeset --no-fail-on-empty-changeset \
    --region "${AWS_REGION}" \
    --stack-name "${SAM_STACK}" \
    --capabilities CAPABILITY_IAM \
    --parameter-overrides "EnvironmentName=${ENVIRONMENT_NAME} EvidencesBucketName=${EVIDENCES_BUCKET} FrontendOrigin=${FRONTEND_URL}"
)

QUEUE_URL="$(aws cloudformation describe-stacks --region "${AWS_REGION}" --stack-name "${SAM_STACK}" --query "Stacks[0].Outputs[?OutputKey=='RAEEEventsQueueUrl'].OutputValue" --output text)"
QUEUE_ARN="$(aws cloudformation describe-stacks --region "${AWS_REGION}" --stack-name "${SAM_STACK}" --query "Stacks[0].Outputs[?OutputKey=='RAEEEventsQueueArn'].OutputValue" --output text)"
SERVERLESS_API="$(aws cloudformation describe-stacks --region "${AWS_REGION}" --stack-name "${SAM_STACK}" --query "Stacks[0].Outputs[?OutputKey=='ServerlessApiUrl'].OutputValue" --output text)"
ALERTS_TOPIC_ARN="$(aws cloudformation describe-stacks --region "${AWS_REGION}" --stack-name "${SAM_STACK}" --query "Stacks[0].Outputs[?OutputKey=='AlertsTopicArn'].OutputValue" --output text)"

validator_arn=$(aws cloudformation describe-stacks --region "$AWS_REGION" --stack-name "$SAM_STACK" --query "Stacks[0].Outputs[?OutputKey=='EvidenceValidatorFunctionArn'].OutputValue" --output text)
api_host=${SERVERLESS_API#https://}
api_id=${api_host%%.*}
[[ "$validator_arn" == arn:* && "$api_host" == *.execute-api.* ]] || exit 1

ECR_REGISTRY="${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
aws ecr get-login-password --region "${AWS_REGION}" | docker login --username AWS --password-stdin "${ECR_REGISTRY}"

for svc in auth-service devices-service evidences-service network-service; do
  REPO_URI="${ECR_REGISTRY}/ecoraee-${svc}-${ENVIRONMENT_NAME}:${IMAGE_TAG}"
  docker build -f "microservices/${svc}/Dockerfile" -t "${REPO_URI}" "microservices"
  docker push "${REPO_URI}"
done

python3 infrastructure/aws/scripts/migrate_ecs.py "$AWS_REGION" "$ECS_STACK" "$ECR_REGISTRY/ecoraee-auth-service-$ENVIRONMENT_NAME:$IMAGE_TAG"

aws cloudformation deploy \
  --region "${AWS_REGION}" \
  --stack-name "${ECS_STACK}" \
  --template-file "infrastructure/aws/cloudformation/04_cloudformation_microservices_ecs.yaml" \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides "EnvironmentName=${ENVIRONMENT_NAME}" "DeployServices=true" "ImageTag=$IMAGE_TAG" "SQSQueueUrl=${QUEUE_URL}" "SQSQueueArn=${QUEUE_ARN}" "AlertsTopicArn=${ALERTS_TOPIC_ARN}" "CorsOrigins=${FRONTEND_URL}" "ValidatorArn=$validator_arn" "ReportApiId=$api_id" "${origin_params[@]}"

ALB_URL="$(aws cloudformation describe-stacks --region "${AWS_REGION}" --stack-name "${ECS_STACK}" --query "Stacks[0].Outputs[?OutputKey=='ALBDnsName'].OutputValue" --output text)"
FRONTEND_BUCKET="ecoraee-frontend-spa-${ENVIRONMENT_NAME}-${ACCOUNT_ID}"

publish_dir="$(mktemp -d)"
cp -R frontend/vanilla/. "$publish_dir/"
cat > "$publish_dir/config.js" <<EOF
window.ECORAEE_CONFIG = Object.freeze({
    apiBaseUrl: "${FRONTEND_URL}",
    serverlessBaseUrl: "${SERVERLESS_API}",
    bucketName: "${EVIDENCES_BUCKET}",
    architectureMode: "hybrid-microservices-serverless"
});
EOF

aws s3 sync "$publish_dir" "s3://${FRONTEND_BUCKET}/" --region "${AWS_REGION}"

echo "Despliegue completado:"
echo "  Frontend URL:   ${FRONTEND_URL}"
echo "  ALB API URL:    ${ALB_URL}"
echo "  Serverless URL: ${SERVERLESS_API}"
