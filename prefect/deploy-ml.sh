#!/usr/bin/env bash
set -e

# settings
PROJECT_ID=${GCP_PROJECT:-"group2-ba882"}
REGION=${GCP_REGION:-"us-central1"}
STAGE_BUCKET=${GCS_FUNCTIONS_BUCKET:-"group2-ba882-functions"}
SERVICE_ACCOUNT=${SERVICE_ACCOUNT:-"group2-ba882@group2-ba882.iam.gserviceaccount.com"}
FUNCTION_PREFIX=${FUNCTION_PREFIX:-""}

echo "======================================================"
echo "Configuring gcloud project to: $PROJECT_ID"
echo "======================================================"
gcloud config set project "$PROJECT_ID"

echo "======================================================"
echo "deploying the ml dataset: case duration"
echo "======================================================"

gcloud functions deploy "${FUNCTION_PREFIX}ml-case-duration" \
    --gen2 \
    --runtime python311 \
    --trigger-http \
    --entry-point task \
    --source ./prefect/functions/case-duration \
    --stage-bucket "$STAGE_BUCKET" \
    --service-account "$SERVICE_ACCOUNT" \
    --region "$REGION" \
    --allow-unauthenticated \
    --memory 1GB  \
    --timeout 300s 