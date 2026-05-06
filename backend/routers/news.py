from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from core.dependencies import require_admin
from database import execute_query
from models.schemas import NewsCategory
from services.news_service import update_all_news


router = APIRouter(prefix="/api/news", tags=["الأخبار الاقتصادية - News"])


@router.get("/")
def get_news(
    category: Optional[NewsCategory] = Query(None, description="فلترة حسب التصنيف"),
    limit: int = Query(20, ge=1, le=100, description="عدد الأخبار المطلوبة"),
):
    if category:
        results = execute_query(
            """
            SELECT * FROM finance_news
            WHERE category = %s
            ORDER BY published_at DESC
            LIMIT %s
            """,
            (category.value, limit),
        )
    else:
        results = execute_query(
            """
            SELECT * FROM finance_news
            ORDER BY published_at DESC
            LIMIT %s
            """,
            (limit,),
        )

    if results is None:
        raise HTTPException(status_code=500, detail="خطأ في جلب الأخبار")

    for item in results:
        if item.get("published_at"):
            item["published_at"] = str(item["published_at"])
        if item.get("fetched_at"):
            item["fetched_at"] = str(item["fetched_at"])
        if item.get("sentiment_score") is not None:
            item["sentiment_score"] = float(item["sentiment_score"])

    return {"status": "success", "count": len(results), "data": results}


@router.get("/{news_id}")
def get_news_by_id(news_id: int):
    results = execute_query("SELECT * FROM finance_news WHERE id = %s", (news_id,))

    if results is None:
        raise HTTPException(status_code=500, detail="خطأ في جلب الأخبار")
    if not results:
        raise HTTPException(status_code=404, detail="الخبر غير موجود")

    article = results[0]
    if article.get("published_at"):
        article["published_at"] = str(article["published_at"])
    if article.get("fetched_at"):
        article["fetched_at"] = str(article["fetched_at"])
    if article.get("sentiment_score") is not None:
        article["sentiment_score"] = float(article["sentiment_score"])

    return {"status": "success", "data": article}


@router.get("/stats/summary")
def get_news_stats():
    categories = execute_query("SELECT category, COUNT(*) as count FROM finance_news GROUP BY category")
    sentiments = execute_query("SELECT sentiment, COUNT(*) as count FROM finance_news GROUP BY sentiment")

    return {
        "status": "success",
        "data": {
            "by_category": categories or [],
            "by_sentiment": sentiments or [],
        },
    }


@router.post("/sync", dependencies=[Depends(require_admin)])
def sync_news():
    saved = update_all_news()
    return {
        "status": "success",
        "message": f"تم جلب وحفظ {saved} خبرًا جديدًا",
        "new_articles": saved,
    }
