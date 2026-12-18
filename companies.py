"""Job Radar 数据源公司注册表。

所有公司集中在这一个文件里维护，先按公司类型分组，组内再按采集平台选择：

  - 自建官网：native(...) / 直接 _entry(...)
  - Moka 招聘 SaaS：moka() / moka_std()
  - 飞书招聘 SaaS：feishu()
  - 北森 iTalent：beisen()（*.zhiye.com 或企业自有域名）
  - 大易 Dayee：dayee()（*.hotjob.cn 或企业自有域名）
  - Workday / Amazon：workday() / amazon()

新增数据源：在对应公司类型的分组里追加一行即可。
`enabled=False` 表示保留配置但暂不抓取（登录墙 / 接口改版 / 站点关停）。
"""


def _entry(key: str, name: str, crawler: str, params: dict | None = None, enabled: bool = True) -> dict:
    item = {"key": key, "name": name, "crawler": crawler}
    if params:
        item["params"] = params
    if not enabled:
        item["enabled"] = False
    return item


def moka(key: str, name: str, page_url: str, org_id: str, enabled: bool = True) -> dict:
    return _entry(key, name, "moka", {"page_url": page_url, "org_id": org_id}, enabled)


def moka_std(key: str, name: str, slug: str, org_id: str, enabled: bool = True) -> dict:
    return moka(key, name, f"https://app.mokahr.com/social-recruitment/{slug}/{org_id}", slug, enabled)


def feishu(key: str, name: str, slug: str, enabled: bool = True) -> dict:
    return _entry(key, name, "feishu", {"base": f"https://{slug}.jobs.feishu.cn"}, enabled)


def beisen(key: str, name: str, host: str, enabled: bool = True) -> dict:
    """北森招聘门户；host 可以是 xxx.zhiye.com，也可以是企业自有域名。"""
    base = host if host.startswith("http") else f"https://{host}"
    return _entry(key, name, "beisen", {"base": base}, enabled)


def dayee(key: str, name: str, host: str, suite: str = "", enabled: bool = True) -> dict:
    """大易招聘门户；suite 为 /SU 后面的 24 位十六进制串（可留空自动探测）。"""
    params = {"host": host}
    if suite:
        params["suite"] = suite
    return _entry(key, name, "dayee", params, enabled)


def workday(key: str, name: str, host: str, tenant: str, site: str, search_text: str = "China") -> dict:
    return _entry(key, name, "workday",
                  {"host": host, "tenant": tenant, "site": site, "search_text": search_text})


def amazon(key: str, name: str, country: str = "CHN") -> dict:
    return _entry(key, name, "amazon", {"country": country})


def group(name: str, items: list[dict]) -> list[dict]:
    for item in items:
        item["group"] = name
    return items


GROUP_ORDER = [
    "互联网", "硬件与芯片", "汽车与出行", "游戏", "金融与保险",
    "企业服务与安全", "通信与制造", "AI 与机器人", "消费与物流",
    "教育", "外企", "其他",
]


COMPANIES = (
    group("互联网", [
        _entry("tencent", "腾讯", "tencent"),
        _entry("alibaba", "阿里巴巴", "alibaba"),
        _entry("bytedance", "字节跳动", "bytedance"),
        _entry("jd", "京东", "jd"),
        _entry("netease", "网易", "netease"),
        _entry("kuaishou", "快手", "kuaishou"),
        _entry("ctrip", "携程", "ctrip"),
        _entry("bilibili", "哔哩哔哩", "bilibili", {"recruit_type": "social"}),
        _entry("xiaohongshu", "小红书", "xiaohongshu"),
        _entry("didi", "滴滴", "didi"),
        feishu("xiaomi", "小米", "mi"),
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
        moka_std("shein", "SHEIN", "shein", "2933"),
        moka_std("shopee", "Shopee 虾皮", "shopee", "2963"),
        moka_std("meitu", "美图", "meitu", "54137"),
        moka_std("guming", "古茗", "guming", "39376"),
        beisen("iqiyi", "爱奇艺", "iqiyi.zhiye.com"),
        beisen("ximalaya", "喜马拉雅", "jobs.ximalaya.com"),
        beisen("hellobike", "哈啰", "hellobike.zhiye.com"),
        beisen("huolala", "货拉拉", "huolala.zhiye.com"),
        feishu("maimai", "脉脉", "maimai"),
        feishu("metaapp", "MetaApp", "meta"),
        feishu("tujia", "途家", "tujia"),
        feishu("ziroom", "自如", "ziroom"),
    ])
    + group("硬件与芯片", [
        _entry("vivo", "vivo", "vivo"),
        _entry("oppo", "OPPO", "oppo"),
        moka_std("zte", "中兴通讯", "zte", "47588"),
        moka_std("skyworth", "创维", "skyworth", "27188"),
        moka_std("ninebot", "九号公司", "ninebot", "45626"),
        moka_std("tuya", "涂鸦智能", "tuya", "3236"),
        moka_std("ecovacs", "科沃斯", "ecovacs", "102402"),
        moka_std("yadea", "雅迪", "yadea", "26984"),
        moka_std("cambricon", "寒武纪", "cambricon", "1113"),
        moka_std("hygon", "海光信息", "hygon", "169938"),
        moka_std("gigadevice", "兆易创新", "gigadevice", "100227"),
        beisen("dahua", "大华股份", "dahua.zhiye.com"),
        beisen("h3c", "新华三", "h3c.zhiye.com"),
        beisen("sugon", "中科曙光", "sugon.zhiye.com"),
        beisen("novastar", "诺瓦星云", "novastar.zhiye.com"),
        beisen("yealink", "亿联网络", "yealink.zhiye.com"),
        beisen("aac", "瑞声科技", "aac.zhiye.com"),
        beisen("boe", "京东方", "boe.zhiye.com"),
        beisen("asustek", "华硕", "asustek.zhiye.com"),
        feishu("coolpad", "酷派科技", "coolpad"),
        dayee("honor", "荣耀", "career.honor.com", "60eea919bef57c1023f6fe78"),
    ])
    + group("汽车与出行", [
        feishu("nio", "蔚来", "nio"),
        feishu("xiaopeng", "小鹏汽车", "xiaopeng"),
        feishu("li", "理想汽车", "li"),
        moka_std("geely", "吉利汽车", "geely", "96123"),
        moka_std("weride", "文远知行", "jingchi", "2138"),
        moka_std("deeproute", "元戎启行", "deeproute", "143885"),
        feishu("momenta", "Momenta", "momenta"),
        feishu("qcraft", "轻舟智航", "qcraft"),
        feishu("ponyai", "小马智行", "ponyai"),
        moka_std("tesla", "特斯拉", "tesla", "46129"),
    ])
    + group("游戏", [
        moka_std("ztgame", "巨人网络", "ztgame", "37485"),
        moka_std("hypergryph", "鹰角网络", "hypergryph", "26325"),
        moka_std("kingnet", "恺英网络", "kingnet", "2247"),
        moka("37", "三七互娱", "https://app.mokahr.com/campus-recruitment/37/58016", "37", enabled=False),
        moka_std("xishanju", "西山居", "xishanju", "5744"),
        moka_std("yostar", "悠星网络", "yostar", "145292"),
        moka_std("zulong", "祖龙娱乐", "zulong", "25157"),
        moka_std("zlongame", "紫龙游戏", "zlongame", "6102"),
        moka_std("shengqu", "盛趣游戏", "shengqu", "4077"),
        feishu("moonton", "沐瞳科技", "moonton"),
        feishu("xd", "心动网络", "xd"),
        moka_std("pwrd", "完美世界", "pwrd", "142341"),
    ])
    + group("金融与保险", [
        moka_std("webank", "微众银行", "webank", "38244"),
        moka_std("cmb", "招银网络科技", "cmb", "170605"),
        moka_std("eastmoney", "东方财富", "eastmoney", "57970"),
        moka_std("xueqiu", "雪球", "xueqiu", "3591"),
        moka_std("zhongan", "众安保险", "zhongan", "102015"),
        beisen("picc", "中国人保", "picc.zhiye.com"),
        beisen("cjzq", "长江证券", "cjzq.zhiye.com"),
        beisen("jobtaikang", "泰康人寿", "jobtaikang.zhiye.com"),
        beisen("cmhk", "招商局集团", "cmhk.zhiye.com"),
        dayee("citicbank", "中信银行信用卡中心", "citicbank.hotjob.cn"),
    ])
    + group("企业服务与安全", [
        moka_std("wps", "金山办公", "wps", "3471"),
        moka("qianxin", "奇安信", "https://app.mokahr.com/campus-recruitment/qianxin/29182", "qianxin", enabled=False),
        moka_std("nsfocus", "绿盟科技", "nsfocus", "29117"),
        moka_std("sangfor", "深信服", "sangfor", "5367"),
        moka_std("cloudwalk", "云从科技", "cloudwalk", "4871"),
        moka_std("4paradigm", "第四范式", "4paradigm", "102013"),
        moka_std("geekplus", "极智嘉", "geekplus", "5030"),
        beisen("venustech", "启明星辰", "venustech.zhiye.com"),
        beisen("topsec", "天融信", "topsec.zhiye.com"),
        beisen("ygsoft", "远光软件", "ygsoft.zhiye.com"),
        moka_std("glodon", "广联达", "glodon", "1751"),
        feishu("feishu", "飞书", "feishu"),
    ])
    + group("通信与制造", [
        beisen("sany", "三一集团", "sany.zhiye.com"),
        beisen("iflytek", "科大讯飞", "iflytek.zhiye.com"),
        beisen("cmi", "中国移动（中移互联网）", "cmi.zhiye.com"),
        dayee("goertek", "歌尔股份", "goertek.hotjob.cn"),
        moka_std("joyson", "均胜电子", "joyson", "94310"),
        beisen("deppon", "德邦快递", "deppon.zhiye.com"),
    ])
    + group("AI 与机器人", [
        feishu("sensetime", "商汤科技", "sensetime"),
        feishu("01ai", "零一万物", "01ai"),
        feishu("shengshu", "生数科技", "shengshu"),
        feishu("xheart", "Xheart", "xheart"),
        moka_std("moonshot", "月之暗面 Kimi", "moonshot", "148506"),
        moka_std("baai", "北京智源人工智能研究院", "baai", "42173"),
        feishu("bambulab", "拓竹科技", "bambulab"),
    ])
    + group("消费与物流", [
        feishu("chagee", "霸王茶姬", "chagee"),
        feishu("haidilao", "海底捞", "haidilao"),
        feishu("jtexpress", "极兔速递", "jtexpress"),
        moka_std("manbang", "满帮集团", "manbang", "46269"),
        moka("dji", "大疆", "https://apply.careers.dji.com/social-recruitment/dji/170070", "dji"),
    ])
    + group("教育", [
        moka_std("zuoyebang", "作业帮", "zuoyebang", "41328"),
        moka_std("tal", "好未来", "tal", "118640"),
    ])
    + group("外企", [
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
        amazon("amazon", "亚马逊 Amazon"),
    ])
    + group("其他", [
        _entry("baidu", "百度", "baidu", enabled=False),
        _entry("meituan", "美团", "meituan", enabled=False),
        _entry("huawei", "华为", "huawei", enabled=False),
        _entry("antgroup", "蚂蚁集团", "alibaba", enabled=False),
        _entry("pinduoduo", "拼多多", "moka", enabled=False),
        _entry("mihoyo", "米哈游", "moka", enabled=False),
        _entry("luckin", "瑞幸咖啡", "feishu", {"base": "https://luckin.jobs.feishu.cn"}, False),
    ])
)

COMPANIES = [c for c in COMPANIES if c]
COMPANY_BY_NAME = {c["name"]: c for c in COMPANIES}

# 公司规模（员工数量级，用于数据源与公司下拉排序；非精确值）
SCALE = {
    "腾讯": 110000, "阿里巴巴": 200000, "字节跳动": 150000, "京东": 500000,
    "网易": 30000, "快手": 30000, "携程": 30000, "哔哩哔哩": 10000,
    "小红书": 10000, "滴滴": 20000, "小米": 35000, "知乎": 3000,
    "搜狐": 5000, "新浪": 10000, "凤凰网": 3000, "迅雷": 1000,
    "斗鱼": 2000, "虎牙": 2000, "58同城": 20000, "贝壳": 100000,
    "途虎养车": 5000, "SHEIN": 10000, "Shopee 虾皮": 10000, "美图": 2000,
    "古茗": 5000, "爱奇艺": 10000, "喜马拉雅": 3000, "哈啰": 5000,
    "货拉拉": 10000, "脉脉": 500, "MetaApp": 500, "途家": 1000, "自如": 10000,
    "vivo": 30000, "OPPO": 30000, "中兴通讯": 70000, "创维": 30000,
    "九号公司": 5000, "涂鸦智能": 3000, "科沃斯": 10000, "雅迪": 10000,
    "寒武纪": 2000, "海光信息": 5000, "兆易创新": 2000, "大华股份": 20000,
    "新华三": 20000, "中科曙光": 10000, "诺瓦星云": 2000, "亿联网络": 5000,
    "瑞声科技": 50000, "京东方": 100000, "华硕": 17000, "酷派科技": 1000,
    "荣耀": 14000, "蔚来": 30000, "小鹏汽车": 20000, "理想汽车": 30000,
    "吉利汽车": 120000, "文远知行": 1000, "元戎启行": 500, "Momenta": 1000,
    "轻舟智航": 500, "小马智行": 1000, "特斯拉": 20000,
    "巨人网络": 4000, "鹰角网络": 1000, "恺英网络": 1000, "三七互娱": 4000,
    "西山居": 2000, "悠星网络": 500, "祖龙娱乐": 1000, "紫龙游戏": 1000,
    "盛趣游戏": 2000, "沐瞳科技": 1000, "心动网络": 1000, "完美世界": 4000,
    "微众银行": 4000, "招银网络科技": 8000, "东方财富": 6000, "雪球": 1000,
    "众安保险": 5000, "中国人保": 200000, "长江证券": 6000, "泰康人寿": 50000,
    "招商局集团": 200000, "中信银行信用卡中心": 10000, "金山办公": 5000,
    "奇安信": 10000, "绿盟科技": 5000, "深信服": 10000, "云从科技": 1000,
    "第四范式": 1000, "极智嘉": 1000, "启明星辰": 5000, "天融信": 5000,
    "远光软件": 5000, "广联达": 10000, "飞书": 5000, "三一集团": 30000,
    "科大讯飞": 15000, "中国移动（中移互联网）": 10000, "歌尔股份": 80000,
    "均胜电子": 50000, "德邦快递": 70000, "商汤科技": 3000, "零一万物": 300,
    "生数科技": 200, "Xheart": 200, "月之暗面 Kimi": 200,
    "北京智源人工智能研究院": 200, "拓竹科技": 1000, "霸王茶姬": 5000,
    "海底捞": 100000, "极兔速递": 10000, "满帮集团": 5000, "大疆": 14000,
    "作业帮": 10000, "好未来": 10000,
    "英伟达 NVIDIA": 30000, "Salesforce": 80000, "Adobe": 30000, "惠普 HP": 50000,
    "PayPal": 20000, "Visa": 30000, "万事达 Mastercard": 30000, "3M": 60000,
    "雅培 Abbott": 100000, "辉瑞 Pfizer": 80000, "诺华 Novartis": 70000,
    "阿斯利康 AstraZeneca": 80000, "葛兰素史克 GSK": 70000,
    "赛诺菲 Sanofi": 90000, "联合利华 Unilever": 100000, "亚马逊 Amazon": 500000,
    "百度": 30000, "美团": 100000, "华为": 200000, "蚂蚁集团": 50000,
    "拼多多": 20000, "米哈游": 5000, "瑞幸咖啡": 30000,
}

for _c in COMPANIES:
    _c["size"] = SCALE.get(_c["name"], 1000)
