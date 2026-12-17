import re

from crawlers.base import BaseCrawler
from models import JobItem
from utils import extract_edu, extract_exp, normalize_time


class AlibabaCrawler(BaseCrawler):
    """阿里巴巴集团校招/社招官网站（talent.alibaba.com）：__sysconfig 解析渠道 + XSRF 双令牌。"""

    SITE = "https://talent.alibaba.com"

    def __init__(self, params: dict | None = None):
        super().__init__(params)
        self._csrf: str | None = None
        self._channel: str | None = None

    def _load_config(self):
        if self._csrf is not None:
            return
        resp = self.get(self.SITE + "/off-campus/position-list")
        m = re.search(r"window\.__sysconfig\s*=\s*(\{.*?\})\s*[;<]", resp.text, re.S) \
            or re.search(r"__sysconfig\s*=\s*(\{.*?\});", resp.text, re.S)
        raw = m.group(1) if m else ""
        chan = None
        cm = re.search(r"channelCodeMap['\"]?\s*[:=]\s*(\{[^}]*\})", raw)
        if cm:
            mm = re.search(r"['\"]?offCampus['\"]?\s*:\s*['\"]([^'\"]+)['\"]", cm.group(1))
            if mm:
                chan = mm.group(1)
        csrf = ""
        for c in self.session.cookies:
            if c.name == "XSRF-TOKEN":
                csrf = c.value
        if not chan or not csrf:
            raise RuntimeError("阿里招聘站未能解析渠道/CSRF（页面结构可能已变化）")
        self._channel = chan
        self._csrf = csrf

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        self._load_config()
        body = {
            "batchId": "", "categories": "", "deptCodes": [], "circleCodes": [],
            "key": "", "pageIndex": page, "pageSize": page_size, "regions": "",
            "subCategories": "", "channel": self._channel, "language": "zh-cn",
        }
        resp = self.post(
            self.SITE + "/position/search?_csrf=" + self._csrf, json=body,
            headers={"X-XSRF-TOKEN": self._csrf,
                     "Referer": self.SITE + "/off-campus/position-list",
                     "Origin": self.SITE},
        )
        content = resp.json().get("content") or {}
        posts = content.get("datas") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("id") or "")
            if not jid:
                continue
            pos_url = p.get("positionUrl") or ""
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("name") or "",
                city=",".join(str(x) for x in (p.get("workLocations") or []) if x),
                category=p.get("categories") or "",
                department=p.get("deptName") or "",
                education=extract_edu(p.get("requirement"), p.get("description")),
                experience=extract_exp(p.get("requirement"), p.get("description")),
                description=p.get("description") or "",
                requirement=p.get("requirement") or "",
                url=self.SITE + pos_url if pos_url.startswith("/") else pos_url,
                publish_time=normalize_time(p.get("publishTime") or p.get("modifyTime")),
            ))
        return items
