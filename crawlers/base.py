import time
from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor

import requests
from requests.adapters import HTTPAdapter

from config import (DEFAULT_HEADERS, PAGE_CONCURRENCY, PAGE_DELAY, PROXY_URL,
                    REQUEST_RETRIES, REQUEST_TIMEOUT, USE_SYSTEM_PROXY)
from models import JobItem


class BaseCrawler(ABC):
    name = ""
    company = ""
    # 服务端单页条数硬上限（0 表示无限制）；接口每页最多返回 PAGE_SIZE_CAP 条
    PAGE_SIZE_CAP = 0
    # 该源期望的每页条数（0 表示沿用全局 PAGE_SIZE）
    PREFERRED_PAGE_SIZE = 0
    # 单源并发翻页窗口；0 表示使用 config.PAGE_CONCURRENCY
    PARALLEL_PAGES = 0
    # 海外站点是否允许走系统代理（国内站点默认直连，避免代理软件干扰）
    USE_PROXY = False

    def __init__(self, params: dict | None = None):
        self.params = params or {}
        self.session = requests.Session()
        self.session.headers.update(DEFAULT_HEADERS)
        follow_proxy = bool(USE_SYSTEM_PROXY or self.USE_PROXY or PROXY_URL)
        self.session.trust_env = follow_proxy
        self.session.proxies = ({"http": PROXY_URL, "https": PROXY_URL}
                                if PROXY_URL else {})
        # 翻页与详情都可能并发，放宽连接池避免反复重建连接
        adapter = HTTPAdapter(pool_connections=64, pool_maxsize=128, max_retries=0)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    @abstractmethod
    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        ...

    def _page_size(self, page_size: int) -> int:
        ps = self.PREFERRED_PAGE_SIZE or page_size
        return min(ps, self.PAGE_SIZE_CAP) if self.PAGE_SIZE_CAP else ps

    def fetch_jobs(self, max_jobs: int, page_size: int) -> list[JobItem]:
        """持续翻页，直到抓满 max_jobs、出现短页（末页）或空页。

        第 1 页串行请求（顺带完成站点 token / 配置初始化），之后按窗口
        并发拉取多页。窗口内一旦出现空页或短页即视为翻到底，避免无谓请求。
        """
        ps = self._page_size(page_size)
        first = self.fetch_page(1, ps)
        items: list[JobItem] = list(first)
        if not first or len(first) < ps:
            return items[:max_jobs]

        width = self.PARALLEL_PAGES or PAGE_CONCURRENCY
        if width <= 1:
            page = 2
            while len(items) < max_jobs:
                batch = self.fetch_page(page, ps)
                if not batch:
                    break
                items.extend(batch)
                if len(batch) < ps:
                    break
                page += 1
                time.sleep(PAGE_DELAY)
            return items[:max_jobs]

        page = 2
        with ThreadPoolExecutor(max_workers=width) as pool:
            while len(items) < max_jobs:
                batches = list(pool.map(lambda p: self.fetch_page(p, ps),
                                        range(page, page + width)))
                reached_end = False
                for batch in batches:
                    if not batch:
                        reached_end = True
                        break
                    items.extend(batch)
                    if len(batch) < ps or len(items) >= max_jobs:
                        reached_end = True
                        break
                if reached_end:
                    break
                page += width
                time.sleep(PAGE_DELAY)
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
