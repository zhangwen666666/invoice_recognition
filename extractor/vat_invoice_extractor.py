from extractor.base_extractor import BaseInvoiceExtractor
from typing import Dict, List, Any
from PIL import Image
from config import vat_config
from utils.error_utils import PromptNotFoundError
from utils.log_utils import logger
from utils.error_utils import OCRParseError
import json
from utils.parse_utils import *
from api.schemas import CommodityDetail, TravelDetail


class VATInvoiceExtractor(BaseInvoiceExtractor):
    """增值税发票信息抽取器（实现提取信息模板）"""
    is_air_itinerary = False  # 是否是航空运输电子客票行程单

    def _get_prompt(self, prompt_type: str = "base") -> Dict[str, str]:
        """获取增值税发票对话模版"""
        # 1. 获取提示词
        system_prompt = vat_config.hunyuan_ocr_prompt_system
        if prompt_type == "base":
            user_prompt = vat_config.hunyuan_ocr_prompt_user_base
        elif prompt_type == "commodity":
            user_prompt = vat_config.hunyuan_ocr_prompt_user_commodity
        elif prompt_type == "travel":
            user_prompt = vat_config.hunyuan_ocr_prompt_user_travel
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

    def extract_info(self, images: List[Image.Image]) -> Dict[str, Any]:
        # logger.info("extract_info方法准备提取数据")
        # 1. 提取基本信息
        base_info = self.extract_base_info(images)
        logger.info(f"当前发票是否是机票：{self.is_air_itinerary}")
        if self.is_air_itinerary:
            # 2. 提取出行明细信息列表
            travel_detail_list = self.extract_travel_info(images)
            return merge_dict_list([base_info, travel_detail_list])
        else:
            # 3. 提取商品明细信息列表
            commodity_detail_list = self.extract_commodity_info(images)
            return merge_dict_list([base_info, commodity_detail_list])

    def extract_base_info(self, images: List[Image.Image]) -> Dict[str, Any]:
        # logger.info("extract_base_info方法执行")
        # 逐一识别信息 (基础信息默认只识别发票的第一页和最后一页)
        # image_list = [images[0]]
        # if len(images) > 1:
        #     image_list.append(images[-1])
        # 只识别最后一页
        image_list = [images[-1]]
        base_info_list = []
        for idx, image in enumerate(image_list):
            # 模型推理
            raw_result = self._get_raw_json(image)
            # logger.info(f"成功获取到第{idx + 1}页的原始基础信息json：{raw_result}")
            # 解析json
            base_info = self._parse_base_info(raw_result)
            base_info_list.append(base_info)
        if len(base_info_list) > 1:
            return merge_dict_list(base_info_list)
        else:
            return base_info_list[0]

    def _parse_base_info(self, json_str: str) -> Dict[str, Any]:
        try:
            # logger.info("_parse_base_info方法执行")
            if not json_str:
                # logger.warning("清理后的OCR输出为空")
                raise OCRParseError("OCR输出为空，无法解析")
            # 1. 解析JSON字符串为原始字典
            raw_data = json.loads(json_str.strip())
            # 2. 判断当前发票是否是航空运输电子客票行程单
            value = raw_data.get("是否是航空运输电子客票行程单")
            logger.info(f"是否是航空运输电子客票行程单：{value}")
            if value is not None and value.strip() == "是":
                self.is_air_itinerary = True
            # 3. 构建结果字典（按映射关系处理字段）
            result = {}
            for old_key, new_key in vat_config.key_mapping.items():
                raw_value = raw_data.get(old_key, "")
                # logger.info(f"{old_key}---{new_key}---{raw_value}")
                if new_key == "Date":
                    result[new_key] = handle_none_str(normalize_date(raw_value))
                elif new_key == "CompanySeal":
                    result[new_key] = "1" if raw_value.strip() == "是" else "0"
                elif new_key in ["TotalAmount", "TotalTax", "AmountInFiguers"]:
                    result[new_key] = handle_none_str(clean_amount(raw_value))
                else:
                    result[new_key] = handle_none_str(raw_value)

            return result
        except json.JSONDecodeError as e:
            # logger.warning("JSON解析失败")
            raise OCRParseError(f"JSON解析失败：{e}")

    def extract_commodity_info(self, images):
        # logger.info("开始提取商品明细信息")
        # 提取所有页的
        # commodity_info_list = []
        # for idx, image in enumerate(images):
        #     # 模型推理
        #     raw_result = self._get_raw_json(image, prompt_type="commodity")
        #     logger.info(f"成功获取到第{idx + 1}页的原始商品明细json：{raw_result}")
        #     # 解析json
        #     commodity_info = self._parse_commodity_info(raw_result)
        #     # logger.info(f"解析后的商品详细信息：{commodity_info}")
        #     commodity_info_list.append(commodity_info)
        # if len(commodity_info_list) > 1:
        #     return merge_detail_list(commodity_info_list, CommodityDetail, "CommodityDetailList")
        # else:
        #     return commodity_info_list[0]
        # 只提取第一页的
        raw_result = self._get_raw_json(images[0], prompt_type="commodity")
        return self._parse_commodity_info(raw_result)

    def _parse_commodity_info(self, json_str):
        try:
            # logger.info("_parse_commodity_info方法执行")
            if not json_str:
                # logger.warning("清理后的OCR输出为空")
                raise OCRParseError("OCR输出为空，无法解析")
            # 1. 解析JSON字符串为原始字典
            raw_data = json.loads(json_str.strip())
            # logger.info("将原始json加载为dict")
            # 2. 构建结果字典（按映射关系处理字段）
            commodity_list = parse_details(raw_data, CommodityDetail, vat_config.commodity_key_mapping)
            # logger.info("构建结果字典成功")
            return {"CommodityDetailList": commodity_list}
        except json.JSONDecodeError as e:
            # logger.warning("JSON解析失败")
            raise OCRParseError(f"JSON解析失败：{e}")

    def extract_travel_info(self, images):
        # logger.info("开始提取出行明细信息")
        # travel_info_list = []
        # for idx, image in enumerate(images):
        #     # 模型推理
        #     raw_result = self._get_raw_json(image, prompt_type="travel")
        #     logger.info(f"成功获取到第{idx + 1}页的原始出行明细json：{raw_result}")
        #     # 解析json
        #     travel_info = self._parse_travel_info(raw_result)
        #     travel_info_list.append(travel_info)
        # if len(travel_info_list) > 1:
        #     return merge_detail_list(travel_info_list, TravelDetail, "TravelDetailList")
        # else:
        #     return travel_info_list[0]
        # 只提取第一页
        raw_result = self._get_raw_json(images[0], prompt_type="travel")
        # 解析json
        return self._parse_travel_info(raw_result)

    def _parse_travel_info(self, json_str):
        try:
            # logger.info("_parse_base_info方法执行")
            if not json_str:
                # logger.warning("清理后的OCR输出为空")
                raise OCRParseError("OCR输出为空，无法解析")
            # 1. 解析JSON字符串为原始字典
            raw_data = json.loads(json_str.strip())
            # 2. 构建结果字典（按映射关系处理字段）
            travel_list = parse_details(raw_data, TravelDetail, vat_config.travel_key_mapping)
            return {"TravelDetailList": travel_list}
        except json.JSONDecodeError as e:
            # logger.warning("JSON解析失败")
            raise OCRParseError(f"JSON解析失败：{e}")


vat_invoice_extractor = VATInvoiceExtractor()
