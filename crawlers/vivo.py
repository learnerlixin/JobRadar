import re

from crawlers.base import BaseCrawler
from models import JobItem


class VivoCrawler(BaseCrawler):
    """vivo 招聘站：portal/page 接口，job_desc 内含职责与要求两部分。"""

    API = "https://hr.vivo.com/api/social/webSite/portal/page"

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        body = {"city_code_list": [], "company_id": 1, "group_id": 1, "user_id": None,
                "job_category_id_list": [], "keyword": "", "max_results": page_size,
                "page": page, "yoe_list": []}
        resp = self.post(
            self.API, json=body,
            headers={"Origin": "https://hr.vivo.com",
                     "Referer": "https://hr.vivo.com/jobs"},
        )
        payload = resp.json()
        if payload.get("code") != 0:
            raise RuntimeError(f"vivo 接口错误：code={payload.get('code')}")
        posts = payload.get("data") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("job_id") or "")
            if not jid:
                continue
            desc = p.get("job_desc") or ""
            parts = re.split(r"岗位要求[：:]", desc, maxsplit=1)
            description = parts[0].strip()
            requirement = parts[1].strip() if len(parts) > 1 else ""
            cities = [loc.get("city") for loc in (p.get("job_location_list") or [])
                      if isinstance(loc, dict) and loc.get("city")]
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("job_title") or "",
                city=",".join(dict.fromkeys(cities)),
                category=str(p.get("job_category") or ""),
                department=p.get("requirement_org_name") or "",
                education=p.get("degree_range_name") or "",
                experience=_yoe(p),
                description=description,
                requirement=requirement,
                url=f"https://hr.vivo.com/job-detail?_irjid={jid}",
                publish_time="",
            ))
        return items


def _yoe(p: dict) -> str:
    lo, hi = str(p.get("yoe_min") or ""), str(p.get("yoe_max") or "")
    if lo.isdigit() and hi.isdigit() and 0 < int(lo) < int(hi):
        return f"{lo}-{hi}年"
    if lo.isdigit() and lo != "0":
        return f"{lo}年以上"
    return ""
