"""
FinSight-AI | Portable Launcher v2.0
======================================
Run this file to start the entire FinSight-AI system automatically.

  python launcher.py          <- from terminal
  Double-click launcher.py    <- from file explorer (if .py opens with Python)
  Double-click the .bat file  <- recommended on university PCs

What happens automatically:
  1. Verifies Python packages, installs any that are missing
  2. Detects MySQL (XAMPP): if unavailable, switches to built-in SQLite
  3. Initialises SQLite database on first run (schema + seed data)
  4. Starts FastAPI backend  on http://localhost:8000
  5. Starts Next.js frontend on http://localhost:3000  (if Node.js is installed)
  6. Opens the browser automatically once both servers are ready
  7. Ctrl+C stops everything cleanly
"""

import subprocess
import sys
import os
import time
import webbrowser
import threading
import shutil
import socket
import io
import signal
from pathlib import Path

# ── Force UTF-8 so Arabic text never crashes on Windows cmd ─────────────────
if sys.platform == "win32":
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    except AttributeError:
        pass   # already wrapped (e.g. IDE consoles)

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT         = Path(__file__).resolve().parent        # project root
BACKEND_DIR  = ROOT / "backend"
FRONTEND_DIR = ROOT / "finsight-frontend"
NEXT_BUILD   = FRONTEND_DIR / ".next"
PYTHON       = sys.executable
BACKEND_PORT = 8000
FRONTEND_PORT = 3000

# ── Console helpers ──────────────────────────────────────────────────────────
os.system("")   # enable ANSI colours on Windows
def bold(s):   return f"\033[1m{s}\033[0m"
def green(s):  return f"\033[92m{s}\033[0m"
def yellow(s): return f"\033[93m{s}\033[0m"
def red(s):    return f"\033[91m{s}\033[0m"
def cyan(s):   return f"\033[96m{s}\033[0m"
def dim(s):    return f"\033[2m{s}\033[0m"

def banner():
    print(cyan("""
+==============================================================+
|      FinSight-AI  |  منصة تحليل السوق المصري                |
|              مشروع التخرج  -  2026                          |
+==============================================================+
"""))

def step(msg):  print(f"\n{bold(cyan('►'))} {msg}")
def ok(msg):    print(f"  {green('✓')} {msg}")
def warn(msg):  print(f"  {yellow('⚠')} {msg}")
def err(msg):   print(f"  {red('✗')} {msg}")
def info(msg):  print(f"  {dim(msg)}")

# ── Keep track of child processes so we can kill them on exit ────────────────
_child_procs: list[subprocess.Popen] = []

def _cleanup(*_):
    print(f"\n\n{yellow('جاري الإيقاف...')}")
    for p in _child_procs:
        try:
            p.terminate()
        except Exception:
            pass
    time.sleep(1)
    for p in _child_procs:
        try:
            p.kill()
        except Exception:
            pass
    print(green("تم إيقاف FinSight-AI. مع السلامة! 👋"))
    sys.exit(0)

signal.signal(signal.SIGINT,  _cleanup)
signal.signal(signal.SIGTERM, _cleanup)


# ─────────────────────────────────────────────────────────────────────────────
# 1. PACKAGE INSTALLER
# ─────────────────────────────────────────────────────────────────────────────
REQUIRED = {
    "fastapi":      "fastapi",
    "uvicorn":      "uvicorn[standard]",
    "bcrypt":       "bcrypt",
    "pydantic":     "pydantic",
    "yfinance":     "yfinance",
    "requests":     "requests",
    "pandas":       "pandas",
    "apscheduler":  "apscheduler",
    "feedparser":   "feedparser",
    "jose":         "python-jose",
    "passlib":      "passlib",
    "mysql":        "mysql-connector-python",
}

def ensure_packages():
    step("التحقق من المكتبات...")
    import importlib
    missing_installs = []
    for import_name, install_name in REQUIRED.items():
        try:
            importlib.import_module(import_name.replace("-", "_"))
        except ImportError:
            missing_installs.append(install_name)

    if not missing_installs:
        ok(f"جميع المكتبات جاهزة ({len(REQUIRED)} مكتبة)")
        return

    warn(f"تثبيت {len(missing_installs)} مكتبة ناقصة...")
    req = BACKEND_DIR / "requirements.txt"
    cmd = [PYTHON, "-m", "pip", "install", "--quiet"]
    cmd += ["-r", str(req)] if req.exists() else missing_installs
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        ok("تم تثبيت المكتبات بنجاح")
    except subprocess.CalledProcessError as e:
        warn(f"فشل جزئي في التثبيت — سنكمل على أي حال: {e.stderr[-100:]!r}")


# ─────────────────────────────────────────────────────────────────────────────
# 2. DATABASE AUTO-DETECT & SQLITE INIT
# ─────────────────────────────────────────────────────────────────────────────
def _port_open(host, port, timeout=1.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


SQLITE_SCHEMA = """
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

SQLITE_SEED = """
INSERT OR IGNORE INTO assets
    (symbol,name_ar,name_en,asset_type,unit,is_active,display_order) VALUES
('GOLD_24K','ذهب عيار 24','Gold 24K','Gold','جنيه/جرام',1,1),
('GOLD_21K','ذهب عيار 21','Gold 21K','Gold','جنيه/جرام',1,2),
('GOLD_18K','ذهب عيار 18','Gold 18K','Gold','جنيه/جرام',1,3),
('GOLD_14K','ذهب عيار 14','Gold 14K','Gold','جنيه/جرام',1,4),
('GOLD_POUND','الجنيه الذهب','Gold Pound','Gold','جنيه مصري',1,5),
('GOLD_OUNCE','أوقية الذهب','Gold Ounce','Gold','دولار/أوقية',1,6),
('USD_EGP','الدولار الأمريكي','US Dollar','Currency','جنيه/دولار',1,10),
('EUR_EGP','اليورو','Euro','Currency','جنيه/يورو',1,11),
('GBP_EGP','الجنيه الإسترليني','British Pound','Currency','جنيه/إسترليني',1,12),
('SAR_EGP','الريال السعودي','Saudi Riyal','Currency','جنيه/ريال',1,13),
('AED_EGP','الدرهم الإماراتي','UAE Dirham','Currency','جنيه/درهم',1,14),
('KWD_EGP','الدينار الكويتي','Kuwaiti Dinar','Currency','جنيه/دينار',1,15),
('JPY_EGP','الين الياباني','Japanese Yen','Currency','جنيه/100 ين',1,16),
('CHF_EGP','الفرنك السويسري','Swiss Franc','Currency','جنيه/فرنك',1,17),
('CAD_EGP','الدولار الكندي','Canadian Dollar','Currency','جنيه/دولار كندي',1,18),
('TRY_EGP','الليرة التركية','Turkish Lira','Currency','جنيه/ليرة',1,19),
('QAR_EGP','الريال القطري','Qatari Riyal','Currency','جنيه/ريال',1,20),
('BHD_EGP','الدينار البحريني','Bahraini Dinar','Currency','جنيه/دينار',1,21),
('OMR_EGP','الريال العُماني','Omani Rial','Currency','جنيه/ريال',1,22),
('JOD_EGP','الدينار الأردني','Jordanian Dinar','Currency','جنيه/دينار',1,23),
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
('AMOC.CA','أنابيب البترول','AMOC Petroleum','Stock','جنيه/سهم',1,49);

INSERT OR IGNORE INTO users (full_name,email,password_hash,phone,role) VALUES
('مدير النظام','admin@finsight-ai.com',
 '$2b$12$PbhSj0JKFakeHashDemo0000000000000000000000000000000000',
 '01000000000','admin');
"""


def init_sqlite():
    import sqlite3
    db_path = BACKEND_DIR / "finsight.db"
    is_new = not db_path.exists()
    conn = sqlite3.connect(str(db_path))
    conn.executescript(SQLITE_SCHEMA)
    conn.executescript(SQLITE_SEED)
    conn.commit()
    conn.close()
    if is_new:
        ok(f"تم إنشاء قاعدة بيانات SQLite: {db_path.name}")
    else:
        ok(f"قاعدة بيانات SQLite جاهزة: {db_path.name}")


def setup_database():
    step("الكشف عن قاعدة البيانات...")
    if _port_open("127.0.0.1", 3306):
        ok("MySQL متاح ← سيتم استخدام قاعدة البيانات الكاملة")
        return False   # use_sqlite=False

    warn("MySQL غير متاح ← تشغيل تلقائي على SQLite (مدمجة في Python)")
    init_sqlite()

    # Monkey-patch 'database' module so FastAPI uses SQLite transparently
    import importlib.util as _ilu
    spec = _ilu.spec_from_file_location("database", BACKEND_DIR / "database_sqlite.py")
    mod  = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sys.modules["database"] = mod
    return True   # use_sqlite=True


# ─────────────────────────────────────────────────────────────────────────────
# 3. FRONTEND CHECK & BUILD
# ─────────────────────────────────────────────────────────────────────────────
def find_npm():
    for cmd in ("npm", "npm.cmd", "npm.ps1"):
        path = shutil.which(cmd)
        if path:
            return path
    return None


def find_node():
    return shutil.which("node") or shutil.which("node.exe")


def ensure_frontend_built():
    step("التحقق من الواجهة الأمامية (Next.js)...")
    if NEXT_BUILD.exists() and any(NEXT_BUILD.iterdir()):
        ok("الواجهة مبنية مسبقًا ✓")
        return

    npm = find_npm()
    if not npm:
        warn("npm غير موجود — لن يتم تشغيل الواجهة الأمامية")
        return

    warn("الواجهة غير مبنية — جاري البناء (قد يستغرق دقيقتين)...")
    result = subprocess.run(
        [npm, "run", "build"],
        cwd=str(FRONTEND_DIR),
        capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    if result.returncode == 0:
        ok("تم بناء الواجهة الأمامية بنجاح")
    else:
        warn("فشل بناء الواجهة — سيستمر الخادم الخلفي فقط")
        info(result.stderr[-300:])


# ─────────────────────────────────────────────────────────────────────────────
# 4. START PROCESSES
# ─────────────────────────────────────────────────────────────────────────────
def start_backend(use_sqlite: bool) -> subprocess.Popen:
    """Launch FastAPI/uvicorn as a subprocess."""
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    # Signal to main.py that SQLite is being used
    if use_sqlite:
        env["FINSIGHT_USE_SQLITE"] = "1"

    proc = subprocess.Popen(
        [PYTHON, "-m", "uvicorn", "main:app",
         "--host", "0.0.0.0",
         "--port", str(BACKEND_PORT),
         "--log-level", "warning"],
        cwd=str(BACKEND_DIR),
        env=env,
    )
    _child_procs.append(proc)
    return proc


def start_frontend(use_network: bool = False) -> subprocess.Popen | None:
    """Launch Next.js production server as a subprocess."""
    if not find_node():
        warn("Node.js غير مثبت — الواجهة الأمامية لن تعمل")
        warn("قم بتحميل Node.js من: https://nodejs.org")
        return None

    if not (NEXT_BUILD.exists() and any(NEXT_BUILD.iterdir())):
        warn("الواجهة غير مبنية — سيعمل الخادم الخلفي فقط")
        return None

    npm = find_npm()
    if not npm:
        return None

    cmd = [npm, "run", "start", "--", "--port", str(FRONTEND_PORT)]
    if use_network:
        cmd.extend(["-H", "0.0.0.0"])

    proc = subprocess.Popen(
        cmd,
        cwd=str(FRONTEND_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    _child_procs.append(proc)
    return proc


def wait_for_port(port: int, timeout: int = 40) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if _port_open("127.0.0.1", port):
            return True
        time.sleep(0.5)
    return False


def fetch_market_data_background(use_sqlite: bool):
    """Pull live prices silently after the server is up."""
    def _run():
        # Wait for backend to be ready
        if not wait_for_port(BACKEND_PORT, timeout=20):
            return
        time.sleep(2)
        try:
            sys.path.insert(0, str(BACKEND_DIR))
            if use_sqlite:
                import importlib.util as _ilu
                spec = _ilu.spec_from_file_location("database", BACKEND_DIR / "database_sqlite.py")
                mod  = _ilu.module_from_spec(spec)
                spec.loader.exec_module(mod)
                sys.modules["database"] = mod

            from services.price_service import update_all_prices
            saved = update_all_prices()
            print(f"\n  {green('✓')} بيانات السوق الحية: {saved} سجل جديد")
        except Exception as exc:
            # Never crash the demo over a network failure
            print(f"\n  {yellow('⚠')} لم تُجلب البيانات الآن (ربما لا يوجد إنترنت): {exc}")
    threading.Thread(target=_run, daemon=True).start()


def open_browser_async(url: str, wait_port: int):
    def _open():
        if wait_for_port(wait_port, timeout=40):
            time.sleep(0.8)
            webbrowser.open(url)
            print(f"\n  {green('✓')} تم فتح المتصفح: {bold(url)}")
        else:
            print(f"\n  {yellow('⚠')} افتح المتصفح يدويًا على: {bold(url)}")
    threading.Thread(target=_open, daemon=True).start()


def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    use_network = "--network" in sys.argv
    banner()

    # 1. Packages
    ensure_packages()

    # 2. Database
    sys.path.insert(0, str(BACKEND_DIR))
    use_sqlite = setup_database()

    # 3. Frontend build check
    ensure_frontend_built()

    # 4. Start servers
    step("تشغيل الخوادم...")
    backend_proc  = start_backend(use_sqlite)
    frontend_proc = start_frontend(use_network)

    has_frontend = frontend_proc is not None
    browser_port = FRONTEND_PORT if has_frontend else BACKEND_PORT
    
    local_url = f"http://localhost:{browser_port}"
    network_url = f"http://{get_local_ip()}:{browser_port}" if use_network else None

    # 5. Background market data fetch
    fetch_market_data_background(use_sqlite)

    # 6. Open browser when ready
    open_browser_async(local_url, browser_port)

    # 7. Print status
    print(f"\n{green('=' * 62)}")
    print(f"  {bold('FinSight-AI يعمل الآن ✓')}")
    print(f"  {cyan('الواجهة (محلي):')}  {local_url}")
    if network_url:
        print(f"  {cyan('الواجهة (شبكة):')}  {network_url}  <- (افتح هذا الرابط من هاتفك)")
    print(f"  {cyan('API:')}             http://localhost:{BACKEND_PORT}/docs")
    if not has_frontend:
        print(f"  {yellow('ملاحظة: Node.js غير موجود — افتح http://localhost:{BACKEND_PORT}')}")
    print(f"\n  اضغط {bold('Ctrl+C')} لإيقاف كل شيء")
    print(f"{green('=' * 62)}\n")

    # 8. Keep alive — wait for either process to die
    try:
        while True:
            if backend_proc.poll() is not None:
                print(f"\n{red('الخادم الخلفي توقف فجأة!')}")
                break
            if has_frontend and frontend_proc.poll() is not None:
                print(f"\n{yellow('خادم الواجهة توقف — الخادم الخلفي لا يزال يعمل')}")
                has_frontend = False
            time.sleep(2)
    except KeyboardInterrupt:
        pass
    finally:
        _cleanup()


if __name__ == "__main__":
    # Support --init-db-only flag for the setup script
    if "--init-db-only" in sys.argv:
        print(cyan("FinSight-AI | تجهيز قاعدة البيانات فقط..."))
        sys.path.insert(0, str(BACKEND_DIR))
        setup_database()
        print(green("تم تجهيز قاعدة البيانات بنجاح!"))
        sys.exit(0)
    main()
