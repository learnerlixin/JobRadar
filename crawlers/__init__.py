from crawlers.base import BaseCrawler
from crawlers.alibaba import AlibabaCrawler
from crawlers.amazon import AmazonCrawler
from crawlers.baidu import BaiduCrawler
from crawlers.beisen import BeisenCrawler
from crawlers.bilibili import BilibiliCrawler
from crawlers.bytedance import BytedanceCrawler
from crawlers.ctrip import CtripCrawler
from crawlers.dayee import DayeeCrawler
from crawlers.feishu import FeishuCrawler
from crawlers.didi import DidiCrawler
from crawlers.huawei import HuaweiCrawler
from crawlers.jd import JdCrawler
from crawlers.kuaishou import KuaishouCrawler
from crawlers.meituan import MeituanCrawler
from crawlers.moka import MokaCrawler
from crawlers.netease import NeteaseCrawler
from crawlers.oppo import OppoCrawler
from crawlers.tencent import TencentCrawler
from crawlers.vivo import VivoCrawler
from crawlers.workday import WorkdayCrawler
from crawlers.xiaohongshu import XiaohongshuCrawler

_CRAWLERS: dict[str, type[BaseCrawler]] = {
    "tencent": TencentCrawler,
    "bytedance": BytedanceCrawler,
    "alibaba": AlibabaCrawler,
    "baidu": BaiduCrawler,
    "meituan": MeituanCrawler,
    "netease": NeteaseCrawler,
    "huawei": HuaweiCrawler,
    "jd": JdCrawler,
    "kuaishou": KuaishouCrawler,
    "didi": DidiCrawler,
    "xiaohongshu": XiaohongshuCrawler,
    "ctrip": CtripCrawler,
    "moka": MokaCrawler,
    "feishu": FeishuCrawler,
    "beisen": BeisenCrawler,
    "dayee": DayeeCrawler,
    "bilibili": BilibiliCrawler,
    "vivo": VivoCrawler,
    "oppo": OppoCrawler,
    "workday": WorkdayCrawler,
    "amazon": AmazonCrawler,
}


def create_crawler(cfg: dict) -> BaseCrawler:
    cls = _CRAWLERS[cfg["crawler"]]
    instance = cls(cfg.get("params") or {})
    instance.name = cfg["key"]
    instance.company = cfg["name"]
    return instance
