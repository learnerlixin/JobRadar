from crawlers.base import BaseCrawler
from models import JobItem
from utils import normalize_time, pick_names


class HuaweiCrawler(BaseCrawler):
    API = "https://career.huawei.com/reccampportal/services/portal/portaljob/getJobJobListForAll"

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        body = {
            "curPage": page, "pageSize": page_size, "searchWord": "",
            "jobType": [], "deptCode": [], "city": [], "recruitType": [],
        }
        resp = self.post(
            self.API, json=body,
            headers={"Referer": "https://career.huawei.com/reccampportal/home",
                     "Origin": "https://career.huawei.com"},
        )
        payload = resp.json()
        posts = payload.get("result") or payload.get("data") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("id") or p.get("jobId") or "")
            if not jid:
                continue
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("jobName") or "",
                city=pick_names(p.get("cityName")) or ",".join(p.get("cityList") or []),
                category=p.get("jobType") or "",
                department=p.get("deptName") or "",
                description=p.get("jobDesc") or "",
                requirement=p.get("jobQualification") or "",
                url=f"https://career.huawei.com/reccampportal/job_detail?jobId={jid}",
                publish_time=normalize_time(p.get("publishTime") or p.get("lastModifyTime")),
            ))
        return items
