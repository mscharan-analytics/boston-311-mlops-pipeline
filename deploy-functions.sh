#!/usr/bin/env bash
######################################################
## Productionized Script to Deploy Cloud Functions  ##
######################################################

# Exit immediately if a command exits with a non-zero status
set -e

# Configuration settings (fallback to default, but easily configurable)
PROJECT_ID=${GCP_PROJECT:-"group2-ba882"}
REGION=${GCP_REGION:-"us-central1"}
STAGE_BUCKET=${GCS_STAGE_BUCKET:-"group2-ba882-project"}
SERVICE_ACCOUNT=${SERVICE_ACCOUNT:-"group2-ba882@group2-ba882.iam.gserviceaccount.com"}
FUNCTION_PREFIX=${FUNCTION_PREFIX:-""} # Prefix for functions (e.g. "group2-" or empty)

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

# Deploying schema setup tasks
deploy_function "schema-department_assignment" "./functions/schema-department_assignment" "task" "512MB" "540s"
deploy_function "schema-location" "./functions/schema-location" "task" "512MB" "540s"
deploy_function "schema-requests" "./functions/schema-requests" "task" "512MB" "540s"
deploy_function "schema-response_time" "./functions/schema-response_time" "task" "512MB" "540s"
deploy_function "schema-status_history" "./functions/schema-status_history" "task" "512MB" "540s"

# Deploying extractor
deploy_function "extract" "./functions/extract" "main" "4GB" "540s"

# Deploying loader
deploy_function "load" "./functions/load" "main" "1GB" "540s"

echo "======================================================"
echo "Deployment of core ETL Cloud Functions completed successfully!"
echo "======================================================"