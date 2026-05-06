import unittest
from datetime import date
from decimal import Decimal
from unittest.mock import patch

from models.schemas import AssetType
from routers import market


class MarketTests(unittest.TestCase):
    @patch("routers.market.execute_query")
    def test_get_latest_prices_uses_asset_type_filter(self, mock_execute_query):
        mock_execute_query.return_value = [
            {
                "symbol": "GOLD_24K",
                "name_ar": "ذهب عيار 24",
                "name_en": "Gold 24 Karat",
                "asset_type": "Gold",
                "unit": "جنيه/جرام",
                "price_date": date(2026, 4, 20),
                "open_price": Decimal("5000.00"),
                "high_price": Decimal("5050.00"),
                "low_price": Decimal("4980.00"),
                "close_price": Decimal("5030.00"),
                "volume": 0,
                "change_amount": Decimal("30.00"),
                "change_percent": Decimal("0.60"),
            }
        ]

        response = market.get_latest_prices(asset_type=AssetType.GOLD)

        self.assertEqual(mock_execute_query.call_args.args[1], ("Gold",))
        self.assertEqual(response["data"][0]["close_price"], 5030.0)
        self.assertEqual(response["data"][0]["price_date"], "2026-04-20")

    @patch("routers.market.save_prices_to_db")
    @patch("routers.market.fetch_gold_prices")
    def test_sync_market_data_by_type(self, mock_fetch_gold_prices, mock_save_prices_to_db):
        mock_fetch_gold_prices.return_value = [{"symbol": "GOLD_24K"}]
        mock_save_prices_to_db.return_value = 5

        response = market.sync_market_data_by_type(AssetType.GOLD)

        self.assertEqual(response["records_saved"], 5)
        mock_fetch_gold_prices.assert_called_once()
        mock_save_prices_to_db.assert_called_once()


if __name__ == "__main__":
    unittest.main()
