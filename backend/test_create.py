
from app import lambda_handler
import json

event = {
    "httpMethod": "POST",
    "path": "/feedback",
    "body": json.dumps({
        "studentName": "Nandani",
        "subject": "AWS DevOps",
        "message": "Practical sessions are useful.",
        "rating": 5
    })
}

result = lambda_handler(event, None)

print(result)
