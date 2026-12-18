import base64
import html
import json
import re

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

from crawlers.base import BaseCrawler
from models import JobItem
from utils import classify_recruit_type, extract_edu, extract_exp, normalize_time, strip_html


class MokaCrawler(BaseCrawler):
    """Moka 招聘平台（知乎 / 大疆等）：init-data 拿 aesIv+siteId，jobs/v2 返回 AES 加密数据。"""

    PAGE_SIZE_CAP = 50  # 服务端每页最多 50 条（非法值会返回 code=102）

    def __init__(self, params: dict | None = None):
        super().__init__(params)
        self.page_url = self.params.get("page_url", "").rstrip("/")
        self.org_id = self.params.get("org_id", "")
        if not self.page_url or not self.org_id:
            raise RuntimeError("moka 爬虫需要在 params 中配置 page_url 和 org_id")
        self.base = re.match(r"(https?://[^/]+)", self.page_url).group(1)
        self.default_recruit = ("校招" if "campus" in self.page_url.lower()
                                else "社招")
        self._aes_iv: str | None = None
        self._site_id = None

    def _load_init(self):
        if self._aes_iv is not None:
            return
        resp = self.get(self.page_url)
        m = (re.search(r"id=&quot;init-data&quot;[^>]*value=&quot;(.*?)&quot;", resp.text, re.S)
             or re.search(r"id=['\"]init-data['\"][^>]*value=['\"](.*?)['\"][^>]*>", resp.text, re.S))
        if not m:
            raise RuntimeError(f"Moka 页面未找到 init-data：{self.page_url}")
        init = json.loads(html.unescape(m.group(1)))
        self._aes_iv = init.get("aesIv", "")
        self._site_id = init.get("siteId")

    def fetch_page(self, page: int, page_size: int) -> list[JobItem]:
        self._load_init()
        body = {"orgId": self.org_id, "siteId": self._site_id, "keyword": "",
                "limit": page_size, "offset": (page - 1) * page_size}
        resp = self.post(
            self.base + "/api/outer/ats-apply/website/jobs/v2", json=body,
            headers={"Referer": self.page_url, "Origin": self.base},
        )
        enc = resp.json()
        if "necromancer" not in enc:
            raise RuntimeError(f"Moka 接口返回未加密内容（可能已改版）：{str(enc)[:120]}")
        cipher = AES.new(enc["necromancer"].encode(), AES.MODE_CBC, self._aes_iv.encode())
        plain = unpad(cipher.decrypt(base64.b64decode(enc["data"])), AES.block_size)
        data = json.loads(plain.decode("utf-8"))
        if data.get("code") not in (0, None) and not data.get("success"):
            raise RuntimeError(f"Moka 接口错误：code={data.get('code')} msg={data.get('msg')}")
        jobs = (data.get("data") or {}).get("jobs") or []
        items: list[JobItem] = []
        for p in jobs:
            jid = str(p.get("id") or "")
            if not jid:
                continue
            cities = []
            for loc in p.get("locations") or []:
                if isinstance(loc, dict) and loc.get("cityName"):
                    cities.append(loc["cityName"])
            desc = strip_html(p.get("jobDescription") or p.get("description"))
            req = strip_html(p.get("requirement") or p.get("jobRequirement"))
            items.append(JobItem(
                source=self.name, company=self.company, job_id=jid,
                title=p.get("title") or "",
                city=",".join(dict.fromkeys(cities)),
                recruit_type=classify_recruit_type(
                    p.get("commitment") or "", p.get("jobType") or "",
                    p.get("title") or "", default=self.default_recruit),
                category=p.get("commitment") or "",
                department="",
                education=extract_edu(req, desc),
                experience=extract_exp(req, desc),
                description=desc,
                requirement=req,
                url=f"{self.page_url}#/job/{jid}",
                publish_time=normalize_time(p.get("publishedAt") or p.get("createdAt")),
            ))
        return items
