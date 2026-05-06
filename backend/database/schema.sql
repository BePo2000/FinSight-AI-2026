-- =====================================================================
-- FinSight-AI | مشروع التخرج
-- قاعدة بيانات منصة تحليل وتتبع السوق المصري
-- تشمل: الذهب بجميع العيارات، العملات مقابل الجنيه، الأسهم المصرية، المعادن
-- =====================================================================
-- تاريخ الإنشاء: 2026
-- التقنية: MySQL 8.0+
-- الترميز: UTF-8 (لدعم اللغة العربية)
-- =====================================================================

-- ==================== إنشاء قاعدة البيانات ====================
CREATE DATABASE IF NOT EXISTS finsight_ai_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE finsight_ai_db;

-- =====================================================================
-- 1. جدول المستخدمين (Users)
-- الغرض: تخزين بيانات المستخدمين المسجلين في المنصة
-- =====================================================================
CREATE TABLE IF NOT EXISTS users (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(100)    NOT NULL    COMMENT 'الاسم الكامل للمستخدم',
    email           VARCHAR(150)    NOT NULL    UNIQUE COMMENT 'البريد الإلكتروني (فريد)',
    password_hash   VARCHAR(255)    NOT NULL    COMMENT 'كلمة المرور المشفرة (bcrypt)',
    phone           VARCHAR(20)     DEFAULT NULL COMMENT 'رقم الهاتف (اختياري)',
    role            ENUM('user', 'admin') DEFAULT 'user' COMMENT 'صلاحية المستخدم',
    is_active       TINYINT(1)      DEFAULT 1   COMMENT 'هل الحساب مفعّل؟ 1=نعم 0=لا',
    created_at      TIMESTAMP       DEFAULT CURRENT_TIMESTAMP COMMENT 'تاريخ إنشاء الحساب',
    updated_at      TIMESTAMP       DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'تاريخ آخر تحديث'
) ENGINE=InnoDB COMMENT='جدول المستخدمين المسجلين في منصة FinSight-AI';


-- =====================================================================
-- 2. جدول الأصول المالية (Assets)
-- الغرض: قاموس يحتوي على كل الأصول المالية التي تتابعها المنصة
-- الأنواع: Gold (ذهب)، Currency (عملات)، Stock (أسهم)، Metal (معادن)
-- =====================================================================
CREATE TABLE IF NOT EXISTS assets (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    symbol          VARCHAR(30)     NOT NULL    UNIQUE COMMENT 'رمز الأصل المالي مثل: GOLD_24K, USD_EGP, COMI.CA',
    name_ar         VARCHAR(100)    NOT NULL    COMMENT 'اسم الأصل بالعربية',
    name_en         VARCHAR(100)    NOT NULL    COMMENT 'اسم الأصل بالإنجليزية',
    asset_type      ENUM('Gold', 'Currency', 'Stock', 'Metal') NOT NULL COMMENT 'نوع الأصل المالي',
    unit            VARCHAR(30)     DEFAULT NULL COMMENT 'وحدة القياس مثل: جنيه/جرام، جنيه/دولار',
    is_active       TINYINT(1)      DEFAULT 1   COMMENT 'هل الأصل مفعّل للتتبع؟',
    display_order   INT             DEFAULT 0   COMMENT 'ترتيب العرض في الواجهة',
    created_at      TIMESTAMP       DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_assets_display_order CHECK (display_order >= 0)
) ENGINE=InnoDB COMMENT='جدول الأصول المالية المتابعة في المنصة';


-- =====================================================================
-- 3. جدول بيانات الأسعار (Market Data / Price History)
-- الغرض: تسجيل حركة الأسعار لكل أصل مالي بشكل دوري
-- يُستخدم لعرض الرسوم البيانية وتحليل الأنماط بالذكاء الاصطناعي
-- =====================================================================
CREATE TABLE IF NOT EXISTS market_data (
    id              BIGINT AUTO_INCREMENT PRIMARY KEY,
    asset_id        INT             NOT NULL    COMMENT 'معرّف الأصل المالي (FK)',
    price_date      DATE            NOT NULL    COMMENT 'تاريخ السعر',
    open_price      DECIMAL(15,4)   NOT NULL    COMMENT 'سعر الافتتاح',
    high_price      DECIMAL(15,4)   NOT NULL    COMMENT 'أعلى سعر',
    low_price       DECIMAL(15,4)   NOT NULL    COMMENT 'أدنى سعر',
    close_price     DECIMAL(15,4)   NOT NULL    COMMENT 'سعر الإغلاق',
    volume          BIGINT          DEFAULT 0   COMMENT 'حجم التداول (للأسهم)',
    change_amount   DECIMAL(15,4)   DEFAULT 0   COMMENT 'مقدار التغيير عن اليوم السابق',
    change_percent  DECIMAL(8,4)    DEFAULT 0   COMMENT 'نسبة التغيير المئوية',
    recorded_at     TIMESTAMP       DEFAULT CURRENT_TIMESTAMP COMMENT 'وقت تسجيل البيانات',

    CONSTRAINT chk_market_prices_non_negative CHECK (
        open_price >= 0 AND high_price >= 0 AND low_price >= 0 AND close_price >= 0
    ),
    CONSTRAINT chk_market_high_low CHECK (high_price >= low_price),
    CONSTRAINT chk_market_volume_non_negative CHECK (volume >= 0),
    FOREIGN KEY (asset_id) REFERENCES assets(id) ON DELETE CASCADE,
    UNIQUE KEY unique_asset_date (asset_id, price_date),
    INDEX idx_asset_date (asset_id, price_date DESC),
    INDEX idx_price_date (price_date DESC)
) ENGINE=InnoDB COMMENT='جدول بيانات الأسعار التاريخية واللحظية (OHLCV)';


-- =====================================================================
-- 4. جدول الأخبار الاقتصادية (Finance News)
-- الغرض: تخزين الأخبار الاقتصادية المجلوبة من مصادر خارجية
-- يمكن لاحقاً تحليل مشاعر الأخبار بالذكاء الاصطناعي
-- =====================================================================
CREATE TABLE IF NOT EXISTS finance_news (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    title           VARCHAR(500)    NOT NULL    COMMENT 'عنوان الخبر',
    summary         TEXT            DEFAULT NULL COMMENT 'ملخص الخبر',
    source          VARCHAR(100)    DEFAULT NULL COMMENT 'مصدر الخبر (مثل: Reuters, Bloomberg, أخبار مصر)',
    url             VARCHAR(500)    DEFAULT NULL COMMENT 'رابط الخبر الأصلي',
    image_url       VARCHAR(500)    DEFAULT NULL COMMENT 'رابط صورة الخبر',
    category        ENUM('عام', 'ذهب', 'عملات', 'أسهم', 'معادن', 'اقتصاد مصري') DEFAULT 'عام' COMMENT 'تصنيف الخبر',
    sentiment       ENUM('positive', 'negative', 'neutral') DEFAULT 'neutral' COMMENT 'تحليل المشاعر بالذكاء الاصطناعي',
    sentiment_score DECIMAL(5,4)    DEFAULT NULL COMMENT 'درجة تحليل المشاعر (0 إلى 1)',
    published_at    DATETIME        NOT NULL    COMMENT 'تاريخ ووقت نشر الخبر',
    fetched_at      TIMESTAMP       DEFAULT CURRENT_TIMESTAMP COMMENT 'تاريخ جلب الخبر للمنصة',

    CONSTRAINT chk_news_sentiment_score CHECK (
        sentiment_score IS NULL OR (sentiment_score >= 0 AND sentiment_score <= 1)
    ),
    UNIQUE KEY unique_news_url (url),
    INDEX idx_published (published_at DESC),
    INDEX idx_category (category),
    INDEX idx_sentiment (sentiment),
    INDEX idx_source (source)
) ENGINE=InnoDB COMMENT='جدول الأخبار الاقتصادية والمالية';


-- =====================================================================
-- 5. جدول الأنماط المكتشفة بالذكاء الاصطناعي (AI Patterns)
-- الغرض: تسجيل الأنماط التي يكتشفها نموذج الذكاء الاصطناعي
-- مثل: Head and Shoulders, Double Top, Bullish Engulfing...
-- =====================================================================
CREATE TABLE IF NOT EXISTS ai_patterns (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    asset_id        INT             NOT NULL    COMMENT 'الأصل المالي المرتبط بالنمط (FK)',
    pattern_name    VARCHAR(100)    NOT NULL    COMMENT 'اسم النمط (مثل: Bullish Engulfing)',
    pattern_name_ar VARCHAR(100)    DEFAULT NULL COMMENT 'اسم النمط بالعربية (مثل: ابتلاع صعودي)',
    pattern_type    ENUM('bullish', 'bearish', 'neutral') NOT NULL COMMENT 'نوع النمط: صعودي أو هبوطي أو محايد',
    confidence      DECIMAL(5,2)    NOT NULL    COMMENT 'نسبة ثقة الذكاء الاصطناعي بالنمط (%)',
    description     TEXT            DEFAULT NULL COMMENT 'شرح النمط والتوصية',
    start_date      DATE            NOT NULL    COMMENT 'بداية تكوّن النمط',
    end_date        DATE            DEFAULT NULL COMMENT 'نهاية النمط (NULL إذا لا يزال قيد التكوّن)',
    status          ENUM('forming', 'confirmed', 'failed') DEFAULT 'forming' COMMENT 'حالة النمط',
    detected_at     TIMESTAMP       DEFAULT CURRENT_TIMESTAMP COMMENT 'وقت اكتشاف النمط',

    CONSTRAINT chk_ai_confidence CHECK (confidence >= 0 AND confidence <= 100),
    CONSTRAINT chk_ai_dates CHECK (end_date IS NULL OR end_date >= start_date),
    FOREIGN KEY (asset_id) REFERENCES assets(id) ON DELETE CASCADE,
    INDEX idx_asset_pattern (asset_id, detected_at DESC),
    INDEX idx_status (status)
) ENGINE=InnoDB COMMENT='جدول الأنماط المكتشفة بالذكاء الاصطناعي';


-- =====================================================================
-- 6. جدول قائمة المتابعة (Watchlist)
-- الغرض: كل مستخدم يقدر يتابع أصول معينة ويضيفها لقائمته
-- =====================================================================
CREATE TABLE IF NOT EXISTS watchlist (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT             NOT NULL    COMMENT 'المستخدم (FK)',
    asset_id        INT             NOT NULL    COMMENT 'الأصل المالي المُتابَع (FK)',
    added_at        TIMESTAMP       DEFAULT CURRENT_TIMESTAMP COMMENT 'تاريخ الإضافة للقائمة',

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (asset_id) REFERENCES assets(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_asset (user_id, asset_id)
) ENGINE=InnoDB COMMENT='جدول قائمة المتابعة لكل مستخدم';


-- =====================================================================
-- 7. جدول التنبيهات السعرية (Price Alerts)
-- الغرض: المستخدم يحدد سعر معين ولما السعر يوصله يتنبه
-- =====================================================================
CREATE TABLE IF NOT EXISTS alerts (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT             NOT NULL    COMMENT 'المستخدم (FK)',
    asset_id        INT             NOT NULL    COMMENT 'الأصل المالي (FK)',
    target_price    DECIMAL(15,4)   NOT NULL    COMMENT 'السعر المستهدف للتنبيه',
    condition_type  ENUM('above', 'below') NOT NULL COMMENT 'التنبيه عند: above=فوق السعر، below=تحت السعر',
    is_triggered    TINYINT(1)      DEFAULT 0   COMMENT 'هل اتفعّل التنبيه؟',
    is_active       TINYINT(1)      DEFAULT 1   COMMENT 'هل التنبيه مفعّل؟',
    triggered_at    DATETIME        DEFAULT NULL COMMENT 'وقت تفعيل التنبيه',
    created_at      TIMESTAMP       DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_alert_target_price CHECK (target_price > 0),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (asset_id) REFERENCES assets(id) ON DELETE CASCADE,
    INDEX idx_active_alerts (is_active, is_triggered),
    INDEX idx_user_alerts (user_id, is_active, is_triggered)
) ENGINE=InnoDB COMMENT='جدول التنبيهات السعرية';
