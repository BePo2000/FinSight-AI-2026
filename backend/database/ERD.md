# 📊 مخطط علاقات الكيانات (ERD) - FinSight-AI

## نظرة عامة
قاعدة بيانات منصة **FinSight-AI** مصممة لتتبع وتحليل السوق المصري (ذهب، عملات، أسهم، معادن).
تتكون من **7 جداول** مترابطة تغطي كل احتياجات المنصة.

---

## مخطط العلاقات (ERD Diagram)

```mermaid
erDiagram
    users ||--o{ watchlist : "يتابع"
    users ||--o{ alerts : "يُنشئ تنبيه"
    assets ||--o{ market_data : "له أسعار"
    assets ||--o{ ai_patterns : "له أنماط مكتشفة"
    assets ||--o{ watchlist : "يُتابَع من"
    assets ||--o{ alerts : "عليه تنبيه"

    users {
        INT id PK "معرّف فريد"
        VARCHAR full_name "الاسم الكامل"
        VARCHAR email UK "البريد الإلكتروني"
        VARCHAR password_hash "كلمة المرور المشفرة"
        VARCHAR phone "رقم الهاتف"
        ENUM role "user أو admin"
        TINYINT is_active "الحساب مفعّل؟"
        TIMESTAMP created_at "تاريخ الإنشاء"
        TIMESTAMP updated_at "تاريخ التحديث"
    }

    assets {
        INT id PK "معرّف فريد"
        VARCHAR symbol UK "رمز الأصل GOLD_24K"
        VARCHAR name_ar "الاسم بالعربية"
        VARCHAR name_en "الاسم بالإنجليزية"
        ENUM asset_type "Gold-Currency-Stock-Metal"
        VARCHAR unit "وحدة القياس"
        TINYINT is_active "مفعّل للتتبع؟"
        INT display_order "ترتيب العرض"
        TIMESTAMP created_at "تاريخ الإنشاء"
    }

    market_data {
        BIGINT id PK "معرّف فريد"
        INT asset_id FK "الأصل المالي"
        DATE price_date "تاريخ السعر"
        DECIMAL open_price "سعر الافتتاح"
        DECIMAL high_price "أعلى سعر"
        DECIMAL low_price "أدنى سعر"
        DECIMAL close_price "سعر الإغلاق"
        BIGINT volume "حجم التداول"
        DECIMAL change_amount "مقدار التغيير"
        DECIMAL change_percent "نسبة التغيير %"
        TIMESTAMP recorded_at "وقت التسجيل"
    }

    finance_news {
        INT id PK "معرّف فريد"
        VARCHAR title "عنوان الخبر"
        TEXT summary "ملخص الخبر"
        VARCHAR source "المصدر"
        VARCHAR url "رابط الخبر"
        VARCHAR image_url "صورة الخبر"
        ENUM category "تصنيف الخبر"
        ENUM sentiment "تحليل المشاعر"
        DECIMAL sentiment_score "درجة المشاعر"
        DATETIME published_at "تاريخ النشر"
        TIMESTAMP fetched_at "تاريخ الجلب"
    }

    ai_patterns {
        INT id PK "معرّف فريد"
        INT asset_id FK "الأصل المالي"
        VARCHAR pattern_name "اسم النمط EN"
        VARCHAR pattern_name_ar "اسم النمط AR"
        ENUM pattern_type "bullish-bearish-neutral"
        DECIMAL confidence "نسبة الثقة %"
        TEXT description "شرح النمط"
        DATE start_date "بداية النمط"
        DATE end_date "نهاية النمط"
        ENUM status "forming-confirmed-failed"
        TIMESTAMP detected_at "وقت الاكتشاف"
    }

    watchlist {
        INT id PK "معرّف فريد"
        INT user_id FK "المستخدم"
        INT asset_id FK "الأصل المُتابَع"
        TIMESTAMP added_at "تاريخ الإضافة"
    }

    alerts {
        INT id PK "معرّف فريد"
        INT user_id FK "المستخدم"
        INT asset_id FK "الأصل المالي"
        DECIMAL target_price "السعر المستهدف"
        ENUM condition_type "above أو below"
        TINYINT is_triggered "اتفعّل؟"
        TINYINT is_active "مفعّل؟"
        DATETIME triggered_at "وقت التفعيل"
        TIMESTAMP created_at "تاريخ الإنشاء"
    }
```

---

## وصف العلاقات

| العلاقة | النوع | الوصف |
|---------|-------|-------|
| `users` → `watchlist` | One-to-Many (1:N) | كل مستخدم يمكن أن يتابع عدة أصول مالية |
| `users` → `alerts` | One-to-Many (1:N) | كل مستخدم يمكن أن ينشئ عدة تنبيهات سعرية |
| `assets` → `market_data` | One-to-Many (1:N) | كل أصل مالي له سجلات أسعار متعددة (يومية) |
| `assets` → `ai_patterns` | One-to-Many (1:N) | كل أصل مالي يمكن أن يُكتشف فيه عدة أنماط |
| `assets` → `watchlist` | One-to-Many (1:N) | كل أصل مالي يمكن أن يتابعه عدة مستخدمين |
| `assets` → `alerts` | One-to-Many (1:N) | كل أصل مالي يمكن أن يكون عليه عدة تنبيهات |
| `watchlist` (user_id + asset_id) | Many-to-Many عبر جدول وسيط | علاقة كثير لكثير بين المستخدمين والأصول |

---

## ملخص الجداول

| # | اسم الجدول | الغرض | عدد الحقول |
|---|-----------|-------|------------|
| 1 | `users` | المستخدمين المسجلين | 9 |
| 2 | `assets` | الأصول المالية (ذهب، عملات، أسهم، معادن) | 9 |
| 3 | `market_data` | بيانات الأسعار التاريخية OHLCV | 11 |
| 4 | `finance_news` | الأخبار الاقتصادية | 11 |
| 5 | `ai_patterns` | الأنماط المكتشفة بالذكاء الاصطناعي | 11 |
| 6 | `watchlist` | قائمة متابعة المستخدم | 4 |
| 7 | `alerts` | التنبيهات السعرية | 9 |

---

## الأصول المالية المدعومة (42 أصل)

### 🥇 الذهب في مصر (6 أصول)
| الرمز | الاسم | الوحدة |
|-------|-------|--------|
| GOLD_24K | ذهب عيار 24 | جنيه/جرام |
| GOLD_21K | ذهب عيار 21 | جنيه/جرام |
| GOLD_18K | ذهب عيار 18 | جنيه/جرام |
| GOLD_14K | ذهب عيار 14 | جنيه/جرام |
| GOLD_POUND | الجنيه الذهب | جنيه مصري |
| GOLD_OUNCE | أوقية الذهب | دولار/أوقية |

### 💱 العملات مقابل الجنيه المصري (10 عملات)
| الرمز | العملة |
|-------|--------|
| USD_EGP | الدولار الأمريكي |
| EUR_EGP | اليورو |
| GBP_EGP | الجنيه الإسترليني |
| SAR_EGP | الريال السعودي |
| AED_EGP | الدرهم الإماراتي |
| KWD_EGP | الدينار الكويتي |
| QAR_EGP | الريال القطري |
| BHD_EGP | الدينار البحريني |
| OMR_EGP | الريال العُماني |
| JOD_EGP | الدينار الأردني |

### 📈 الأسهم المصرية - EGX (20 سهمًا)
| الرمز | الشركة |
|-------|--------|
| COMI.CA | البنك التجاري الدولي (CIB) |
| HRHO.CA | القابضة المصرية الكويتية |
| TMGH.CA | طلعت مصطفى القابضة |
| EAST.CA | الشرقية - إيسترن كومباني |
| ETEL.CA | المصرية للاتصالات |
| SWDY.CA | السويدي إليكتريك |
| ABUK.CA | أبو قير للأسمدة |
| ORWE.CA | النساجون الشرقيون |
| JUFO.CA | جهينة للصناعات الغذائية |
| EFIH.CA | إي إف جي هيرمس |
| FWRY.CA | فوري لتكنولوجيا البنوك والمدفوعات |
| MNTC.CA | المنصورة للدواجن |
| CLHO.CA | مستشفى كليوباترا |
| PHDC.CA | بالم هيلز للتعمير |
| EGTS.CA | المصرية للمنتجعات السياحية |
| MFPC.CA | موبكو للأسمدة |
| BINV.CA | بلتون القابضة |
| OCDI.CA | مدينة نصر للإسكان والتعمير |
| SKPC.CA | سيدي كرير للبتروكيماويات |
| AMOC.CA | الإسكندرية للزيوت المعدنية |

### ⚙️ المعادن العالمية (6 معادن)
| الرمز | المعدن |
|-------|--------|
| SILVER | الفضة |
| PLATINUM | البلاتينيوم |
| PALLADIUM | البالاديوم |
| COPPER | النحاس |
| ALUMINUM | الألومنيوم |
| NICKEL | النيكل |
