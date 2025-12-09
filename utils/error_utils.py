from fastapi import status
from pydantic import BaseModel
from typing import Optional, Dict, Any
from api.status_enum import StatusCode


# ------------------------------
# 自定义异常类
# ------------------------------
class InvoiceRecognitionError(Exception):
    """项目根异常"""
    pass


class ImageProcessError(InvoiceRecognitionError):
    """图片处理异常（加载、转换、保存）"""
    pass


class NoInvoiceDetectedError(InvoiceRecognitionError):
    """未检测到发票区域"""
    pass


class ModelLoadError(InvoiceRecognitionError):
    """OCR模型加载异常"""
    pass


class OCRParseError(InvoiceRecognitionError):
    """OCR结果JSON解析异常"""
    pass


class PDFParseError(InvoiceRecognitionError):
    """PDF转换异常"""
    pass


class PromptNotFoundError(InvoiceRecognitionError):
    """OCR模型提示词未找到异常"""
    pass


# ------------------------------
# API响应模型
# ------------------------------
class APIResponse(BaseModel):
    """成功响应"""
    code: int = StatusCode.SUCCESS.code
    message: str = StatusCode.SUCCESS.message
    data: Optional[Dict[str, Any]] = None


class APIErrorResponse(BaseModel):
    """错误响应"""
    code: int
    message: str
    detail: Optional[str] = None


# ------------------------------
# 异常处理函数（FastAPI专用）
# ------------------------------
def register_exception_handlers(app):
    @app.exception_handler(ImageProcessError)
    async def handle_image_error(request, exc):
        return {
            "code": StatusCode.IMAGE_PROCESS_ERROR.code,
            "message": StatusCode.INVOICE_PROCESS_ERROR.message,
            "detail": str(exc)
        }

    @app.exception_handler(NoInvoiceDetectedError)
    async def handle_no_invoice(request, exc):
        return {
            "code": StatusCode.NO_INVOICE_DETECTED.code,
            "message": StatusCode.NO_INVOICE_DETECTED.message,
            "detail": str(exc)
        }

    @app.exception_handler(PDFParseError)
    async def handle_pdf_error(request, exc):
        return {
            "code": StatusCode.PDF_PROCESS_ERROR.code,
            "message": StatusCode.PDF_PROCESS_ERROR.message,
            "detail": str(exc)
        }

    @app.exception_handler(ModelLoadError)
    async def handle_ocr_load(request, exc):
        return {
            "code": StatusCode.MODEL_LOAD_ERROR.code,
            "message": StatusCode.MODEL_LOAD_ERROR.message,
            "detail": str(exc)
        }

    @app.exception_handler(OCRParseError)
    async def handle_ocr_parse(request, exc):
        return {
            "code": StatusCode.OCR_PARSE_ERROR.code,
            "message": StatusCode.OCR_PARSE_ERROR.message,
            "detail": str(exc)
        }

    @app.exception_handler(Exception)
    async def handle_unknown(request, exc):
        return {
            "code": StatusCode.UNKNOWN_ERROR.code,
            "message": StatusCode.UNKNOWN_ERROR.message,
            "detail": str(exc)
        }

    @app.exception_handler(Exception)
    async def prompt_not_found_error(request, exc):
        return {
            "code": StatusCode.PROMPT_NOT_FOUND_ERROR.code,
            "message": StatusCode.PROMPT_NOT_FOUND_ERROR.message,
            "detail": str(exc)
        }
