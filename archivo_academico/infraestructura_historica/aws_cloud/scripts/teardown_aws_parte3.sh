#!/usr/bin/env bash
set -euo pipefail

ENVIRONMENT_NAME="${1:-dev}"
AWS_REGION="${2:-us-east-1}"
ECS_STACK="${3:-ecoraee-ecs-parte3}"
SAM_STACK="${4:-ecoraee-serverless-parte3}"

ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text)"
aws s3 rm "s3://ecoraee-evidencias-storage-${ENVIRONMENT_NAME}-${ACCOUNT_ID}" --recursive --region "${AWS_REGION}" || true
aws s3 rm "s3://ecoraee-frontend-spa-${ENVIRONMENT_NAME}-${ACCOUNT_ID}" --recursive --region "${AWS_REGION}" || true

for svc in auth-service devices-service evidences-service network-service; do
  REPO="ecoraee-${svc}-${ENVIRONMENT_NAME}"
  IMAGES="$(aws ecr list-images --repository-name "${REPO}" --region "${AWS_REGION}" --query 'imageIds[*]' --output json || echo '[]')"
  if [ "${IMAGES}" != "[]" ]; then
    aws ecr batch-delete-image --repository-name "${REPO}" --region "${AWS_REGION}" --image-ids "${IMAGES}" >/dev/null || true
  fi
done

aws cloudformation delete-stack --stack-name "${SAM_STACK}" --region "${AWS_REGION}"
aws cloudformation wait stack-delete-complete --stack-name "${SAM_STACK}" --region "${AWS_REGION}"

aws cloudformation delete-stack --stack-name "${ECS_STACK}" --region "${AWS_REGION}"
aws cloudformation wait stack-delete-complete --stack-name "${ECS_STACK}" --region "${AWS_REGION}"
echo "Recursos AWS eliminados."
