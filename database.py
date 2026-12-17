import os
import sqlite3
import threading

from config import COMPANIES, DATA_DIR, DB_PATH
from models import JobItem, now_str
from utils import normalize_city

_local = threading.local()
_write_lock = threading.Lock()

_SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    source TEXT NOT NULL,
    job_id TEXT NOT NULL,
    company TEXT NOT NULL,
    title TEXT NOT NULL,
    city TEXT DEFAULT '',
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
        conn.commit()
        # 清理已禁用/已移除数据源的状态残留，避免前端误展示“抓取失败”
        enabled = [c["key"] for c in COMPANIES if c.get("enabled", True)]
        if enabled:
            marks = ",".join("?" * len(enabled))
            conn.execute(f"DELETE FROM source_status WHERE source NOT IN ({marks})", enabled)
            conn.commit()


def upsert_jobs(items: list[JobItem]) -> tuple[int, int]:
    if not items:
        return 0, 0
    new_count = 0
    with _write_lock:
        conn = get_conn()
        cur = conn.cursor()
        for item in items:
            item.city = normalize_city(item.city)
            row = cur.execute(
                "SELECT 1 FROM jobs WHERE source=? AND job_id=?", (item.source, item.job_id)
            ).fetchone()
            if row:
                cur.execute(
                    """UPDATE jobs SET company=?, title=?, city=?, category=?, department=?,
                       education=?, experience=?, description=?, requirement=?, url=?,
                       publish_time=?, fetched_at=?
                       WHERE source=? AND job_id=?""",
                    (item.company, item.title, item.city, item.category, item.department,
                     item.education, item.experience, item.description, item.requirement,
                     item.url, item.publish_time, item.fetched_at, item.source, item.job_id),
                )
            else:
                cur.execute(
                    """INSERT INTO jobs (source, job_id, company, title, city, category, department,
                       education, experience, description, requirement, url, publish_time,
                       first_seen, fetched_at)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (item.source, item.job_id, item.company, item.title, item.city, item.category,
                     item.department, item.education, item.experience, item.description,
                     item.requirement, item.url, item.publish_time, item.fetched_at,
                     item.fetched_at),
                )
                new_count += 1
        conn.commit()
        # 清理本轮抓取中已消失（下架）的岗位
        ids = [item.job_id for item in items]
        stale = [r[0] for r in cur.execute(
            "SELECT job_id FROM jobs WHERE source=?", (items[0].source,)
        ).fetchall() if r[0] not in set(ids)]
        for jid in stale:
            cur.execute("DELETE FROM jobs WHERE source=? AND job_id=?",
                        (items[0].source, jid))
        if stale:
            conn.commit()
        total = cur.execute(
            "SELECT COUNT(*) FROM jobs WHERE source=?", (items[0].source,)
        ).fetchone()[0]
    return new_count, total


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
               order: str = "publish", page: int = 1, page_size: int = 20) -> tuple[list[dict], int]:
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
        where.append("category LIKE ?")
        params.append(f"%{category}%")
    clause = (" WHERE " + " AND ".join(where)) if where else ""
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM jobs" + clause, params).fetchone()[0]
    order_clause = "publish_time DESC, first_seen DESC" if order == "publish" else "first_seen DESC, publish_time DESC"
    rows = conn.execute(
        f"SELECT * FROM jobs{clause} ORDER BY {order_clause} LIMIT ? OFFSET ?",
        params + [page_size, (page - 1) * page_size],
    ).fetchall()
    return [dict(r) for r in rows], total


def get_facets() -> dict:
    conn = get_conn()
    companies = [dict(r) for r in conn.execute(
        "SELECT company AS name, COUNT(*) AS count FROM jobs GROUP BY company ORDER BY count DESC")]
    city_counter: dict[str, int] = {}
    for (city,) in conn.execute("SELECT city FROM jobs"):
        for part in str(city or "").split(","):
            part = part.strip()
            if part:
                city_counter[part] = city_counter.get(part, 0) + 1
    cities = sorted(({"name": k, "count": v} for k, v in city_counter.items()),
                    key=lambda x: -x["count"])
    categories = [dict(r) for r in conn.execute(
        "SELECT category AS name, COUNT(*) AS count FROM jobs WHERE category != '' GROUP BY category ORDER BY count DESC LIMIT 80")]
    return {"companies": companies, "cities": cities, "categories": categories}


def get_stats() -> dict:
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
    sources = [dict(r) for r in conn.execute("SELECT * FROM source_status ORDER BY company")]
    last_update = ""
    for s in sources:
        if s.get("last_run") and s["last_run"] > last_update:
            last_update = s["last_run"]
    return {"total": total, "last_update": last_update, "sources": sources}
