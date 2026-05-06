import unittest
from datetime import date
from decimal import Decimal
from unittest.mock import patch

from fastapi import HTTPException

from models.schemas import WatchlistAdd
from routers import users


CURRENT_USER = {"id": 5, "full_name": "Test User", "email": "test@example.com", "role": "user", "is_active": 1}


class WatchlistTests(unittest.TestCase):
    @patch("routers.users.execute_query")
    def test_get_my_watchlist_serializes_numbers_and_dates(self, mock_execute_query):
        mock_execute_query.return_value = [
            {
                "id": 1,
                "user_id": 5,
                "asset_id": 2,
                "symbol": "USD_EGP",
                "name_ar": "الدولار الأمريكي",
                "name_en": "US Dollar",
                "asset_type": "Currency",
                "unit": "جنيه/دولار",
                "close_price": Decimal("51.20"),
                "change_percent": Decimal("0.10"),
                "price_date": date(2026, 4, 20),
            }
        ]

        response = users.get_my_watchlist(current_user=CURRENT_USER)

        self.assertEqual(response["data"][0]["close_price"], 51.2)
        self.assertEqual(response["data"][0]["change_percent"], 0.1)
        self.assertEqual(response["data"][0]["price_date"], "2026-04-20")

    @patch("routers.users.execute_query")
    def test_add_to_watchlist_blocks_duplicates(self, mock_execute_query):
        mock_execute_query.side_effect = [[{"id": 10}], [{"id": 3}]]

        with self.assertRaises(HTTPException) as ctx:
            users.add_to_watchlist(WatchlistAdd(asset_id=3), current_user=CURRENT_USER)

        self.assertEqual(ctx.exception.status_code, 400)


if __name__ == "__main__":
    unittest.main()
