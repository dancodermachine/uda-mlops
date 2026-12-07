# Verify the NER API endpoint
# Finds the public IP of the running ECS task and sends test requests to it.

# AWS credentials
unset AWS_PROFILE  # no ~/.aws/config exists; use the key variables below instead
export AWS_PAGER=""  # print output directly instead of pausing in a pager
export AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY"
export AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY"

AWS_REGION="$AWS_REGION"

# Get public IP of the running task
# Fargate gives each task its own network interface (ENI), and the public IP
# lives on that ENI, so we go: task -> ENI -> public IP.

# 1. Find the ARN (unique ID) of the first task running in the service
TASK_ARN=$(aws ecs list-tasks \
  --cluster ner-api-cluster \
  --service-name ner-api-service \
  --query taskArns[0] --output text --region $AWS_REGION)

# 2. Look up the ID of the network interface attached to that task
ENI_ID=$(aws ecs describe-tasks \
  --cluster ner-api-cluster --tasks $TASK_ARN --region $AWS_REGION \
  --query 'tasks[0].attachments[0].details[?name==`networkInterfaceId`].value' \
  --output text)

# 3. Read the public IP assigned to that network interface
PUBLIC_IP=$(aws ec2 describe-network-interfaces \
  --network-interface-ids $ENI_ID \
  --query 'NetworkInterfaces[0].Association.PublicIp' \
  --output text)

echo "Service running at: http://$PUBLIC_IP:8000"

# Health check: confirms the container is up and the API responds
curl http://$PUBLIC_IP:8000/health

# Predict: sends a sentence and should return the named entities it finds
# (here "Apple" as an organization and "Cupertino" as a location)
curl -X POST http://$PUBLIC_IP:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Apple is headquartered in Cupertino."}'
s