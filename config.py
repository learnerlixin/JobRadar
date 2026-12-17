import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "jobs.db")
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
INDEX_PATH = os.path.join(TEMPLATES_DIR, "index.html")

HOST = "127.0.0.1"
PORT = 8686

CRAWL_INTERVAL_MINUTES = 30
CRAWL_ON_STARTUP = True
PARALLEL_WORKERS = 6
REQUEST_TIMEOUT = 15
REQUEST_RETRIES = 2
# 每个数据源最多抓取的岗位数（各源全量翻页直到抓满或翻完）
MAX_JOBS_PER_SOURCE = 20000
PAGE_SIZE = 50

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

COMPANIES = [
    # ---- 已验证可用数据源 ----
    {"key": "tencent", "name": "腾讯", "crawler": "tencent"},
    {"key": "alibaba", "name": "阿里巴巴", "crawler": "alibaba"},
    {"key": "bytedance", "name": "字节跳动", "crawler": "bytedance"},
    {"key": "jd", "name": "京东", "crawler": "jd"},
    {"key": "netease", "name": "网易", "crawler": "netease"},
    {"key": "xiaomi", "name": "小米", "crawler": "xiaomi"},
    {"key": "kuaishou", "name": "快手", "crawler": "kuaishou"},
    {"key": "ctrip", "name": "携程", "crawler": "ctrip"},
    {"key": "bilibili", "name": "哔哩哔哩", "crawler": "bilibili", "params": {"recruit_type": "social"}},
    {"key": "vivo", "name": "vivo", "crawler": "vivo"},
    {"key": "oppo", "name": "OPPO", "crawler": "oppo"},
    {"key": "zhihu", "name": "知乎", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/apply/zhihu/78336", "org_id": "zhihu"}},
    {"key": "didi", "name": "滴滴", "crawler": "didi"},
    {"key": "xiaohongshu", "name": "小红书", "crawler": "xiaohongshu"},
    {"key": "dji", "name": "大疆", "crawler": "moka",
     "params": {"page_url": "https://apply.careers.dji.com/social-recruitment/dji/170070", "org_id": "dji"}},
    # ---- Moka 白标站（2026-12 验证） ----
    {"key": "zte", "name": "中兴通讯", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/zte/47588", "org_id": "zte"}},
    {"key": "wps", "name": "金山办公", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/campus-recruitment/wps/41436", "org_id": "wps"}},
    {"key": "ztgame", "name": "巨人网络", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/ztgame/37485", "org_id": "ztgame"}},
    {"key": "geely", "name": "吉利汽车", "crawler": "moka",
     "params": {"page_url": "https://campus.geely.com", "org_id": "geely"}},
    {"key": "hypergryph", "name": "鹰角网络", "crawler": "moka",
     "params": {"page_url": "https://jobs.hypergryph.com", "org_id": "hypergryph"}},
    {"key": "weride", "name": "文远知行", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/apply/jingchi/2138", "org_id": "jingchi"}},
    # ---- 飞书招聘 SaaS 门户（2026-12 验证） ----
    {"key": "nio", "name": "蔚来", "crawler": "feishu",
     "params": {"base": "https://nio.jobs.feishu.cn"}},
    {"key": "xiaopeng", "name": "小鹏汽车", "crawler": "feishu",
     "params": {"base": "https://xiaopeng.jobs.feishu.cn"}},
    {"key": "poizon", "name": "得物", "crawler": "feishu",
     "params": {"base": "https://poizon.jobs.feishu.cn"}},
    {"key": "momenta", "name": "Momenta", "crawler": "feishu",
     "params": {"base": "https://momenta.jobs.feishu.cn"}},
    {"key": "sensetime", "name": "商汤科技", "crawler": "feishu",
     "params": {"base": "https://sensetime.jobs.feishu.cn"}},
    {"key": "chagee", "name": "霸王茶姬", "crawler": "feishu",
     "params": {"base": "https://chagee.jobs.feishu.cn"}},
    {"key": "01ai", "name": "零一万物", "crawler": "feishu",
     "params": {"base": "https://01ai.jobs.feishu.cn"}},
    {"key": "qcraft", "name": "轻舟智航", "crawler": "feishu",
     "params": {"base": "https://qcraft.jobs.feishu.cn"}},
    {"key": "tujia", "name": "途家", "crawler": "feishu",
     "params": {"base": "https://tujia.jobs.feishu.cn"}},
    {"key": "shengshu", "name": "生数科技", "crawler": "feishu",
     "params": {"base": "https://shengshu.jobs.feishu.cn"}},
    {"key": "xheart", "name": "Xheart", "crawler": "feishu",
     "params": {"base": "https://xheart.jobs.feishu.cn"}},
    {"key": "meitu", "name": "美图", "crawler": "feishu",
     "params": {"base": "https://meitu.jobs.feishu.cn"}},
    # ---- Moka 白标站第二批（2026-12 自动发现+验证） ----
    {"key": "tuhu", "name": "途虎养车", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/tuhu/6848", "org_id": "tuhu"}},
    {"key": "sohu", "name": "搜狐", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/sohu/43256", "org_id": "sohu"}},
    {"key": "xunlei", "name": "迅雷", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/xunlei/26599", "org_id": "xunlei"}},
    {"key": "eastmoney", "name": "东方财富", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/eastmoney/57970", "org_id": "eastmoney"}},
    {"key": "xueqiu", "name": "雪球", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/xueqiu/3591", "org_id": "xueqiu"}},
    {"key": "yostar", "name": "悠星网络", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/yostar/145292", "org_id": "yostar"}},
    {"key": "xd", "name": "心动公司", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/xd/168155", "org_id": "xd"},
     "enabled": False},
    {"key": "kingnet", "name": "恺英网络", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/kingnet/2247", "org_id": "kingnet"}},
    {"key": "37", "name": "三七互娱", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/campus-recruitment/37/58016", "org_id": "37"}},
    {"key": "webank", "name": "微众银行", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/webank/38244", "org_id": "webank"}},
    {"key": "cmb", "name": "招银网络科技", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/cmb/170605", "org_id": "cmb"}},
    {"key": "geekplus", "name": "极智嘉", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/geekplus/5030", "org_id": "geekplus"}},
    {"key": "ninebot", "name": "九号公司", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/ninebot/45626", "org_id": "ninebot"}},
    {"key": "skyworth", "name": "创维", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/skyworth/27188", "org_id": "skyworth"}},
    {"key": "cloudwalk", "name": "云从科技", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/cloudwalk/4871", "org_id": "cloudwalk"}},
    {"key": "4paradigm", "name": "第四范式", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/4paradigm/102013", "org_id": "4paradigm"}},
    {"key": "deeproute", "name": "元戎启行", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/deeproute/143885", "org_id": "deeproute"}},
    {"key": "shein", "name": "SHEIN", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/shein/2933", "org_id": "shein"}},
    {"key": "qianxin", "name": "奇安信", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/campus-recruitment/qianxin/29182", "org_id": "qianxin"}},
    {"key": "nsfocus", "name": "绿盟科技", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/nsfocus/29117", "org_id": "nsfocus"}},
    {"key": "sangfor", "name": "深信服", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/sangfor/5367", "org_id": "sangfor"}},
    {"key": "joyson", "name": "均胜电子", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/joyson/94310", "org_id": "joyson"}},
    {"key": "ke", "name": "贝壳", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/ke/168496", "org_id": "ke"}},
    {"key": "douyu", "name": "斗鱼", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/douyu/7622", "org_id": "douyu"}},
    {"key": "huya", "name": "虎牙", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/huya/4111", "org_id": "huya"}},
    {"key": "58", "name": "58同城", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/58/150952", "org_id": "58"}},
    {"key": "zuoyebang", "name": "作业帮", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/zuoyebang/41328", "org_id": "zuoyebang"}},
    {"key": "xishanju", "name": "西山居", "crawler": "moka",
     "params": {"page_url": "https://app.mokahr.com/social-recruitment/xishanju/5744", "org_id": "xishanju"}},
    # ---- 外企公开 API（2026-12 验证） ----
    {"key": "nvidia", "name": "英伟达", "crawler": "workday",
     "params": {"host": "nvidia.wd5.myworkdayjobs.com", "tenant": "nvidia",
                "site": "NVIDIAExternalCareerSite", "search_text": "China"}},
    {"key": "amazon", "name": "亚马逊", "crawler": "amazon",
     "params": {"country": "CHN"}},
    # ---- 暂不可用（反爬/登录墙/端点未验证），保留配置但禁用 ----
    {"key": "antgroup", "name": "蚂蚁集团", "crawler": "alibaba", "enabled": False},
    {"key": "baidu", "name": "百度", "crawler": "baidu", "enabled": False},
    {"key": "meituan", "name": "美团", "crawler": "meituan", "enabled": False},
    {"key": "huawei", "name": "华为", "crawler": "huawei", "enabled": False},
    {"key": "pinduoduo", "name": "拼多多", "crawler": "moka", "enabled": False},
    {"key": "mihoyo", "name": "米哈游", "crawler": "moka", "enabled": False},
]

COMPANY_BY_KEY = {c["key"]: c for c in COMPANIES}
