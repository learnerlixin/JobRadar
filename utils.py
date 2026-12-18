import re
from datetime import datetime, timedelta, timezone

CN_TZ = timezone(timedelta(hours=8))


def strip_html(text) -> str:
    if not text:
        return ""
    if isinstance(text, list):
        text = "\n".join(str(x) for x in text)
    text = str(text)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</(p|div|li|h\d)>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    for ent, ch in (("&nbsp;", " "), ("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&#39;", "'")):
        text = text.replace(ent, ch)
    lines = [ln.strip() for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln)


# 只保留国内城市：英文写法 -> 中文（国外城市不再转换，直接丢弃）
CITY_EN_CN = {
    "beijing": "北京", "shanghai": "上海", "shenzhen": "深圳", "guangzhou": "广州",
    "hangzhou": "杭州", "chengdu": "成都", "chongqing": "重庆", "wuhan": "武汉",
    "xian": "西安", "xi'an": "西安", "nanjing": "南京", "hefei": "合肥",
    "shenyang": "沈阳", "changsha": "长沙", "suzhou": "苏州", "tianjin": "天津",
    "xiamen": "厦门", "qingdao": "青岛", "dalian": "大连", "zhengzhou": "郑州",
    "jinan": "济南", "foshan": "佛山", "dongguan": "东莞", "ningbo": "宁波",
    "wuxi": "无锡", "nantong": "南通", "guilin": "桂林", "zhuhai": "珠海",
    "sanya": "三亚", "haikou": "海口", "nanchang": "南昌", "changchun": "长春",
    "harbin": "哈尔滨", "kunming": "昆明", "urumqi": "乌鲁木齐", "hohhot": "呼和浩特",
    "shijiazhuang": "石家庄", "yantai": "烟台", "jishou": "吉首", "huaian": "淮安",
    "chengmai": "澄迈", "tongren": "铜仁", "tangshan": "唐山", "baoding": "保定",
    "langfang": "廊坊", "handan": "邯郸", "qinhuangdao": "秦皇岛",
    "hong kong": "香港", "hongkong": "香港", "macau": "澳门", "macao": "澳门",
    "taipei": "台北", "taichung": "台中", "kaohsiung": "高雄",
}

PROVINCES = {
    "北京", "天津", "上海", "重庆", "河北", "山西", "辽宁", "吉林", "黑龙江",
    "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南", "湖北", "湖南",
    "广东", "海南", "四川", "贵州", "云南", "陕西", "甘肃", "青海", "宁夏",
    "新疆", "西藏", "广西", "内蒙古", "台湾",
}

FOREIGN = {
    "新加坡", "东京", "大阪", "首尔", "曼谷", "伦敦", "巴黎", "西雅图", "悉尼",
    "墨尔本", "纽约", "旧金山", "洛杉矶", "法兰克福", "柏林", "马德里", "米兰",
    "罗马", "莫斯科", "迪拜", "阿布扎比", "伊斯坦布尔", "多伦多", "温哥华",
    "墨西哥城", "圣保罗", "布宜诺斯艾利斯", "开罗", "吉隆坡", "雅加达", "马尼拉",
    "河内", "福冈", "日本", "美国", "英国", "德国", "法国", "加拿大", "澳大利亚",
    "印度", "韩国", "马来西亚", "泰国", "越南", "菲律宾", "印度尼西亚", "印尼",
    "阿联酋", "沙特", "巴西", "墨西哥", "俄罗斯", "荷兰", "西班牙", "意大利",
    "瑞士", "瑞典", "丹麦", "挪威", "芬兰", "波兰", "爱尔兰", "以色列", "土耳其",
    "南非", "埃及", "新西兰", "圣何塞", "慕尼黑", "波士顿", "芝加哥", "奥斯汀",
    "凤凰城", "波特兰", "圣地亚哥", "达拉斯", "休斯顿", "华盛顿", "亚特兰大",
    "迈阿密", "丹佛", "拉斯维加斯", "底特律", "匹兹堡", "罗利", "牛津", "曼彻斯特",
    "爱丁堡", "都柏林", "阿姆斯特丹", "布鲁塞尔", "苏黎世", "日内瓦", "维也纳",
    "哥本哈根", "斯德哥尔摩", "奥斯陆", "赫尔辛基", "布拉格", "华沙", "布达佩斯",
    "雅典", "里斯本", "巴塞罗那", "京都", "名古屋", "横滨", "神户", "札幌", "釜山",
    "西雅图", "硅谷", "山景城", "帕洛阿尔托", "库比蒂诺", "雷德蒙德",
}

_DISTRICT_SUFFIX = ("新区", "开发区", "高新区", "经开区", "工业园区", "自治县", "自治旗",
                    "地区", "林区", "街道", "区", "县", "旗", "镇", "乡")
_SKIP_WORDS = ("国外", "海外", "境外", "全国", "全球", "海内外", "不限", "远程", "多地",
               "其他", "中国大陆", "总部", "个地点", "locations")

# 县级市 / 市辖区 -> 所属地级市，保证城市只到“市”一级
COUNTY_CITY = {
    "昆山": "苏州", "常熟": "苏州", "张家港": "苏州", "太仓": "苏州",
    "江阴": "无锡", "宜兴": "无锡", "慈溪": "宁波", "余姚": "宁波",
    "义乌": "金华", "东阳": "金华", "永康": "金华", "兰溪": "金华",
    "诸暨": "绍兴", "嵊州": "绍兴", "晋江": "泉州", "石狮": "泉州",
    "顺德": "佛山", "南海": "佛山", "三水": "佛山", "高明": "佛山",
    "宁乡": "长沙", "浏阳": "长沙", "增城": "广州", "从化": "广州",
    "新郑": "郑州", "荥阳": "郑州", "长乐": "福州", "福清": "福州",
    "龙口": "烟台", "莱州": "烟台", "胶州": "青岛", "即墨": "青岛",
    "平度": "青岛", "莱西": "青岛", "溧阳": "常州", "金坛": "常州",
    "丹阳": "镇江", "扬中": "镇江", "句容": "镇江", "靖江": "泰州",
    "泰兴": "泰州", "兴化": "泰州", "海门": "南通", "启东": "南通",
    "如皋": "南通", "海安": "南通", "温岭": "台州", "临海": "台州",
    "玉环": "台州", "瑞安": "温州", "乐清": "温州",
    "余杭": "杭州", "萧山": "杭州", "富阳": "杭州", "临安": "杭州",
    "宝安": "深圳", "龙岗": "深圳", "龙华": "深圳", "坪山": "深圳", "光明": "深圳",
    "浦东": "上海", "闵行": "上海", "宝山": "上海", "嘉定": "上海",
    "松江": "上海", "青浦": "上海", "奉贤": "上海",
    "通州": "北京", "顺义": "北京", "昌平": "北京", "大兴": "北京",
    "房山": "北京", "门头沟": "北京",
    "滨海": "天津", "武清": "天津", "宝坻": "天津", "静海": "天津",
    "两江": "重庆", "渝北": "重庆", "巴南": "重庆", "北碚": "重庆",
}
_MUNICIPALITIES = {"北京", "上海", "天津", "重庆"}

FOREIGN_EN = {
    "singapore", "tokyo", "osaka", "seoul", "bangkok", "london", "paris", "seattle",
    "sydney", "melbourne", "new york", "san francisco", "los angeles", "frankfurt",
    "berlin", "madrid", "milan", "rome", "moscow", "dubai", "abu dhabi", "istanbul",
    "toronto", "vancouver", "mexico city", "sao paulo", "buenos aires", "cairo",
    "kuala lumpur", "jakarta", "manila", "hanoi", "fukuoka", "japan", "usa",
    "united states", "uk", "germany", "france", "canada", "australia", "india",
    "korea", "malaysia", "thailand", "vietnam", "philippines", "indonesia", "uae",
    "saudi arabia", "brazil", "mexico", "russia", "netherlands", "spain", "italy",
    "switzerland", "sweden", "denmark", "norway", "finland", "poland", "ireland",
    "israel", "turkey", "south africa", "egypt", "new zealand", "remote", "overseas",
}


def _clean_city(part: str) -> str:
    p = part.strip().strip("-—–· ")
    if not p:
        return ""
    p = re.sub(r"^(中国|china)[-—–·\s]*", "", p, flags=re.I)
    if not p:
        return ""
    if any(w in p for w in _SKIP_WORDS):
        return ""
    low = p.lower().replace("_", " ")
    if low in FOREIGN_EN:
        return ""
    en = CITY_EN_CN.get(low)
    if en:
        p = en
    if p in FOREIGN or p.lower() in FOREIGN:
        return ""
    # 城市名里不应出现数字或未识别的英文（如 “2 Locations”“Fremont”）
    if re.search(r"\d", p):
        return ""
    if re.search(r"[A-Za-z]", p):
        return ""
    # 必须是中文城市名，过滤 ":"、">" 等标点碎片
    if not re.search(r"[\u4e00-\u9fff]", p):
        return ""
    if "香港" in p:
        return "香港"
    if "澳门" in p:
        return "澳门"
    if "台湾" in p:
        return ""
    # 去掉“省 / 自治区”前缀，只保留后面的城市
    for sep in ("自治区", "省"):
        idx = p.find(sep)
        if idx >= 0:
            p = p[idx + len(sep):].lstrip("-—–· ")
            break
    if not p:
        return ""
    # 取第一个“市”之前的城市名，天然过滤区/县/县级市
    idx = p.find("市")
    if idx > 0:
        return p[:idx].strip("-—–· ")
    if p in _MUNICIPALITIES:
        return p
    if p in PROVINCES or p.endswith(("省", "自治区", "特别行政区")):
        return ""
    if p.endswith(_DISTRICT_SUFFIX):
        return ""
    # “广东深圳”这类无“市”写法：去掉省名后保留城市
    for prov in PROVINCES:
        if p.startswith(prov) and len(p) > len(prov):
            rest = p[len(prov):].strip("-—–· ")
            return "" if rest.endswith(_DISTRICT_SUFFIX) else rest
    if len(p) > 8:
        return ""
    return p


RECRUIT_TYPES = ("社招", "校招", "实习")
_RECRUIT_ALIASES = {
    "社会招聘": "社招", "社招": "社招", "experienced": "社招", "social": "社招",
    "校园招聘": "校招", "校招": "校招", "campus": "校招", "应届": "校招",
    "实习生招聘": "实习", "实习": "实习", "intern": "实习", "internship": "实习",
}


def classify_recruit_type(value: str = "", *context: str, default: str = "社招") -> str:
    """把各平台的招聘类型字段统一成 社招 / 校招 / 实习。

    显式字段优先；没有显式字段时，从标题、职类、描述里推断。
    """
    for raw in (value,) + context:
        text = str(raw or "").strip().lower()
        if not text:
            continue
        for alias, label in _RECRUIT_ALIASES.items():
            if alias.lower() in text:
                return label
    return default


_CATEGORY_BLOCK = {
    "全职", "兼职", "实习", "合同工", "临时工", "劳务", "派遣", "社会招聘", "校园招聘",
    "社招", "校招", "socialr", "social", "campus", "综合类", "不限",
    "无", "未知", "全部",
}
# 顺序敏感：先匹配更具体的职能，再落到技术/其他
_CATEGORY_RULES = (
    ("供应链/制造", ("生产", "制造", "加工", "质量", "工艺", "设备", "供应链", "物流",
                     "采购", "仓储", "计划", "厂务", "精益", "汽车销售与服务")),
    ("设计", ("设计", "视觉", "交互", "ui", "ux", "美术", "动画", "原画", "平面")),
    ("产品", ("产品",)),
    ("运营", ("运营",)),
    ("市场", ("市场", "营销", "品牌", "公关", "媒介", "广告", "增长")),
    ("销售", ("销售", "商务", "business development", "bd", "客户", "渠道", "门店", "拓展")),
    ("保险", ("保险",)),
    ("金融", ("金融", "银行", "证券", "基金", "投资", "理财", "风控")),
    ("职能", ("职能", "人力", "hr", "招聘", "财务", "会计", "法务", "行政", "战略", "审计",
              "合规", "支持")),
    ("教育", ("教育", "教师", "教研", "课程", "培训")),
    ("医疗", ("医疗", "医药", "临床", "医生", "护理", "药学", "生物")),
    ("客服", ("客服", "售后", "服务")),
    ("技术研发", ("研发", "技术", "算法", "后端", "前端", "客户端", "测试", "安全", "运维",
                  "基础架构", "数据", "软件", "硬件", "嵌入式", "结构", "电子", "电气",
                  "机械", "工程", "信息", "it", "开发", "研究")),
)


def _category_of(text: str) -> str:
    low = str(text or "").strip().lower()
    if not low or low in _CATEGORY_BLOCK:
        return ""
    for family, keywords in _CATEGORY_RULES:
        if any(k in low for k in keywords):
            return family
    return ""


def normalize_category(value: str = "", *context: str) -> str:
    """把杂乱的职类收敛成固定职能；原值无效时再从标题等上下文推断。"""
    for raw in (value,) + context:
        family = _category_of(raw)
        if family:
            return family
    return "其他"


def normalize_city(text) -> str:
    """城市归一化：只保留国内、城市一级；去掉省份、区县与国外城市。"""
    if not text:
        return ""
    s = str(text).strip()
    if not s:
        return ""
    whole = CITY_EN_CN.get(s.lower().replace("_", " "))
    if whole:
        return whole
    if s.lower() in FOREIGN_EN:
        return ""
    parts: list[str] = []
    for raw in re.split(r"[,，、;；/|·\-—–\s]+", s):
        city = _clean_city(raw)
        city = COUNTY_CITY.get(city, city)
        if city and city not in parts:
            parts.append(city)
    return ",".join(parts)


def normalize_time(value) -> str:
    if value is None:
        return ""
    if isinstance(value, (int, float)):
        return _from_ts(float(value))
    s = str(value).strip()
    if not s:
        return ""
    if re.fullmatch(r"\d{10}", s):
        return _from_ts(int(s))
    if re.fullmatch(r"\d{13}", s):
        return _from_ts(int(s) / 1000)
    s = s.replace("T", " ").replace("Z", "")
    s = re.sub(r"\+08:?00$", "", s)
    s = re.sub(r"\.\d+$", "", s)
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d", "%Y.%m.%d", "%Y/%m/%d %H:%M:%S", "%Y/%m/%d", "%Y年%m月%d日", "%B %d, %Y", "%d %B %Y"):
        try:
            d = datetime.strptime(s, fmt)
        except ValueError:
            continue
        if fmt in ("%Y-%m-%d", "%Y.%m.%d", "%Y/%m/%d", "%Y年%m月%d日", "%B %d, %Y", "%d %B %Y"):
            return d.strftime("%Y-%m-%d")
        return d.strftime("%Y-%m-%d %H:%M")
    return ""


def _from_ts(ts: float) -> str:
    try:
        d = datetime.fromtimestamp(ts, tz=CN_TZ)
        return d.strftime("%Y-%m-%d %H:%M")
    except Exception:
        return ""


_EDU_BASES = ("博士", "硕士", "研究生", "本科", "大专", "专科", "MBA")
_EDU_ALIAS = {"研究生": "硕士", "专科": "大专"}


def extract_edu(*texts) -> str:
    """从岗位要求文本中提取学历要求，如“本科及以上”。"""
    for text in texts:
        if not text:
            continue
        s = str(text)
        if re.search(r"学历不限|不限学历|专业不限.{0,6}学历", s):
            return "学历不限"
        m = re.search(r"(" + "|".join(_EDU_BASES) + r")\s*(?:及|或)?\s*以上", s)
        if m:
            return _EDU_ALIAS.get(m.group(1), m.group(1)) + "及以上"
        m = re.search(r"学历(?:要求)?[：:为\s]*(" + "|".join(_EDU_BASES) + r")", s)
        if m:
            return _EDU_ALIAS.get(m.group(1), m.group(1)) + "及以上"
    return ""


def extract_exp(*texts) -> str:
    """从岗位要求文本中提取工作年限要求，如“5-10年”“3年以上”。"""
    for text in texts:
        if not text:
            continue
        s = str(text)
        m = re.search(r"(\d+)\s*[-~至到]\s*(\d+)\s*年", s)
        if m:
            lo, hi = int(m.group(1)), int(m.group(2))
            if 0 < lo < hi <= 50:
                return f"{lo}-{hi}年"
        m = re.search(r"(\d+)\s*年(?:以上|及以上)", s)
        if m and 0 < int(m.group(1)) <= 50:
            return f"{m.group(1)}年以上"
        m = re.search(r"(\d+)\s*\+\s*年", s)
        if m and 0 < int(m.group(1)) <= 50:
            return f"{m.group(1)}年以上"
        if re.search(r"\d+\s*\+?\s*年.{0,6}经验", s) and not re.search(r"经验.{0,4}\d+\s*年", s):
            m = re.search(r"(\d+)\s*\+?\s*年.{0,6}经验", s)
            if m and 0 < int(m.group(1)) <= 50:
                return f"{m.group(1)}年以上"
    return ""


def pick_names(value) -> str:
    if not value:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        for key in ("names", "name", "list", "zh_name"):
            if key in value:
                return pick_names(value[key])
        return ""
    if isinstance(value, list):
        parts = []
        for item in value:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                nm = item.get("name") or item.get("en_name") or item.get("text") or item.get("title")
                if nm:
                    parts.append(str(nm))
        return ",".join(dict.fromkeys(p for p in parts if p))
    return str(value)
