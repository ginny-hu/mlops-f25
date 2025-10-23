# Local Project Preparation and Containerization
1.Export the trained model
  Serialize the trained machine learning model into a file.
  joblib.dump(model, 'model_params.pkl')
2.Create requirements.txt and install fastapi
  Install necessary packages (e.g., fastapi, pydantic, etc.).
  command: pip install "fastapi[standard]" or pip install -r requirements.txt
3.Create fastapi files
  Write the main application file app/main.py, including /predict API.
4.Create Dockerfile
  Define the container build steps, set the working directory, copy the code and dependencies, and specify the Uvicorn start command.
5.Build and run FastAPI image on Docker
  command: docker build -t fastapi-model .
           docker run -d -p 8000:80 fastapi-model
  Make sure container runs well locally.

# AWS ECR Container Registration and IAM Permissions
6.Create AWS IAM user
  Create a set of IAM Access Keys for use by GitHub Actions for programmatic access.
  This user needs permissions for ECR, ECS, and IAM:PassRole.
7.Create repository in ECR and push docker image
  Create a container repository in Elastic Container Registry.
  Log in to ECR using AWS CLI, tag the local image, and push it to the remote repository.
  command: aws ecr get-login-password --region $AWS_REGION | docker login --username AWS \--password-stdin $ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com 
           docker tag <your-local-repository-name:<your-local-image-tag> \$ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$APP_NAME:$IMAGE_TAG
           docker push $ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$APP_NAME:$IMAGE_TAG

# AWS ECS Deployment
8.Create ECS cluster and IAM execution role
  Create an ECS Fargate Cluster.
  Create the Task Execution Role, which must have AmazonECSTaskExecutionRolePolicy attached, to allow pulling ECR images and writing CloudWatch logs.
9.Create ECS task and service
  Create the Task Definition, referencing the ECR image URI and the Task Execution Role.
  Create the Service to run the Task and configure networking.
  Create VPC, subnets and security group for the service.
10.Test deployment
  Check the ECS Service status and confirm the Task is in the RUNNING state.
  Access the API service via the Task's Public IP.

# Github Actions Automated Deploy
11.Create Github Actions Workflow
  Create the deploy.yml file in the .github/workflows/ folder.
  The workflow must include steps for AWS Authentication, ECR Login, Docker Build & Push, ECS Task Definition rendering, and ECS Service deployment.

# Resources
https://fastapi.tiangolo.com/
https://fastapi.tiangolo.com/deployment/docker/
https://www.notion.so/Steps-to-create-an-AWS-Deployment-on-Fargate-using-a-Docker-Image-28781f26ba9980929db8e0b0698fcb7d#28781f26ba99800aa467d95fb886bd7c
https://plainenglish.io/blog/build-push-docker-image-to-aws-ecr-using-github-actions
