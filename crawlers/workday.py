import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

from crawlers.base import BaseCrawler
from models import JobItem
from utils import extract_edu, extract_exp, normalize_city, strip_html


class WorkdayCrawler(BaseCrawler):
    """Workday CXS 招聘门户（英伟达等）：
    1) POST /wday/cxs/{tenant}/{site}/jobs 拿列表（limit/offset，单页上限 20）；
    2) GET  /wday/cxs/{tenant}/{site}{externalPath} 拿详情（职责描述/要求）。"""

    USE_PROXY = True
    PAGE_SIZE_CAP = 20
    # 详情需要逐条请求；多个 Workday 源会并行跑，页内再并发太高会拖垮连接
    PARALLEL_PAGES = 1

    def __init__(self, params: dict | None = None):
        super().__init__(params)
        self.host = self.params.get("host", "")
        self.tenant = self.params.get("tenant", "")
        self.site = self.params.get("site", "")
        self.search_text = self.params.get("search_text", "")
        self.locale = self.params.get("locale", "en-US")
        if not (self.host and self.tenant and self.site):
            raise RuntimeError("workday 爬虫需要在 params 中配置 host/tenant/site")
        self.base = "https://" + self.host
        self.api = f"{self.base}/wday/cxs/{self.tenant}/{self.site}"
        self.page_url = f"{self.base}/{self.locale}/{self.site}"

    def _parse_posted(self, text) -> str:
        """Workday 的 postedOn 是相对文案（Posted 3 Days Ago / Posted Today），换算成日期。"""
        if not text:
            return ""
        s = str(text).strip()
        if re.search(r"Today|Hour", s, re.I):
            return datetime.now().strftime("%Y-%m-%d")
        m = re.search(r"(\d+)", s)
        if m:
            days = min(int(m.group(1)), 365)
            return (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        return ""

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        resp = self.post(
            self.api + "/jobs",
            json={"appliedFacets": {}, "limit": page_size,
                  "offset": (page - 1) * page_size, "searchText": self.search_text},
            headers={"Accept": "application/json", "Referer": self.page_url},
        )
        payload = resp.json()
        posts = payload.get("jobPostings") or []
        tasks = [(str(p.get("externalPath") or ""), p.get("title") or "", p.get("locationsText") or "")
                 for p in posts]
        tasks = [t for t in tasks if t[0]]
        if not tasks:
            return []
        # 详情接口逐个请求，并发拉取（列表页只返回摘要，描述必须逐条取）
        with ThreadPoolExecutor(max_workers=min(6, len(tasks))) as pool:
            return list(pool.map(lambda t: self._build_item(t[0], t[1], t[2]), tasks))

    def _build_item(self, path: str, title: str, locations: str) -> JobItem:
        desc = req = posted = req_id = ""
        try:
            resp = self.get(self.api + path,
                            headers={"Accept": "application/json", "Referer": self.page_url})
            info = resp.json().get("jobPostingInfo") or {}
            desc = strip_html(info.get("jobDescription") or "")
            posted = info.get("postedOn") or ""
            req_id = str(info.get("jobReqId") or "")
        except Exception:
            pass
        jid = req_id or (path.rstrip("/").split("/")[-1])
        return JobItem(
            source=self.name, company=self.company, job_id=jid,
            title=title,
            city=normalize_city(locations.split(",")[-1]) if locations else "",
            category="",
            department="",
            education=extract_edu(desc),
            experience=extract_exp(desc),
            description=desc,
            requirement=req,
            url=self.page_url + path,
            publish_time=self._parse_posted(posted),
        )
