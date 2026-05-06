from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from core.dependencies import require_admin
from database import execute_query
from models.schemas import PatternStatus, PatternType
from services.pattern_service import detect_patterns_for_all_assets


router = APIRouter(prefix="/api/ai", tags=["الذكاء الاصطناعي - AI Patterns"])


@router.get("/patterns")
def get_patterns(
    symbol: Optional[str] = Query(None, description="فلترة حسب رمز الأصل"),
    pattern_type: Optional[PatternType] = Query(None, description="فلترة حسب نوع النمط"),
    status: Optional[PatternStatus] = Query(None, description="فلترة حسب حالة النمط"),
    limit: int = Query(20, ge=1, le=100, description="عدد النتائج"),
):
    query = """
        SELECT ap.*, a.symbol, a.name_ar, a.asset_type
        FROM ai_patterns ap
        INNER JOIN assets a ON a.id = ap.asset_id
        WHERE 1=1
    """
    params = []

    if symbol:
        query += " AND a.symbol = %s"
        params.append(symbol.upper())
    if pattern_type:
        query += " AND ap.pattern_type = %s"
        params.append(pattern_type.value)
    if status:
        query += " AND ap.status = %s"
        params.append(status.value)

    query += " ORDER BY ap.detected_at DESC LIMIT %s"
    params.append(limit)
    results = execute_query(query, tuple(params))

    if results is None:
        raise HTTPException(status_code=500, detail="خطأ في جلب البيانات")

    for item in results:
        for key in ["start_date", "end_date", "detected_at"]:
            if item.get(key) is not None:
                item[key] = str(item[key])
        if item.get("confidence") is not None:
            item["confidence"] = float(item["confidence"])

    return {"status": "success", "count": len(results), "data": results}


@router.get("/patterns/{symbol}")
def get_patterns_for_asset(symbol: str):
    results = execute_query(
        """
        SELECT ap.*, a.symbol, a.name_ar, a.asset_type
        FROM ai_patterns ap
        INNER JOIN assets a ON a.id = ap.asset_id
        WHERE a.symbol = %s
        ORDER BY ap.detected_at DESC
        """,
        (symbol.upper(),),
    )

    if results is None:
        raise HTTPException(status_code=500, detail="خطأ في جلب البيانات")

    for item in results:
        for key in ["start_date", "end_date", "detected_at"]:
            if item.get(key) is not None:
                item[key] = str(item[key])
        if item.get("confidence") is not None:
            item["confidence"] = float(item["confidence"])

    return {"status": "success", "symbol": symbol.upper(), "count": len(results), "data": results}


@router.get("/summary")
def get_ai_summary():
    total = execute_query("SELECT COUNT(*) as total FROM ai_patterns")
    by_type = execute_query("SELECT pattern_type, COUNT(*) as count FROM ai_patterns GROUP BY pattern_type")
    by_status = execute_query("SELECT status, COUNT(*) as count FROM ai_patterns GROUP BY status")
    recent = execute_query(
        """
        SELECT ap.pattern_name, ap.pattern_name_ar, ap.pattern_type,
               ap.confidence, ap.status, a.symbol, a.name_ar
        FROM ai_patterns ap
        INNER JOIN assets a ON a.id = ap.asset_id
        ORDER BY ap.detected_at DESC
        LIMIT 5
        """
    )

    for item in recent or []:
        if item.get("confidence") is not None:
            item["confidence"] = float(item["confidence"])

    return {
        "status": "success",
        "data": {
            "total_patterns": total[0]["total"] if total else 0,
            "by_type": by_type or [],
            "by_status": by_status or [],
            "recent_patterns": recent or [],
        },
    }


@router.post("/detect", dependencies=[Depends(require_admin)])
def detect_ai_patterns():
    result = detect_patterns_for_all_assets()
    return {
        "status": "success",
        "message": "تم تنفيذ اكتشاف الأنماط بنجاح",
        "data": result,
    }
