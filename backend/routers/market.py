from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from core.dependencies import require_admin
from database import execute_query
from models.schemas import AssetType
from services.price_service import (
    fetch_currency_prices,
    fetch_gold_prices,
    fetch_metal_prices,
    fetch_stock_prices,
    save_prices_to_db,
    update_all_prices,
)


router = APIRouter(prefix="/api/market", tags=["بيانات السوق - Market Data"])


@router.get("/latest")
def get_latest_prices(asset_type: Optional[AssetType] = Query(None, description="فلترة حسب النوع")):
    query = """
        SELECT
            a.symbol,
            a.name_ar,
            a.name_en,
            a.asset_type,
            a.unit,
            md.price_date,
            md.open_price,
            md.high_price,
            md.low_price,
            md.close_price,
            md.volume,
            md.change_amount,
            md.change_percent
        FROM assets a
        INNER JOIN market_data md ON a.id = md.asset_id
        INNER JOIN (
            SELECT asset_id, MAX(price_date) as max_date
            FROM market_data
            GROUP BY asset_id
        ) latest ON md.asset_id = latest.asset_id AND md.price_date = latest.max_date
        WHERE a.is_active = 1
    """
    params = None
    if asset_type:
        query += " AND a.asset_type = %s"
        params = (asset_type.value,)

    query += " ORDER BY a.display_order"
    results = execute_query(query, params)

    if results is None:
        raise HTTPException(status_code=500, detail="خطأ في جلب البيانات")

    for item in results:
        if item.get("price_date"):
            item["price_date"] = str(item["price_date"])
        for key in ["open_price", "high_price", "low_price", "close_price", "change_amount", "change_percent"]:
            if item.get(key) is not None:
                item[key] = float(item[key])
        if item.get("volume") is not None:
            item["volume"] = int(item["volume"])

    return {"status": "success", "count": len(results), "data": results}


@router.get("/live-summary")
def get_live_summary():
    """
    Fast endpoint that returns the latest price + real change % for every active asset.
    The frontend uses this to display accurate ticker and stats data.
    """
    results = execute_query(
        """
        SELECT
            a.symbol,
            a.name_ar,
            a.name_en,
            a.asset_type,
            a.unit,
            md.close_price,
            md.change_amount,
            md.change_percent,
            md.price_date
        FROM assets a
        INNER JOIN market_data md ON a.id = md.asset_id
        INNER JOIN (
            SELECT asset_id, MAX(price_date) as max_date
            FROM market_data
            GROUP BY asset_id
        ) latest ON md.asset_id = latest.asset_id AND md.price_date = latest.max_date
        WHERE a.is_active = 1
        ORDER BY a.display_order
        """
    )

    if results is None:
        raise HTTPException(status_code=500, detail="خطأ في جلب البيانات")

    summary: dict = {
        "gold": [],
        "currency": [],
        "stock": [],
        "metal": [],
    }

    for item in results:
        if item.get("price_date"):
            item["price_date"] = str(item["price_date"])
        for key in ["close_price", "change_amount", "change_percent"]:
            if item.get(key) is not None:
                item[key] = float(item[key])

        asset_type = (item.get("asset_type") or "").lower()
        bucket = summary.get(asset_type, [])
        bucket.append({
            "symbol": item["symbol"],
            "name_ar": item.get("name_ar"),
            "name_en": item.get("name_en"),
            "price": item["close_price"],
            "change": item.get("change_amount", 0),
            "change_percent": item.get("change_percent", 0),
            "unit": item.get("unit"),
        })
        summary[asset_type] = bucket

    return {"status": "success", "data": summary}


@router.get("/history/{symbol}")
def get_price_history(symbol: str, days: int = Query(30, ge=1, le=365, description="عدد الأيام")):
    results = execute_query(
        """
        SELECT
            md.price_date,
            md.open_price,
            md.high_price,
            md.low_price,
            md.close_price,
            md.volume,
            md.change_amount,
            md.change_percent
        FROM market_data md
        INNER JOIN assets a ON a.id = md.asset_id
        WHERE a.symbol = %s
          AND md.price_date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
        ORDER BY md.price_date ASC
        """,
        (symbol.upper(), days),
    )

    if results is None:
        raise HTTPException(status_code=500, detail="خطأ في جلب البيانات")
    if not results:
        raise HTTPException(status_code=404, detail=f"لا توجد بيانات للأصل '{symbol}'")

    for item in results:
        if item.get("price_date"):
            item["price_date"] = str(item["price_date"])
        for key in ["open_price", "high_price", "low_price", "close_price", "change_amount", "change_percent"]:
            if item.get(key) is not None:
                item[key] = float(item[key])
        if item.get("volume") is not None:
            item["volume"] = int(item["volume"])

    return {"status": "success", "symbol": symbol.upper(), "count": len(results), "data": results}


@router.get("/overview")
def get_market_overview():
    top_gainers = execute_query(
        """
        SELECT a.symbol, a.name_ar, a.asset_type, md.close_price, md.change_percent
        FROM market_data md
        INNER JOIN assets a ON a.id = md.asset_id
        INNER JOIN (
            SELECT asset_id, MAX(price_date) as max_date
            FROM market_data
            GROUP BY asset_id
        ) latest ON md.asset_id = latest.asset_id AND md.price_date = latest.max_date
        WHERE a.is_active = 1
        ORDER BY md.change_percent DESC
        LIMIT 5
        """
    )

    top_losers = execute_query(
        """
        SELECT a.symbol, a.name_ar, a.asset_type, md.close_price, md.change_percent
        FROM market_data md
        INNER JOIN assets a ON a.id = md.asset_id
        INNER JOIN (
            SELECT asset_id, MAX(price_date) as max_date
            FROM market_data
            GROUP BY asset_id
        ) latest ON md.asset_id = latest.asset_id AND md.price_date = latest.max_date
        WHERE a.is_active = 1
        ORDER BY md.change_percent ASC
        LIMIT 5
        """
    )

    for collection in [top_gainers or [], top_losers or []]:
        for item in collection:
            item["close_price"] = float(item["close_price"])
            item["change_percent"] = float(item["change_percent"])

    return {
        "status": "success",
        "data": {
            "top_gainers": top_gainers or [],
            "top_losers": top_losers or [],
        },
    }


@router.post("/sync", dependencies=[Depends(require_admin)])
def sync_all_market_data():
    total = update_all_prices()
    return {
        "status": "success",
        "message": f"تم تحديث بيانات السوق وحفظ {total} سجلًا",
        "records_saved": total,
    }


@router.post("/sync/{asset_type}", dependencies=[Depends(require_admin)])
def sync_market_data_by_type(asset_type: AssetType):
    if asset_type == AssetType.GOLD:
        prices = fetch_gold_prices()
    elif asset_type == AssetType.CURRENCY:
        prices = fetch_currency_prices()
    elif asset_type == AssetType.STOCK:
        prices = fetch_stock_prices()
    else:
        prices = fetch_metal_prices()

    saved = save_prices_to_db(prices)
    return {
        "status": "success",
        "message": f"تم تحديث بيانات {asset_type.value} وحفظ {saved} سجلًا",
        "records_saved": saved,
    }
