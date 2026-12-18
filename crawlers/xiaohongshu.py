from crawlers.base import BaseCrawler
from models import JobItem
from utils import extract_edu, extract_exp, normalize_time, strip_html


class XiaohongshuCrawler(BaseCrawler):
    """小红书招聘站（job.xiaohongshu.com）：
    POST /websiterecruit/position/pageQueryPosition，
    请求体 {"pageIndex","pageSize","recruitType":"social"}，响应为明文 JSON。"""

    PAGE_SIZE_CAP = 100
    PREFERRED_PAGE_SIZE = 100

    API = "https://job.xiaohongshu.com/websiterecruit/position/pageQueryPosition"
    REFERER = "https://job.xiaohongshu.com/social/position"
    ORIGIN = "https://job.xiaohongshu.com"

    def __init__(self, params: dict | None = None):
        super().__init__(params)
        self.recruit_type = self.params.get("recruit_type", "social")

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        resp = self.post(
            self.API,
            json={"pageNum": page, "pageSize": page_size,
                  "recruitType": self.recruit_type},
            headers={"Referer": self.REFERER, "Origin": self.ORIGIN},
        )
        payload = resp.json()
        if payload.get("statusCode") not in (200, None):
            raise RuntimeError(f"小红书接口错误：code={payload.get('statusCode')} "
                               f"msg={payload.get('errorMsg') or payload.get('alertMsg')}")
        data = payload.get("data") or {}
        posts = data.get("list") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("positionId") or "")
            if not jid:
                continue
            desc = strip_html(p.get("duty") or "")
            req = strip_html(p.get("qualification") or "")
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("positionName") or "",
                city=p.get("workplace") or "",
                recruit_type="校招" if self.recruit_type == "campus" else "社招",
                category=p.get("jobType") or "",
                department=p.get("jobProjectName") or "",
                education=extract_edu(req, desc),
                experience=extract_exp(req, desc),
                description=desc,
                requirement=req,
                url=f"https://job.xiaohongshu.com/{self.recruit_type}/position/{jid}",
                publish_time=normalize_time(p.get("publishTime")),
            ))
        return items
