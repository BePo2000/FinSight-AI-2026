from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from database import execute_query
from models.schemas import AssetType


router = APIRouter(prefix="/api/assets", tags=["الأصول المالية - Assets"])


@router.get("/")
def get_all_assets(
    asset_type: Optional[AssetType] = Query(None, description="فلترة حسب النوع: Gold, Currency, Stock, Metal"),
):
    if asset_type:
        results = execute_query(
            "SELECT * FROM assets WHERE asset_type = %s AND is_active = 1 ORDER BY display_order",
            (asset_type.value,),
        )
    else:
        results = execute_query("SELECT * FROM assets WHERE is_active = 1 ORDER BY display_order")

    if results is None:
        raise HTTPException(status_code=500, detail="خطأ في الاتصال بقاعدة البيانات")

    return {"status": "success", "count": len(results), "data": results}


@router.get("/{symbol}")
def get_asset_by_symbol(symbol: str):
    results = execute_query("SELECT * FROM assets WHERE symbol = %s", (symbol.upper(),))

    if results is None:
        raise HTTPException(status_code=500, detail="خطأ في الاتصال بقاعدة البيانات")
    if not results:
        raise HTTPException(status_code=404, detail=f"الأصل المالي '{symbol}' غير موجود")

    return {"status": "success", "data": results[0]}


@router.get("/summary/all")
def get_assets_summary():
    results = execute_query(
        """
        SELECT asset_type, COUNT(*) as count
        FROM assets
        WHERE is_active = 1
        GROUP BY asset_type
        ORDER BY CASE asset_type
            WHEN 'Gold' THEN 1
            WHEN 'Currency' THEN 2
            WHEN 'Stock' THEN 3
            WHEN 'Metal' THEN 4
            ELSE 5
        END
        """
    )

    if results is None:
        raise HTTPException(status_code=500, detail="خطأ في الاتصال بقاعدة البيانات")

    return {
        "status": "success",
        "total_assets": sum(item["count"] for item in results),
        "breakdown": results,
    }
