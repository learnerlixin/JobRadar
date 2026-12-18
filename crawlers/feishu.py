import re
import time

from crawlers.base import BaseCrawler
from models import JobItem
from utils import extract_edu, extract_exp, normalize_time, strip_html


class FeishuCrawler(BaseCrawler):
    """飞书招聘 SaaS 门户（*.jobs.feishu.cn）：
    1) GET 站点首页；2) POST /api/v1/csrf/token 换 X-CSRF-Token；
    3) POST /api/v1/search/job/posts（limit/offset 翻页，单页上限 100）。"""

    PAGE_SIZE_CAP = 100
    PREFERRED_PAGE_SIZE = 100

    def __init__(self, params: dict | None = None):
        super().__init__(params)
        self.base = self.params.get("base", "").rstrip("/")
        if not self.base:
            raise RuntimeError("feishu 爬虫需要在 params 中配置 base")
        self._token: str | None = None
        self._token_at = 0.0

    def _load_token(self):
        # token 简单缓存，10 分钟后强制刷新
        if self._token and time.time() - self._token_at < 600:
            return
        self.get(self.base + "/", headers={"Referer": self.base + "/"})
        resp = self.post(self.base + "/api/v1/csrf/token", json={},
                         headers={"Origin": self.base, "Referer": self.base + "/"})
        token = (resp.json().get("data") or {}).get("token") or ""
        if not token:
            raise RuntimeError(f"飞书 csrf token 获取失败：{self.base}")
        self._token = token
        self._token_at = time.time()

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        self._load_token()
        resp = self.post(
            self.base + "/api/v1/search/job/posts",
            json={"keyword": "", "limit": page_size, "offset": (page - 1) * page_size},
            headers={"X-CSRF-Token": self._token, "Origin": self.base,
                     "Referer": self.base + "/"},
        )
        payload = resp.json()
        if payload.get("code") not in (0, None):
            self._token = None
            raise RuntimeError(f"飞书接口错误：code={payload.get('code')} msg={payload.get('message')}")
        data = payload.get("data") or {}
        posts = data.get("job_post_list") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("id") or "")
            if not jid:
                continue
            cities = [c.get("name") for c in (p.get("city_list") or [])
                      if isinstance(c, dict) and c.get("name")]
            cat = p.get("job_category") or {}
            category = ""
            if isinstance(cat, dict):
                leaf = cat.get("i18n_name") or cat.get("name") or ""
                parent = ((cat.get("parent") or {}).get("i18n_name")
                          or (cat.get("parent") or {}).get("name") or "")
                category = f"{parent}/{leaf}" if parent and leaf else (leaf or parent)
            desc = strip_html(p.get("description") or "")
            req = strip_html(p.get("requirement") or "")
            rt = p.get("recruit_type") or {}
            rt_name = ""
            if isinstance(rt, dict):
                rt_name = ((rt.get("parent") or {}).get("name") or rt.get("name") or "")
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("title") or "",
                city=",".join(dict.fromkeys(cities)),
                recruit_type=rt_name,
                category=category,
                department="",
                education=extract_edu(desc, req),
                experience=extract_exp(desc, req),
                description=desc,
                requirement=req,
                url=f"{self.base}/position/detail/{jid}",
                publish_time=normalize_time(p.get("publish_time")),
            ))
        return items
