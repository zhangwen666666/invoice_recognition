import re
from typing import Optional


def handle_none_str(value: any) -> any:
    """如果值是字符串"None"（含前后空格），转为None；否则返回原值"""
    if isinstance(value, str) and value.strip() == "None":
        return None
    return value


def normalize_date(date_str: str) -> Optional[str]:
    """
    标准化日期格式（统一转为 YYYY-MM-DD）
    匹配两种合法格式：
    1. 年-月-日（支持 2010年10月21日、2010年10月21、2010-10-21）
    2. 年-月（支持 2010年10月、2010-10）
    :param date_str:
    :return:
    """
    date_pattern = re.compile(r'^(\d{4})[年-](\d{1,2})(?:[月-](\d{1,2})[日]?)?$')
    match = date_pattern.fullmatch(str(date_str).strip())

    if not match:
        # 未匹配到年-月 或 年-月-日（如仅年、乱码），返回None
        return None

    year, month, day = match.groups()  # day 可能为 None（仅年-月时）
    # 校验年、月的合法性（必须存在且有效）
    try:
        year_int = int(year)
        month_int = int(month)
        # 年份：1900-2100，月份：1-12
        if not (1900 <= year_int <= 2100 and 1 <= month_int <= 12):
            return None

        # 若有日，校验日的合法性（1-31）
        if day is not None:
            day_int = int(day)
            if not (1 <= day_int <= 31):
                return None
            # 年-月-日格式：补零为 YYYY-MM-DD
            return f"{year_int:04d}-{month_int:02d}-{day_int:02d}"
        else:
            # 仅年-月格式：补零为 YYYY-MM
            return f"{year_int:04d}-{month_int:02d}"

    except ValueError:
        # 年/月/日转换为数字失败（如含非数字字符），返回None
        return None


def clean_amount(amount_str: str) -> Optional[str]:
    """
    清理金额单位（去掉￥、$、元，保留两位小数）
    :param amount_str:
    :return:
    """
    cleaned = str(amount_str).strip()
    cleaned = cleaned.replace("¥", "").replace("$", "").replace("元", "").replace("￥", "")
    cleaned = cleaned.strip()
    if not cleaned:
        return None
    try:
        return f"{float(cleaned):.2f}"
    except (ValueError, TypeError):
        return None


def clean_distance(distance_str: str) -> Optional[str]:
    """
    清理里程单位（去掉km，保留数字）
    :param distance_str:
    :return:
    """
    # 提取数字（支持整数/小数，如 8km、8.1km）
    distance_match = re.search(r'(\d+\.?\d*)', str(distance_str))
    return distance_match.group(1) if distance_match else None


def process_taxi_num(taxi_num: str) -> Optional[str]:
    """
    将车牌号中的 '.' 和 '-' 替换为 '·'
    :param taxi_num:
    :return:
    """
    return str(taxi_num).replace(".", "·").replace("-", "·")
