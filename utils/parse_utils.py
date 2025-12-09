import re
from typing import Optional, List, Dict, Type
from pydantic import BaseModel


def handle_none_str(value: any) -> any:
    """
    严格版：
    - 仅字符串类型会被处理（"None"/空串→None）
    - 非字符串类型（包括None）→ 原样返回
    """
    if isinstance(value, str):
        stripped_val = value.strip()
        if stripped_val == "None" or stripped_val == "":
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
    清理金额单位（去掉￥、$、元，保留小数规则：
    - 纯数字整数：至少保留两位小数（如100 → 100.00）
    - 纯数字浮点数：保留所有原始小数位（如100.5 → 100.5；100.123 → 100.123）
    - 非纯数字：返回None
    :param amount_str: 原始金额字符串
    :return: 清洗后的金额字符串 / None
    """
    # 1. 清洗：去除符号、空格
    if amount_str is None:
        return None
    cleaned = str(amount_str).strip()
    cleaned = (cleaned.replace("¥", "").replace("$", "")
               .replace("元", "").replace("￥", "").replace("CNY ", "")
               .strip())

    # 2. 空值判断
    if not cleaned:
        return None

    # 3. 判断是否为纯数字（兼容整数/浮点数，排除多小数点、字母等）
    def is_pure_numeric(s: str) -> bool:
        try:
            float(s)
            # 额外校验：避免多个小数点（如"100.12.34"转float不报错，但实际非法）
            return s.count(".") <= 1 and not s.startswith(".") and not s.endswith(".")
        except (ValueError, TypeError):
            return False

    if not is_pure_numeric(cleaned):
        return None

    # 4. 处理小数位：整数补两位小数，浮点数保留所有小数位
    if "." in cleaned:
        # 浮点数：直接返回原始小数位
        return cleaned
    else:
        # 整数：补两位小数
        return f"{cleaned}.00"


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


def merge_dict_list(dict_list: List[Dict]) -> Dict:
    """
    合并字典列表（至少2个字典），优先保留后面字典的内容
    规则：
    1. 若同一key在多个字典中出现，后一个字典的非空值覆盖前一个的空值；
    2. 若同一key在多个字典中都非空，保留最后一个字典的值；
    3. 仅在部分字典中出现的key，保留对应值（后出现的优先）；
    :param dict_list: 字典列表（至少包含2个字典）
    :return: 合并后的字典
    :raises ValueError: 字典列表长度小于2时抛出异常
    """
    # 校验输入：至少2个字典
    if len(dict_list) < 2:
        raise ValueError("字典列表长度必须≥2")

    # 步骤1：初始化合并结果为最后一个字典（优先级最高）
    merged_dict = dict_list[-1].copy()

    # 步骤2：逆序遍历前面的所有字典（从倒数第二个到第一个），按规则合并
    for d in reversed(dict_list[:-1]):
        # 获取当前遍历字典和已合并字典的所有键
        all_keys = set(d.keys()).union(set(merged_dict.keys()))

        temp_dict = {}
        for key in all_keys:
            # val_current：当前遍历的字典值；val_merged：已合并的字典值（后一个字典）
            val_current = d.get(key, None)
            val_merged = merged_dict.get(key, None)

            # 核心规则（优先保留后一个字典的内容）：
            # 规则1：key仅在当前字典出现 → 保留当前值
            if key in d and key not in merged_dict:
                temp_dict[key] = val_current
            # 规则2：key仅在已合并字典出现 → 保留已合并值（后一个字典）
            elif key not in d and key in merged_dict:
                temp_dict[key] = val_merged
            # 规则3：key在两个字典都出现
            else:
                # 3.1 已合并值非空 → 保留（后一个字典优先）
                if val_merged is not None:
                    temp_dict[key] = val_merged
                # 3.2 已合并值为空，当前值非空 → 取当前值补充
                elif val_merged is None and val_current is not None:
                    temp_dict[key] = val_current
                # 3.3 都为空 → 保留None
                else:
                    temp_dict[key] = None

        # 更新合并结果
        merged_dict = temp_dict

    return merged_dict


def merge_detail_list(dict_list: List[Dict[str, List]], model_cls: Type[BaseModel], target_key: str) -> Dict[str, List]:
    """
    合并字典列表中所有CommodityDetailList对应的value列表
    输入：字典列表（例如：每个字典的key为CommodityDetailList，value为CommodityDetail对象列表）
    输出：合并后的字典（key=CommodityDetailList，value为所有对象拼接后的列表）

    :param model_cls: 字典的value中对象的类型
    :param target_key: 字典的key
    :param dict_list: 待合并的字典列表
    :return: 合并后的字典
    :raises ValueError: 字典key/value类型不符合要求时抛出异常
    """
    # 初始化合并后的列表
    merged_details = []
    # 目标key（固定为CommodityDetailList）
    target_key = target_key

    # 遍历每个字典，按规则合并
    for single_dict in dict_list:
        # 1. 校验当前字典是否仅包含目标key
        if list(single_dict.keys()) != [target_key]:
            raise ValueError(
                f"字典必须仅包含 '{target_key}' 一个key，当前字典的key为：{list(single_dict.keys())}"
            )

        # 2. 取出当前字典的value并校验是否为列表
        current_detail_list = single_dict[target_key]
        if not isinstance(current_detail_list, list):
            raise ValueError(
                f"'{target_key}' 的值必须是列表类型，当前类型：{type(current_detail_list)}"
            )

        # # 3. 校验列表中的元素是否为CommodityDetail对象
        for item in current_detail_list:
            if not isinstance(item, model_cls):
                raise ValueError(
                    f"列表元素必须是{model_cls}对象，当前元素类型：{type(item)}"
                )

        # 4. 拼接列表（核心逻辑：保留所有元素和原始顺序）
        merged_details.extend(current_detail_list)

    # 5. 返回合并后的字典
    return {target_key: merged_details}


def parse_details(
        raw_data: dict,
        model_cls: Type[BaseModel],
        field_mapping: Dict[str, str],
) -> List[BaseModel]:
    """
    解析商品明细数据（兼容单条字符串/多条列表，字段缺失自动设为None）
    :param raw_data: 原始JSON字典（包含项目名称、规格型号等字段）
    :param model_cls: 要封装的Pydantic模型类
    :param field_mapping: 原始字段名到模型属性名的映射
    :return: 传入模型类的实例列表（如List[CommodityDetail]）
    """
    detail_list: List[BaseModel] = []
    target_keys = list(field_mapping.keys())
    # 3. 取第一个存在的字段判断值类型（避免因第一个字段缺失导致判断失败）
    judge_key = None
    for key in target_keys:
        if key in raw_data:
            judge_key = key
            break
    if not judge_key:
        return detail_list

    # 4. 判断值类型（字符串/列表）
    judge_value = raw_data[judge_key]
    if isinstance(judge_value, str):
        # 场景1：单条明细（字段值为字符串）
        detail_kwargs = {}
        for raw_key in target_keys:
            # 原始字段值 → 处理空值 → 映射到模型属性名
            val = raw_data.get(raw_key, None)
            processed_val = handle_none_str(val)
            model_field = field_mapping.get(raw_key)  # 拿到模型对应的属性名
            if model_field:  # 仅处理有映射的字段
                detail_kwargs[model_field] = processed_val
        # 封装为传入的模型类实例
        single_detail = model_cls(**detail_kwargs)
        detail_list.append(single_detail)

    elif isinstance(judge_value, list):
        # 场景2：多条明细（字段值为列表）
        # 计算各字段列表长度（缺失字段视为长度0）
        field_lengths = {}
        for key in target_keys:
            val = raw_data.get(key, [])
            field_lengths[key] = len(val) if isinstance(val, list) else 0
        min_length = min([l for l in field_lengths.values() if l > 0], default=0)

        # 长度不一致提示（不报错）
        # if len(set(field_lengths.values())) > 1:
        #     print(f"提示：商品明细字段长度不一致 → {field_lengths}，已按最短长度({min_length}条)解析")

        # 遍历封装为模型实例
        for idx in range(min_length):
            detail_kwargs = {}
            for raw_key in target_keys:
                model_field = field_mapping.get(raw_key)
                if not model_field:
                    continue  # 跳过无映射的字段
                # 处理列表值：下标越界/值为"None" → 设为None
                val = raw_data.get(raw_key, [None])
                if isinstance(val, list) and idx < len(val):
                    processed_val = handle_none_str(val[idx])
                else:
                    processed_val = None
                detail_kwargs[model_field] = processed_val
            # 实例化传入的模型类
            detail_obj = model_cls(**detail_kwargs)
            detail_list.append(detail_obj)

    else:
        # 不支持的类型 → 返回空列表（不报错）
        # print(f"提示：不支持的商品明细值类型 {type(judge_value)}，返回空列表")
        raise ValueError("不支持的明细类型")

    return detail_list
