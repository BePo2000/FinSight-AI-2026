# =====================================================================
# FinSight-AI | نماذج البيانات (Pydantic Schemas)
# الغرض: تحديد شكل البيانات المرسلة والمستقبلة من الـ API
# Pydantic بيتأكد إن البيانات صحيحة قبل ما توصل للسيرفر
# =====================================================================

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
from enum import Enum


EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


# =====================================================================
# 1. نماذج الأصول المالية (Assets)
# =====================================================================
class AssetType(str, Enum):
    """أنواع الأصول المالية المدعومة في المنصة"""
    GOLD = "Gold"
    CURRENCY = "Currency"
    STOCK = "Stock"
    METAL = "Metal"


class NewsCategory(str, Enum):
    """تصنيفات الأخبار الاقتصادية المدعومة"""
    GENERAL = "عام"
    GOLD = "ذهب"
    CURRENCY = "عملات"
    STOCKS = "أسهم"
    METALS = "معادن"
    EGYPT_ECONOMY = "اقتصاد مصري"


class NewsSentiment(str, Enum):
    """تحليل المشاعر للخبر"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class AlertConditionType(str, Enum):
    """نوع شرط التنبيه السعري"""
    ABOVE = "above"
    BELOW = "below"


class AssetResponse(BaseModel):
    """نموذج عرض الأصل المالي (الرد من السيرفر)"""
    id: int
    symbol: str
    name_ar: str
    name_en: str
    asset_type: AssetType
    unit: Optional[str] = None
    is_active: int
    display_order: int

    class Config:
        from_attributes = True


# =====================================================================
# 2. نماذج بيانات الأسعار (Market Data)
# =====================================================================
class MarketDataResponse(BaseModel):
    """نموذج عرض بيانات السعر"""
    id: int
    asset_id: int
    price_date: date
    open_price: float = Field(..., ge=0)
    high_price: float = Field(..., ge=0)
    low_price: float = Field(..., ge=0)
    close_price: float = Field(..., ge=0)
    volume: int = Field(0, ge=0)
    change_amount: float = 0
    change_percent: float = 0


class LatestPriceResponse(BaseModel):
    """نموذج عرض آخر سعر مع تفاصيل الأصل"""
    symbol: str
    name_ar: str
    name_en: str
    asset_type: AssetType
    unit: Optional[str]
    price_date: date
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    change_amount: float
    change_percent: float


# =====================================================================
# 3. نماذج الأخبار (News)
# =====================================================================
class NewsResponse(BaseModel):
    """نموذج عرض الخبر"""
    id: int
    title: str
    summary: Optional[str] = None
    source: Optional[str] = None
    url: Optional[str] = None
    image_url: Optional[str] = None
    category: NewsCategory = NewsCategory.GENERAL
    sentiment: NewsSentiment = NewsSentiment.NEUTRAL
    sentiment_score: Optional[float] = Field(None, ge=0, le=1)
    published_at: datetime


# =====================================================================
# 4. نماذج الأنماط (AI Patterns)
# =====================================================================
class PatternType(str, Enum):
    BULLISH = "bullish"
    BEARISH = "bearish"
    NEUTRAL = "neutral"


class PatternStatus(str, Enum):
    FORMING = "forming"
    CONFIRMED = "confirmed"
    FAILED = "failed"


class AIPatternResponse(BaseModel):
    """نموذج عرض النمط المكتشف"""
    id: int
    asset_id: int
    symbol: Optional[str] = None
    name_ar: Optional[str] = None
    pattern_name: str
    pattern_name_ar: Optional[str] = None
    pattern_type: PatternType
    confidence: float = Field(..., ge=0, le=100)
    description: Optional[str] = None
    start_date: date
    end_date: Optional[date] = None
    status: PatternStatus
    detected_at: datetime


# =====================================================================
# 5. نماذج المستخدمين (Users)
# =====================================================================
class UserCreate(BaseModel):
    """نموذج إنشاء مستخدم جديد (التسجيل)"""
    full_name: str = Field(..., min_length=2, max_length=100, description="الاسم الكامل")
    email: str = Field(..., pattern=EMAIL_PATTERN, description="البريد الإلكتروني")
    password: str = Field(..., min_length=6, description="كلمة المرور (6 أحرف على الأقل)")
    phone: Optional[str] = None


class UserLogin(BaseModel):
    """نموذج تسجيل الدخول"""
    email: str = Field(..., pattern=EMAIL_PATTERN)
    password: str


class UserResponse(BaseModel):
    """نموذج عرض بيانات المستخدم (بدون كلمة المرور)"""
    id: int
    full_name: str
    email: str
    phone: Optional[str] = None
    role: str
    is_active: int


class TokenResponse(BaseModel):
    """نموذج رد تسجيل الدخول"""
    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    user: UserResponse


# =====================================================================
# 6. نماذج قائمة المتابعة (Watchlist)
# =====================================================================
class WatchlistAdd(BaseModel):
    """نموذج إضافة أصل لقائمة المتابعة"""
    asset_id: int = Field(..., gt=0)


class WatchlistResponse(BaseModel):
    """نموذج عرض عنصر من قائمة المتابعة"""
    id: int
    user_id: int
    asset_id: int
    symbol: Optional[str] = None
    name_ar: Optional[str] = None
    asset_type: Optional[AssetType] = None


# =====================================================================
# 7. نماذج التنبيهات (Alerts)
# =====================================================================
class AlertCreate(BaseModel):
    """نموذج إنشاء تنبيه سعري"""
    asset_id: int = Field(..., gt=0)
    target_price: float = Field(..., gt=0)
    condition_type: AlertConditionType = Field(..., description="above أو below")


class AlertResponse(BaseModel):
    """نموذج عرض التنبيه"""
    id: int
    user_id: int
    asset_id: int
    symbol: Optional[str] = None
    name_ar: Optional[str] = None
    target_price: float = Field(..., gt=0)
    condition_type: AlertConditionType
    is_triggered: int
    is_active: int


# =====================================================================
# 8. نموذج الاستجابة العامة (Generic Response)
# =====================================================================
class APIResponse(BaseModel):
    """نموذج الرد العام من الـ API"""
    status: str = "success"
    message: str
    data: Optional[dict | list] = None
