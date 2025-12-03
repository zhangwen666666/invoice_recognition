from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import api_config
from api.routes import router
from utils.log_utils import logger
from utils.error_utils import register_exception_handlers
import argparse

# 创建FastAPI应用
app = FastAPI(
    title="出租车发票识别API",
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

# 注册路由和异常处理
app.include_router(router)
register_exception_handlers(app)

# 启动服务
if __name__ == "__main__":
    import uvicorn

    parser = argparse.ArgumentParser(description="出租车发票分割+PPStructureV3识别API服务启动脚本")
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