from crawlers.base import BaseCrawler
from models import JobItem
from utils import classify_recruit_type, extract_edu, extract_exp, normalize_time, strip_html


class CtripCrawler(BaseCrawler):
    """携程招聘站：getJobAd 接口，翻页参数为 pager:{index,size}（字符串）。"""

    API = "https://careers.ctrip.com/api/hrrecruit/getJobAd"

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        body = {"condition": {"keyword": ""},
                "pager": {"index": str(page), "size": str(page_size)}}
        resp = self.post(
            self.API, json=body,
            headers={"Origin": "https://careers.ctrip.com",
                     "Referer": "https://careers.ctrip.com/campus"},
        )
        payload = resp.json()
        posts = (payload.get("retValue") or {}).get("recruitJobAdList") or []
        if not posts and payload.get("retCode") != 201:
            raise RuntimeError(f"携程接口错误：{payload.get('retMessage')}")
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("id") or "")
            if not jid:
                continue
            kind = p.get("kindName") or ""
            is_campus = "校园" in kind
            from_id = str(p.get("fromId") or "")
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("jobTitle") or "",
                city=p.get("cityName") or p.get("city") or "",
                recruit_type=classify_recruit_type(kind, p.get("jobTitle") or ""),
                category=kind or p.get("jobFamilyGroupName") or "",
                department=p.get("buName") or "",
                education=extract_edu(p.get("requirements"), p.get("duty")),
                experience=extract_exp(p.get("requirements"), p.get("duty")),
                description=strip_html(p.get("duty")),
                requirement=strip_html(p.get("requirements")),
                url=(f"https://careers.ctrip.com/campus/job-detail/{from_id}" if is_campus
                     else f"https://careers.ctrip.com/experienced/job-detail/{from_id}")
                if from_id else
                ("https://careers.ctrip.com/campus" if is_campus
                 else "https://careers.ctrip.com/social"),
                publish_time=normalize_time(p.get("publishDate")),
            ))
        return items
