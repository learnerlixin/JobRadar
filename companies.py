"""Job Radar 数据源公司注册表。

所有公司集中在这一个文件里维护，按采集平台分组，config.py 直接复用：

  - NATIVE   自建招聘官网，每家一个适配器（crawlers/<key>.py）
  - MOKA     Moka 招聘 SaaS 白标站（app.mokahr.com / 企业自有域名）
  - FEISHU   飞书招聘 SaaS 门户（https://<slug>.jobs.feishu.cn）
  - WORKDAY  Workday CXS 校园/社招官网（外企为主）
  - AMAZON   amazon.jobs 公开 API

新增数据源：在对应分组追加一行即可。
`enabled=False` 表示保留配置但本轮不抓取（登录墙 / 接口改版 / 站点关停）。
"""


def _entry(key: str, name: str, crawler: str, params: dict | None = None, enabled: bool = True) -> dict:
    item = {"key": key, "name": name, "crawler": crawler}
    if params:
        item["params"] = params
    if not enabled:
        item["enabled"] = False
    return item


def moka(key: str, name: str, page_url: str, org_id: str, enabled: bool = True) -> dict:
    """Moka 白标站：page_url 为职位列表页，org_id 为接口里的组织标识。"""
    return _entry(key, name, "moka", {"page_url": page_url, "org_id": org_id}, enabled)


def moka_std(key: str, name: str, slug: str, org_id: str, enabled: bool = True) -> dict:
    """标准 Moka 域名下的白标站（app.mokahr.com/social-recruitment/<slug>/<org_id>）。"""
    return moka(key, name, f"https://app.mokahr.com/social-recruitment/{slug}/{org_id}", slug, enabled)


def feishu(key: str, name: str, slug: str, enabled: bool = True) -> dict:
    """飞书招聘门户：https://<slug>.jobs.feishu.cn。"""
    return _entry(key, name, "feishu", {"base": f"https://{slug}.jobs.feishu.cn"}, enabled)


def workday(key: str, name: str, host: str, tenant: str, site: str, search_text: str = "China") -> dict:
    """Workday CXS：host 为 *.myworkdayjobs.com 域名。"""
    return _entry(key, name, "workday",
                  {"host": host, "tenant": tenant, "site": site, "search_text": search_text})


# ---------------------------------------------------------------------------
# 自建招聘官网
# ---------------------------------------------------------------------------
NATIVE = [
    _entry("tencent", "腾讯", "tencent"),
    _entry("alibaba", "阿里巴巴", "alibaba"),
    _entry("bytedance", "字节跳动", "bytedance"),
    _entry("jd", "京东", "jd"),
    _entry("netease", "网易", "netease"),
    _entry("kuaishou", "快手", "kuaishou"),
    _entry("ctrip", "携程", "ctrip"),
    _entry("bilibili", "哔哩哔哩", "bilibili", {"recruit_type": "social"}),
    _entry("vivo", "vivo", "vivo"),
    _entry("oppo", "OPPO", "oppo"),
    _entry("didi", "滴滴", "didi"),
    _entry("xiaohongshu", "小红书", "xiaohongshu"),
]

# ---------------------------------------------------------------------------
# Moka 招聘 SaaS
# ---------------------------------------------------------------------------
MOKA = [
    # 互联网 / 内容 / 社区
    moka_std("zhihu", "知乎", "zhihu", "78336"),
    moka_std("sohu", "搜狐", "sohu", "43256"),
    moka_std("sina", "新浪", "sina", "43535"),
    moka_std("ifeng", "凤凰网", "ifeng", "7541"),
    moka_std("xunlei", "迅雷", "xunlei", "26599"),
    moka_std("douyu", "斗鱼", "douyu", "7622"),
    moka_std("huya", "虎牙", "huya", "4111"),
    moka_std("58", "58同城", "58", "150952"),
    moka_std("ke", "贝壳", "ke", "168496"),
    moka_std("tuhu", "途虎养车", "tuhu", "6848"),
    # 电商 / 本地生活 / 出行
    moka_std("shein", "SHEIN", "shein", "2933"),
    moka_std("shopee", "Shopee 虾皮", "shopee", "2963"),
    moka_std("meitu", "美图", "meitu", "54137"),
    moka_std("guming", "古茗", "guming", "39376"),
    moka_std("geely", "吉利汽车", "geely", "96123"),
    moka_std("weride", "文远知行", "jingchi", "2138"),
    moka_std("deeproute", "元戎启行", "deeproute", "143885"),
    moka_std("moonshot", "月之暗面 Kimi", "moonshot", "148506"),
    moka("dji", "大疆", "https://apply.careers.dji.com/social-recruitment/dji/170070", "dji"),
    # 游戏
    moka_std("ztgame", "巨人网络", "ztgame", "37485"),
    moka_std("hypergryph", "鹰角网络", "hypergryph", "26325"),
    moka_std("kingnet", "恺英网络", "kingnet", "2247"),
    moka("37", "三七互娱", "https://app.mokahr.com/campus-recruitment/37/58016", "37"),
    moka_std("xishanju", "西山居", "xishanju", "5744"),
    moka_std("yostar", "悠星网络", "yostar", "145292"),
    moka_std("zulong", "祖龙娱乐", "zulong", "25157"),
    moka_std("zlongame", "紫龙游戏", "zlongame", "6102"),
    moka_std("shengqu", "盛趣游戏", "shengqu", "4077"),
    # 企业服务 / 硬件 / 芯片
    moka_std("zte", "中兴通讯", "zte", "47588"),
    moka_std("wps", "金山办公", "wps", "3471"),
    moka_std("skyworth", "创维", "skyworth", "27188"),
    moka_std("ninebot", "九号公司", "ninebot", "45626"),
    moka_std("tuya", "涂鸦智能", "tuya", "3236"),
    moka_std("ecovacs", "科沃斯", "ecovacs", "102402"),
    moka_std("yadea", "雅迪", "yadea", "26984"),
    moka_std("dahua", "大华股份", "dahua", "55997"),
    moka_std("cambricon", "寒武纪", "cambricon", "1113"),
    moka_std("hygon", "海光信息", "hygon", "169938"),
    moka_std("gigadevice", "兆易创新", "gigadevice", "100227"),
    # 安全 / 云 / 数据
    moka("qianxin", "奇安信", "https://app.mokahr.com/campus-recruitment/qianxin/29182", "qianxin"),
    moka_std("nsfocus", "绿盟科技", "nsfocus", "29117"),
    moka_std("sangfor", "深信服", "sangfor", "5367"),
    moka_std("cloudwalk", "云从科技", "cloudwalk", "4871"),
    moka_std("4paradigm", "第四范式", "4paradigm", "102013"),
    moka_std("geekplus", "极智嘉", "geekplus", "5030"),
    # 金融
    moka_std("eastmoney", "东方财富", "eastmoney", "57970"),
    moka_std("xueqiu", "雪球", "xueqiu", "3591"),
    moka_std("webank", "微众银行", "webank", "38244"),
    moka_std("cmb", "招银网络科技", "cmb", "170605"),
    moka_std("zhongan", "众安保险", "zhongan", "102015"),
    # 教育 / 汽车零部件
    moka_std("zuoyebang", "作业帮", "zuoyebang", "41328"),
    moka_std("tal", "好未来", "tal", "118640"),
    moka_std("joyson", "均胜电子", "joyson", "94310"),
]

# ---------------------------------------------------------------------------
# 飞书招聘 SaaS
# ---------------------------------------------------------------------------
FEISHU = [
    feishu("xiaomi", "小米", "mi"),
    feishu("nio", "蔚来", "nio"),
    feishu("xiaopeng", "小鹏汽车", "xiaopeng"),
    feishu("li", "理想汽车", "li"),
    feishu("poizon", "得物", "poizon"),
    feishu("momenta", "Momenta", "momenta"),
    feishu("qcraft", "轻舟智航", "qcraft"),
    feishu("sensetime", "商汤科技", "sensetime"),
    feishu("moonton", "沐瞳科技", "moonton"),
    feishu("xd", "心动网络", "xd"),
    feishu("jtexpress", "极兔速递", "jtexpress"),
    feishu("chagee", "霸王茶姬", "chagee"),
    feishu("01ai", "零一万物", "01ai"),
    feishu("shengshu", "生数科技", "shengshu"),
    feishu("xheart", "Xheart", "xheart"),
    feishu("ziroom", "自如", "ziroom"),
    feishu("tujia", "途家", "tujia"),
    feishu("maimai", "脉脉", "maimai"),
    feishu("haidilao", "海底捞", "haidilao"),
    feishu("coolpad", "酷派科技", "coolpad"),
    feishu("metaapp", "MetaApp", "meta"),
    feishu("feishu", "飞书", "feishu"),
]

# ---------------------------------------------------------------------------
# Workday / 海外大厂
# ---------------------------------------------------------------------------
WORKDAY = [
    workday("nvidia", "英伟达 NVIDIA", "nvidia.wd5.myworkdayjobs.com", "nvidia", "NVIDIAExternalCareerSite"),
    workday("salesforce", "Salesforce", "salesforce.wd12.myworkdayjobs.com", "salesforce", "External_Career_Site"),
    workday("adobe", "Adobe", "adobe.wd5.myworkdayjobs.com", "adobe", "external_experienced"),
    workday("hp", "惠普 HP", "hp.wd5.myworkdayjobs.com", "hp", "ExternalCareerSite"),
    workday("paypal", "PayPal", "paypal.wd1.myworkdayjobs.com", "paypal", "jobs"),
    workday("visa", "Visa", "visa.wd5.myworkdayjobs.com", "visa", "Visa"),
    workday("mastercard", "万事达 Mastercard", "mastercard.wd1.myworkdayjobs.com", "mastercard", "CorporateCareers"),
    workday("3m", "3M", "3m.wd1.myworkdayjobs.com", "3m", "Search"),
    workday("abbott", "雅培 Abbott", "abbott.wd5.myworkdayjobs.com", "abbott", "abbottcareers"),
    workday("pfizer", "辉瑞 Pfizer", "pfizer.wd1.myworkdayjobs.com", "pfizer", "PfizerCareers"),
    workday("novartis", "诺华 Novartis", "novartis.wd3.myworkdayjobs.com", "novartis", "Novartis_Careers"),
    workday("astrazeneca", "阿斯利康 AstraZeneca", "astrazeneca.wd3.myworkdayjobs.com", "astrazeneca", "Careers"),
    workday("gsk", "葛兰素史克 GSK", "gsk.wd5.myworkdayjobs.com", "gsk", "GSKCareers"),
    workday("sanofi", "赛诺菲 Sanofi", "sanofi.wd3.myworkdayjobs.com", "sanofi", "SanofiCareers"),
    workday("unilever", "联合利华 Unilever", "unilever.wd3.myworkdayjobs.com", "unilever",
            "Unilever_Experienced_Professionals"),
]

AMAZON = [
    _entry("amazon", "亚马逊 Amazon", "amazon", {"country": "CHN"}),
]

# ---------------------------------------------------------------------------
# 暂不可用：保留配置，便于后续接口恢复 / 适配
# ---------------------------------------------------------------------------
DISABLED = [
    _entry("baidu", "百度", "baidu", enabled=False),          # 接口已改版，返回空列表
    _entry("meituan", "美团", "meituan", enabled=False),      # 接口返回空列表
    _entry("huawei", "华为", "huawei", enabled=False),        # 登录墙 / 风控
    _entry("antgroup", "蚂蚁集团", "alibaba", enabled=False), # 会复用阿里招聘数据，重复
    _entry("pinduoduo", "拼多多", "moka", enabled=False),     # 端点未开放
    _entry("mihoyo", "米哈游", "moka", enabled=False),        # Moka 站点已关停
    _entry("luckin", "瑞幸咖啡", "feishu", {"base": "https://luckin.jobs.feishu.cn"}, False),  # 无在招岗位
    _entry("huolala", "货拉拉", "feishu", {"base": "https://huolala.jobs.feishu.cn"}, False),  # 无在招岗位
]

COMPANIES = NATIVE + MOKA + FEISHU + WORKDAY + AMAZON + DISABLED
