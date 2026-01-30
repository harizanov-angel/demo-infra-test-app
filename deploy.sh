#!/bin/bash

# ---- Configuration ----
AWS_REGION="eu-central-1"
CLUSTER_NAME="demo-infra-test-cluster"
SERVICE_NAME="demo-infra-test-service"
REPOSITORY_NAME="demo-infra-test-app"
ECR_URI="965289704390.dkr.ecr.${AWS_REGION}.amazonaws.com/${REPOSITORY_NAME}"
IMAGE_TAG="$(date +%Y%m%d%H%M%S)"  # Date-based tag (e.g., 20250725123000)
LATEST_TAG="latest"
TASK_DEF_FAMILY="demo-infra-test-app"

# ---- Authenticate Docker to AWS ECR ----
echo "Authenticating Docker to ECR..."
aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${ECR_URI}

# ---- Build the Docker image ----
echo "Building Docker image with tag: ${IMAGE_TAG}..."
docker build -t ${ECR_URI}:${IMAGE_TAG} .

# ---- Tag the image with the latest tag ----
echo "Tagging the image with the latest tag..."
docker tag ${ECR_URI}:${IMAGE_TAG} ${ECR_URI}:${LATEST_TAG}

# ---- Push both the date-based tag and latest tag to ECR ----
echo "Pushing image to ECR with tags: ${IMAGE_TAG} and ${LATEST_TAG}..."
docker push ${ECR_URI}:${IMAGE_TAG}
docker push ${ECR_URI}:${LATEST_TAG}

echo "Image pushed to ECR with tags: ${IMAGE_TAG} and ${LATEST_TAG}"

# ---- Get the latest Task Definition ----
echo "Fetching latest task definition..."
LATEST_TASK_DEF=$(aws ecs describe-task-definition \
  --task-definition $TASK_DEF_FAMILY \
  --region $AWS_REGION)

# ---- Create new Task Definition with updated image ----
echo "Creating new task definition revision..."
UPDATED_TASK_DEF=$(echo "$LATEST_TASK_DEF" | jq \
  --arg IMAGE "${ECR_URI}:${IMAGE_TAG}" '
  .taskDefinition |
  {
    family,
    networkMode,
    requiresCompatibilities,
    cpu,
    memory,
    executionRoleArn,
    taskRoleArn,
    containerDefinitions: (
      .containerDefinitions | map(. + {image: $IMAGE})
    )
  }')

# ---- Register new Task Definition ----
NEW_REVISION=$(aws ecs register-task-definition \
  --region $AWS_REGION \
  --cli-input-json "$UPDATED_TASK_DEF" \
  --query 'taskDefinition.revision' \
  --output text)

echo "New task revision: ${TASK_DEF_FAMILY}:${NEW_REVISION}"

# ---- Update ECS Service with new Task Definition ----
echo "Updating ECS service..."
aws ecs update-service \
  --cluster $CLUSTER_NAME \
  --service $SERVICE_NAME \
  --task-definition ${TASK_DEF_FAMILY}:${NEW_REVISION} \
  --region $AWS_REGION

echo "✅ Deployment triggered successfully with image tag: ${IMAGE_TAG}"
