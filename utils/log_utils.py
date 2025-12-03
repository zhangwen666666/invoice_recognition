import logging
from pathlib import Path
from config import log_config


def init_logger():
    """初始化日志（文件+控制台输出）"""
    log_dir = Path(log_config.LOG_FILE).parent
    log_dir.mkdir(parents=True, exist_ok=True)

    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s"
    handlers = [
        logging.FileHandler(log_config.LOG_FILE, encoding="utf-8"),  # 文件
        # logging.StreamHandler()  # 控制台
    ]

    logging.basicConfig(
        level=log_config.LOG_LEVEL,
        format=log_format,
        handlers=handlers,
        force=True
    )

    return logging.getLogger("invoice_recognition_api")


logger = init_logger()
