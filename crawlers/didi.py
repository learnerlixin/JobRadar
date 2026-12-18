from crawlers.base import BaseCrawler
from models import JobItem
from utils import extract_edu, extract_exp, normalize_time, strip_html


class DidiCrawler(BaseCrawler):
    """滴滴招聘站（talent.didiglobal.com）：
    GET /recruit-portal-service/api/job/front/list?page&size，明文 JSON。"""

    PAGE_SIZE_CAP = 100
    PREFERRED_PAGE_SIZE = 100

    API = "https://talent.didiglobal.com/recruit-portal-service/api/job/front/list"

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        resp = self.get(
            self.API,
            params={"page": page, "size": page_size},
            headers={"Referer": "https://talent.didiglobal.com/social/position",
                     "Origin": "https://talent.didiglobal.com"},
        )
        payload = resp.json()
        meta = payload.get("meta") or {}
        if meta.get("code") not in (0, None):
            raise RuntimeError(f"滴滴接口错误：code={meta.get('code')} msg={meta.get('message')}")
        data = payload.get("data") or {}
        posts = data.get("items") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("jdId") or p.get("id") or "")
            if not jid:
                continue
            desc = strip_html(p.get("jobDuty") or "")
            req = strip_html(p.get("jobQualification") or "")
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("jobName") or "",
                city=p.get("workArea") or "",
                category=p.get("jobTypeName") or "",
                department=p.get("deptName") or "",
                education=extract_edu(req, desc),
                experience=extract_exp(req, desc),
                description=desc,
                requirement=req,
                url=f"https://talent.didiglobal.com/social/p/{jid}",
                publish_time=normalize_time(p.get("refreshTime") or p.get("createTime")),
            ))
        return items
