# Project
1. Build Docker image and push it to ECR
2. Create ECR cluster.
3. Create task execution role.
4. Create a dedicated CloudWatch log group.
5. Create the ECS service using Fargate with 1 desired task.

## Autoscaling
Register the ECS service as a scalable target with a minimum of 1 task and a maximum of 4 tasks. Create two Step Scaling policies:
* A scale-out Step Scaling policy that adds 1 task when CPU utilization is greater than or equal to 70%.
* A scale-in Step Scaling policy that removes 1 task when CPU utilization is less than or equal to 10% for 5 consecutive minutes.

Each policy needs a cooldown, the time it waits after a scaling action before it's willing to act again. Choose a cooldown for each policy, and consider why scale-out and scale-in might warrant different values.

[Reference Link](https://docs.aws.amazon.com/autoscaling/application/userguide/create-step-scaling-policy-cli.html#create-step-scaling-policy
)

## CloudWatch Alarms
CloudWatch alarms connect a metric to a scaling policy. Each alarm monitors CPU utilization on your ECS service and triggers the corresponding policy when the threshold is exceeded.
* The scale-out alarm triggers the scale-out policy when CPU > 70% for 1 consecutive minute.
* The scale-in alarm triggers the scale-in policy when CPU < 10% for 5 consecutive minutes. 