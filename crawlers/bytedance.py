import threading

from config import PROXY_URL, USE_SYSTEM_PROXY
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
            "job_category_id_list": [], "tag_id_list": [], "location_code_list": [],
            "subject_id_list": [], "recruitment_id_list": [], "portal_type": 2,
            "job_function_id_list": [], "storefront_id_list": [], "job_post_id_list": [],
        }
        last_exc: Exception | None = None
        data = None
        for _ in range(3):
            try:
                resp = self._session().post(
                    self.API, json=body, timeout=25,
                    headers={"Referer": "https://jobs.bytedance.com/experienced/positions"},
                )
                data = resp.json().get("data") or {}
                break
            except Exception as e:
                last_exc = e
        if data is None:
            raise last_exc or RuntimeError("字节接口请求失败")
        posts = data.get("job_post_list") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("id") or "")
            if not jid:
                continue
            cat = p.get("job_category")
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("title") or "",
                city=pick_names(p.get("city_list") or p.get("city_info")),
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
