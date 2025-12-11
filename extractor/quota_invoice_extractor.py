from extractor.base_extractor import BaseInvoiceExtractor
from typing import Dict, Optional, List, Any
from PIL import Image
import json
from utils.parse_utils import handle_none_str, normalize_date, clean_amount, clean_distance, process_taxi_num
from utils.error_utils import OCRParseError
from utils.log_utils import logger
from config import quota_config


class QuotaInvoiceExtractor(BaseInvoiceExtractor):
    """定额发票信息抽取器（实现提取信息模板）"""

    def _get_prompt(self, prompt_type: str = "base"):
        """获取定额发票对话模版"""
        # 1. 获取提示词
        system_prompt = quota_config.hunyuan_ocr_prompt_system
        user_prompt = quota_config.hunyuan_ocr_prompt_user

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

    def _parse_info(self, json_str: str) -> Optional[Dict]:
        try:
            if not json_str:
                logger.warning("清理后的OCR输出为空")
                raise OCRParseError("OCR输出为空，无法解析")
            # 1. 解析JSON字符串为原始字典
            # logger.info("开始准备解析原始数据")
            raw_data = json.loads(json_str.strip())

            # 2. 构建结果字典（按映射关系处理字段）
            result = {}
            for old_key, new_key in quota_config.key_mapping.items():
                raw_value = raw_data.get(old_key, "")
                result[new_key] = handle_none_str(raw_value)

            # 3. 新增字段InvoiceRateLowercase(发票金额小写)
            invoice_rate = handle_none_str(raw_data.get("大写发票金额"))  # 大写发票金额
            if invoice_rate is None:
                result["InvoiceRateLowercase"] = None
            else:
                result["InvoiceRateLowercase"] = handle_none_str(quota_config.price_mapping.get(invoice_rate, ""))
            return result

        except json.JSONDecodeError as e:
            logger.warning("JSON解析失败")
            raise OCRParseError(f"JSON解析失败：{e}")

    def extract_info(self, images: List[Image.Image]) -> Dict[str, Any]:
        """
        抽取发票信息（统一接口）
        :param images: 裁剪后的发票图像（PIL）
        :return: 结构化发票信息（JSON格式）
        """
        try:
            logger.info("开始抽取定额发票信息")
            # 1. 从集合中获取单张定额发票
            pil_invoice = images[0]

            # 2. 获取原始json数据
            raw_result = self._get_raw_json(pil_invoice)
            # logger.info(f"原始json数据为：{raw_result}")

            # 3. 解析json
            quota_invoice_info = self._parse_info(raw_result)

            # logger.info("发票信息抽取成功")
            return quota_invoice_info
        except Exception as e:
            # logger.error(f"发票信息抽取失败：{str(e)}")
            raise OCRParseError(f"发票信息抽取失败：{str(e)}") from e


# 全局单例抽取器（API启动时初始化一次）
quota_invoice_extractor = QuotaInvoiceExtractor()
