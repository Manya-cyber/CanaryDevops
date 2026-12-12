# Student Feedback Management System – API Documentation

## 1. Project Overview
This backend provides CRUD operations for managing student feedback using Python AWS Lambda and DynamoDB.

## 2. Feedback Fields

| Field | Description |
|---|---|
| feedbackId | Unique feedback ID |
| studentName | Student name |
| subject | Subject name |
| message | Feedback message |
| rating | Rating between 1 and 5 |
| createdAt | Feedback creation time |

## 3. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /feedback | Create feedback |
| GET | /feedback | Get all feedback |
| GET | /feedback/{feedbackId} | Get one feedback |
| PUT | /feedback/{feedbackId} | Update feedback |
| DELETE | /feedback/{feedbackId} | Delete feedback |

## 4. Validation
- Student name is required.
- Subject is required.
- Feedback message is required.
- Rating must be an integer between 1 and 5.
- Invalid JSON returns HTTP 400.

## 5. Technology Stack
- Python
- AWS Lambda
- Amazon DynamoDB
- Amazon API Gateway
- React

## 6. Deployment
AWS infrastructure and API Gateway deployment will be configured by Member 2 using AWS SAM / CloudFormation.
