
import json
import unittest
from unittest.mock import patch, MagicMock

from app import lambda_handler


class TestFeedbackAPI(unittest.TestCase):

    def setUp(self):
        self.table = MagicMock()

    @patch("app.get_table")
    def test_create_feedback(self, mock_get_table):

        mock_get_table.return_value = self.table

        event = {
            "httpMethod": "POST",
            "path": "/feedback",
            "body": json.dumps({
                "studentName": "Nandani",
                "subject": "AWS DevOps",
                "message": "Useful practical sessions",
                "rating": 5
            })
        }

        result = lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 201)
        self.assertIn("feedbackId", json.loads(result["body"])["feedback"])
        self.table.put_item.assert_called_once()

    @patch("app.get_table")
    def test_create_invalid_feedback(self, mock_get_table):

        event = {
            "httpMethod": "POST",
            "path": "/feedback",
            "body": json.dumps({
                "studentName": "Nandani",
                "rating": 8
            })
        }

        result = lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 400)
        mock_get_table.assert_not_called()

    @patch("app.get_table")
    def test_get_all_feedback(self, mock_get_table):

        self.table.scan.return_value = {
            "Items": [{"feedbackId": "fb-101"}]
        }
        mock_get_table.return_value = self.table

        event = {
            "httpMethod": "GET",
            "path": "/feedback"
        }

        result = lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 200)
        self.assertEqual(
            len(json.loads(result["body"])["feedback"]), 1
        )

    @patch("app.get_table")
    def test_get_one_feedback(self, mock_get_table):

        self.table.get_item.return_value = {
            "Item": {"feedbackId": "fb-101"}
        }
        mock_get_table.return_value = self.table

        event = {
            "httpMethod": "GET",
            "path": "/feedback/fb-101"
        }

        result = lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 200)

    @patch("app.get_table")
    def test_update_feedback(self, mock_get_table):

        self.table.update_item.return_value = {
            "Attributes": {"feedbackId": "fb-101"}
        }
        mock_get_table.return_value = self.table

        event = {
            "httpMethod": "PUT",
            "path": "/feedback/fb-101",
            "body": json.dumps({
                "studentName": "Nandani",
                "subject": "AWS",
                "message": "Updated feedback",
                "rating": 4
            })
        }

        result = lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 200)
        self.table.update_item.assert_called_once()

    @patch("app.get_table")
    def test_delete_feedback(self, mock_get_table):

        mock_get_table.return_value = self.table

        event = {
            "httpMethod": "DELETE",
            "path": "/feedback/fb-101"
        }

        result = lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 200)
        self.table.delete_item.assert_called_once()


if __name__ == "__main__":
    unittest.main()
