import hashlib
import hmac
import time

from crawlers.base import BaseCrawler
from models import JobItem
from utils import extract_edu, extract_exp, normalize_time, strip_html


class KuaishouCrawler(BaseCrawler):
    """快手招聘站：开放接口 + HMAC-SHA256 请求签名（sign/signTimestamp 头）。
    接口只返回英文城市代码（workLocationsCode），由 normalize_city 统一转中文。"""

    API = "https://zhaopin.kuaishou.cn/recruit/e/api/v1/open/positions/simple"
    SIGN_KEY = "652f962a-0575-4575-98d2-f04e2291bee2"

    def _signed_get(self, query: dict):
        ts = int(time.time() * 1000)
        qs = "&".join(f"{k}={query[k]}" for k in sorted(query.keys()))
        sign = hmac.new(self.SIGN_KEY.encode(), (str(ts) + qs + self.SIGN_KEY).encode(),
                        hashlib.sha256).hexdigest()
        return self.get(
            self.API, params=query,
            headers={"sign": sign, "signTimestamp": str(ts),
                     "Referer": "https://zhaopin.kuaishou.cn/recruit/e"},
        )

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        resp = self._signed_get({"pageNum": page, "pageSize": page_size})
        result = resp.json().get("result") or {}
        posts = result.get("list") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("id") or "")
            if not jid:
                continue
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("name") or "",
                city=",".join(str(x) for x in (p.get("workLocationsCode")
                                               or p.get("workLocations") or []) if x),
                category=p.get("recruitProjectCode") or "",
                department=p.get("departmentName") or "",
                education=extract_edu(p.get("positionDemand"), p.get("description")),
                experience=extract_exp(p.get("positionDemand"), p.get("description")),
                description=strip_html(p.get("description")),
                requirement=strip_html(p.get("positionDemand")),
                url=f"https://zhaopin.kuaishou.cn/recruit/e/#/official/social/job-info/{jid}",
                publish_time=normalize_time(p.get("releaseTime") or p.get("createTime")),
            ))
        return items
