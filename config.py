from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

class APIConfig:
    # ------------------------------
    # API配置
    # ------------------------------
    API_HOST = "0.0.0.0"  # 允许外部访问
    API_PORT = 18320  # API端口
    API_RELOAD = False  # 开发模式设为True，生产模式设为False


api_config = APIConfig()


class LogConfig:
    # ------------------------------
    # 日志配置
    # ------------------------------
    LOG_LEVEL = "INFO"
    LOG_FILE = str(PROJECT_ROOT / "invoice_recognition" / "logs" / "invoice_api.log")


# 创建配置实例，供其他模块导入
log_config = LogConfig()


class YOLOConfig:
    # ------------------------------
    # YOLO配置
    # ------------------------------
    MODEL_PATH = "best_800.pt"  # 发票检测模型
    CONF_THRESHOLD = 0.4  # 置信度阈值
    MIN_INVOICE_AREA = 5000  # 最小发票面积
    # 文件支持配置
    SUPPORTED_IMAGE_FORMATS = (".jpg", ".jpeg", ".png", ".bmp")
    SUPPORTED_PDF_FORMATS = (".pdf",)
    SUPPORTED_FORMATS = SUPPORTED_IMAGE_FORMATS + SUPPORTED_PDF_FORMATS  # 所有支持格式


yolo_config = YOLOConfig()


class HunyuanOCRConfig:
    # ------------------------------
    # HunyuanOCR配置
    # ------------------------------
    HUNYUAN_OCR_MODEL_PATH = str(PROJECT_ROOT / "invoice_recognition" / "models" / "HunyuanOCR")  # 本地模型路径
    OCR_MAX_TOKENS = 16384  # 生成结果最大长度
    OCR_TEMPERATURE = 0.0  # 0=无随机性，确保结果稳定

    # 文件支持配置
    SUPPORTED_IMAGE_FORMATS = (".jpg", ".jpeg", ".png", ".bmp")
    SUPPORTED_PDF_FORMATS = (".pdf",)
    SUPPORTED_FORMATS = SUPPORTED_IMAGE_FORMATS + SUPPORTED_PDF_FORMATS  # 所有支持格式


hunyuan_ocr_config = HunyuanOCRConfig()


class TaxiConfig:
    hunyuan_ocr_prompt_system = "你是专业的出租车发票信息提取工具，严格按照要求提取指定字段，仅返回JSON格式字符串，无任何多余文字。"
    hunyuan_ocr_prompt_user = ("提取图片中的：['发票代码', '发票号码', '开票日期', '车号', '上车时间', '下车时间', "
                               "'单价', '里程数', '附加费', '总金额', '开票城市', '省', '市']的字段内容，并且按照JSON格式返回。")
    # ------------------------------
    # 出租车发票映射规则
    # ------------------------------
    key_mapping = {
        "发票代码": "InvoiceCode",
        "发票号码": "InvoiceNum",
        "车号": "TaxiNum",
        "开票日期": "Date",
        "上车时间": "PickupTime",
        "下车时间": "DropoffTime",
        "附加费": "FuelOilSurcharge",
        "总金额": "TotalFare",
        "开票城市": "Location",
        "省": "Province",
        "市": "City",
        "单价": "PricePerkm",
        "里程数": "Distance"
    }


taxi_config = TaxiConfig()
