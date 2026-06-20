#!/bin/bash
# Exit on error
set -e

# Configurable variables
SERVICE_NAME="microblogger-ai"
REGION="us-central1"

# Check if Project ID is provided as argument
if [ -z "$1" ]; then
  echo "Usage: ./deploy.sh <GCP_PROJECT_ID> [REGION]"
  echo "Default region is us-central1 if not specified."
  exit 1
fi

PROJECT_ID=$1
if [ ! -z "$2" ]; then
  REGION=$2
fi

echo "Deploying $SERVICE_NAME to project $PROJECT_ID in region $REGION..."

# Configure gcloud for this project
gcloud config set project "$PROJECT_ID"

# Build and deploy using Google Cloud Run
# This automatically builds the container image using Cloud Build and deploys it to Cloud Run.
gcloud run deploy "$SERVICE_NAME" \
  --source . \
  --region "$REGION" \
  --allow-unauthenticated

echo "Deployment complete! Make sure to configure the GEMINI_API_KEY env variable in the Cloud Run service settings if needed."
