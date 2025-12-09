# from abc import ABC, abstractmethod
# import re
# from typing import Dict, Any, List
# from config import hunyuan_ocr_config
# from vllm import LLM, SamplingParams
# from transformers import AutoProcessor
# from utils.error_utils import ModelLoadError
# from utils.log_utils import logger
# from PIL import Image
# import time
#
#
# class BaseInvoiceExtractor(ABC):
#     """发票信息抽取器基类（统一接口）"""
#
#     def __init__(self):
#         self.llm = self._load_ocr_model()
#         self.processor = self._load_processor()
#         self.sampling_params = self._init_sampling_params()
#
#     def _clean_markdown_codeblock(self, text: str) -> str:
#         """清理Markdown代码块标记（```json/```）"""
#         # 匹配 ```json 开头（支持大小写，如```JSON、```Json）
#         text = re.sub(r'^```(json)?\s*', '', text, flags=re.IGNORECASE)
#         # 匹配 ``` 结尾（支持后面有空格/换行）
#         text = re.sub(r'\s*```$', '', text)
#         return text.strip()
#
#     def clean_repeated_substrings(self, text):
#         """Clean repeated substrings in text"""
#         n = len(text)
#         if n < 8000:
#             return text
#         for length in range(2, n // 10 + 1):
#             candidate = text[-length:]
#             count = 0
#             i = n - length
#
#             while i >= 0 and text[i:i + length] == candidate:
#                 count += 1
#                 i -= length
#
#             if count >= 10:
#                 return text[:n - length * (count - 1)]
#
#         return text
#
#     def _load_ocr_model(self) -> LLM:
#         """加载HunyuanOCR模型（全局仅加载一次）"""
#         try:
#             logger.info(f"加载HunyuanOCR模型：{hunyuan_ocr_config.HUNYUAN_OCR_MODEL_PATH}")
#             llm = LLM(
#                 model=hunyuan_ocr_config.HUNYUAN_OCR_MODEL_PATH,
#                 dtype="auto",  # 自动适配GPU精度（V100用float16）
#                 gpu_memory_utilization=hunyuan_ocr_config.GPU_MEMORY_UTILIZATION,
#                 seed=0,
#                 disable_log_stats=True
#             )
#             logger.info("HunyuanOCR模型加载成功")
#             return llm
#         except Exception as e:
#             logger.error(f"HunyuanOCR模型加载失败：{str(e)}")
#             raise ModelLoadError(f"HunyuanOCR模型加载失败：{str(e)}") from e
#
#     def _load_processor(self) -> AutoProcessor:
#         """加载HunyuanOCR的processor（处理对话模板）"""
#         try:
#             processor = AutoProcessor.from_pretrained(
#                 hunyuan_ocr_config.HUNYUAN_OCR_MODEL_PATH,
#                 trust_remote_code=True
#             )
#             return processor
#         except Exception as e:
#             logger.error(f"加载processor失败：{str(e)}")
#             raise ModelLoadError(f"加载processor失败：{str(e)}") from e
#
#     def _init_sampling_params(self) -> SamplingParams:
#         """初始化OCR生成参数"""
#         return SamplingParams(
#             temperature=hunyuan_ocr_config.OCR_TEMPERATURE,
#             max_tokens=hunyuan_ocr_config.OCR_MAX_TOKENS
#         )
#
#     @abstractmethod
#     def _get_prompt(self, prompt_type: str = "base"):
#         """
#         根据提示词类型获取对话模版
#         不同的发票有不同类型的提示词，需要子类实现
#         """
#         pass
#
#     def _get_raw_json(self, image: Image.Image) -> str:
#         """输入图像，获取OCR模型原始json结果"""
#         # 1. 生成对话模板
#         start = time.time()
#         prompt = self._get_prompt()
#         logger.info(f"生成对话模版耗时：{time.time() - start:.2f}s")
#
#         # 2. 模型推理
#         inputs = {
#             "prompt": prompt,
#             "multi_modal_data": {"image": [image]}
#         }
#         start = time.time()
#         outputs = self.llm.generate([inputs], self.sampling_params)[0]
#         logger.info(f"ocr推理耗时：{time.time() - start:.2f}s")
#         raw_result = outputs.outputs[0].text.strip()
#
#         # 3. 清理Markdown代码块标记和重复子串
#         raw_result = self._clean_markdown_codeblock(raw_result)
#         raw_result = self.clean_repeated_substrings(raw_result)
#
#         # 4. 返回原始json输出
#         return raw_result
#
#     @abstractmethod
#     def extract_info(self, images: List[Image.Image]) -> Dict[str, Any]:
#         """
#         抽取发票信息（统一接口）
#         不同的发票有不同的抽取方法，需要子类实现
#         :param images: 单张发票对应的图像集合（PIL.Image对象（RGB））
#         :return: 结构化发票信息（JSON格式）
#         """
#         pass


from abc import ABC, abstractmethod
import re
import threading
from typing import Dict, Any, List
from functools import lru_cache

from config import hunyuan_ocr_config
from vllm import LLM, SamplingParams
from transformers import AutoProcessor
from utils.error_utils import ModelLoadError
from utils.log_utils import logger
from PIL import Image
import time


# ===================== 新增：全局单例模型加载器 =====================
class SingletonModelLoader:
    """单例模型加载器，确保LLM/Processor仅初始化一次"""
    _instance = None
    _lock = threading.Lock()
    # 缓存已加载的模型/处理器实例
    _llm_instance = None
    _processor_instance = None

    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def load_llm(self) -> LLM:
        """加载VLLM模型，仅加载一次"""
        if self._llm_instance is None:
            with self._lock:
                if self._llm_instance is None:
                    try:
                        logger.info(f"开始加载HunyuanOCR模型：{hunyuan_ocr_config.HUNYUAN_OCR_MODEL_PATH}")
                        start = time.time()
                        self._llm_instance = LLM(
                            model=hunyuan_ocr_config.HUNYUAN_OCR_MODEL_PATH,
                            dtype="float16",  # 自动适配GPU精度（V100用float16）
                            gpu_memory_utilization=hunyuan_ocr_config.GPU_MEMORY_UTILIZATION,  # gpu显存占用比例
                            seed=0,
                            disable_log_stats=True,  # 是否禁用vllm内置的统计日志
                            max_num_batched_tokens=1024,  # 增加批处理token数
                            max_num_seqs=8,  # GPU侧最大并发序列数
                        )
                        logger.info(f"HunyuanOCR模型加载完成，耗时：{time.time() - start:.2f}s")
                    except Exception as e:
                        logger.error(f"HunyuanOCR模型加载失败：{str(e)}")
                        raise ModelLoadError(f"HunyuanOCR模型加载失败：{str(e)}") from e
        return self._llm_instance

    def load_processor(self) -> AutoProcessor:
        """加载Processor，仅加载一次"""
        if self._processor_instance is None:
            with self._lock:
                if self._processor_instance is None:
                    try:
                        logger.info(f"开始加载HunyuanOCR Processor：{hunyuan_ocr_config.HUNYUAN_OCR_MODEL_PATH}")
                        start = time.time()
                        self._processor_instance = AutoProcessor.from_pretrained(
                            hunyuan_ocr_config.HUNYUAN_OCR_MODEL_PATH,
                            trust_remote_code=True,
                            use_fast=False,  # 禁用fast版本，直接用慢速版
                        )
                        logger.info(f"HunyuanOCR Processor加载完成，耗时：{time.time() - start:.2f}s")
                    except Exception as e:
                        logger.error(f"加载Processor失败：{str(e)}")
                        raise ModelLoadError(f"加载Processor失败：{str(e)}") from e
        return self._processor_instance


# ===================== 缓存装饰器：确保单例加载 =====================
@lru_cache(maxsize=1)
def get_singleton_model_loader() -> SingletonModelLoader:
    """获取单例模型加载器（缓存结果，仅创建一次）"""
    return SingletonModelLoader()


# ===================== 原有基类修改 =====================
class BaseInvoiceExtractor(ABC):
    """发票信息抽取器基类（统一接口）"""

    def __init__(self):
        # 替换原有直接加载逻辑，改为从单例加载器获取
        self.model_loader = get_singleton_model_loader()
        self.llm = self.model_loader.load_llm()  # 全局唯一LLM实例
        self.processor = self.model_loader.load_processor()  # 全局唯一Processor实例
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

    def _init_sampling_params(self) -> SamplingParams:
        """初始化OCR生成参数"""
        return SamplingParams(
            temperature=hunyuan_ocr_config.OCR_TEMPERATURE,
            max_tokens=hunyuan_ocr_config.OCR_MAX_TOKENS,
            top_p=1.0,  # 关闭核采样，减少计算
            top_k=-1,  # 关闭top-k采样（0.11需显式设-1）
            repetition_penalty=1.0,  # 关闭重复惩罚
            # stop=["\n```", "}\n"],  # 精准停止符（匹配JSON结尾），立即终止生成
            # skip_special_tokens=True,  # 跳过特殊token，减少后处理
            # ignore_eos=False,  # 严格按stop符终止，不提前结束
        )

    @abstractmethod
    def _get_prompt(self, prompt_type: str = "base"):
        """
        根据提示词类型获取对话模版
        不同的发票有不同类型的提示词，需要子类实现
        """
        pass

    def _get_raw_json(self, image: Image.Image, prompt_type: str = "base") -> str:
        """输入图像，获取OCR模型原始json结果"""
        # 1. 生成对话模板
        start = time.time()
        prompt = self._get_prompt(prompt_type)
        logger.info(f"生成对话模版耗时：{time.time() - start:.2f}s")

        # 2. 模型推理
        inputs = {
            "prompt": prompt,
            "multi_modal_data": {"image": [image]}
        }
        start = time.time()
        outputs = self.llm.generate([inputs], self.sampling_params, use_tqdm=True)[0]
        logger.info(f"ocr推理耗时：{time.time() - start:.2f}s")
        raw_result = outputs.outputs[0].text.strip()

        # 3. 清理Markdown代码块标记和重复子串
        raw_result = self._clean_markdown_codeblock(raw_result)
        raw_result = self.clean_repeated_substrings(raw_result)

        # 4. 返回原始json输出
        return raw_result

    @abstractmethod
    def extract_info(self, images: List[Image.Image]) -> Dict[str, Any]:
        """
        抽取发票信息（统一接口）
        不同的发票有不同的抽取方法，需要子类实现
        :param images: 单张发票对应的图像集合（PIL.Image对象（RGB））
        :return: 结构化发票信息（JSON格式）
        """
        pass
