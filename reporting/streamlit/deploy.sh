#!/usr/bin/env bash
############################################################
## Productionized Script to Deploy Streamlit Dashboard     ##
############################################################

set -e

# settings (easily customizable via env vars)
PROJECT_ID=${GCP_PROJECT:-"group2-ba882"}
REGION=${GCP_REGION:-"us-central1"}
SERVICE_ACCOUNT=${SERVICE_ACCOUNT:-"group2-ba882@group2-ba882.iam.gserviceaccount.com"}
IMAGE_NAME=${IMAGE_NAME:-"streamlit-poc"}

echo "======================================================"
echo "Configuring gcloud project to: $PROJECT_ID"
echo "======================================================"
gcloud config set project "$PROJECT_ID"

echo "======================================================"
echo "build (no cache)"
echo "======================================================"
docker build --no-cache -t "gcr.io/$PROJECT_ID/$IMAGE_NAME" .

echo "======================================================"
echo "push"
echo "======================================================"
docker push "gcr.io/$PROJECT_ID/$IMAGE_NAME"

echo "======================================================"
echo "deploy run"
echo "======================================================"
gcloud run deploy "$IMAGE_NAME" \
    --image "gcr.io/$PROJECT_ID/$IMAGE_NAME" \
    --platform managed \
    --region "$REGION" \
    --allow-unauthenticated \
    --service-account "$SERVICE_ACCOUNT" \
    --memory 1Gi