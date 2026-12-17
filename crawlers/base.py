import time
from abc import ABC, abstractmethod

import requests

from config import DEFAULT_HEADERS, REQUEST_RETRIES, REQUEST_TIMEOUT
from models import JobItem


class BaseCrawler(ABC):
    name = ""
    company = ""
    # 服务端单页条数硬上限（0 表示无限制）；接口每页最多返回 PAGE_SIZE_CAP 条
    PAGE_SIZE_CAP = 0

    def __init__(self, params: dict | None = None):
        self.params = params or {}
        self.session = requests.Session()
        self.session.headers.update(DEFAULT_HEADERS)
        self.session.trust_env = False

    @abstractmethod
    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        ...

    def fetch_jobs(self, max_jobs: int, page_size: int) -> list[JobItem]:
        """从第 1 页开始持续翻页，直到抓满 max_jobs、出现短页（末页）或空页。"""
        items: list[JobItem] = []
        page = 1
        while len(items) < max_jobs:
            ps = min(page_size, self.PAGE_SIZE_CAP) if self.PAGE_SIZE_CAP else page_size
            batch = self.fetch_page(page, ps)
            if not batch:
                break
            items.extend(batch)
            if len(batch) < ps:
                break
            page += 1
            time.sleep(0.6)
        return items[:max_jobs]

    def get(self, url: str, **kw) -> requests.Response:
        return self._request("GET", url, **kw)

    def post(self, url: str, **kw) -> requests.Response:
        return self._request("POST", url, **kw)

    def _request(self, method: str, url: str, **kw) -> requests.Response:
        kw.setdefault("timeout", REQUEST_TIMEOUT)
        last_exc: Exception | None = None
        for attempt in range(REQUEST_RETRIES + 1):
            try:
                resp = self.session.request(method, url, **kw)
                resp.raise_for_status()
                return resp
            except Exception as e:
                last_exc = e
                time.sleep(1 + attempt)
        raise last_exc
