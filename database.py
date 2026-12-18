import os
import sqlite3
import threading

from companies import GROUP_ORDER
from config import COMPANIES, DATA_DIR, DB_PATH
from models import JobItem, now_str
from utils import classify_recruit_type, normalize_category, normalize_city

_local = threading.local()
_write_lock = threading.Lock()
_GROUP_BY_NAME = {c["name"]: c.get("group", "其他") for c in COMPANIES}
_SIZE_BY_NAME = {c["name"]: c.get("size", 1000) for c in COMPANIES}

_SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    source TEXT NOT NULL,
    job_id TEXT NOT NULL,
    company TEXT NOT NULL,
    title TEXT NOT NULL,
    city TEXT DEFAULT '',
    recruit_type TEXT DEFAULT '社招',
    category TEXT DEFAULT '',
    department TEXT DEFAULT '',
    education TEXT DEFAULT '',
    experience TEXT DEFAULT '',
    description TEXT DEFAULT '',
    requirement TEXT DEFAULT '',
    url TEXT DEFAULT '',
    publish_time TEXT DEFAULT '',
    first_seen TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    PRIMARY KEY (source, job_id)
);
CREATE INDEX IF NOT EXISTS idx_jobs_publish ON jobs(publish_time DESC);
CREATE INDEX IF NOT EXISTS idx_jobs_company ON jobs(company);
CREATE INDEX IF NOT EXISTS idx_jobs_first_seen ON jobs(first_seen DESC);
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS source_status (
    source TEXT PRIMARY KEY,
    company TEXT NOT NULL,
    ok INTEGER DEFAULT 0,
    message TEXT DEFAULT '',
    new_jobs INTEGER DEFAULT 0,
    total_jobs INTEGER DEFAULT 0,
    last_run TEXT DEFAULT ''
);
"""


def get_conn() -> sqlite3.Connection:
    conn = getattr(_local, "conn", None)
    if conn is None:
        os.makedirs(DATA_DIR, exist_ok=True)
        conn = sqlite3.connect(DB_PATH, timeout=30)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=30000")
        _local.conn = conn
    return conn


def init_db() -> None:
    with _write_lock:
        get_conn().executescript(_SCHEMA)
        # 旧库增量迁移：补充 education/experience 列
        conn = get_conn()
        cols = {r["name"] for r in conn.execute("PRAGMA table_info(jobs)")}
        for col in ("education", "experience"):
            if col not in cols:
                conn.execute(f"ALTER TABLE jobs ADD COLUMN {col} TEXT DEFAULT ''")
        if "recruit_type" not in cols:
            conn.execute("ALTER TABLE jobs ADD COLUMN recruit_type TEXT DEFAULT '社招'")
            # 旧库没有类型字段，先按标题粗分，后续抓取会用平台字段覆盖
            conn.execute("""UPDATE jobs SET recruit_type = CASE
                WHEN title LIKE '%实习%' THEN '实习'
                WHEN title LIKE '%校招%' OR title LIKE '%校园%' OR title LIKE '%应届%'
                     OR title LIKE '%管培生%' THEN '校招'
                ELSE '社招' END""")
        conn.commit()
        # 清理已禁用/已移除数据源的状态残留，避免前端误展示“抓取失败”
        enabled = [c["key"] for c in COMPANIES if c.get("enabled", True)]
        if enabled:
            marks = ",".join("?" * len(enabled))
            conn.execute(f"DELETE FROM source_status WHERE source NOT IN ({marks})", enabled)
            conn.commit()


def upsert_jobs(items: list[JobItem], prune: bool = True) -> tuple[int, int]:
    """批量 upsert 单个数据源的岗位，并清理本轮已下架的岗位。

    采用一条 INSERT ... ON CONFLICT DO UPDATE + executemany，避免逐行
    SELECT/UPDATE 的 N+1 查询；一次事务内完成写入与下架清理。
    """
    if not items:
        return 0, 0
    source = items[0].source
    rows = []
    for item in items:
        item.city = normalize_city(item.city)
        item.recruit_type = classify_recruit_type(
            item.recruit_type, item.title, item.category)
        item.category = normalize_category(item.category, item.title)
        rows.append((item.source, item.job_id, item.company, item.title, item.city,
                     item.recruit_type, item.category, item.department, item.education, item.experience,
                     item.description, item.requirement, item.url, item.publish_time,
                     item.fetched_at, item.fetched_at))
    ids = {item.job_id for item in items}
    with _write_lock:
        conn = get_conn()
        cur = conn.cursor()
        existing = {r[0] for r in cur.execute(
            "SELECT job_id FROM jobs WHERE source=?", (source,))}
        cur.executemany(
            """INSERT INTO jobs (source, job_id, company, title, city, recruit_type, category,
               department, education, experience, description, requirement, url, publish_time,
               first_seen, fetched_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(source, job_id) DO UPDATE SET
                 company=excluded.company, title=excluded.title, city=excluded.city,
                 recruit_type=excluded.recruit_type,
                 category=excluded.category, department=excluded.department,
                 education=excluded.education, experience=excluded.experience,
                 description=excluded.description, requirement=excluded.requirement,
                 url=excluded.url, publish_time=excluded.publish_time,
                 fetched_at=excluded.fetched_at""",
            rows,
        )
        stale = (existing - ids) if prune else set()
        if stale:
            cur.executemany("DELETE FROM jobs WHERE source=? AND job_id=?",
                            [(source, jid) for jid in stale])
        conn.commit()
        total = cur.execute("SELECT COUNT(*) FROM jobs WHERE source=?", (source,)).fetchone()[0]
    return len(ids - existing), total


def get_meta(key: str, default: str = "") -> str:
    row = get_conn().execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
    return row["value"] if row else default


def set_meta(key: str, value: str) -> None:
    with _write_lock:
        conn = get_conn()
        conn.execute(
            "INSERT INTO meta (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, value),
        )
        conn.commit()


def update_source_status(source: str, company: str, ok: bool, message: str = "",
                         new_jobs: int = 0, total_jobs: int | None = None) -> None:
    with _write_lock:
        conn = get_conn()
        row = conn.execute(
            "SELECT total_jobs FROM source_status WHERE source=?", (source,)
        ).fetchone()
        if total_jobs is None:
            total_jobs = row["total_jobs"] if row else conn.execute(
                "SELECT COUNT(*) FROM jobs WHERE source=?", (source,)
            ).fetchone()[0]
        conn.execute(
            """INSERT INTO source_status (source, company, ok, message, new_jobs, total_jobs, last_run)
               VALUES (?,?,?,?,?,?,?)
               ON CONFLICT(source) DO UPDATE SET company=excluded.company, ok=excluded.ok,
                 message=excluded.message, new_jobs=excluded.new_jobs,
                 total_jobs=excluded.total_jobs, last_run=excluded.last_run""",
            (source, company, 1 if ok else 0, message, new_jobs, total_jobs, now_str()),
        )
        conn.commit()


def query_jobs(keyword: str = "", company: str = "", city: str = "", category: str = "",
               order: str = "publish", page: int = 1,
               page_size: int = 20) -> tuple[list[dict], int]:
    where, params = [], []
    if keyword:
        like = f"%{keyword}%"
        where.append("(title LIKE ? OR description LIKE ? OR requirement LIKE ? OR category LIKE ? OR department LIKE ? OR company LIKE ?)")
        params.extend([like] * 6)
    if company:
        where.append("company = ?")
        params.append(company)
    if city:
        where.append("city LIKE ?")
        params.append(f"%{city}%")
    if category:
        where.append("category = ?")
        params.append(category)
    clause = (" WHERE " + " AND ".join(where)) if where else ""
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM jobs" + clause, params).fetchone()[0]
    order_clause = "publish_time DESC, first_seen DESC" if order == "publish" else "first_seen DESC, publish_time DESC"
    rows = conn.execute(
        f"SELECT * FROM jobs{clause} ORDER BY {order_clause} LIMIT ? OFFSET ?",
        params + [page_size, (page - 1) * page_size],
    ).fetchall()
    return [dict(r) for r in rows], total


def _facet_where(keyword: str = "", company: str = "", city: str = "",
                 category: str = "", exclude: str = "") -> tuple[str, list]:
    where, params = [], []
    if keyword:
        like = f"%{keyword}%"
        where.append("(title LIKE ? OR description LIKE ? OR requirement LIKE ? "
                     "OR category LIKE ? OR department LIKE ? OR company LIKE ?)")
        params.extend([like] * 6)
    if company and exclude != "company":
        where.append("company = ?")
        params.append(company)
    if city and exclude != "city":
        where.append("city LIKE ?")
        params.append(f"%{city}%")
    if category and exclude != "category":
        where.append("category = ?")
        params.append(category)
    clause = (" WHERE " + " AND ".join(where)) if where else ""
    return clause, params


def get_facets(keyword: str = "", company: str = "", city: str = "",
               category: str = "") -> dict:
    conn = get_conn()

    clause, params = _facet_where(keyword, company, city, category, exclude="company")
    companies = []
    for r in conn.execute(
            "SELECT company AS name, COUNT(*) AS count FROM jobs" + clause +
            " GROUP BY company ORDER BY count DESC", params):
        row = dict(r)
        row["group"] = _GROUP_BY_NAME.get(row["name"], "其他")
        row["size"] = _SIZE_BY_NAME.get(row["name"], 1000)
        companies.append(row)

    clause, params = _facet_where(keyword, company, city, category, exclude="city")
    city_counter: dict[str, int] = {}
    for (value,) in conn.execute("SELECT city FROM jobs" + clause, params):
        for part in str(value or "").split(","):
            part = part.strip()
            if part:
                city_counter[part] = city_counter.get(part, 0) + 1
    cities = sorted(({"name": k, "count": v} for k, v in city_counter.items()),
                    key=lambda x: -x["count"])

    clause, params = _facet_where(keyword, company, city, category, exclude="category")
    categories = [dict(r) for r in conn.execute(
        "SELECT category AS name, COUNT(*) AS count FROM jobs" + clause +
        " AND category != '' GROUP BY category ORDER BY count DESC LIMIT 80"
        if clause else
        "SELECT category AS name, COUNT(*) AS count FROM jobs "
        "WHERE category != '' GROUP BY category ORDER BY count DESC LIMIT 80", params)]
    return {"companies": companies, "cities": cities, "categories": categories,
            "groups": GROUP_ORDER}


def get_stats() -> dict:
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
    sources = []
    for r in conn.execute("SELECT * FROM source_status ORDER BY company"):
        row = dict(r)
        row["size"] = _SIZE_BY_NAME.get(row["company"], 1000)
        sources.append(row)
    last_update = ""
    for s in sources:
        if s.get("last_run") and s["last_run"] > last_update:
            last_update = s["last_run"]
    return {"total": total, "last_update": last_update, "sources": sources}
