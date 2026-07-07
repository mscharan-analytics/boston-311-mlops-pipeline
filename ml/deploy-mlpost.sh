#!/usr/bin/env bash
############################################################
## Productionized Script to Deploy ML Train/Serve GCFs    ##
############################################################

set -e

# Configuration settings (fallback to default, but easily configurable)
PROJECT_ID=${GCP_PROJECT:-"group2-ba882"}
REGION=${GCP_REGION:-"us-central1"}
STAGE_BUCKET=${GCS_FUNCTIONS_BUCKET:-"group2-ba882-functions"}
SERVICE_ACCOUNT=${SERVICE_ACCOUNT:-"group2-ba882@group2-ba882.iam.gserviceaccount.com"}
FUNCTION_PREFIX=${FUNCTION_PREFIX:-""}

echo "======================================================"
echo "Configuring gcloud project to: $PROJECT_ID"
echo "======================================================"
gcloud config set project "$PROJECT_ID"

# Helper function to deploy a Cloud Function
deploy_function() {
    local name=$1
    local source_path=$2
    local entry_point=$3
    local memory=$4
    local timeout=$5

    echo "------------------------------------------------------"
    echo "Deploying function: ${FUNCTION_PREFIX}${name}"
    echo "------------------------------------------------------"

    gcloud functions deploy "${FUNCTION_PREFIX}${name}" \
        --gen2 \
        --runtime python311 \
        --trigger-http \
        --entry-point "$entry_point" \
        --source "$source_path" \
        --stage-bucket "$STAGE_BUCKET" \
        --service-account "$SERVICE_ACCOUNT" \
        --region "$REGION" \
        --allow-unauthenticated \
        --memory "$memory" \
        --timeout "$timeout"
}

# Deploy training function
deploy_function "ml-case-duration-train" "./ml/functions/ml-case_duration_train" "main" "1GB" "300s"

# Deploy serving function
deploy_function "ml-case-duration-serve" "./ml/functions/ml-case_duration_serve" "task" "1GB" "300s"

echo "======================================================"
echo "Deployment of ML Train/Serve Cloud Functions completed!"
echo "======================================================"