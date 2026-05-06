import unittest
from unittest.mock import patch

from models.schemas import UserCreate, UserLogin
from routers import users
from core.security import create_access_token, decode_access_token, hash_password


class AuthTests(unittest.TestCase):
    def test_create_and_decode_access_token(self):
        token = create_access_token(user_id=7, email="user@example.com", role="user", expires_minutes=5)
        payload = decode_access_token(token)

        self.assertEqual(payload["sub"], "7")
        self.assertEqual(payload["email"], "user@example.com")
        self.assertEqual(payload["role"], "user")

    @patch("routers.users.execute_query")
    def test_register_user_hashes_password(self, mock_execute_query):
        mock_execute_query.side_effect = [[], 1]

        payload = UserCreate(
            full_name="Ahmed Ali",
            email="ahmed@example.com",
            password="secret123",
            phone="01000000000",
        )
        response = users.register_user(payload)

        insert_call = mock_execute_query.call_args_list[1]
        insert_params = insert_call.args[1]

        self.assertEqual(response["status"], "success")
        self.assertNotEqual(insert_params[2], "secret123")
        self.assertTrue(insert_params[2].startswith("$2"))

    @patch("routers.users.execute_query")
    def test_login_user_returns_access_token(self, mock_execute_query):
        mock_execute_query.return_value = [
            {
                "id": 2,
                "full_name": "Ahmed Ali",
                "email": "ahmed@example.com",
                "password_hash": hash_password("secret123"),
                "role": "user",
                "is_active": 1,
                "phone": "01000000000",
            }
        ]

        response = users.login_user(UserLogin(email="ahmed@example.com", password="secret123"))

        self.assertEqual(response["status"], "success")
        self.assertIn("access_token", response["data"])
        self.assertEqual(response["data"]["token_type"], "bearer")


if __name__ == "__main__":
    unittest.main()
