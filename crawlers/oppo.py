from crawlers.base import BaseCrawler
from models import JobItem
from utils import normalize_time

_EDU_ENUM = {
    "UNDERGRADUATE-AND-ABOVE": "本科及以上",
    "MASTER-AND-ABOVE": "硕士及以上",
    "DOCTOR-AND-ABOVE": "博士及以上",
    "JUNIOR-COLLEGE-AND-ABOVE": "大专及以上",
    "UNDERGRADUATE": "本科",
    "MASTER": "硕士",
    "DOCTOR": "博士",
    "UNLIMITED": "学历不限",
}


def _work_years(p: dict) -> str:
    lo, hi = str(p.get("minWorkYears") or ""), str(p.get("maxWorkYears") or "")
    if lo.isdigit() and hi.isdigit() and 0 < int(lo) < int(hi):
        return f"{lo}-{hi}年"
    if lo.isdigit() and lo != "0":
        return f"{lo}年以上"
    return ""


class OppoCrawler(BaseCrawler):
    """OPPO 社招站（career.oppo.com）：queryPositionList 开放接口。"""

    API = "https://career.oppo.com/ats-candidate-api/open-api/position/queryPositionList"

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        resp = self.post(
            self.API, json={"pageNum": page, "pageSize": page_size},
            headers={"Origin": "https://career.oppo.com",
                     "Referer": "https://career.oppo.com/"},
        )
        payload = resp.json()
        if payload.get("code") != "0":
            raise RuntimeError(f"OPPO 接口错误：code={payload.get('code')} msg={payload.get('msg')}")
        posts = (payload.get("data") or {}).get("list") or []
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("positionId") or "")
            if not jid:
                continue
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("publishName") or p.get("jobName") or "",
                city=p.get("workCityName") or "",
                category=p.get("jobType") or "",
                department="",
                education=_EDU_ENUM.get(str(p.get("educationRequire") or ""),
                                        str(p.get("educationRequire") or "")),
                experience=_work_years(p),
                description=p.get("jobDuty") or "",
                requirement=p.get("workRequire") or "",
                url=f"https://career.oppo.com/recruitment/post/{jid}",
                publish_time=normalize_time(p.get("publishDate")),
            ))
        return items
