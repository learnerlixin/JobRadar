import os

from companies import COMPANIES

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "jobs.db")
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
INDEX_PATH = os.path.join(TEMPLATES_DIR, "index.html")

HOST = "127.0.0.1"
PORT = 8686

CRAWL_INTERVAL_MINUTES = 30
CRAWL_ON_STARTUP = True

# 并发策略：
#   PARALLEL_WORKERS  同时抓取多少家公司
#   PAGE_CONCURRENCY  单个数据源内部同时请求多少页（窗口式翻页）
#   PAGE_DELAY        每批翻页之间的间隔（秒），用于轻微限速
PARALLEL_WORKERS = 16
PAGE_CONCURRENCY = 4
PAGE_DELAY = 0.1

REQUEST_TIMEOUT = 15
REQUEST_RETRIES = 2
# 每个数据源最多抓取的岗位数（各源全量翻页直到抓满或翻完）
MAX_JOBS_PER_SOURCE = 20000
PAGE_SIZE = 50

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

COMPANY_BY_KEY = {c["key"]: c for c in COMPANIES}
