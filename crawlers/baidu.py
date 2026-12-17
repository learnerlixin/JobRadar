from crawlers.base import BaseCrawler
from models import JobItem
from utils import normalize_time, strip_html


class BaiduCrawler(BaseCrawler):
    API = "https://talent.baidu.com/httservices/getposition"

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        form = {
            "name": "", "pn": str(page), "rn": str(page_size), "orderBy": "",
            "workplace": "", "education": "", "workYear": "", "c0": "", "c1": "",
        }
        resp = self.post(
            self.API, data=form,
            headers={"Referer": "https://talent.baidu.com/jobs/social-list",
                     "Origin": "https://talent.baidu.com",
                     "X-Requested-With": "XMLHttpRequest"},
        )
        payload = resp.json()
        data = payload.get("data") or {}
        posts = data.get("list") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("recruitmentId") or p.get("postId") or p.get("id") or "")
            if not jid:
                continue
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("name") or "",
                city=p.get("jobLocaiton") or p.get("jobLocation") or "",
                category=p.get("postType") or "",
                department=p.get("department") or "",
                description=strip_html(p.get("serviceResponsibility")),
                requirement=strip_html(p.get("serviceCondition")),
                url=f"https://talent.baidu.com/jobs/social-list?recruitId={jid}",
                publish_time=normalize_time(p.get("publishTime")),
            ))
        return items
