import re
from concurrent.futures import ThreadPoolExecutor

from crawlers.base import BaseCrawler
from models import JobItem
from utils import extract_edu, extract_exp, normalize_city, normalize_time, strip_html


class DayeeCrawler(BaseCrawler):
    """大易 Dayee 招聘门户（*.hotjob.cn 或企业自有域名）。

    列表：POST /wecruit/positionInfo/listPosition/SU{suite}
    详情：POST /wecruit/positionInfo/listPositionDetail/SU{suite}
    recruitType: 1=校园招聘, 2=社会招聘。
    """

    def __init__(self, params: dict | None = None):
        super().__init__(params)
        host = self.params.get("host", "")
        if not host:
            raise RuntimeError("dayee 爬虫需要在 params 中配置 host")
        self.base = "https://" + host.strip("/")
        self._suite = self.params.get("suite", "")
        self._referer = self.base + "/"

    def _load_suite(self) -> str:
        if self._suite:
            return self._suite
        host = self.base.split("//", 1)[1]
        resp = self.post(self.base + "/wecruit/common/getSLD", data={"sld": host},
                         headers={"Referer": self._referer})
        payload = resp.json()
        link = ((payload.get("data") or {}).get("linkData") or {}).get("link") or ""
        m = re.search(r"/SU([0-9a-f]{24})/", link)
        if not m:
            raise RuntimeError(f"大易门户未解析到 suite：{host}")
        self._suite = m.group(1)
        return self._suite

    def _post(self, path: str, data: dict):
        suite = self._load_suite()
        url = f"{self.base}/wecruit/positionInfo/{path}/SU{suite}"
        return self.post(url, data=data, headers={"Referer": self._referer},
                         params={"iSaJAx": "isAjax", "request_locale": "zh_CN"})

    def _list_page(self, recruit_type: int, page: int) -> dict:
        resp = self._post("listPosition", {
            "isFrompb": "true", "recruitType": recruit_type,
            "pageSize": 50, "currentPage": page,
        })
        payload = resp.json()
        if payload.get("state") not in ("200", 200):
            raise RuntimeError(f"大易接口错误：{payload.get('msg')}")
        return ((payload.get("data") or {}).get("pageForm") or {})

    def _detail(self, post_id: str) -> dict:
        try:
            payload = self._post("listPositionDetail", {"postId": post_id}).json()
            return payload.get("data") or {}
        except Exception:
            return {}

    def fetch_jobs(self, max_jobs: int, page_size: int) -> list[JobItem]:
        raw: list[dict] = []
        seen: set[str] = set()
        for recruit_type in (2, 1):
            first = self._list_page(recruit_type, 1)
            total_pages = int(first.get("totalPage") or 0)
            pages = [first]
            for page in range(2, total_pages + 1):
                pages.append(self._list_page(recruit_type, page))
            for form in pages:
                for p in form.get("pageData") or []:
                    pid = str(p.get("postId") or "")
                    if not pid or pid in seen:
                        continue
                    seen.add(pid)
                    p["_recruitType"] = recruit_type
                    raw.append(p)
                    if len(raw) >= max_jobs:
                        break
                if len(raw) >= max_jobs:
                    break
            if len(raw) >= max_jobs:
                break
        if not raw:
            return []

        with ThreadPoolExecutor(max_workers=min(12, len(raw))) as pool:
            details = list(pool.map(lambda p: self._detail(str(p.get("postId") or "")), raw))

        items: list[JobItem] = []
        for p, d in zip(raw, details):
            desc = strip_html(d.get("workContent") or p.get("workContent") or "")
            city = normalize_city(d.get("workPlaceStr") or p.get("workPlaceStr") or "")
            edu = p.get("educationStr") or d.get("education") or ""
            years = p.get("workYears") or d.get("workYears") or ""
            jid = str(p.get("postId") or "")
            items.append(JobItem(
                source=self.name,
                company=self.company,
                job_id=jid,
                title=p.get("postName") or "",
                city=city,
                recruit_type="校招" if p.get("_recruitType") == 1 else "社招",
                category=p.get("postTypeName") or "",
                department=p.get("department") or d.get("department") or "",
                education=edu or extract_edu(desc),
                experience=years or extract_exp(desc),
                description=desc,
                requirement="",
                url=f"{self.base}/SU{self._suite}/pb/social.html",
                publish_time=normalize_time(p.get("publishDate")),
            ))
        return items

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        return self.fetch_jobs(min(page_size, 5), page_size)
