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


yolo_config = YOLOConfig()


class HunyuanOCRConfig:
    # ------------------------------
    # HunyuanOCR配置
    # ------------------------------
    HUNYUAN_OCR_MODEL_PATH = str(PROJECT_ROOT / "invoice_recognition" / "models" / "HunyuanOCR")  # 本地模型路径
    OCR_MAX_TOKENS = 4096  # 生成结果最大长度
    OCR_TEMPERATURE = 0.0  # 0=无随机性，确保结果稳定
    GPU_MEMORY_UTILIZATION = 0.2  # GPU显存占用比例(0-1)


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
    SUPPORTED_FORMATS = (".jpg", ".jpeg", ".png")


taxi_config = TaxiConfig()


class VATConfig:
    hunyuan_ocr_prompt_system = "你是专业的增值税发票信息提取工具，严格按照以下要求提取指定字段。仅返回JSON格式字符串，无任何多余文字。"
    hunyuan_ocr_prompt_user_base = (
        "提取图片中的以下字段内容并且按照JSON格式返回："
        "['发票种类', '发票消费类型', '发票号码', '发票代码', '开票日期', '电子支付标识', '是否存在公司印章', '是否是航空运输电子客票行程单',"
        "'购方名称', '购方纳税人识别号', '购方地址及电话', '购方开户行及账号',"
        "'销售方名称', '销售方纳税人识别号', '销售方地址及电话', '销售方开户行及账号',"
        "'小计金额', '小计税额', '合计金额', '合计税额', '大写价税合计', '小写价税合计', '备注', '开票人', '收款人', '复核'], "
        "其中'发票种类'是发票最中上部分的内容，'是否存在公司印章'返回'是'或'否'，'是否是航空运输电子客票行程单'返回'是'或'否'")
    hunyuan_ocr_prompt_user_commodity = ("图片中有一个没有内部线条的表格，"
                                         "表头是['项目名称', '规格型号', '单位', '单价', '数量', '金额', '税率', '税额']，"
                                         "请你按表格的行来识别所有的表数据，空缺位置填入'null'，并且将识别的集合转为json格式"
                                         "（key是表头，value是表数据集合）返回，只返回最后的json")
    hunyuan_ocr_prompt_user_travel = ("图片中有一个没有内部线条的表格，"
                                      "表头是['出行人', '有效身份证件号', '出行日期', '出发地', '到达地', '等级', '交通工具类型']，"
                                      "请你按表格的行来识别所有的表数据，空缺位置填入'null'，并且将识别的集合转为json格式"
                                      "（key是表头，value转换为表数据集合）返回，只返回最后的json")
    # ------------------------------
    # 出租车发票映射规则
    # ------------------------------
    key_mapping = {
        "发票消费类型": "ServiceType",
        "发票种类": "InvoiceType",
        "发票号码": "InvoiceNum",
        "发票代码": "InvoiceCode",
        "开票日期": "Date",
        "电子支付标识": "OnlinePay",
        "是否存在公司印章": "CompanySeal",
        "购方名称": "PurchaserName",
        "购方纳税人识别号": "PurchaserRegisterNum",
        "购方地址及电话": "PurchaserAddress",
        "购方开户行及账号": "PurchaserBank",
        "销售方名称": "SellerName",
        "销售方纳税人识别号": "SellerRegisterNum",
        "销售方地址及电话": "SellerAddress",
        "销售方开户行及账号": "SellerBank",
        "合计金额": "TotalAmount",
        "合计税额": "TotalTax",
        "大写价税合计": "AmountInWords",
        "小写价税合计": "AmountInFiguers",
        "开票人": "NoteDrawer",
        "收款人": "Payee",
        "复核": "Checker",
        "备注": "Remarks"
    }
    commodity_key_mapping = {
        "项目名称": "CommodityName",
        "规格型号": "CommodityType",
        "单位": "CommodityUnit",
        "单价": "CommodityPrice",
        "数量": "CommodityNum",
        "金额": "CommodityAmount",
        "税率": "CommodityTaxRate",
        "税额": "CommodityTax"
    }
    travel_key_mapping = {
        "出行人": "PassengerName",
        "有效身份证件号": "PassengerIdNum",
        "出行日期": "PassengerDate",
        "出发地": "PassengerDeparture",
        "到达地": "PassengerArrival",
        "等级": "PassengerClass",
        "交通工具类型": "PassengerVehicleType"
    }
    SUPPORTED_FORMATS = (".jpg", ".jpeg", ".png", '.pdf')
    PDF_DPI = 108  # PDF转图片的分辨率（越高越清晰，占用资源越多）
    PDF_PAGE_RANGE = (1, 5)  # 转换PDF的页码范围（None表示全部页面，如(1,3)表示1-3页）


vat_config = VATConfig()
