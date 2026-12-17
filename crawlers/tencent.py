import time

from crawlers.base import BaseCrawler
from models import JobItem
from utils import normalize_time


class TencentCrawler(BaseCrawler):
    API = "https://careers.tencent.com/tencentcareer/api/post/Query"

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        params = {
            "timestamp": int(time.time() * 1000),
            "keyword": "",
            "pageIndex": page,
            "pageSize": page_size,
            "language": "zh-cn",
        }
        resp = self.get(
            self.API, params=params,
            headers={"Referer": "https://careers.tencent.com/search.html",
                     "Origin": "https://careers.tencent.com"},
        )
        data = resp.json().get("Data") or {}
        posts = data.get("Posts") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("PostId") or p.get("RecruitPostId") or "")
            if not jid:
                continue
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("RecruitPostName") or "",
                city=p.get("LocationName") or "",
                category=p.get("CategoryName") or "",
                department=" / ".join(x for x in (p.get("BGName"), p.get("ProductName")) if x),
                experience=p.get("RequireWorkYearsName") or "",
                description=p.get("Responsibility") or "",
                requirement="",
                url=(p.get("PostURL") or f"https://careers.tencent.com/jobdesc.html?postId={jid}").replace("http://", "https://", 1),
                publish_time=normalize_time(p.get("LastUpdateTime")),
            ))
        return items
