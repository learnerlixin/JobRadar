import threading
import time

from config import INCREMENTAL_MAX_JOBS, PROXY_URL, USE_SYSTEM_PROXY
from crawlers.base import BaseCrawler
from models import JobItem
from utils import extract_edu, extract_exp, normalize_time, pick_names, strip_html

try:
    from curl_cffi import requests as curl_requests
except ImportError:
    curl_requests = None


class BytedanceCrawler(BaseCrawler):
    """字节跳动招聘站：网关按 TLS 指纹拦截，必须用 curl_cffi 模拟 Chrome 指纹。"""

    API = "https://jobs.bytedance.com/api/v1/search/job/posts"
    PAGE_SIZE_CAP = 100
    PREFERRED_PAGE_SIZE = 100
    PARALLEL_PAGES = 6

    def __init__(self, params: dict | None = None) -> None:
        super().__init__(params)
        self._local = threading.local()
        self._category_filter: list[str] = []
        self._seen_categories: set[str] = set()
        self._cat_lock = threading.Lock()

    def _session(self):
        sess = getattr(self._local, "session", None)
        if sess is None:
            sess = curl_requests.Session(impersonate="chrome124")
            sess.trust_env = bool(USE_SYSTEM_PROXY or PROXY_URL)
            sess.proxies = ({"http": PROXY_URL, "https": PROXY_URL}
                            if PROXY_URL else {})
            self._local.session = sess
        return sess

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        if curl_requests is None:
            raise RuntimeError("缺少 curl_cffi 依赖（pip install curl_cffi），无法抓取字节招聘站")
        body = {
            "keyword": "", "limit": page_size, "offset": (page - 1) * page_size,
            "job_category_id_list": list(self._category_filter),
            "tag_id_list": [], "location_code_list": [],
            "subject_id_list": [], "recruitment_id_list": [], "portal_type": 2,
            "job_function_id_list": [], "storefront_id_list": [], "job_post_id_list": [],
        }
        last_exc: Exception | None = None
        data = None
        for attempt in range(4):
            try:
                resp = self._session().post(
                    self.API, json=body, timeout=25,
                    headers={"Referer": "https://jobs.bytedance.com/experienced/positions"},
                )
                data = resp.json().get("data") or {}
                break
            except Exception as e:
                last_exc = e
                time.sleep(0.4 * (attempt + 1))
        if data is None:
            raise last_exc or RuntimeError("字节接口请求失败")
        posts = data.get("job_post_list") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("id") or "")
            if not jid:
                continue
            cat = p.get("job_category")
            if isinstance(cat, dict) and cat.get("id"):
                # 只按一级职类切分，父类查询会包含子类，避免大量重复
                parent = cat.get("parent") or {}
                cid = parent.get("id") or cat.get("id")
                with self._cat_lock:
                    self._seen_categories.add(str(cid))
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("title") or "",
                city=pick_names(p.get("city_list") or p.get("city_info")),
                recruit_type=((p.get("recruit_type") or {}).get("parent") or {}).get("name") or "",
                category=cat.get("name") or "" if isinstance(cat, dict) else str(cat or ""),
                department=pick_names(p.get("department_info")),
                education=extract_edu(p.get("requirement"), p.get("description")),
                experience=extract_exp(p.get("requirement"), p.get("description")),
                description=strip_html(p.get("description")),
                requirement=strip_html(p.get("requirement")),
                url=f"https://jobs.bytedance.com/experienced/position/{jid}/detail",
                publish_time=normalize_time(p.get("publish_time")),
            ))
        return items

    def fetch_jobs(self, max_jobs: int, page_size: int) -> list[JobItem]:
        """默认查询最多只返回 10000 条；全量时按职类再切分，突破接口上限。"""
        if max_jobs <= INCREMENTAL_MAX_JOBS:
            return super().fetch_jobs(max_jobs, page_size)

        self._category_filter = []
        base = super().fetch_jobs(max_jobs, page_size)
        merged: dict[str, JobItem] = {item.job_id: item for item in base}
        pending = set(self._seen_categories)
        done: set[str] = set()
        while pending and len(merged) < max_jobs:
            cid = pending.pop()
            if cid in done:
                continue
            done.add(cid)
            self._category_filter = [cid]
            try:
                part = super().fetch_jobs(max_jobs, page_size)
            except Exception:
                continue
            for item in part:
                merged.setdefault(item.job_id, item)
            pending |= (self._seen_categories - done)
        self._category_filter = []
        return list(merged.values())[:max_jobs]
