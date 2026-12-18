from crawlers.base import BaseCrawler
from models import JobItem
from utils import normalize_city, normalize_time, strip_html


class BeisenCrawler(BaseCrawler):
    """北森 iTalent 招聘门户（*.zhiye.com 或企业自有域名）。

    POST /api/Jobad/GetJobAdPageList，一次返回列表 + 职责/要求。
    Category: 1=社会招聘, 2=校园招聘, 3=实习生招聘。
    """

    PAGE_SIZE = 200
    RECRUIT_TYPES = {"1": "社招", "2": "校招", "3": "实习"}

    def __init__(self, params: dict | None = None):
        super().__init__(params)
        base = self.params.get("base", "")
        if not base:
            raise RuntimeError("beisen 爬虫需要在 params 中配置 base")
        self.base = base.rstrip("/")
        self.api = self.base + "/api/Jobad/GetJobAdPageList"
        self.site = self.base + "/social/jobs"

    def _fetch_category(self, category: str, max_jobs: int) -> list[JobItem]:
        items: list[JobItem] = []
        page = 0
        total_pages = 1
        while page < total_pages and len(items) < max_jobs:
            body = {
                "PageIndex": page,
                "PageSize": self.PAGE_SIZE,
                "Category": [category],
                "KeyWords": "",
                "SpecialType": 0,
                "PortalId": "",
                "DisplayFields": ["Category", "Kind", "LocId", "PostDate", "Degree",
                                  "YearsOfWorking", "ClassificationOne", "Org"],
            }
            payload = self.post(self.api, json=body).json()
            if payload.get("Code") != 200:
                raise RuntimeError(f"北森接口错误：{payload.get('Message')}")
            rows = payload.get("Data") or []
            if not rows:
                break
            count = int(payload.get("Count") or 0)
            total_pages = max(1, (count + self.PAGE_SIZE - 1) // self.PAGE_SIZE)
            for p in rows:
                jid = str(p.get("JobAdId") or "")
                if not jid:
                    continue
                duty = strip_html(p.get("Duty"))
                require = strip_html(p.get("Require"))
                city = normalize_city(",".join(p.get("LocNames") or []))
                items.append(JobItem(
                    source=self.name,
                    company=self.company,
                    job_id=jid,
                    title=p.get("JobAdName") or "",
                    city=city,
                    recruit_type=self.RECRUIT_TYPES.get(category, "社招"),
                    category=p.get("ClassificationOne") or p.get("Category") or "",
                    department=p.get("Org") or "",
                    education=p.get("Degree") or "",
                    experience=p.get("YearsOfWorking") or "",
                    description=duty,
                    requirement=require,
                    url=self.site,
                    publish_time=normalize_time(p.get("PostDate")),
                ))
                if len(items) >= max_jobs:
                    break
            page += 1
        return items

    def fetch_jobs(self, max_jobs: int, page_size: int) -> list[JobItem]:
        items: list[JobItem] = []
        seen: set[str] = set()
        for category in ("1", "2", "3"):
            for item in self._fetch_category(category, max_jobs):
                if item.job_id in seen:
                    continue
                seen.add(item.job_id)
                items.append(item)
                if len(items) >= max_jobs:
                    return items
        return items

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        items = self._fetch_category("1", page_size)
        return items
