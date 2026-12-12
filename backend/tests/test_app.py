
import unittest
import json
from unittest.mock import patch, MagicMock
from backend import app


class TestFeedbackAPI(unittest.TestCase):

    def test_invalid_json(self):
        event = {"body": "{invalid json"}
        result = app.create_feedback(event)
        self.assertEqual(result["statusCode"], 400)

    def test_missing_fields(self):
        event = {
            "body": json.dumps({
                "studentName": "Nandani"
            })
        }
        result = app.create_feedback(event)
        self.assertEqual(result["statusCode"], 400)

    def test_invalid_rating(self):
        event = {
            "body": json.dumps({
                "studentName": "Nandani",
                "subject": "AWS",
                "message": "Good course",
                "rating": 6
            })
        }
        result = app.create_feedback(event)
        self.assertEqual(result["statusCode"], 400)

    def test_successful_feedback_creation(self):
        mock_table = MagicMock()

        with patch("backend.app.get_table", return_value=mock_table):
            event = {
                "body": json.dumps({
                    "studentName": "Nandani",
                    "subject": "AWS",
                    "message": "Good course",
                    "rating": 5
                })
            }

            result = app.create_feedback(event)

        self.assertEqual(result["statusCode"], 201)
        mock_table.put_item.assert_called_once()
    def test_lambda_handler_options(self):
        event = {
            "httpMethod": "OPTIONS",
            "path": "/feedback"
        }

        result = app.lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 200)

    def test_lambda_handler_unknown_route(self):
        event = {
            "httpMethod": "GET",
            "path": "/unknown"
        }

        result = app.lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 404)

    def test_get_all_feedback(self):
        mock_table = MagicMock()
        mock_table.scan.return_value = {
            "Items": [
                {"feedbackId": "101", "studentName": "Nandani"}
            ]
        }

        with patch("backend.app.get_table", return_value=mock_table):
            result = app.get_all_feedback()

        self.assertEqual(result["statusCode"], 200)
        mock_table.scan.assert_called_once()

    def test_get_one_feedback(self):
        mock_table = MagicMock()
        mock_table.get_item.return_value = {
            "Item": {
                "feedbackId": "101",
                "studentName": "Nandani"
            }
        }

        with patch("backend.app.get_table", return_value=mock_table):
            result = app.get_one_feedback("101")

        self.assertEqual(result["statusCode"], 200)
        mock_table.get_item.assert_called_once()

    def test_update_feedback(self):
        mock_table = MagicMock()
        mock_table.update_item.return_value = {
            "Attributes": {
                "feedbackId": "101",
                "studentName": "Nandani",
                "subject": "AWS",
                "message": "Updated feedback",
                "rating": 4
            }
        }

        event = {
            "body": json.dumps({
                "studentName": "Nandani",
                "subject": "AWS",
                "message": "Updated feedback",
                "rating": 4
            })
        }

        with patch("backend.app.get_table", return_value=mock_table):
            result = app.update_feedback("101", event)

        self.assertEqual(result["statusCode"], 200)
        mock_table.update_item.assert_called_once()

    def test_delete_feedback(self):
        mock_table = MagicMock()

        with patch("backend.app.get_table", return_value=mock_table):
            result = app.delete_feedback("101")

        self.assertEqual(result["statusCode"], 200)
        mock_table.delete_item.assert_called_once()

if __name__ == "__main__":
    unittest.main()
