from fastapi import APIRouter, Depends, HTTPException, status

from core.config import get_settings
from core.dependencies import get_current_user
from core.security import create_access_token, hash_password, verify_password
from database import execute_query
from models.schemas import AlertCreate, TokenResponse, UserCreate, UserLogin, UserResponse, WatchlistAdd


router = APIRouter(prefix="/api/users", tags=["المستخدمين - Users"])
settings = get_settings()


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate):
    existing = execute_query("SELECT id FROM users WHERE email = %s", (user.email,))
    if existing is None:
        raise HTTPException(status_code=500, detail="خطأ في التحقق من البريد الإلكتروني")
    if existing:
        raise HTTPException(status_code=400, detail="البريد الإلكتروني مسجل بالفعل")

    result = execute_query(
        """
        INSERT INTO users (full_name, email, password_hash, phone, role)
        VALUES (%s, %s, %s, %s, 'user')
        """,
        (user.full_name, user.email, hash_password(user.password), user.phone),
        fetch=False,
    )

    if result is None:
        raise HTTPException(status_code=500, detail="خطأ في إنشاء الحساب")

    return {"status": "success", "message": "تم إنشاء الحساب بنجاح"}


@router.post("/login")
def login_user(user: UserLogin):
    results = execute_query("SELECT * FROM users WHERE email = %s AND is_active = 1", (user.email,))

    if results is None:
        raise HTTPException(status_code=500, detail="خطأ في التحقق من بيانات المستخدم")
    if not results:
        raise HTTPException(status_code=401, detail="البريد الإلكتروني أو كلمة المرور غير صحيحة")

    db_user = results[0]
    if not verify_password(user.password, db_user["password_hash"]):
        raise HTTPException(status_code=401, detail="البريد الإلكتروني أو كلمة المرور غير صحيحة")

    access_token = create_access_token(
        user_id=int(db_user["id"]),
        email=db_user["email"],
        role=db_user["role"],
    )

    response = TokenResponse(
        access_token=access_token,
        expires_in_minutes=settings.jwt_expire_minutes,
        user=UserResponse(
            id=int(db_user["id"]),
            full_name=db_user["full_name"],
            email=db_user["email"],
            phone=db_user.get("phone"),
            role=db_user["role"],
            is_active=int(db_user["is_active"]),
        ),
    )
    return {"status": "success", "message": f"مرحباً {db_user['full_name']}", "data": response.model_dump()}


@router.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return {"status": "success", "data": current_user}


@router.get("/me/watchlist")
def get_my_watchlist(current_user: dict = Depends(get_current_user)):
    results = execute_query(
        """
        SELECT w.id, w.user_id, w.asset_id,
               a.symbol, a.name_ar, a.name_en, a.asset_type, a.unit,
               md.close_price, md.change_percent, md.price_date
        FROM watchlist w
        INNER JOIN assets a ON a.id = w.asset_id
        LEFT JOIN market_data md ON md.asset_id = a.id
            AND md.price_date = (SELECT MAX(price_date) FROM market_data WHERE asset_id = a.id)
        WHERE w.user_id = %s
        ORDER BY w.added_at DESC
        """,
        (current_user["id"],),
    )

    if results is None:
        raise HTTPException(status_code=500, detail="خطأ في جلب قائمة المتابعة")

    for item in results:
        if item.get("price_date"):
            item["price_date"] = str(item["price_date"])
        for key in ["close_price", "change_percent"]:
            if item.get(key) is not None:
                item[key] = float(item[key])

    return {"status": "success", "count": len(results), "data": results}


@router.post("/me/watchlist")
def add_to_watchlist(item: WatchlistAdd, current_user: dict = Depends(get_current_user)):
    asset_exists = execute_query("SELECT id FROM assets WHERE id = %s AND is_active = 1", (item.asset_id,))
    if asset_exists is None:
        raise HTTPException(status_code=500, detail="خطأ في التحقق من الأصل المالي")
    if not asset_exists:
        raise HTTPException(status_code=404, detail="الأصل المالي غير موجود أو غير مفعّل")

    duplicate = execute_query(
        "SELECT id FROM watchlist WHERE user_id = %s AND asset_id = %s",
        (current_user["id"], item.asset_id),
    )
    if duplicate is None:
        raise HTTPException(status_code=500, detail="خطأ في التحقق من قائمة المتابعة")
    if duplicate:
        raise HTTPException(status_code=400, detail="الأصل المالي موجود بالفعل في قائمة المتابعة")

    result = execute_query(
        "INSERT INTO watchlist (user_id, asset_id) VALUES (%s, %s)",
        (current_user["id"], item.asset_id),
        fetch=False,
    )
    if result is None:
        raise HTTPException(status_code=500, detail="خطأ في إضافة الأصل")

    return {"status": "success", "message": "تمت الإضافة إلى قائمة المتابعة"}


@router.delete("/me/watchlist/{watchlist_id}")
def remove_from_watchlist(watchlist_id: int, current_user: dict = Depends(get_current_user)):
    result = execute_query(
        "DELETE FROM watchlist WHERE id = %s AND user_id = %s",
        (watchlist_id, current_user["id"]),
        fetch=False,
    )

    if result is None:
        raise HTTPException(status_code=500, detail="خطأ في حذف العنصر")
    if result == 0:
        raise HTTPException(status_code=404, detail="العنصر غير موجود")

    return {"status": "success", "message": "تم حذف العنصر من قائمة المتابعة"}


@router.get("/me/alerts")
def get_my_alerts(current_user: dict = Depends(get_current_user)):
    results = execute_query(
        """
        SELECT al.*, a.symbol, a.name_ar, a.asset_type
        FROM alerts al
        INNER JOIN assets a ON a.id = al.asset_id
        WHERE al.user_id = %s
        ORDER BY al.created_at DESC
        """,
        (current_user["id"],),
    )

    if results is None:
        raise HTTPException(status_code=500, detail="خطأ في جلب التنبيهات")

    for item in results:
        if item.get("target_price") is not None:
            item["target_price"] = float(item["target_price"])
        for key in ["triggered_at", "created_at"]:
            if item.get(key) is not None:
                item[key] = str(item[key])

    return {"status": "success", "count": len(results), "data": results}


@router.post("/me/alerts")
def create_alert(alert: AlertCreate, current_user: dict = Depends(get_current_user)):
    asset_exists = execute_query("SELECT id FROM assets WHERE id = %s AND is_active = 1", (alert.asset_id,))
    if asset_exists is None:
        raise HTTPException(status_code=500, detail="خطأ في التحقق من الأصل المالي")
    if not asset_exists:
        raise HTTPException(status_code=404, detail="الأصل المالي غير موجود أو غير مفعّل")

    duplicate = execute_query(
        """
        SELECT id FROM alerts
        WHERE user_id = %s AND asset_id = %s AND target_price = %s
          AND condition_type = %s AND is_active = 1
        """,
        (current_user["id"], alert.asset_id, alert.target_price, alert.condition_type.value),
    )
    if duplicate is None:
        raise HTTPException(status_code=500, detail="خطأ في التحقق من التنبيه")
    if duplicate:
        raise HTTPException(status_code=400, detail="يوجد تنبيه مطابق ومفعّل بالفعل")

    result = execute_query(
        """
        INSERT INTO alerts (user_id, asset_id, target_price, condition_type)
        VALUES (%s, %s, %s, %s)
        """,
        (current_user["id"], alert.asset_id, alert.target_price, alert.condition_type.value),
        fetch=False,
    )

    if result is None:
        raise HTTPException(status_code=500, detail="خطأ في إنشاء التنبيه")

    return {"status": "success", "message": "تم إنشاء التنبيه السعري بنجاح"}


@router.delete("/me/alerts/{alert_id}")
def delete_alert(alert_id: int, current_user: dict = Depends(get_current_user)):
    result = execute_query(
        "DELETE FROM alerts WHERE id = %s AND user_id = %s",
        (alert_id, current_user["id"]),
        fetch=False,
    )

    if result is None:
        raise HTTPException(status_code=500, detail="خطأ في حذف التنبيه")
    if result == 0:
        raise HTTPException(status_code=404, detail="التنبيه غير موجود")

    return {"status": "success", "message": "تم حذف التنبيه"}
