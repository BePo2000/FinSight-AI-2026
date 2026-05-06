-- =====================================================================
-- FinSight-AI | Migration
-- التاريخ: 2026-04-20
-- الغرض: مواءمة قيود قاعدة البيانات الحالية مع ERD المحدث
-- ملاحظة: هذا السكربت مخصص للتشغيل مرة واحدة على قاعدة موجودة بالفعل
-- =====================================================================

USE finsight_ai_db;

ALTER TABLE assets
    ADD CONSTRAINT chk_assets_display_order CHECK (display_order >= 0);

ALTER TABLE market_data
    ADD CONSTRAINT chk_market_prices_non_negative CHECK (
        open_price >= 0 AND high_price >= 0 AND low_price >= 0 AND close_price >= 0
    ),
    ADD CONSTRAINT chk_market_high_low CHECK (high_price >= low_price),
    ADD CONSTRAINT chk_market_volume_non_negative CHECK (volume >= 0);

ALTER TABLE finance_news
    ADD CONSTRAINT chk_news_sentiment_score CHECK (
        sentiment_score IS NULL OR (sentiment_score >= 0 AND sentiment_score <= 1)
    ),
    ADD UNIQUE INDEX unique_news_url (url),
    ADD INDEX idx_source (source);

ALTER TABLE ai_patterns
    ADD CONSTRAINT chk_ai_confidence CHECK (confidence >= 0 AND confidence <= 100),
    ADD CONSTRAINT chk_ai_dates CHECK (end_date IS NULL OR end_date >= start_date);

ALTER TABLE alerts
    ADD CONSTRAINT chk_alert_target_price CHECK (target_price > 0),
    ADD INDEX idx_user_alerts (user_id, is_active, is_triggered);
