# CanaryDevops: Serverless Feedback API with Canary Releases

![AWS](https://img.shields.io/badge/AWS-Cloud-orange?style=flat-square&logo=amazon-aws)
![Python](https://img.shields.io/badge/Python-3.12-blue?style=flat-square&logo=python)
![AWS SAM](https://img.shields.io/badge/AWS-SAM-red?style=flat-square)
![CI/CD](https://img.shields.io/badge/CI%2FCD-CodePipeline-green?style=flat-square)

## Overview
This repository contains the infrastructure and backend code for a Student Feedback Management System. The API is built using a fully serverless architecture (API Gateway, Lambda, DynamoDB) and deployed via AWS SAM. 

To ensure high availability and zero downtime during updates, the deployment pipeline utilizes a **Canary Release Strategy (Canary10Percent5Minutes)**. This is integrated with AWS CloudWatch for automated failure detection and rollback.

## Team & Responsibilities
*   **Manya** — DevOps & Canary Deployment (CI/CD, IAM, CodeDeploy, CloudWatch)
*   **Janhvi** — Infrastructure as Code (AWS SAM, API Gateway, DynamoDB)
*   **Nandani** — Backend API Development (Python Lambda, Postman, Frontend)

---

## Architecture & Deployment Flow

1.  **Source:** Code pushed to the `main` branch triggers AWS CodePipeline.
2.  **Build:** AWS CodeBuild executes the `buildspec.yml` to install dependencies, run `sam build`, and package the artifacts.
3.  **Deploy:** AWS CloudFormation deploys the new Lambda version.
4.  **Canary Release:** AWS CodeDeploy shifts **10% of traffic** to the new version. 
5.  **Monitoring & Rollback:** A CloudWatch Alarm monitors the Lambda `Errors` metric. If any error occurs during the 5-minute canary window, CodeDeploy automatically aborts the deployment and rolls back to the previous stable version.

*(Note: Ensure your architecture diagram image is placed in the `/docs` folder)*
> `![Architecture Diagram](docs/architecture.png)`

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/feedback` | Create a new feedback entry |
| `GET` | `/feedback` | Retrieve all feedback |
| `GET` | `/feedback/{feedbackId}` | Retrieve feedback by ID |
| `PUT` | `/feedback/{feedbackId}` | Update existing feedback |
| `DELETE` | `/feedback/{feedbackId}` | Delete feedback |

**Validation:** All fields (`studentName`, `subject`, `message`, `rating`) are required. Rating must be an integer between 1 and 5.

---

## CI/CD Configuration Deep Dive

The core of this project's DevOps implementation relies on two files:

<details>
<summary><b>1. buildspec.yml (AWS CodeBuild)</b></summary>

This file instructs CodeBuild on how to prepare and package the application.

```yaml
version: 0.2

phases:
  install:
    runtime-versions:
      python: 3.12
  build:
    commands:
      - echo "Building SAM application..."
      - sam build
  post_build:
    commands:
      - echo "Packaging SAM application..."
      - sam package --s3-bucket $ARTIFACT_BUCKET --output-template-file packaged.yaml

artifacts:
  files:
    - packaged.yaml
