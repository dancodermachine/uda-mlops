# Project
* Amazon Elastic Container Registry (ECR): It is a fully managed container image registry service from AWS for storing, managing, and deploying Docker images. It is a managed Docker container registry, think of it like a private Docker Hub for your AWS account.
* Amazon Elastic Container Service (ECS): It is a fully managed container orchestration service from AWS for deploying, running, and scaling containerized applications.

Recipe example:
1. Build: You maintain 4 Dockerfiles (one per microservice) and build 4 distinct container images.
2. Store (Amazon ECR): You create 4 private repositories in ECR and push each microservice's image to its matching repository.
3. Run (ECS, EKS): Your container orchestrator pulls all 4 images from ECR and runs them side-by-side, routing API traffic (often via an Application Load Balancer or API Gateway) to the right microservice based on the URL path (e.g., /users vs. /orders).

## Registering the task definition
Next, you define a task definition, a specification for your container: which image to run, how much CPU and memory to allocate, which ports to expose, and where to send logs. It doesn't run anything itself, it's just a blueprint that a running task will later be created from.

Task definitions in ECS are written as JSON:
* `family` names the task definition.
* `networkMode` and `requiresCompatibilities` are set for Fargate's networking mode
* `cpu` and `memory` specify allocated compute.
* `executionRoleArn` points to the IAM role ECS uses to pull your image and write logs.
* `containerDefinitions` describes the container itself: the image to pull from ECR, the port it listens on, and a CloudWatch log group for logging.

![alt text](image.png)

## Creating the service
Finally, you create a service, which sits on top of your task definition and keeps a desired number of tasks (running instances of that task definition) alive. It pulls your image, runs it, and restarts it automatically if it fails.
```
aws ecs create-service \
  --cluster ner-api-cluster \
  --service-name ner-api-service \
  --task-definition ner-api \
  --desired-count 1 \
  --launch-type FARGATE \
  ...
```
This tells Fargate which cluster and task definition to use, how many tasks to run, and, via the network configuration, which subnet and security group to attach so it knows where to place the task and what traffic to allow.