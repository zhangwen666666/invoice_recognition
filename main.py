from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import api_config
from api.routes import router
from utils.log_utils import logger
from utils.error_utils import register_exception_handlers
import argparse
import torch
import os
# 禁用 CUDA 上下文回收
os.environ["CUDA_DEVICE_MAX_CONNECTIONS"] = "1"

# 创建FastAPI应用
app = FastAPI(
    title="发票识别API",
    description="基于YOLO+HunyuanOCR的发票识别API（支持扩展多发票类型）",
    version="1.0.0"
)

# 跨域配置（允许前端调用）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境建议指定具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def init_device():
    """初始化计算设备（优先GPU，兼容降级）"""
    # 解决sm_61兼容问题：忽略算力警告 + 启用cuDNN加速
    import warnings
    warnings.filterwarnings("ignore", category=UserWarning, module="torch.cuda")  # 屏蔽GPU兼容警告
    torch.backends.cudnn.benchmark = True  # 加速固定尺寸推理
    torch.backends.cudnn.deterministic = False

    if torch.cuda.is_available():
        device = torch.device("cuda:0")
        torch.cuda.set_device(device)
        print(f"✅ 启用GPU：{torch.cuda.get_device_name(0)}")
    else:
        device = torch.device("cpu")
        print("⚠️ GPU不可用，使用CPU（耗时会飙升）")
    return device


# 全局设备（整个项目共用）
DEVICE = init_device()

# 注册路由和异常处理
app.include_router(router)
register_exception_handlers(app)

# 启动服务
if __name__ == "__main__":
    import uvicorn

    parser = argparse.ArgumentParser(description="发票分割识别API服务启动脚本")
    parser.add_argument("--host", type=str, default=api_config.API_HOST, help="绑定IP（0.0.0.0允许公网访问）")
    parser.add_argument("--port", type=int, default=api_config.API_PORT, help="监听端口（1-65535）")
    parser.add_argument("--reload", type=bool, default=api_config.API_RELOAD, help="项目文件发生变化后是否自动重启")
    args = parser.parse_args()
    if not (1 <= args.port <= 65535):
        logger(f"❌ 错误：端口 {args.port} 非法（范围1-65535）")
        exit(1)
    logger.info(f"启动发票识别服务启动，地址：http://{api_config.API_HOST}:{api_config.API_PORT}")

    uvicorn.run(
        "main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="warning"
    )