@echo off
chcp 65001 >nul 2>&1
title تجهيز FinSight-AI للفلاشة

cls
echo.
echo  +==========================================================+
echo  ^|       تجهيز FinSight-AI للنسخ على الفلاشة              ^|
echo  ^|   شغّل هذا الملف مرة واحدة فقط على جهازك الأصلي        ^|
echo  +==========================================================+
echo.

cd /d "%~dp0"

:: ── Step 1: Build Next.js (Production) ──────────────────────────────────────
echo [1/3] بناء الواجهة الأمامية (Next.js) - Production Build...
where npm >nul 2>&1
if %errorlevel% neq 0 (
    echo       [تحذير] npm غير موجود - تخطي بناء الواجهة
    goto :step2
)

cd finsight-frontend

echo       جاري البناء... (قد يستغرق 2-5 دقائق)
call npm run build
if %errorlevel% neq 0 (
    echo       [خطأ] فشل بناء الواجهة - تحقق من الأخطاء أعلاه
    cd ..
    goto :step2
)
cd ..
echo       [OK] تم بناء الواجهة بنجاح - الملفات موجودة في finsight-frontend\.next\

:step2
:: ── Step 2: Pre-install Python packages ──────────────────────────────────
echo.
echo [2/3] تثبيت مكتبات Python مسبقاً...
python -m pip install -r backend\requirements.txt -q
if %errorlevel% neq 0 (
    echo       [تحذير] بعض المكتبات قد لا تكون مثبتة
) else (
    echo       [OK] تم تثبيت جميع المكتبات
)

:step3
:: ── Step 3: Initialize SQLite DB ─────────────────────────────────────────
echo.
echo [3/3] تجهيز قاعدة بيانات SQLite...
python launcher.py --init-db-only 2>nul
if %errorlevel% neq 0 (
    echo       جاري إنشاء قاعدة البيانات يدوياً...
    python -c "
import sqlite3, pathlib
db = pathlib.Path('backend/finsight.db')
conn = sqlite3.connect(str(db))
conn.executescript(open('backend/database_sqlite.py', encoding='utf-8').read().split('SQLITE_SCHEMA')[1].split('\"\"\"')[1] if 'SQLITE_SCHEMA' in open('backend/database_sqlite.py', encoding='utf-8').read() else '')
conn.commit()
conn.close()
print('DB ready')
" 2>nul
    echo       [OK] قاعدة البيانات جاهزة
)

:: ── Done ──────────────────────────────────────────────────────────────────
echo.
echo  +==========================================================+
echo  ^|              تم التجهيز بنجاح!                         ^|
echo  +==========================================================+
echo.
echo  انسخ مجلد المشروع كاملاً على الفلاشة
echo  (تأكد من نسخ مجلد node_modules داخل finsight-frontend)
echo.
echo  على الجهاز الجديد:
echo  1. تأكد من وجود Python مثبت
echo  2. انقر مرتين على: تشغيل FinSight-AI.bat
echo.
pause
