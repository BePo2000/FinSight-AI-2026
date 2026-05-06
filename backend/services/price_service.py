from collections import defaultdict
from datetime import datetime

import yfinance as yf

from core.logging_config import get_logger
from database import execute_query


logger = get_logger(__name__)

# ═══════════════════════════════════════════════════════════════════════
# Currency mappings — 14+ currencies vs EGP
# ═══════════════════════════════════════════════════════════════════════

# Currencies where Yahoo Finance provides a direct XXX/EGP pair
CURRENCY_DIRECT: dict[str, str] = {
    "USD_EGP": "USDEGP=X",
    "EUR_EGP": "EUREGP=X",
    "GBP_EGP": "GBPEGP=X",
    "JPY_EGP": "JPYEGP=X",
    "CHF_EGP": "CHFEGP=X",
    "CAD_EGP": "CADEGP=X",
}

# Currencies NOT available as XXX/EGP on Yahoo — calculated via USD pivot:
#   rate_EGP = (1 / USD_per_X) * USD_EGP
CURRENCY_PIVOT: dict[str, str] = {
    "SAR_EGP": "USDSAR=X",
    "AED_EGP": "USDAED=X",
    "KWD_EGP": "USDKWD=X",
    "QAR_EGP": "USDQAR=X",
    "BHD_EGP": "USDBHD=X",
    "OMR_EGP": "USDOMR=X",
    "JOD_EGP": "USDJOD=X",
    "TRY_EGP": "USDTRY=X",
    # ── NEW: 4 additional currencies ──
    "CNY_EGP": "USDCNY=X",   # Chinese Yuan
    "INR_EGP": "USDINR=X",   # Indian Rupee
    "RUB_EGP": "USDRUB=X",   # Russian Ruble
    "SEK_EGP": "USDSEK=X",   # Swedish Krona
}

# Combined alias
CURRENCY_SYMBOLS: dict[str, str] = {**CURRENCY_DIRECT, **{k: v for k, v in CURRENCY_PIVOT.items()}}

STOCK_SYMBOLS = {
    "COMI.CA": "COMI.CA",
    "HRHO.CA": "HRHO.CA",
    "TMGH.CA": "TMGH.CA",
    "EAST.CA": "EAST.CA",
    "ETEL.CA": "ETEL.CA",
    "SWDY.CA": "SWDY.CA",
    "ABUK.CA": "ABUK.CA",
    "ORWE.CA": "ORWE.CA",
    "JUFO.CA": "JUFO.CA",
    "EFIH.CA": "EFIH.CA",
    "FWRY.CA": "FWRY.CA",
    "MNTC.CA": "MNTC.CA",
    "CLHO.CA": "CLHO.CA",
    "PHDC.CA": "PHDC.CA",
    "EGTS.CA": "EGTS.CA",
    "MFPC.CA": "MFPC.CA",
    "BINV.CA": "BINV.CA",
    "OCDI.CA": "OCDI.CA",
    "SKPC.CA": "SKPC.CA",
    "AMOC.CA": "AMOC.CA",
}

METAL_SYMBOLS = {
    "SILVER": "SI=F",
    "PLATINUM": "PL=F",
    "PALLADIUM": "PA=F",
    "COPPER": "HG=F",
    "ALUMINUM": "ALI=F",
    "NICKEL": "NI=F",
}


def get_usd_egp_rate() -> float:
    try:
        ticker = yf.Ticker("USDEGP=X")
        data = ticker.history(period="1d")
        if not data.empty:
            rate = float(data["Close"].iloc[-1])
            logger.info("USD/EGP fetched successfully: %.4f", rate)
            return rate
    except Exception as exc:
        logger.warning("Failed to fetch USD/EGP rate: %s", exc)

    # Updated fallback rate — realistic for 2026
    fallback_rate = 51.0
    logger.warning("Using fallback USD/EGP rate: %.2f", fallback_rate)
    return fallback_rate


def _records_from_history(our_symbol: str, history, price_digits: int = 4, include_volume: bool = False) -> list[dict]:
    records = []
    for index, row in history.iterrows():
        record = {
            "symbol": our_symbol,
            "date": index.date(),
            "open": round(float(row["Open"]), price_digits),
            "high": round(float(row["High"]), price_digits),
            "low": round(float(row["Low"]), price_digits),
            "close": round(float(row["Close"]), price_digits),
        }
        if include_volume:
            record["volume"] = int(row["Volume"]) if float(row["Volume"]) > 0 else 0
        records.append(record)
    return records


def _fetch_symbol_history(feed_map: dict[str, str], label: str, price_digits: int = 4, include_volume: bool = False) -> list[dict]:
    results = []
    logger.info("Fetching %s prices", label)

    for our_symbol, yf_symbol in feed_map.items():
        try:
            history = yf.Ticker(yf_symbol).history(period="5d")
            if history.empty:
                logger.warning("No market data returned for %s", our_symbol)
                continue

            results.extend(_records_from_history(our_symbol, history, price_digits=price_digits, include_volume=include_volume))
            logger.info("Fetched %s latest close=%.4f", our_symbol, float(history["Close"].iloc[-1]))
        except Exception as exc:
            logger.warning("Failed to fetch %s: %s", our_symbol, exc)

    logger.info("Fetched %s records for %s", len(results), label)
    return results


def fetch_gold_prices() -> list[dict]:
    logger.info("Fetching gold prices for Egyptian market")

    try:
        gold_history = yf.Ticker("GC=F").history(period="5d")
        if gold_history.empty:
            logger.warning("No gold history data returned")
            return []
    except Exception as exc:
        logger.error("Failed to fetch global gold price: %s", exc)
        return []

    usd_egp = get_usd_egp_rate()
    results = []

    for index, row in gold_history.iterrows():
        row_date = index.date()
        ounce_open = float(row["Open"])
        ounce_high = float(row["High"])
        ounce_low = float(row["Low"])
        ounce_close = float(row["Close"])

        gram_24_open = (ounce_open / 31.1035) * usd_egp
        gram_24_high = (ounce_high / 31.1035) * usd_egp
        gram_24_low = (ounce_low / 31.1035) * usd_egp
        gram_24_close = (ounce_close / 31.1035) * usd_egp

        results.extend(
            [
                {
                    "symbol": "GOLD_24K",
                    "date": row_date,
                    "open": round(gram_24_open, 2),
                    "high": round(gram_24_high, 2),
                    "low": round(gram_24_low, 2),
                    "close": round(gram_24_close, 2),
                },
                {
                    "symbol": "GOLD_21K",
                    "date": row_date,
                    "open": round(gram_24_open * (21 / 24), 2),
                    "high": round(gram_24_high * (21 / 24), 2),
                    "low": round(gram_24_low * (21 / 24), 2),
                    "close": round(gram_24_close * (21 / 24), 2),
                },
                {
                    "symbol": "GOLD_18K",
                    "date": row_date,
                    "open": round(gram_24_open * (18 / 24), 2),
                    "high": round(gram_24_high * (18 / 24), 2),
                    "low": round(gram_24_low * (18 / 24), 2),
                    "close": round(gram_24_close * (18 / 24), 2),
                },
                {
                    "symbol": "GOLD_14K",
                    "date": row_date,
                    "open": round(gram_24_open * (14 / 24), 2),
                    "high": round(gram_24_high * (14 / 24), 2),
                    "low": round(gram_24_low * (14 / 24), 2),
                    "close": round(gram_24_close * (14 / 24), 2),
                },
                {
                    "symbol": "GOLD_9K",
                    "date": row_date,
                    "open": round(gram_24_open * (9 / 24), 2),
                    "high": round(gram_24_high * (9 / 24), 2),
                    "low": round(gram_24_low * (9 / 24), 2),
                    "close": round(gram_24_close * (9 / 24), 2),
                },
                {
                    "symbol": "GOLD_POUND",
                    "date": row_date,
                    "open": round(gram_24_open * (21 / 24) * 8, 2),
                    "high": round(gram_24_high * (21 / 24) * 8, 2),
                    "low": round(gram_24_low * (21 / 24) * 8, 2),
                    "close": round(gram_24_close * (21 / 24) * 8, 2),
                },
                {
                    "symbol": "GOLD_OUNCE",
                    "date": row_date,
                    "open": round(ounce_open, 2),
                    "high": round(ounce_high, 2),
                    "low": round(ounce_low, 2),
                    "close": round(ounce_close, 2),
                },
                {
                    "symbol": "GOLD_OUNCE_EGP",
                    "date": row_date,
                    "open": round(ounce_open * usd_egp, 2),
                    "high": round(ounce_high * usd_egp, 2),
                    "low": round(ounce_low * usd_egp, 2),
                    "close": round(ounce_close * usd_egp, 2),
                },
            ]
        )

    logger.info("Calculated %s gold records", len(results))
    return results


def fetch_currency_prices() -> list[dict]:
    """
    Fetch all currency vs EGP rates.

    Strategy:
      - DIRECT pairs  (e.g. USDEGP=X) : fetched as-is from Yahoo Finance.
      - PIVOT  pairs  (e.g. SAR, AED) : Yahoo only has USD/XXX crosses.
        Formula: EGP_per_X = (1 / USD_per_X) * USD_EGP_rate
        This works because: 1 SAR = (1/3.75) USD = (1/3.75) * 51.96 EGP
    """
    results: list[dict] = []

    # ── Step 1: fetch direct pairs ──────────────────────────────────────────
    results.extend(
        _fetch_symbol_history(CURRENCY_DIRECT, label="currency (direct)", price_digits=4)
    )

    # ── Step 2: get live USD/EGP for pivot calculation ──────────────────────
    usd_egp = get_usd_egp_rate()
    logger.info("Using USD/EGP = %.4f for pivot currency calculation", usd_egp)

    # ── Step 3: fetch pivot currencies via USD cross ─────────────────────────
    logger.info("Fetching pivot currencies (USD cross → EGP)")
    for our_symbol, yf_symbol in CURRENCY_PIVOT.items():
        try:
            history = yf.Ticker(yf_symbol).history(period="5d")
            if history.empty:
                logger.warning("No data for pivot %s (%s)", our_symbol, yf_symbol)
                continue

            for index, row in history.iterrows():
                # yf_symbol = "USDxxx=X"  →  row["Close"] = units of XXX per 1 USD
                # EGP per 1 XXX  =  USD_EGP / Close
                def to_egp(usd_per_x: float, _rate: float = usd_egp) -> float:
                    return round(_rate / usd_per_x, 4) if usd_per_x else 0.0

                results.append({
                    "symbol": our_symbol,
                    "date":   index.date(),
                    "open":   to_egp(float(row["Open"])),
                    "high":   to_egp(float(row["Low"])),   # inverted: low USD = high EGP
                    "low":    to_egp(float(row["High"])),  # inverted: high USD = low EGP
                    "close":  to_egp(float(row["Close"])),
                })

            last_usd_cross = float(history["Close"].iloc[-1])
            logger.info(
                "Fetched %s via pivot | %s=%.4f | EGP/unit=%.4f",
                our_symbol, yf_symbol, last_usd_cross, usd_egp / last_usd_cross,
            )
        except Exception as exc:
            logger.warning("Failed pivot fetch for %s: %s", our_symbol, exc)

    logger.info("Total currency records fetched: %s", len(results))
    return results


def fetch_stock_prices() -> list[dict]:
    return _fetch_symbol_history(STOCK_SYMBOLS, label="Egyptian stock", price_digits=4, include_volume=True)


def fetch_metal_prices() -> list[dict]:
    """
    Fetch metals from yfinance and convert each to EGP per KG using the correct
    unit multiplier for the specific futures contract.
    """
    METAL_UNIT_CONFIG: dict[str, tuple[str, float]] = {
        "SILVER":    ("SI=F",  32.1507),   # USD/troy oz  -> USD/kg
        "PLATINUM":  ("PL=F",  32.1507),   # USD/troy oz  -> USD/kg
        "PALLADIUM": ("PA=F",  32.1507),   # USD/troy oz  -> USD/kg
        "COPPER":    ("HG=F",   2.20462),  # USD/lb       -> USD/kg
        "ALUMINUM":  ("ALI=F",  0.001),    # USD/MT       -> USD/kg
        "NICKEL":    ("NI=F",   0.001),    # USD/MT       -> USD/kg
    }

    usd_egp = get_usd_egp_rate()
    results: list[dict] = []
    logger.info("Fetching metal prices with per-metal unit conversion (EGP/kg)")

    for our_symbol, (yf_symbol, kg_mult) in METAL_UNIT_CONFIG.items():
        try:
            history = yf.Ticker(yf_symbol).history(period="5d")
            if history.empty:
                logger.warning("No market data returned for %s (%s)", our_symbol, yf_symbol)
                continue

            for index, row in history.iterrows():
                def to_egp_kg(raw_usd: float, _mult: float = kg_mult, _rate: float = usd_egp) -> float:
                    return round(raw_usd * _mult * _rate, 2)

                results.append({
                    "symbol": our_symbol,
                    "date":   index.date(),
                    "open":   to_egp_kg(float(row["Open"])),
                    "high":   to_egp_kg(float(row["High"])),
                    "low":    to_egp_kg(float(row["Low"])),
                    "close":  to_egp_kg(float(row["Close"])),
                })

            last_usd = float(history["Close"].iloc[-1])
            last_egp = round(last_usd * kg_mult * usd_egp, 2)
            logger.info(
                "Fetched %s | raw=%.4f USD | %.2f EGP/kg (mult=%.5f, rate=%.2f)",
                our_symbol, last_usd, last_egp, kg_mult, usd_egp,
            )
        except Exception as exc:
            logger.warning("Failed to fetch %s: %s", our_symbol, exc)

    logger.info("Fetched %s metal records (EGP/kg)", len(results))
    return results


def save_prices_to_db(price_records: list[dict]) -> int:
    if not price_records:
        logger.info("No price records to save")
        return 0

    assets = execute_query("SELECT id, symbol FROM assets")
    if assets is None:
        logger.error("Failed to load assets before saving price records")
        return 0

    asset_map = {row["symbol"]: row["id"] for row in assets}
    saved = 0
    previous_close_cache: dict[int, float] = {}

    grouped_records = sorted(price_records, key=lambda item: (item["symbol"], item["date"]))
    missing_symbols = defaultdict(int)

    for record in grouped_records:
        asset_id = asset_map.get(record["symbol"])
        if not asset_id:
            missing_symbols[record["symbol"]] += 1
            continue

        if asset_id not in previous_close_cache:
            prev_result = execute_query(
                """
                SELECT close_price FROM market_data
                WHERE asset_id = %s AND price_date < %s
                ORDER BY price_date DESC
                LIMIT 1
                """,
                (asset_id, record["date"]),
            )
            previous_close_cache[asset_id] = float(prev_result[0]["close_price"]) if prev_result else record["open"]

        prev_close = previous_close_cache[asset_id]
        change_amount = round(record["close"] - prev_close, 4)
        change_percent = round((change_amount / prev_close) * 100, 4) if prev_close else 0
        volume = int(record.get("volume", 0))

        result = execute_query(
            """
            INSERT INTO market_data
            (asset_id, price_date, open_price, high_price, low_price, close_price, volume, change_amount, change_percent)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                open_price = VALUES(open_price),
                high_price = VALUES(high_price),
                low_price = VALUES(low_price),
                close_price = VALUES(close_price),
                volume = VALUES(volume),
                change_amount = VALUES(change_amount),
                change_percent = VALUES(change_percent)
            """,
            (
                asset_id,
                record["date"],
                record["open"],
                record["high"],
                record["low"],
                record["close"],
                volume,
                change_amount,
                change_percent,
            ),
            fetch=False,
        )

        if result is not None:
            saved += 1
            previous_close_cache[asset_id] = record["close"]

    if missing_symbols:
        logger.warning("Skipped records for unknown symbols: %s", dict(missing_symbols))

    logger.info("Saved %s price records", saved)
    return saved


def update_all_prices() -> int:
    logger.info("Starting full market data update at %s", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    total_saved = 0
    total_saved += save_prices_to_db(fetch_gold_prices())
    total_saved += save_prices_to_db(fetch_currency_prices())
    total_saved += save_prices_to_db(fetch_stock_prices())
    total_saved += save_prices_to_db(fetch_metal_prices())

    logger.info("Full market data update completed with %s saved records", total_saved)
    return total_saved


if __name__ == "__main__":
    update_all_prices()
