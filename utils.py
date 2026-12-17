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


CITY_EN_CN = {
    "beijing": "北京", "shanghai": "上海", "shenzhen": "深圳", "guangzhou": "广州",
    "hangzhou": "杭州", "chengdu": "成都", "chongqing": "重庆", "wuhan": "武汉",
    "xian": "西安", "nanjing": "南京", "hefei": "合肥", "shenyang": "沈阳",
    "changsha": "长沙", "suzhou": "苏州", "tianjin": "天津", "xiamen": "厦门",
    "qingdao": "青岛", "dalian": "大连", "zhengzhou": "郑州", "jinan": "济南",
    "foshan": "佛山", "dongguan": "东莞", "ningbo": "宁波", "wuxi": "无锡",
    "hong kong": "香港", "taipei": "台北", "singapore": "新加坡", "tokyo": "东京",
    "osaka": "大阪", "seoul": "首尔", "bangkok": "曼谷", "london": "伦敦",
    "paris": "巴黎", "seattle": "西雅图", "sydney": "悉尼", "melbourne": "墨尔本",
    "nantong": "南通", "guilin": "桂林", "zhuhai": "珠海", "sanya": "三亚",
    "haikou": "海口", "nanchang": "南昌", "changchun": "长春", "harbin": "哈尔滨",
    "kunming": "昆明", "urumqi": "乌鲁木齐", "hohhot": "呼和浩特", "fukuoka": "福冈",
    "shijiazhuang": "石家庄", "yantai": "烟台", "jishou": "吉首", "huaian": "淮安",
    "chengmai": "澄迈", "tongren": "铜仁", "hongkong": "香港", "tangshan": "唐山",
    "baoding": "保定", "langfang": "廊坊", "handan": "邯郸", "qinhuangdao": "秦皇岛",
    "kuala lumpur": "吉隆坡", "jakarta": "雅加达", "manila": "马尼拉", "hanoi": "河内",
    "new york": "纽约", "san francisco": "旧金山", "los angeles": "洛杉矶",
    "frankfurt": "法兰克福", "berlin": "柏林", "madrid": "马德里", "milan": "米兰",
    "rome": "罗马", "moscow": "莫斯科", "dubai": "迪拜", "abu dhabi": "阿布扎比",
    "istanbul": "伊斯坦布尔", "toronto": "多伦多", "vancouver": "温哥华",
    "mexico city": "墨西哥城", "sao paulo": "圣保罗", "buenos aires": "布宜诺斯艾利斯",
    "cairo": "开罗", "jakarta": "雅加达", "taichung": "台中", "kaohsiung": "高雄",
}


def normalize_city(text) -> str:
    """城市字段归一化：拆分多城市、英文转中文、去“市”后缀、去重。"""
    if not text:
        return ""
    s = str(text).strip()
    if not s:
        return ""
    parts: list[str] = []
    for raw in re.split(r"[,，、;；/|]+", s):
        part = raw.strip()
        if not part:
            continue
        part = CITY_EN_CN.get(part.lower()) or part
        if part.endswith("市") and len(part) >= 3:
            part = part[:-1]
        if part not in parts:
            parts.append(part)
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
