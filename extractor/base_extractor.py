from abc import ABC, abstractmethod
import numpy as np
import re
from typing import Dict, Any, Optional
from config import hunyuan_ocr_config
from vllm import LLM, SamplingParams
from transformers import AutoProcessor
from utils.image_utils import cv2_to_pil
from utils.error_utils import ModelLoadError, OCRParseError
from utils.log_utils import logger


class BaseInvoiceExtractor(ABC):
    """发票信息抽取器基类（统一接口）"""

    def __init__(self):
        self.llm = self._load_ocr_model()
        self.processor = self._load_processor()
        self.sampling_params = self._init_sampling_params()

    def _clean_markdown_codeblock(self, text: str) -> str:
        """清理Markdown代码块标记（```json/```）"""
        # 匹配 ```json 开头（支持大小写，如```JSON、```Json）
        text = re.sub(r'^```(json)?\s*', '', text, flags=re.IGNORECASE)
        # 匹配 ``` 结尾（支持后面有空格/换行）
        text = re.sub(r'\s*```$', '', text)
        return text.strip()

    def clean_repeated_substrings(self, text):
        """Clean repeated substrings in text"""
        n = len(text)
        if n < 8000:
            return text
        for length in range(2, n // 10 + 1):
            candidate = text[-length:]
            count = 0
            i = n - length

            while i >= 0 and text[i:i + length] == candidate:
                count += 1
                i -= length

            if count >= 10:
                return text[:n - length * (count - 1)]

        return text

    def _load_ocr_model(self) -> LLM:
        """加载HunyuanOCR模型（全局仅加载一次）"""
        try:
            logger.info(f"加载HunyuanOCR模型：{hunyuan_ocr_config.HUNYUAN_OCR_MODEL_PATH}")
            llm = LLM(
                model=hunyuan_ocr_config.HUNYUAN_OCR_MODEL_PATH,
                dtype="auto",  # 自动适配GPU精度（V100用float16）
                gpu_memory_utilization=0.8,
                seed=0,
                disable_log_stats=True
            )
            logger.info("HunyuanOCR模型加载成功")
            return llm
        except Exception as e:
            logger.error(f"HunyuanOCR模型加载失败：{str(e)}")
            raise ModelLoadError(f"HunyuanOCR模型加载失败：{str(e)}") from e

    def _load_processor(self) -> AutoProcessor:
        """加载HunyuanOCR的processor（处理对话模板）"""
        try:
            processor = AutoProcessor.from_pretrained(
                hunyuan_ocr_config.HUNYUAN_OCR_MODEL_PATH,
                trust_remote_code=True
            )
            return processor
        except Exception as e:
            logger.error(f"加载processor失败：{str(e)}")
            raise ModelLoadError(f"加载processor失败：{str(e)}") from e

    def _init_sampling_params(self) -> SamplingParams:
        """初始化OCR生成参数"""
        return SamplingParams(
            temperature=hunyuan_ocr_config.OCR_TEMPERATURE,
            max_tokens=hunyuan_ocr_config.OCR_MAX_TOKENS
        )

    @abstractmethod
    def _get_prompt_template(self) -> Dict[str, str]:
        """获取发票类型对应的提示词模板（子类必须实现）"""
        pass

    @abstractmethod
    def _parse_info(self, json_str: str) -> Optional[Dict]:
        """将OCR提取的信息进一步处理"""
        pass

    def extract_info(self, cv2_invoice_img: np.ndarray) -> Dict[str, Any]:
        """
        抽取发票信息（统一接口）
        :param cv2_invoice_img: 裁剪后的发票图像（OpenCV，BGR）
        :return: 结构化发票信息（JSON格式）
        """
        try:
            # logger.info("开始抽取出租车发票信息")
            # 1. OpenCV图像 → PIL图像（适配HunyuanOCR）
            pil_invoice = cv2_to_pil(cv2_invoice_img)

            # 2. 获取提示词模板
            prompt_template = self._get_prompt_template()
            system_prompt = prompt_template["system"]
            user_prompt = prompt_template["user"]

            # 3. 构建对话消息
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": [
                    {"type": "image", "image": "invoice"},
                    {"type": "text", "text": user_prompt}
                ]}
            ]

            # 4. 生成对话模板
            prompt = self.processor.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True
            )

            # 5. 模型推理
            inputs = {
                "prompt": prompt,
                "multi_modal_data": {"image": [pil_invoice]}
            }
            outputs = self.llm.generate([inputs], self.sampling_params)[0]
            raw_result = outputs.outputs[0].text.strip()

            # 6. 清理Markdown代码块标记和重复子串
            raw_result = self._clean_markdown_codeblock(raw_result)
            raw_result = self.clean_repeated_substrings(raw_result)

            # 7. 解析json
            taxi_invoice_info = self._parse_info(raw_result)

            # logger.info(f"发票信息抽取成功：{taxi_invoice_info}")
            logger.info("发票信息抽取成功")
            return taxi_invoice_info
        except Exception as e:
            logger.error(f"发票信息抽取失败：{str(e)}")
            raise OCRParseError(f"发票信息抽取失败：{str(e)}") from e
