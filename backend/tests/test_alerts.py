import unittest
from unittest.mock import patch

from fastapi import HTTPException

from models.schemas import AlertCreate
from routers import users


CURRENT_USER = {"id": 5, "full_name": "Test User", "email": "test@example.com", "role": "user", "is_active": 1}


class AlertTests(unittest.TestCase):
    @patch("routers.users.execute_query")
    def test_create_alert_uses_current_user(self, mock_execute_query):
        mock_execute_query.side_effect = [[{"id": 3}], [], 1]

        response = users.create_alert(
            AlertCreate(asset_id=3, target_price=5200, condition_type="above"),
            current_user=CURRENT_USER,
        )

        insert_call = mock_execute_query.call_args_list[2]
        self.assertEqual(insert_call.args[1][0], CURRENT_USER["id"])
        self.assertEqual(response["status"], "success")

    @patch("routers.users.execute_query")
    def test_delete_alert_returns_not_found_when_missing(self, mock_execute_query):
        mock_execute_query.return_value = 0

        with self.assertRaises(HTTPException) as ctx:
            users.delete_alert(alert_id=99, current_user=CURRENT_USER)

        self.assertEqual(ctx.exception.status_code, 404)


if __name__ == "__main__":
    unittest.main()
