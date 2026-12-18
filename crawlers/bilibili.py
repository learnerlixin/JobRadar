from crawlers.base import BaseCrawler
from models import JobItem
from utils import extract_edu, extract_exp, normalize_time, strip_html


class BilibiliCrawler(BaseCrawler):
    """哔哩哔哩招聘站：X-AppKey 换 CSRF token，再带 X-CSRF 头查职位列表。

    params.recruit_type: "social"（社招 /api/srs/...）或 "campus"（校招 /api/campus/...）
    """

    TOKEN_API = "https://jobs.bilibili.com/api/auth/v1/csrf/token"
    LIST_API = {
        "social": "https://jobs.bilibili.com/api/srs/position/positionList",
        "campus": "https://jobs.bilibili.com/api/campus/position/positionList",
    }

    def __init__(self, params: dict | None = None):
        super().__init__(params)
        self.recruit_type = self.params.get("recruit_type", "social")
        if self.recruit_type not in self.LIST_API:
            raise RuntimeError(f"bilibili 爬虫不支持的 recruit_type：{self.recruit_type}")
        self._token: str | None = None

    def _load_token(self):
        if self._token:
            return
        resp = self.get(self.TOKEN_API, headers={"X-AppKey": "ops.ehr-api.auth",
                                                 "X-UserType": "2"})
        token = resp.json().get("data") or ""
        if not token:
            raise RuntimeError("B站 CSRF token 获取失败")
        self._token = token

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        self._load_token()
        resp = self.post(
            self.LIST_API[self.recruit_type], json={"pageNum": page, "pageSize": page_size},
            headers={"X-AppKey": "ops.ehr-api.auth", "X-UserType": "2",
                     "X-CSRF": self._token,
                     "Origin": "https://jobs.bilibili.com",
                     "Referer": "https://jobs.bilibili.com/campus/positions"
                     if self.recruit_type == "campus" else "https://jobs.bilibili.com/social/positions"},
        )
        payload = resp.json()
        if payload.get("code") != 0:
            raise RuntimeError(f"B站接口错误：code={payload.get('code')} msg={payload.get('message')}")
        data = payload.get("data") or {}
        posts = data.get("list") or []
        prefix = "campus" if self.recruit_type == "campus" else "social"
        items: list[JobItem] = []
        for p in posts:
            jid = str(p.get("id") or "")
            if not jid:
                continue
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("positionName") or "",
                city=p.get("workLocation") or "",
                recruit_type="校招" if self.recruit_type == "campus" else "社招",
                category=p.get("positionTypeName") or "",
                department=p.get("postCodeName") or "",
                education=extract_edu(p.get("positionDescription")),
                experience=extract_exp(p.get("positionDescription")),
                description=strip_html(p.get("positionDescription")),
                requirement="",
                url=f"https://jobs.bilibili.com/{prefix}/positions/{jid}",
                publish_time=normalize_time(p.get("pushTime")),
            ))
        return items
