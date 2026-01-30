# Support app for the infrastructure created for a Demo infra test

The main purpose of this app is to be hosted on ECS and use RDS. We don't expect complexity of this app, however good coding principles are followed as much as possible.

## How to deploy on ECS

Make sure the infrastructure is in place. Then, just run the `deploy.sh` script. This will build a Docker image and push it on ECR with a date-based image tag. After that, ECS task definition will be updated to use the new image with that tag.