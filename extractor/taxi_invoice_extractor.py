from extractor.base_extractor import BaseInvoiceExtractor
from typing import Dict, Optional
import json
from utils.parse_utils import handle_none_str, normalize_date, clean_amount, clean_distance, process_taxi_num
from utils.error_utils import OCRParseError
from utils.log_utils import logger
from config import taxi_config


class TaxiInvoiceExtractor(BaseInvoiceExtractor):
    """出租车发票信息抽取器（实现提示词模板）"""

    def _get_prompt_template(self) -> Dict[str, str]:
        """出租车发票提示词模板（英文key+字段映射）"""
        return {
            "system": taxi_config.hunyuan_ocr_prompt_system,
            "user": taxi_config.hunyuan_ocr_prompt_user
        }

    def _parse_info(self, json_str: str) -> Optional[Dict]:
        try:
            if not json_str:
                logger.warning("清理后的OCR输出为空")
                raise OCRParseError("OCR输出为空，无法解析")
            # 1. 解析JSON字符串为原始字典
            raw_data = json.loads(json_str.strip())

            # 2. 构建结果字典（按映射关系处理字段）
            result = {}
            for old_key, new_key in taxi_config.key_mapping.items():
                raw_value = raw_data.get(old_key, "")
                if new_key == "Date":
                    result[new_key] = handle_none_str(normalize_date(raw_value))
                elif new_key in ["FuelOilSurcharge", "TotalFare", "PricePerkm"]:
                    # 调用修复后的 clean_amount
                    result[new_key] = handle_none_str(clean_amount(raw_value))
                elif new_key == "Distance":
                    result[new_key] = handle_none_str(clean_distance(raw_value))
                elif new_key == "TaxiNum":
                    result[new_key] = handle_none_str(process_taxi_num(raw_value))
                else:
                    result[new_key] = handle_none_str(raw_value)

            # 3. 新增字段
            result["Fare"] = handle_none_str(result.get("TotalFare"))
            result["CallServiceSurcharge"] = None

            return result

        except json.JSONDecodeError as e:
            logger.warning("JSON解析失败")
            raise OCRParseError(f"JSON解析失败：{e}")


# 全局单例抽取器（API启动时初始化一次）
taxi_invoice_extractor = TaxiInvoiceExtractor()
