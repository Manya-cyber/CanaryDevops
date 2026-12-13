import uuid
from datetime import datetime, timezone
import json
import os
import boto3
from decimal import Decimal

def decimal_default(obj):
    if isinstance(obj, Decimal):
        if obj % 1 == 0:
            return int(obj)
        return float(obj)

    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")

def response(status_code, data):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS"
        },
        "body": json.dumps(data,default=decimal_default)
    }

def get_table():
    dynamodb = boto3.resource("dynamodb")
    table_name = os.environ["TABLE_NAME"]

    return dynamodb.Table(table_name)

def create_feedback(event, version="v1"):

    try:
        body = json.loads(event.get("body") or "{}")
    except (json.JSONDecodeError, TypeError):
        return response(400, {"message": "Invalid JSON"})

    if not isinstance(body, dict):
        return response(400, {"message": "Invalid request body"})

    student_name = body.get("studentName")
    subject = body.get("subject")
    message = body.get("message")
    rating = body.get("rating")

    if not all([
        isinstance(student_name, str) and student_name.strip(),
        isinstance(subject, str) and subject.strip(),
        isinstance(message, str) and message.strip()
    ]):
        return response(400, {"message": "All fields are required"})

    if type(rating) is not int or rating < 1 or rating > 5:
        return response(400, {"message": "Rating must be between 1 and 5"})

    feedback = {
        "feedbackId": str(uuid.uuid4()),
        "studentName": student_name.strip(),
        "subject": subject.strip(),
        "message": message.strip(),
        "rating": rating,
        "createdAt": datetime.now(timezone.utc).isoformat()
    }

    try:
        table = get_table()
        table.put_item(Item=feedback)
        return response(201, {
            "message": (
                "Feedback created successfully"
                if version == "v1"
                else "Feedback submitted successfully"
            ),
            "version": version,
            "feedback": feedback
        })

    except Exception:
        return response(500, {"message": "Unable to save feedback"})


def get_all_feedback():

    try:
        table = get_table()

        result = table.scan()

        feedback_list = result.get("Items", [])

        while "LastEvaluatedKey" in result:
            result = table.scan(
                ExclusiveStartKey=result["LastEvaluatedKey"]
            )
            feedback_list.extend(result.get("Items", []))

        return response(200, {
            "message": "Feedback retrieved successfully",
            "feedback": feedback_list
        })

    except Exception:
        return response(500, {
            "message": "Unable to retrieve feedback"
        })


def get_one_feedback(feedback_id):

    try:
        table = get_table()

        result = table.get_item(
            Key={"feedbackId": feedback_id}
        )

        feedback = result.get("Item")

        if not feedback:
            return response(404, {
                "message": "Feedback not found"
            })

        return response(200, {
            "message": "Feedback retrieved successfully",
            "feedback": feedback
        })

    except Exception:
        return response(500, {
            "message": "Unable to retrieve feedback"
        })


def update_feedback(feedback_id, event):

    try:
        body = json.loads(event.get("body") or "{}")
    except (json.JSONDecodeError, TypeError):
        return response(400, {"message": "Invalid JSON"})

    if not isinstance(body, dict):
        return response(400, {"message": "Invalid request body"})

    student_name = body.get("studentName")
    subject = body.get("subject")
    message = body.get("message")
    rating = body.get("rating")

    if not all([
        isinstance(student_name, str) and student_name.strip(),
        isinstance(subject, str) and subject.strip(),
        isinstance(message, str) and message.strip()
    ]):
        return response(400, {"message": "All fields are required"})

    if type(rating) is not int or not 1 <= rating <= 5:
        return response(400, {"message": "Rating must be between 1 and 5"})

    try:
        table = get_table()

        result = table.update_item(
            Key={"feedbackId": feedback_id},
            UpdateExpression=(
                "SET studentName = :name, "
                "subject = :subject, "
                "message = :message, "
                "rating = :rating"
            ),
            ExpressionAttributeValues={
                ":name": student_name.strip(),
                ":subject": subject.strip(),
                ":message": message.strip(),
                ":rating": rating
            },
            ConditionExpression="attribute_exists(feedbackId)",
            ReturnValues="ALL_NEW"
        )

        return response(200, {
            "message": "Feedback updated successfully",
            "feedback": result["Attributes"]
        })

    except Exception:
        return response(500, {"message": "Unable to update feedback"})


def delete_feedback(feedback_id):

    try:
        table = get_table()

        table.delete_item(
            Key={"feedbackId": feedback_id},
            ConditionExpression="attribute_exists(feedbackId)"
        )

        return response(200, {
            "message": "Feedback deleted successfully",
            "feedbackId": feedback_id
        })

    except Exception:
        return response(500, {
            "message": "Unable to delete feedback"
        })


def lambda_handler(event, context):
   # raise Exception("Testing Canary Rollback!") 
    
    version = os.environ.get("APP_VERSION", "v1")
    
    method = event.get("httpMethod")
    
    # ... rest of your code ...

    if not method:
        method = (
            event.get("requestContext", {})
            .get("http", {})
            .get("method")
        )

    path = event.get("path") or event.get("rawPath", "")

    if method == "OPTIONS":
        return response(200, {"message": "CORS preflight successful"})

    parts = [part for part in path.strip("/").split("/") if part]

    if parts == ["feedback"]:

        if method == "POST":
            return create_feedback(event, version)

        elif method == "GET":
            return get_all_feedback()

    elif len(parts) == 2 and parts[0] == "feedback":

        feedback_id = parts[1]

        if method == "GET":
            return get_one_feedback(feedback_id)

        elif method == "PUT":
            return update_feedback(feedback_id, event)

        elif method == "DELETE":
            return delete_feedback(feedback_id)

    return response(404, {"message": "Route not found"})