import re
from datetime import datetime
from time import mktime

import feedparser

from core.logging_config import get_logger
from database import execute_query


logger = get_logger(__name__)

# ═══════════════════════════════════════════════════════════════════════
# News feeds — trusted Egyptian & Arabic financial sources
# ═══════════════════════════════════════════════════════════════════════
NEWS_FEEDS = [
    # ── Google News Arabic clusters ──────────────────────────────────
    {
        "url": "https://news.google.com/rss/search?q=%D8%A7%D9%82%D8%AA%D8%B5%D8%A7%D8%AF+%D9%85%D8%B5%D8%B1&hl=ar&gl=EG&ceid=EG:ar",
        "category": "اقتصاد مصري",
        "description": "Economy Egypt",
    },
    {
        "url": "https://news.google.com/rss/search?q=%D8%A3%D8%B3%D8%B9%D8%A7%D8%B1+%D8%A7%D9%84%D8%B0%D9%87%D8%A8+%D9%85%D8%B5%D8%B1&hl=ar&gl=EG&ceid=EG:ar",
        "category": "ذهب",
        "description": "Gold Prices Egypt",
    },
    {
        "url": "https://news.google.com/rss/search?q=%D8%A7%D9%84%D8%A8%D9%88%D8%B1%D8%B5%D8%A9+%D8%A7%D9%84%D9%85%D8%B5%D8%B1%D9%8A%D8%A9&hl=ar&gl=EG&ceid=EG:ar",
        "category": "أسهم",
        "description": "Egyptian Stock Exchange",
    },
    {
        "url": "https://news.google.com/rss/search?q=%D8%B3%D8%B9%D8%B1+%D8%A7%D9%84%D8%AF%D9%88%D9%84%D8%A7%D8%B1+%D9%85%D8%B5%D8%B1&hl=ar&gl=EG&ceid=EG:ar",
        "category": "عملات",
        "description": "USD EGP Rate",
    },
    {
        "url": "https://news.google.com/rss/search?q=%D8%A7%D9%84%D8%A8%D9%86%D9%83+%D8%A7%D9%84%D9%85%D8%B1%D9%83%D8%B2%D9%8A+%D8%A7%D9%84%D9%85%D8%B5%D8%B1%D9%8A&hl=ar&gl=EG&ceid=EG:ar",
        "category": "اقتصاد مصري",
        "description": "Central Bank Egypt",
    },
    # ── Direct RSS from trusted Egyptian sources ────────────────────
    {
        "url": "https://www.youm7.com/rss/SectionRss?SectionID=297",
        "category": "اقتصاد مصري",
        "description": "اليوم السابع - اقتصاد",
    },
    {
        "url": "https://www.youm7.com/rss/SectionRss?SectionID=325",
        "category": "أسهم",
        "description": "اليوم السابع - بورصة",
    },
    {
        "url": "https://www.masrawy.com/rss/economy",
        "category": "اقتصاد مصري",
        "description": "مصراوي - اقتصاد",
    },
    {
        "url": "https://gate.ahram.org.eg/rss/Economy",
        "category": "اقتصاد مصري",
        "description": "بوابة الأهرام - اقتصاد",
    },
    {
        "url": "https://news.google.com/rss/search?q=%D8%A3%D8%B3%D8%B9%D8%A7%D8%B1+%D8%A7%D9%84%D9%85%D8%B9%D8%A7%D8%AF%D9%86+%D9%85%D8%B5%D8%B1&hl=ar&gl=EG&ceid=EG:ar",
        "category": "معادن",
        "description": "Metals Prices Egypt",
    },
]

POSITIVE_TERMS = {
    "ارتفاع", "صعود", "تحسن", "مكاسب", "نمو", "زيادة", "استقرار",
    "أرباح", "قفزة", "إيجابي", "تعافي", "انتعاش", "فائض", "توسع",
    "gain", "growth", "rise", "positive", "improve", "surge", "rally",
    "bullish", "profit", "recovery", "uptick",
}

NEGATIVE_TERMS = {
    "هبوط", "تراجع", "انخفاض", "خسائر", "تراجعًا", "ضغوط", "تذبذب",
    "عجز", "أزمة", "ركود", "سلبي", "انهيار", "تدهور", "تباطؤ",
    "loss", "drop", "fall", "decline", "negative", "crash", "bearish",
    "slump", "recession", "downturn",
}

# Known source display names — map hostname fragments to clean names
_SOURCE_ALIASES: dict[str, str] = {
    "youm7": "اليوم السابع",
    "masrawy": "مصراوي",
    "ahram": "الأهرام",
    "mubasher": "مباشر",
    "reuters": "Reuters",
    "bloomberg": "Bloomberg",
    "cnbc": "CNBC Arabia",
    "enterprise": "Enterprise",
    "dailynewsegypt": "Daily News Egypt",
    "egypttoday": "Egypt Today",
    "alarabiya": "العربية",
    "aljazeera": "الجزيرة",
    "skynews": "سكاي نيوز",
}


def _resolve_source(raw_source: str, url: str | None) -> str:
    """Return a clean, user-friendly source name."""
    combined = f"{raw_source} {url or ''}".lower()
    for key, nice_name in _SOURCE_ALIASES.items():
        if key in combined:
            return nice_name
    return raw_source or "أخبار"


def analyze_sentiment(text: str) -> tuple[str, float]:
    normalized_text = text.lower()
    positive_hits = sum(term in normalized_text for term in POSITIVE_TERMS)
    negative_hits = sum(term in normalized_text for term in NEGATIVE_TERMS)
    total_hits = positive_hits + negative_hits

    if total_hits == 0:
        return "neutral", 0.5
    if positive_hits > negative_hits:
        return "positive", min(1.0, positive_hits / total_hits)
    if negative_hits > positive_hits:
        return "negative", min(1.0, negative_hits / total_hits)
    return "neutral", 0.5


def _extract_image_url(entry) -> str | None:
    """Try to extract an image URL from an RSS entry."""
    # 1. media:content / media:thumbnail
    if hasattr(entry, "media_content") and entry.media_content:
        for m in entry.media_content:
            if m.get("url"):
                return m["url"]
    if hasattr(entry, "media_thumbnail") and entry.media_thumbnail:
        for m in entry.media_thumbnail:
            if m.get("url"):
                return m["url"]
    # 2. <enclosure> tag
    if hasattr(entry, "enclosures") and entry.enclosures:
        for enc in entry.enclosures:
            if enc.get("type", "").startswith("image"):
                return enc.get("href") or enc.get("url")
    # 3. First <img> in summary HTML
    summary_html = getattr(entry, "summary", "")
    img_match = re.search(r'<img[^>]+src=["\']([^"\']+)', summary_html)
    if img_match:
        return img_match.group(1)
    return None


def fetch_from_feed(feed_info: dict, max_articles: int = 8) -> list[dict]:
    articles = []

    try:
        logger.info("Fetching news feed: %s", feed_info["description"])
        feed = feedparser.parse(feed_info["url"])
        if not feed.entries:
            logger.warning("No entries found for %s", feed_info["description"])
            return articles

        for entry in feed.entries[:max_articles]:
            published_at = (
                datetime.fromtimestamp(mktime(entry.published_parsed))
                if hasattr(entry, "published_parsed") and entry.published_parsed
                else datetime.now()
            )

            raw_source = (
                entry.source.title
                if hasattr(entry, "source") and hasattr(entry.source, "title")
                else feed_info.get("description", "Google News")
            )
            link = entry.link if hasattr(entry, "link") else None
            source = _resolve_source(raw_source, link)

            title = entry.title if hasattr(entry, "title") else "No Title"
            summary = re.sub(r"<[^>]+>", "", getattr(entry, "summary", ""))[:500]
            sentiment, sentiment_score = analyze_sentiment(f"{title} {summary}")
            image_url = _extract_image_url(entry)

            articles.append(
                {
                    "title": title,
                    "summary": summary,
                    "source": source,
                    "url": link,
                    "image_url": image_url,
                    "category": feed_info["category"],
                    "sentiment": sentiment,
                    "sentiment_score": sentiment_score,
                    "published_at": published_at,
                }
            )

        logger.info("Fetched %s articles from %s", len(articles), feed_info["description"])
    except Exception as exc:
        logger.warning("News feed failed for %s: %s", feed_info["description"], exc)

    return articles


def save_news_to_db(articles: list[dict]) -> int:
    if not articles:
        return 0

    saved = 0
    for article in articles:
        duplicate = execute_query(
            """
            SELECT id FROM finance_news
            WHERE (url IS NOT NULL AND url = %s) OR title = %s
            LIMIT 1
            """,
            (article["url"], article["title"]),
        )

        if duplicate:
            continue

        result = execute_query(
            """
            INSERT INTO finance_news
            (title, summary, source, url, image_url, category, sentiment, sentiment_score, published_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                article["title"],
                article["summary"],
                article["source"],
                article["url"],
                article.get("image_url"),
                article["category"],
                article["sentiment"],
                article["sentiment_score"],
                article["published_at"],
            ),
            fetch=False,
        )

        if result is not None:
            saved += 1

    logger.info("Saved %s new articles", saved)
    return saved


def update_all_news() -> int:
    logger.info("Starting news update from %s feeds", len(NEWS_FEEDS))
    all_articles = []
    for feed_info in NEWS_FEEDS:
        all_articles.extend(fetch_from_feed(feed_info, max_articles=8))

    total_saved = save_news_to_db(all_articles)
    logger.info("News update completed: fetched=%s saved=%s", len(all_articles), total_saved)
    return total_saved


def get_latest_news(category=None, limit=20):
    if category:
        return execute_query(
            """
            SELECT * FROM finance_news
            WHERE category = %s
            ORDER BY published_at DESC
            LIMIT %s
            """,
            (category, limit),
        )

    return execute_query("SELECT * FROM finance_news ORDER BY published_at DESC LIMIT %s", (limit,))


if __name__ == "__main__":
    update_all_news()
