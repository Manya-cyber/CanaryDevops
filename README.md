<div align="center">

# CanaryDevops: Serverless Feedback API

**A fully automated CI/CD pipeline for a Serverless REST API, featuring progressive traffic shifting, CloudWatch monitoring, and automated failure recovery.**

[![AWS](https://img.shields.io/badge/AWS-Cloud-orange?style=for-the-badge&logo=amazonaws)](https://aws.amazon.com/)
[![Python](https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python)](https://www.python.org/)
[![AWS SAM](https://img.shields.io/badge/AWS-SAM-red?style=for-the-badge)](https://aws.amazon.com/serverless/sam/)
[![CI/CD](https://img.shields.io/badge/CI%2FCD-Automated-green?style=for-the-badge)](https://aws.amazon.com/codepipeline/)

</div>

---

## 📖 Overview

**CanaryDevops** is a serverless Student Feedback Management System designed to demonstrate automated application deployment, controlled traffic shifting, monitoring, and failure recovery using AWS services.

The application provides REST APIs for managing student feedback. Amazon API Gateway handles incoming requests, AWS Lambda executes backend operations, and Amazon DynamoDB stores feedback records.

The deployment process is fully automated via **AWS CodePipeline** and **CodeBuild**, with **AWS SAM** managing the infrastructure. A Canary release strategy using **AWS CodeDeploy** allows a new Lambda version to receive a small percentage of production traffic before full deployment. **Amazon CloudWatch** monitors for errors and works with CodeDeploy to initiate an automatic rollback if an alarm is triggered.

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Backend** | Python 3.12 | Application logic |
| **Compute** | AWS Lambda | Serverless execution |
| **API** | Amazon API Gateway | REST API management |
| **Database** | Amazon DynamoDB | Feedback storage |
| **IaC** | AWS SAM / CloudFormation | Infrastructure definition |
| **CI/CD** | CodePipeline / CodeBuild | Pipeline orchestration |
| **Deployment** | AWS CodeDeploy | Canary traffic shifting & rollback |
| **Monitoring** | Amazon CloudWatch | Error monitoring & alarms |
| **Testing** | Postman | Endpoint testing |

---

## 🏗️ System Architecture

The application follows a serverless architecture where a client communicates with backend services through API Gateway.

```mermaid
graph LR
    Client[Client/Frontend] -->|HTTP Request| APIGW[Amazon API Gateway]
    APIGW -->|Invoke| Lambda[AWS Lambda]
    Lambda -->|CRUD Operations| DynamoDB[(Amazon DynamoDB)]
```

![System Architecture](docs/architecture.png)

> **Note:** Ensure the architecture diagram is placed in the `docs/` directory as `architecture.png`.

---

## 🚀 CI/CD Pipeline Flow

The pipeline automates the build and deployment process. Whenever changes are pushed to the `main` branch, the pipeline is triggered.

```mermaid
graph TD
    Git[GitHub Repository] -->|Push to main| CP[AWS CodePipeline]
    CP --> CB[AWS CodeBuild: sam build & package]
    CB --> S3[(Amazon S3 Artifact Bucket)]
    S3 --> CFN[AWS CloudFormation Deploy]
    CFN --> CD[AWS CodeDeploy Canary Release]
    CD --> Live((Lambda Live Alias))
```
<img src="pipeline/rollback.png" width="400" alt="Rollback"/> 

### Build & Deployment Configuration

<details>
<summary><b>1. buildspec.yml (CodeBuild Instructions)</b></summary>

This file instructs CodeBuild to set up Python, build the SAM application, and package the artifacts.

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
```
</details>

<details>
<summary><b>2. template.yaml (Canary Strategy Configuration)</b></summary>

The SAM template uses the `Canary10Percent5Minutes` deployment preference, tying it directly to a CloudWatch alarm for automatic rollback.

```yaml
  FeedbackFunction:
    Type: AWS::Serverless::Function
    Properties:
      # ... (Standard configuration)
      AutoPublishAlias: live
      DeploymentPreference:
        Type: Canary10Percent5Minutes
        Alarms:
          - !Ref CanaryAlarm
```
</details>

---

## 📊 Canary Deployment & Automated Rollback



Instead of directing all production traffic to a newly published Lambda version immediately, CodeDeploy gradually shifts traffic.

<img src="success/rollback.png" width="400" alt="Rollback"/> 


### How the `Canary10Percent5Minutes` strategy works:
1. A new Lambda version is published and the `live` alias is updated.
2. **10%** of production traffic is directed to the new version.
3. The deployment waits for **5 minutes** while monitoring the `CanaryAlarm`.
4. If healthy, the remaining traffic shifts to **100%**. If an alarm triggers, CodeDeploy aborts and rolls back.

```mermaid
graph TD
    NewVer([New Lambda Version]) --> Shift[Shift 10% Traffic]
    Shift --> Monitor[CloudWatch Monitors Errors for 5 Mins]
    Monitor --> Check{CanaryAlarm Triggered?}
    Check -- No --> Complete[Shift 100% Traffic to New Version]
    Check -- Yes --> Rollback[CodeDeploy Halts & Reverts to Stable]
```

---

## 📸 Failure Simulation & Evidence

To verify the reliability of the pipeline, the team intentionally pushed broken code to the repository to trigger the CloudWatch alarm and test the rollback.


<img src="evidence/rollback.png" width="400" alt="Rollback"/> 

---

## 📡 API Documentation

The application exposes REST endpoints for managing student feedback.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/feedback` | Create a feedback entry |
| `GET` | `/feedback` | Retrieve all feedback |
| `GET` | `/feedback/{feedbackId}` | Retrieve feedback by ID |
| `PUT` | `/feedback/{feedbackId}` | Update an existing entry |
| `DELETE` | `/feedback/{feedbackId}` | Delete a feedback entry |

> **Validation Rules:** Invalid JSON or missing required fields (`studentName`, `subject`, `message`, `rating`) return an `HTTP 400 Bad Request`.

---

## 📂 Repository Structure

```text
CanaryDevops/
├── backend/                  # Lambda source code (app.py, requirements.txt)
├── frontend/                 # React UI
├── docs/                     # Architecture diagrams
├── evidence/                 # Screenshots of pipeline, canary shift & rollback
├── buildspec.yml             # CodeBuild instructions
├── template.yaml             # AWS SAM Infrastructure as Code
├── samconfig.toml            # SAM deployment config
└── README.md
```

---

## 💻 Getting Started

### Prerequisites
* AWS CLI & AWS SAM CLI
* Python 3.12
* Git

### Local Deployment
```bash
# Clone the repository
git clone https://github.com/Manya-cyber/CanaryDevops.git
cd CanaryDevops

# Build and deploy to your AWS account
sam build
sam deploy --guided
```

### Automated Deployment
Once the repository is connected to AWS CodePipeline, simply push your changes to trigger the pipeline:

```bash
git add .
git commit -m "feat: update application"
git push origin main
```

---

## 🛡️ Security & Cost Awareness

* **IAM Least Privilege:** Lambda execution roles are tightly scoped using `DynamoDBCrudPolicy`. CodePipeline and CodeDeploy roles have specific permissions required for deployment.
* **No Secrets in Code:** No hardcoded AWS access keys. Configuration is managed via environment variables and CloudFormation parameters.
* **Encryption:** Amazon DynamoDB server-side encryption (SSE) is enabled.
* **Cost Optimization:** The architecture relies on AWS Free Tier eligible services (API Gateway, Lambda, DynamoDB On-Demand). For a student project workload, the estimated cost is **\$0.00 - \$1.00/month**.

---

## 🧹 Resource Cleanup

To avoid unnecessary AWS charges after the demonstration, the entire infrastructure can be destroyed using the SAM CLI:

```bash
sam delete --stack-name canarydevops-student-feedback
```

> **Note:** CloudFormation `DELETE_COMPLETE` screenshot is stored in the `/evidence` folder as proof of cleanup (Criterion 7).

---

## 👥 Team & Responsibilities

| Member | Responsibilities |
| :--- | :--- |
| **Manya** | DevOps, CI/CD Pipeline, CodeDeploy Canary Strategy, CloudWatch Monitoring & Automated Rollback |
| **Janhvi** | AWS Architecture, SAM Template, DynamoDB, API Gateway |
| **Nandani** | Backend API (Python), CRUD Operations, Postman, Frontend |

<br/>
<div align="center">
  <i>UC06 – Serverless Canary Deployment Project</i>
</div>
