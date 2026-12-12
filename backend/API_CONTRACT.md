
# Student Feedback API Contract

## Application
Student Feedback Management System

## AWS Resources
- Lambda function: StudentFeedbackFunction
- DynamoDB table: StudentFeedback
- Partition key: feedbackId (String)
- Lambda environment variable: TABLE_NAME

## API Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | /feedback | Create feedback |
| GET | /feedback | Retrieve all feedback |
| GET | /feedback/{feedbackId} | Retrieve one feedback |
| PUT | /feedback/{feedbackId} | Update feedback |
| DELETE | /feedback/{feedbackId} | Delete feedback |

## Create Feedback Request

{
  "studentName": "Nandani",
  "subject": "AWS DevOps",
  "message": "Practical sessions are useful.",
  "rating": 5
}

## Data Stored in DynamoDB

- feedbackId
- studentName
- subject
- message
- rating
- createdAt

## HTTP Response Codes

- 200: Successful retrieval, update or deletion
- 201: Feedback created
- 400: Invalid request
- 404: Feedback not found
- 500: Internal server error

## Lambda Handler

app.lambda_handler

## Runtime

Python 3.11
