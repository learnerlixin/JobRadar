from crawlers.base import BaseCrawler
from models import JobItem
from utils import normalize_time


class NeteaseCrawler(BaseCrawler):
    API = "https://hr.163.com/api/hr163/position/queryPage"

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        body = {
            "currentPage": page, "pageSize": page_size, "keyword": "",
            "jobFamilyIdList": [], "postIdList": [], "locationIdList": [],
        }
        resp = self.post(
            self.API, json=body,
            headers={"Referer": "https://hr.163.com/job-list.html",
                     "Origin": "https://hr.163.com"},
        )
        data = resp.json().get("data") or {}
        posts = data.get("list") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("id") or "")
            if not jid:
                continue
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("name") or "",
                city=",".join(str(x) for x in (p.get("workPlaceNameList") or []) if x),
                category=p.get("jobFamilyName") or "",
                department=p.get("departmentName") or "",
                education=p.get("reqEducationName") or "",
                experience=p.get("reqWorkYearsName") or "",
                description=p.get("description") or "",
                requirement=p.get("requirement") or "",
                url=f"https://hr.163.com/job-detail.html?id={jid}",
                publish_time=normalize_time(p.get("publishTime")),
            ))
        return items
