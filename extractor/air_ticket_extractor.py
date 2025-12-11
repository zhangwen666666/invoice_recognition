from extractor.base_extractor import BaseInvoiceExtractor
from typing import Dict, List, Any, Union
from PIL import Image
from config import air_config
from utils.error_utils import PromptNotFoundError
from utils.log_utils import logger
from utils.error_utils import OCRParseError
import json
from utils.parse_utils import *
from api.schemas import TripDetail


class AirTicketExtractor(BaseInvoiceExtractor):
    """飞机票行程单信息抽取器（实现提取信息模板）"""

    def _get_prompt(self, prompt_type: str = "base") -> Dict[str, str]:
        """获取增值税发票对话模版"""
        # 1. 获取提示词
        system_prompt = air_config.hunyuan_ocr_prompt_system
        if prompt_type == "base":
            user_prompt = air_config.hunyuan_ocr_prompt_user_base
        elif prompt_type == "trip":
            user_prompt = air_config.hunyuan_ocr_prompt_user_trip_list
        else:
            raise PromptNotFoundError("提示词未找到")

        # 2. 构建对话消息
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": [
                {"type": "image", "image": "invoice"},
                {"type": "text", "text": user_prompt}
            ]}
        ]

        # 3. 生成对话模板
        return self.processor.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )

    def extract(self, images: List[Image.Image], multi_detect: bool) -> Dict[str, Any]:
        logger.info(f"准备抽取飞机行程单数据, 是否开启多航班信息识别：{multi_detect}")
        if not multi_detect:
            # 不开启多航班信息识别
            air_ticket = self.extract_info(images)
            return air_ticket
        else:
            # 开启多航班信息识别
            raw_result = self._get_raw_json(images[0])
            air_ticket = self._parse_base_info(raw_result)
            trip_json = self._get_raw_json(images[0], "trip")
            trip_list = self._parse_trip_list(trip_json)
            air_ticket["TripDetailList"] = trip_list
            return air_ticket

    def extract_info(self, images: List[Image.Image]) -> Dict[str, Any]:
        # logger.info("extract_info方法准备提取数据")
        # 1. 提取基本信息
        # 只识别第一页
        # 模型推理
        raw_result = self._get_raw_json(images[0])
        # logger.info(f"成功获取到原始基础信息json：{raw_result}")
        # 解析json
        air_ticket = self._parse_base_info(raw_result)
        trip_list = self._parse_trip_info(raw_result)
        air_ticket["TripDetailList"] = trip_list
        return air_ticket

    def _parse_base_info(self, json_str: str) -> Dict[str, Any]:
        try:
            # logger.info("_parse_base_info方法执行")
            if not json_str:
                # logger.warning("清理后的OCR输出为空")
                raise OCRParseError("OCR输出为空，无法解析")
            # 1. 解析JSON字符串为原始字典
            raw_data = json.loads(json_str.strip())
            # 2. 构建结果字典（按映射关系处理字段）
            result = {}
            for old_key, new_key in air_config.base_mapping.items():
                raw_value = raw_data.get(old_key, "")
                if new_key == "IssuedDate":
                    result[new_key] = handle_none_str(normalize_date(raw_value))
                else:
                    result[new_key] = handle_none_str(raw_value)

            return result
        except json.JSONDecodeError as e:
            logger.warning("JSON解析失败")
            raise OCRParseError(f"JSON解析失败：{e}")

    def _parse_trip_info(self, json_str) -> List[TripDetail]:
        try:
            # logger.info("_parse_trip_info方法执行")
            if not json_str:
                raise OCRParseError("OCR输出为空，无法解析")
            # 1. 解析JSON字符串为原始字典
            raw_data = json.loads(json_str.strip())
            # 2. 构建结果字典（按映射关系处理字段）
            result = {}
            for old_key, new_key in air_config.trip_mapping.items():
                raw_value = raw_data.get(old_key, "")
                if new_key == "Date":
                    result[new_key] = handle_none_str(normalize_date(raw_value))
                else:
                    result[new_key] = handle_none_str(raw_value)
            # 把字典封装为TripDetail对象
            trip_detail = TripDetail(**result)
            return [trip_detail]
        except json.JSONDecodeError as e:
            logger.warning("JSON解析失败")
            raise OCRParseError(f"JSON解析失败：{e}")

    def _parse_trip_list(self, json_str) -> List[TripDetail]:
        try:
            # logger.info("_parse_trip_list方法执行")
            if not json_str:
                raise OCRParseError("OCR输出为空，无法解析")
            # 1. 解析JSON字符串为原始字典
            raw_data = json.loads(json_str.strip())
            # 2. 构建结果字典（按映射关系处理字段）
            result = {}
            for old_key, new_key in air_config.trip_mapping.items():
                raw_value = raw_data.get(old_key, "")
                # if new_key == "Date":
                #     result[new_key] = handle_none_str(normalize_date(raw_value))
                # else:
                #     result[new_key] = handle_none_str(raw_value)
                result[new_key] = handle_none_str(raw_value)
            # result的value可能是单个字符串，也可能是集合
            # logger.info(f"原始多行程数据：{result}")
            return self.dict_to_trip_detail_list(result)
        except json.JSONDecodeError as e:
            logger.warning("JSON解析失败")
            raise OCRParseError(f"JSON解析失败：{e}")

    def dict_to_trip_detail_list(self, raw_dict: Dict[str, Union[list, str, None]]) -> List[TripDetail]:
        """
        将原始字典转换为 TripDetail 列表（兼容所有值类型：字符串/列表/None）
        核心规则：
        1. 行程数规则：
           - StartingStation是列表且长度≥2 → 行程数=长度-1（多段：起点=start[n]，终点=start[n+1]）；
           - StartingStation是字符串/列表长度=1 → 行程数=1（单段：起点=StartingStation，终点=DestinationStation）；
           - StartingStation无效 → 返回空列表。
        2. 字段取值规则：
           - 列表 → 按下标取值（越界设None）；非列表（字符串/None/空值）→ 所有行程复用该值。
        :param raw_dict: 原始字典（各key值支持字符串/列表/None）
        :return: TripDetail 对象列表
        """
        # 1. 提取并归一化 StartingStation（统一转为列表）
        start_val = raw_dict.get("StartingStation", None)
        if isinstance(start_val, str):
            start_list = [start_val]  # 字符串→单元素列表
        elif isinstance(start_val, list):
            start_list = start_val  # 列表→保持原列表
        else:
            return []  # StartingStation为None/非字符串/非列表 → 返回空列表

        # 2. 计算行程数并确定行程链路规则
        start_len = len(start_list)
        if start_len >= 2:
            # 场景1：多段行程（StartingStation列表长度≥2）
            trip_count = start_len - 1
            is_multi_trip = True
        elif start_len == 1:
            # 场景2：单段行程（StartingStation是字符串/列表长度=1）
            trip_count = 1
            is_multi_trip = False
        else:
            # StartingStation列表为空 → 返回空列表
            return []

        # 3. 提取 DestinationStation 用于单段行程的终点
        dest_val = raw_dict.get("DestinationStation", None)

        # 4. 定义所有需要映射的字段
        all_fields = [
            "Carrier", "Flight", "Class", "Date", "Time",
            "FareBasis", "EffectiveDate", "ExpirationDate", "Allow"
        ]

        trip_detail_list = []
        # 5. 遍历每一段行程，生成 TripDetail 对象
        for trip_idx in range(trip_count):
            detail_kwargs = {}

            # ---------------------- 核心：行程链路（起点+终点） ----------------------
            if is_multi_trip:
                # 多段行程：起点=start_list[trip_idx]，终点=start_list[trip_idx+1]
                detail_kwargs["StartingStation"] = start_list[trip_idx]
                detail_kwargs["DestinationStation"] = start_list[trip_idx + 1]
            else:
                # 单段行程：起点=start_list[0]，终点=DestinationStation（字符串/列表[0]/None）
                detail_kwargs["StartingStation"] = start_list[0]
                # 处理单段行程的终点
                if isinstance(dest_val, str):
                    detail_kwargs["DestinationStation"] = dest_val
                elif isinstance(dest_val, list) and len(dest_val) > 0:
                    detail_kwargs["DestinationStation"] = dest_val[0]
                else:
                    detail_kwargs["DestinationStation"] = None

            # ---------------------- 处理其他字段（统一取值规则） ----------------------
            for field in all_fields:
                field_val = raw_dict.get(field, None)
                if isinstance(field_val, list):
                    # 列表 → 按下标取值，越界设None
                    detail_kwargs[field] = field_val[trip_idx] if trip_idx < len(field_val) else None
                else:
                    # 非列表（字符串/None/空值）→ 所有行程复用该值
                    detail_kwargs[field] = field_val

            # 封装为 TripDetail 对象并加入列表
            trip_detail = TripDetail(**detail_kwargs)
            trip_detail_list.append(trip_detail)

        return trip_detail_list


air_ticket_extractor = AirTicketExtractor()
