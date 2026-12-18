import re

from crawlers.base import BaseCrawler
from models import JobItem
from utils import extract_edu, extract_exp, normalize_city, normalize_time, strip_html


class AmazonCrawler(BaseCrawler):
    """亚马逊招聘官网（amazon.jobs）：
    GET /en/search.json?country=CHN&result_limit=&offset=&sort=recent（单页上限 10）。"""

    USE_PROXY = True
    PAGE_SIZE_CAP = 100
    PREFERRED_PAGE_SIZE = 100
    BASE = "https://www.amazon.jobs"

    def __init__(self, params: dict | None = None):
        super().__init__(params)
        self.country = self.params.get("country", "CHN")

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        resp = self.get(
            self.BASE + "/en/search.json",
            params={"country": self.country, "result_limit": page_size,
                    "offset": (page - 1) * page_size, "sort": "recent"},
            headers={"Referer": self.BASE + "/en/search"},
        )
        jobs = resp.json().get("jobs") or []
        items: list[JobItem] = []
        for j in jobs:
            jid = str(j.get("id") or "")
            if not jid:
                continue
            basic = strip_html(j.get("basic_qualifications") or "")
            preferred = strip_html(j.get("preferred_qualifications") or "")
            preferred = "" if preferred.lower() in ("none", "null") else preferred
            desc = "\n".join(x for x in (basic, preferred) if x)
            loc = str(j.get("location") or "")
            city = normalize_city(loc.split(",")[-1].strip()) if loc else ""
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=j.get("title") or "",
                city=city,
                category=j.get("business_category") or "",
                department="",
                education=extract_edu(basic, preferred),
                experience=extract_exp(basic, preferred),
                description=desc,
                requirement=basic,
                url=self.BASE + (j.get("job_path") or ""),
                publish_time=normalize_time(j.get("posted_date")),
            ))
        return items
