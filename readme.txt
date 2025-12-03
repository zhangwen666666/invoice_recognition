项目结构

invoice_recognition_api/
├── api/                     # API接口模块
│   ├── routes.py            # API路由（出租车发票识别接口）
│   └── schemas.py           # 请求/响应数据模型（Pydantic）
├── detector/                # YOLO发票检测模块
│   └── yolo_detector.py     # 发票专用检测器（基于YOLO11）
├── extractor/               # OCR信息抽取模块（支持多发票类型扩展）
│   ├── base_extractor.py    # 抽取器基类（定义统一接口）
│   └── taxi_invoice_extractor.py  # 出租车发票专用抽取器
├── utils/                   # 工具函数模块（格式转换、解码、错误处理）
│   ├── error_utils.py       # 自定义异常+统一响应
│   ├── image_utils.py       # 图像格式转换（OpenCV↔PIL、Base64解码等）
│   ├── log_utils.py         # 日志配置
│   └── parse_utils.py       # 数据解析工具类
├── main.py                  # 项目入口（启动API服务）
└── requirements.txt         # 项目依赖清单