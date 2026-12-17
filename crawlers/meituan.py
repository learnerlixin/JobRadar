from crawlers.base import BaseCrawler
from models import JobItem
from utils import normalize_time, strip_html


class MeituanCrawler(BaseCrawler):
    API = "https://zhaopin.meituan.com/api/position/list"

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        params = {
            "pageNo": page, "pageSize": page_size, "keywords": "",
            "positionType": "", "recruitType": "SOCIAL",
        }
        resp = self.get(
            self.API, params=params,
            headers={"Referer": "https://zhaopin.meituan.com/",
                     "Origin": "https://zhaopin.meituan.com"},
        )
        payload = resp.json()
        data = payload.get("data") or {}
        posts = data.get("list") or data.get("records") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("id") or p.get("positionId") or "")
            if not jid:
                continue
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("positionName") or p.get("name") or "",
                city=p.get("cityName") or p.get("city") or "",
                category=p.get("postType") or p.get("positionType") or "",
                department=p.get("department") or p.get("orgName") or "",
                description=strip_html(p.get("duty") or p.get("jobDuty")),
                requirement=strip_html(p.get("require") or p.get("jobRequire")),
                url=f"https://zhaopin.meituan.com/position/{jid}",
                publish_time=normalize_time(p.get("publishTime") or p.get("updateTime")),
            ))
        return items
