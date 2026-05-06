from statistics import mean

from core.logging_config import get_logger
from database import execute_query


logger = get_logger(__name__)


def _safe_float(value) -> float:
    return float(value) if value is not None else 0.0


def _detect_pattern_from_history(history: list[dict]) -> dict | None:
    if len(history) < 6:
        return None

    closes = [_safe_float(row["close_price"]) for row in history]
    latest_close = closes[-1]
    previous_window = closes[-6:-1]
    short_ma = mean(closes[-5:])
    long_ma = mean(closes[-10:]) if len(closes) >= 10 else mean(closes)
    recent_volatility = ((max(previous_window) - min(previous_window)) / short_ma * 100) if short_ma else 0
    latest_change = ((latest_close - closes[-2]) / closes[-2] * 100) if closes[-2] else 0

    latest_date = history[-1]["price_date"]
    window_start = history[-5]["price_date"]

    if latest_close > max(previous_window) and short_ma > long_ma:
        confidence = min(95.0, 72.0 + abs(latest_change * 4))
        return {
            "pattern_name": "Bullish Breakout",
            "pattern_name_ar": "اختراق صعودي",
            "pattern_type": "bullish",
            "confidence": round(confidence, 2),
            "description": "السعر اخترق قمته الأخيرة مع متوسط قصير أعلى من المتوسط الأطول، ما يشير إلى زخم صعودي قوي.",
            "start_date": window_start,
            "end_date": latest_date,
            "status": "confirmed",
        }

    if latest_close < min(previous_window) and short_ma < long_ma:
        confidence = min(95.0, 72.0 + abs(latest_change * 4))
        return {
            "pattern_name": "Bearish Breakdown",
            "pattern_name_ar": "كسر هبوطي",
            "pattern_type": "bearish",
            "confidence": round(confidence, 2),
            "description": "السعر كسر أدنى مستوى حديث مع ضعف واضح في المتوسط القصير، ما يدعم استمرار الاتجاه الهابط.",
            "start_date": window_start,
            "end_date": latest_date,
            "status": "confirmed",
        }

    if recent_volatility <= 2.5:
        confidence = max(55.0, 70.0 - recent_volatility * 5)
        return {
            "pattern_name": "Sideways Range",
            "pattern_name_ar": "حركة عرضية",
            "pattern_type": "neutral",
            "confidence": round(confidence, 2),
            "description": "التحرك السعري خلال الأيام الأخيرة ضيق نسبيًا، ما يشير إلى سوق عرضي يحتاج إلى اختراق لتأكيد الاتجاه.",
            "start_date": window_start,
            "end_date": latest_date,
            "status": "forming",
        }

    increasing = closes[-1] > closes[-2] > closes[-3]
    decreasing = closes[-1] < closes[-2] < closes[-3]

    if increasing and short_ma > long_ma:
        return {
            "pattern_name": "Bullish Momentum",
            "pattern_name_ar": "زخم صعودي",
            "pattern_type": "bullish",
            "confidence": 68.0,
            "description": "الإغلاقات الثلاثة الأخيرة صاعدة مع تفوق المتوسط القصير، ما يدعم استمرار الاتجاه الصاعد.",
            "start_date": history[-3]["price_date"],
            "end_date": latest_date,
            "status": "forming",
        }

    if decreasing and short_ma < long_ma:
        return {
            "pattern_name": "Bearish Momentum",
            "pattern_name_ar": "زخم هبوطي",
            "pattern_type": "bearish",
            "confidence": 68.0,
            "description": "الإغلاقات الثلاثة الأخيرة هابطة مع ضعف في المتوسط القصير، ما يدعم استمرار الضغط البيعي.",
            "start_date": history[-3]["price_date"],
            "end_date": latest_date,
            "status": "forming",
        }

    return None


def detect_patterns_for_asset(asset_id: int) -> int:
    history = execute_query(
        """
        SELECT recent.price_date, recent.close_price
        FROM (
            SELECT price_date, close_price
            FROM market_data
            WHERE asset_id = %s
            ORDER BY price_date DESC
            LIMIT 30
        ) recent
        ORDER BY recent.price_date ASC
        """,
        (asset_id,),
    )

    if history is None or not history:
        return 0

    pattern = _detect_pattern_from_history(history)
    if pattern is None:
        return 0

    exists = execute_query(
        """
        SELECT id FROM ai_patterns
        WHERE asset_id = %s
          AND pattern_name = %s
          AND start_date = %s
          AND DATE(detected_at) = CURDATE()
        LIMIT 1
        """,
        (asset_id, pattern["pattern_name"], pattern["start_date"]),
    )

    if exists:
        return 0

    result = execute_query(
        """
        INSERT INTO ai_patterns
        (asset_id, pattern_name, pattern_name_ar, pattern_type, confidence, description, start_date, end_date, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            asset_id,
            pattern["pattern_name"],
            pattern["pattern_name_ar"],
            pattern["pattern_type"],
            pattern["confidence"],
            pattern["description"],
            pattern["start_date"],
            pattern["end_date"],
            pattern["status"],
        ),
        fetch=False,
    )

    return 1 if result is not None else 0


def detect_patterns_for_all_assets() -> dict:
    assets = execute_query("SELECT id, symbol FROM assets WHERE is_active = 1 ORDER BY display_order")
    if assets is None:
        logger.error("Failed to load assets for pattern detection")
        return {"processed": 0, "saved": 0}

    processed = 0
    saved = 0
    for asset in assets:
        processed += 1
        try:
            saved += detect_patterns_for_asset(asset["id"])
        except Exception as exc:
            logger.warning("Pattern detection failed for asset %s: %s", asset["symbol"], exc)

    logger.info("Pattern detection completed: processed=%s saved=%s", processed, saved)
    return {"processed": processed, "saved": saved}
