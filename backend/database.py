"""
FinSight-AI | Smart Database Module
=====================================
Auto-detects MySQL availability. If MySQL is up → uses it.
If MySQL is down (or this is a portable/USB run) → silently falls back to SQLite.

This means `python main.py` works on ANY machine without any manual config.
"""

import os
import sys
import socket
import importlib.util
from pathlib import Path

from core.logging_config import get_logger

logger = get_logger(__name__)

# ── Detect whether we should force SQLite ────────────────────────────────────
# The launcher sets this env-var when it determines MySQL is unavailable.
_FORCE_SQLITE = os.environ.get("FINSIGHT_USE_SQLITE", "").strip() in ("1", "true", "yes")

# ── Try an actual MySQL login (not just a TCP ping) ──────────────────────────
def _mysql_reachable(host: str = "127.0.0.1", port: int = 3306, timeout: float = 2.0) -> bool:
    """Return True only if we can actually authenticate to MySQL."""
    if _FORCE_SQLITE:
        return False
    # First check if TCP port is open (fast)
    try:
        with socket.create_connection((host, port), timeout=timeout):
            pass
    except OSError:
        return False
    # Port open — now try a real login
    try:
        import mysql.connector
        from core.config import get_settings
        settings = get_settings()
        conn = mysql.connector.connect(
            connect_timeout=int(timeout),
            **settings.database_config,
        )
        conn.close()
        return True
    except Exception:
        return False


# ── Choose backend ────────────────────────────────────────────────────────────
_BACKEND_DIR = Path(__file__).resolve().parent

if _mysql_reachable():
    # ── MySQL path ────────────────────────────────────────────────────────────
    try:
        import mysql.connector
        from mysql.connector import Error, pooling
        from core.config import get_settings

        settings = get_settings()
        _connection_pool = None

        def _initialize_pool():
            global _connection_pool
            if _connection_pool is not None:
                return _connection_pool
            try:
                _connection_pool = pooling.MySQLConnectionPool(
                    pool_name="finsight_pool",
                    pool_size=settings.db_pool_size,
                    pool_reset_session=True,
                    **settings.database_config,
                )
                logger.info("MySQL connection pool initialized")
            except Error as exc:
                logger.warning("MySQL pool init failed, will use SQLite: %s", exc)
                _connection_pool = None
            return _connection_pool

        def get_db_connection():
            pool = _initialize_pool()
            if pool:
                try:
                    return pool.get_connection()
                except Error as exc:
                    logger.error("Failed to get connection from pool: %s", exc)
            try:
                return mysql.connector.connect(**settings.database_config)
            except Error as exc:
                logger.error("MySQL connection failed, falling back to SQLite: %s", exc)
                return None

        def execute_query(query, params=None, fetch=True):
            conn = get_db_connection()
            if conn is None:
                # MySQL pool is gone – fall through to SQLite
                return _sqlite_execute(query, params, fetch)

            cursor = None
            try:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(query, params)
                if fetch:
                    return cursor.fetchall()
                conn.commit()
                return cursor.rowcount
            except Error as exc:
                logger.error("MySQL query failed: %s", exc)
                if not fetch and conn:
                    conn.rollback()
                return None
            finally:
                if cursor is not None:
                    cursor.close()
                if conn:
                    conn.close()

        def test_connection():
            conn = get_db_connection()
            if conn:
                try:
                    info = conn.get_server_info()
                    conn.close()
                    return {"status": "success", "message": f"Connected to MySQL Server {info}"}
                except Exception:
                    pass
            return {"status": "error", "message": "MySQL connection failed"}

        logger.info("Database backend: MySQL")

    except Exception as _mysql_exc:
        logger.warning("MySQL import/init failed (%s) – switching to SQLite", _mysql_exc)
        _mysql_reachable_flag = False  # force SQLite below
else:
    _mysql_reachable_flag = False


# ── SQLite fallback (used when MySQL is unreachable or broken) ────────────────
def _load_sqlite_module():
    """Dynamically load database_sqlite.py and return it."""
    sqlite_path = _BACKEND_DIR / "database_sqlite.py"
    spec = importlib.util.spec_from_file_location("_sqlite_db", sqlite_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# Build SQLite module once (lazy)
_sqlite_mod = None

def _get_sqlite():
    global _sqlite_mod
    if _sqlite_mod is None:
        _sqlite_mod = _load_sqlite_module()
        # Initialise the DB schema + seed data on first use
        _ensure_sqlite_ready()
    return _sqlite_mod


def _ensure_sqlite_ready():
    """Create tables and seed assets if the SQLite DB is fresh."""
    import sqlite3

    db_path = _BACKEND_DIR / "finsight.db"

    SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    phone TEXT,
    role TEXT DEFAULT 'user',
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS assets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL UNIQUE,
    name_ar TEXT NOT NULL,
    name_en TEXT NOT NULL,
    asset_type TEXT NOT NULL,
    unit TEXT,
    is_active INTEGER DEFAULT 1,
    display_order INTEGER DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS market_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id INTEGER NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    price_date TEXT NOT NULL,
    open_price REAL NOT NULL,
    high_price REAL NOT NULL,
    low_price  REAL NOT NULL,
    close_price REAL NOT NULL,
    volume INTEGER DEFAULT 0,
    change_amount REAL DEFAULT 0,
    change_percent REAL DEFAULT 0,
    recorded_at TEXT DEFAULT (datetime('now')),
    UNIQUE (asset_id, price_date)
);

CREATE TABLE IF NOT EXISTS finance_news (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    summary TEXT,
    source TEXT,
    url TEXT UNIQUE,
    image_url TEXT,
    category TEXT DEFAULT 'عام',
    sentiment TEXT DEFAULT 'neutral',
    sentiment_score REAL,
    published_at TEXT NOT NULL,
    fetched_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS ai_patterns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id INTEGER NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    pattern_name TEXT NOT NULL,
    pattern_name_ar TEXT,
    pattern_type TEXT NOT NULL,
    confidence REAL NOT NULL,
    description TEXT,
    start_date TEXT NOT NULL,
    end_date TEXT,
    status TEXT DEFAULT 'forming',
    detected_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS watchlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    asset_id INTEGER NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    added_at TEXT DEFAULT (datetime('now')),
    UNIQUE (user_id, asset_id)
);

CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    asset_id INTEGER NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    target_price REAL NOT NULL,
    condition_type TEXT NOT NULL,
    is_triggered INTEGER DEFAULT 0,
    is_active INTEGER DEFAULT 1,
    triggered_at TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);
"""

    ASSETS = [
        ('GOLD_24K','ذهب عيار 24','Gold 24K','Gold','جنيه/جرام',1,1),
        ('GOLD_21K','ذهب عيار 21','Gold 21K','Gold','جنيه/جرام',1,2),
        ('GOLD_18K','ذهب عيار 18','Gold 18K','Gold','جنيه/جرام',1,3),
        ('GOLD_14K','ذهب عيار 14','Gold 14K','Gold','جنيه/جرام',1,4),
        ('GOLD_9K','ذهب عيار 9','Gold 9K','Gold','جنيه/جرام',1,5),
        ('GOLD_POUND','الجنيه الذهب','Gold Pound','Gold','جنيه مصري',1,6),
        ('GOLD_OUNCE','أوقية الذهب','Gold Ounce','Gold','دولار/أوقية',1,7),
        ('GOLD_OUNCE_EGP','أوقية الذهب بالجنيه','Gold Ounce EGP','Gold','جنيه/أوقية',1,8),
        ('USD_EGP','الدولار الأمريكي','US Dollar','Currency','جنيه/دولار',1,10),
        ('EUR_EGP','اليورو','Euro','Currency','جنيه/يورو',1,11),
        ('GBP_EGP','الجنيه الإسترليني','British Pound','Currency','جنيه/إسترليني',1,12),
        ('SAR_EGP','الريال السعودي','Saudi Riyal','Currency','جنيه/ريال',1,13),
        ('AED_EGP','الدرهم الإماراتي','UAE Dirham','Currency','جنيه/درهم',1,14),
        ('KWD_EGP','الدينار الكويتي','Kuwaiti Dinar','Currency','جنيه/دينار',1,15),
        ('JPY_EGP','الين الياباني','Japanese Yen','Currency','جنيه/100ين',1,16),
        ('CHF_EGP','الفرنك السويسري','Swiss Franc','Currency','جنيه/فرنك',1,17),
        ('CAD_EGP','الدولار الكندي','Canadian Dollar','Currency','جنيه/دولار كندي',1,18),
        ('TRY_EGP','الليرة التركية','Turkish Lira','Currency','جنيه/ليرة',1,19),
        ('QAR_EGP','الريال القطري','Qatari Riyal','Currency','جنيه/ريال',1,20),
        ('BHD_EGP','الدينار البحريني','Bahraini Dinar','Currency','جنيه/دينار',1,21),
        ('OMR_EGP','الريال العُماني','Omani Rial','Currency','جنيه/ريال',1,22),
        ('JOD_EGP','الدينار الأردني','Jordanian Dinar','Currency','جنيه/دينار',1,23),
        ('CNY_EGP','اليوان الصيني','Chinese Yuan','Currency','جنيه/يوان',1,24),
        ('INR_EGP','الروبية الهندية','Indian Rupee','Currency','جنيه/روبية',1,25),
        ('RUB_EGP','الروبل الروسي','Russian Ruble','Currency','جنيه/روبل',1,26),
        ('SEK_EGP','الكرون السويدي','Swedish Krona','Currency','جنيه/كرون',1,27),
        ('SILVER','الفضة','Silver','Metal','جنيه/كيلو',1,50),
        ('PLATINUM','البلاتين','Platinum','Metal','جنيه/كيلو',1,51),
        ('PALLADIUM','البلاديوم','Palladium','Metal','جنيه/كيلو',1,52),
        ('COPPER','النحاس','Copper','Metal','جنيه/كيلو',1,53),
        ('ALUMINUM','الألومنيوم','Aluminum','Metal','جنيه/كيلو',1,54),
        ('NICKEL','النيكل','Nickel','Metal','جنيه/كيلو',1,55),
        ('COMI.CA','البنك التجاري الدولي','Commercial International Bank','Stock','جنيه/سهم',1,30),
        ('HRHO.CA','هيرميس القابضة','EFG Hermes Holding','Stock','جنيه/سهم',1,31),
        ('TMGH.CA','طلعت مصطفى القابضة','Talaat Moustafa Group','Stock','جنيه/سهم',1,32),
        ('EAST.CA','ايسترن كومباني','Eastern Company','Stock','جنيه/سهم',1,33),
        ('ETEL.CA','المصرية للاتصالات','Telecom Egypt','Stock','جنيه/سهم',1,34),
        ('SWDY.CA','السويدي إليكتريك','El Sewedy Electric','Stock','جنيه/سهم',1,35),
        ('ABUK.CA','أبو قير للأسمدة','Abu Qir Fertilizers','Stock','جنيه/سهم',1,36),
        ('ORWE.CA','الأوروبية المصرية','Oriental Weavers','Stock','جنيه/سهم',1,37),
        ('JUFO.CA','جهينة للغذاء','Juhayna Food Industries','Stock','جنيه/سهم',1,38),
        ('EFIH.CA','EFG القابضة','EFG Holding','Stock','جنيه/سهم',1,39),
        ('FWRY.CA','فوري للتكنولوجيا','Fawry Banking & Technology','Stock','جنيه/سهم',1,40),
        ('MNTC.CA','المصرية للاتصالات الدولية','Mobinil','Stock','جنيه/سهم',1,41),
        ('CLHO.CA','سيدي كرير للبتروكيماويات','SIDPEC','Stock','جنيه/سهم',1,42),
        ('PHDC.CA','فيلادلفيا للعقارات','PHDC','Stock','جنيه/سهم',1,43),
        ('EGTS.CA','مصر للسياحة','Egypt for Tourism','Stock','جنيه/سهم',1,44),
        ('MFPC.CA','مصر للأوراق المالية','Misr Financial Products','Stock','جنيه/سهم',1,45),
        ('BINV.CA','بلتون','Beltone Financial','Stock','جنيه/سهم',1,46),
        ('OCDI.CA','أوراسكوم للانشاءات','Orascom Construction','Stock','جنيه/سهم',1,47),
        ('SKPC.CA','سيدبك','SIDPEC','Stock','جنيه/سهم',1,48),
        ('AMOC.CA','أنابيب البترول','AMOC Petroleum','Stock','جنيه/سهم',1,49),
    ]

    try:
        conn = sqlite3.connect(str(db_path))
        conn.executescript(SCHEMA)
        conn.executemany(
            "INSERT OR IGNORE INTO assets "
            "(symbol,name_ar,name_en,asset_type,unit,is_active,display_order) "
            "VALUES (?,?,?,?,?,?,?)",
            ASSETS,
        )
        conn.commit()
        count = conn.execute("SELECT COUNT(*) FROM assets").fetchone()[0]
        conn.close()
        logger.info("SQLite DB ready at %s (%d assets)", db_path.name, count)
    except Exception as exc:
        logger.error("Failed to init SQLite DB: %s", exc)


def _sqlite_execute(query, params=None, fetch=True):
    return _get_sqlite().execute_query(query, params, fetch)


# ── If MySQL was NOT reachable, override the functions defined above ───────────
if not _mysql_reachable():
    logger.info("Database backend: SQLite (MySQL not available)")

    def execute_query(query, params=None, fetch=True):  # noqa: F811
        return _sqlite_execute(query, params, fetch)

    def test_connection():  # noqa: F811
        return _get_sqlite().test_connection()

    def get_db_connection():  # noqa: F811
        return _get_sqlite().get_db_connection()
