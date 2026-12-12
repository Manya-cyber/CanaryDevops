
from app import lambda_handler

event1 = {"httpMethod": "POST", "path": "/feedback"}
event2 = {"httpMethod": "GET", "path": "/feedback"}
event3 = {"httpMethod": "GET", "path": "/feedback/fb-101"}
event4 = {"httpMethod": "PUT", "path": "/feedback/fb-101"}
event5 = {"httpMethod": "DELETE", "path": "/feedback/fb-101"}

events = [event1, event2, event3, event4, event5]

for event in events:
    result = lambda_handler(event, None)
    print(result)
