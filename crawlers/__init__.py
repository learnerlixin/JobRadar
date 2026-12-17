from crawlers.base import BaseCrawler
from crawlers.alibaba import AlibabaCrawler
from crawlers.amazon import AmazonCrawler
from crawlers.baidu import BaiduCrawler
from crawlers.bilibili import BilibiliCrawler
from crawlers.bytedance import BytedanceCrawler
from crawlers.ctrip import CtripCrawler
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
from crawlers.xiaomi import XiaomiCrawler

_CRAWLERS: dict[str, type[BaseCrawler]] = {
    "tencent": TencentCrawler,
    "bytedance": BytedanceCrawler,
    "alibaba": AlibabaCrawler,
    "baidu": BaiduCrawler,
    "meituan": MeituanCrawler,
    "netease": NeteaseCrawler,
    "huawei": HuaweiCrawler,
    "jd": JdCrawler,
    "xiaomi": XiaomiCrawler,
    "kuaishou": KuaishouCrawler,
    "didi": DidiCrawler,
    "xiaohongshu": XiaohongshuCrawler,
    "ctrip": CtripCrawler,
    "moka": MokaCrawler,
    "feishu": FeishuCrawler,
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
