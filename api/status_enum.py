from enum import Enum


class StatusCode(Enum):
    """状态码枚举类（包含成功和失败状态）"""
    # 成功状态
    SUCCESS = (200, "操作成功")
    HEALTHY = (200, "发票识别API运行正常")

    # 客户端错误（4xx）
    PARAM_ERROR = (400, "请求参数/格式错误")
    NO_INVOICE_DETECTED = (441, "未检测到有效出租车发票")
    PDF_PROCESS_ERROR = (442, "PDF转为图片异常")

    # 服务器错误（5xx）
    MODEL_LOAD_ERROR = (520, "模型加载失败")
    OCR_PARSE_ERROR = (521, "结果解析失败，可能是图片清晰度太低，请重新上传")
    IMAGE_PROCESS_ERROR = (522, "图片处理失败")
    INVOICE_PROCESS_ERROR = (523, "发票处理失败")
    UNKNOWN_ERROR = (524, "服务器内部错误")
    PROMPT_NOT_FOUND_ERROR = (525, "未找到提示词")

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
