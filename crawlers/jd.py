from crawlers.base import BaseCrawler
from models import JobItem
from utils import extract_edu, extract_exp, normalize_time


class JdCrawler(BaseCrawler):
    """京东招聘站：form 表单 POST，返回 JSON 数组。"""

    API = "https://zhaopin.jd.com/web/job/job_list"

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        resp = self.post(
            self.API,
            data={"pageIndex": page, "pageSize": page_size, "workCityJson": "",
                  "jobTypeJson": "", "jobSearch": "", "depTypeJson": "",
                  "jobFamilyJson": ""},
            headers={"Referer": "https://zhaopin.jd.com/web/job/job_info_list/1",
                     "Origin": "https://zhaopin.jd.com",
                     "X-Requested-With": "XMLHttpRequest"},
        )
        posts = resp.json()
        if not isinstance(posts, list):
            raise RuntimeError(f"京东接口返回结构异常：{str(posts)[:120]}")
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("id") or "")
            if not jid:
                continue
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("positionNameOpen") or p.get("positionName") or "",
                city=p.get("workCity") or "",
                category=p.get("jobType") or "",
                department=p.get("positionDeptName") or "",
                education=extract_edu(p.get("qualification"), p.get("workContent")),
                experience=extract_exp(p.get("qualification"), p.get("workContent")),
                description=p.get("workContent") or "",
                requirement=p.get("qualification") or "",
                url="https://zhaopin.jd.com/web/job/job_info_list/1",
                publish_time=normalize_time(p.get("publishTime")),
            ))
        return items
