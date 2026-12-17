from crawlers.base import BaseCrawler
from models import JobItem
from utils import extract_edu, extract_exp, normalize_time, pick_names, strip_html


class XiaomiCrawler(BaseCrawler):
    """小米招聘站：官方 agent 查询接口。"""

    API = "https://hr.xiaomi.com/website/api/agent/searchJobPage"
    PAGE = "https://hr.xiaomi.com/website/opportunities.html"

    def __init__(self, params: dict | None = None):
        super().__init__(params)
        self._warmed_up = False

    def _warm_up(self):
        if not self._warmed_up:
            self.get(self.PAGE, headers={"Referer": "https://hr.xiaomi.com/website/index.html"})
            self._warmed_up = True

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        self._warm_up()
        resp = self.get(
            self.API,
            params={"keyword": "", "cityZhNames": "", "pageSize": page_size,
                    "pageNum": page, "type": 1},
            headers={"Referer": self.PAGE},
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
                title=p.get("title") or "",
                city=pick_names(p.get("cityZhNames")),
                category=str(p.get("type") or ""),
                department=p.get("levelOneDeptName") or "",
                education=extract_edu(p.get("requirement"), p.get("description")),
                experience=extract_exp(p.get("requirement"), p.get("description")),
                description=strip_html(p.get("description")),
                requirement=strip_html(p.get("requirement")),
                url=p.get("url") or "https://hr.xiaomi.com/website/opportunities.html",
                publish_time=normalize_time(p.get("publishTime")),
            ))
        return items
