#!/bin/bash
# Verify the Beans API endpoint

# AWS credentials
unset AWS_PROFILE  # no ~/.aws/config exists; use the key variables below instead
export AWS_PAGER=""  # print output directly instead of pausing in a pager
export AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY"
export AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY"

AWS_REGION="$AWS_REGION"
CLUSTER=beans-api-cluster
SERVICE=beans-api-service

# Get public IP of the running task
TASK_ARN=$(aws ecs list-tasks \
  --cluster $CLUSTER --service-name $SERVICE \
  --query taskArns[0] --output text --region $AWS_REGION)

ENI_ID=$(aws ecs describe-tasks \
  --cluster $CLUSTER --tasks $TASK_ARN --region $AWS_REGION \
  --query 'tasks[0].attachments[0].details[?name==`networkInterfaceId`].value' \
  --output text)

PUBLIC_IP=$(aws ec2 describe-network-interfaces \
  --network-interface-ids $ENI_ID \
  --query 'NetworkInterfaces[0].Association.PublicIp' \
  --output text)

echo "Service running at: http://$PUBLIC_IP:8000"

# Health check
curl http://$PUBLIC_IP:8000/health

# Predict with a sample bean image
curl -sL -o test.jpg \
  "https://huggingface.co/nateraw/vit-base-beans/resolve/main/angular_leaf_spot.jpeg"

curl -X POST http://$PUBLIC_IP:8000/predict \
  -F "file=@test.jpg"
