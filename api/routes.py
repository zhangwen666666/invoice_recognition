from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from typing import List
from api.schemas import *
from api.status_enum import StatusCode
from detector.yolo_detector import invoice_detector
from extractor.air_ticket_extractor import air_ticket_extractor
from extractor.train_ticket_extractor import train_ticket_extractor
from extractor.taxi_invoice_extractor import taxi_invoice_extractor
from extractor.vat_invoice_extractor import vat_invoice_extractor
from extractor.quota_invoice_extractor import quota_invoice_extractor
from utils.image_utils import load_image_to_cv2, cv2_to_pil, pdf_to_pil, load_image_to_pil
from utils.log_utils import logger
import os
from config import taxi_config, vat_config, quota_config, air_config, train_config
from functools import wraps
import json
import time

router = APIRouter(prefix="/api/invoice", tags=["发票识别"])


def handle_api_exception(func):
    """FastAPI异步接口通用异常处理装饰器"""

    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except HTTPException:
            # 主动抛出的HTTPException直接透传
            raise
        except Exception as e:
            logger.error(f"接口请求失败：{str(e)}")
            # 根据异常信息匹配状态码
            if "模型" in str(e):
                status = StatusCode.MODEL_LOAD_ERROR
            elif "提示词" in str(e):
                status = StatusCode.PROMPT_NOT_FOUND_ERROR
            elif "解析" in str(e):
                status = StatusCode.OCR_PARSE_ERROR
            elif "图片" in str(e):
                status = StatusCode.IMAGE_PROCESS_ERROR
            else:
                status = StatusCode.UNKNOWN_ERROR
            # 抛出标准化HTTP异常
            raise HTTPException(
                status_code=status.code,
                detail=f"{status.message}：{str(e)}"
            ) from e

    return wrapper


# 定义耗时统计装饰器
def time_it(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)  # 异步执行被装饰的函数
        end_time = time.time()
        elapsed_time = end_time - start_time
        logger.info(f"异步方法 {func.__name__} 执行耗时：{elapsed_time:.4f} 秒")
        return result
    return wrapper


#
@router.post(
    "/taxi_invoice",
    response_model=APIResponse,
    responses={400: {"model": APIErrorResponse}, 500: {"model": APIErrorResponse}},
    description="出租车发票识别接口（支持文件上传）"
)
@time_it
@handle_api_exception
async def recognize_taxi_invoice(
        image_file: UploadFile = File(..., description="支持图片（JPG/JPEG/PNG）")
) -> APIResponse:
    """
    出租车发票识别流程：
    1. 接收图片输入（文件）
    2. YOLO检测并裁剪发票区域
    3. HunyuanOCR抽取结构化信息
    4. 返回JSON结果
    """
    # 1. 验证文件格式
    file_ext = os.path.splitext(image_file.filename)[-1].lower()
    if file_ext not in taxi_config.SUPPORTED_FORMATS:
        return APIResponse(
            code=StatusCode.PARAM_ERROR.code,
            message=f"{StatusCode.PARAM_ERROR.message}！仅支持 {taxi_config.SUPPORTED_FORMATS}",
            data=None
        )

    # 2. 加载图片为OpenCV格式
    logger.info("接收出租车发票识别请求，加载图片")
    image_bytes = await image_file.read()
    cv2_img = load_image_to_cv2(image_bytes)

    result_list: List[TaxiInvoiceResponse] = []
    # 3. YOLO检测裁剪发票
    cropped_imgs = invoice_detector.segment_invoice(cv2_img)
    invoice_count = len(cropped_imgs)
    if not cropped_imgs:
        return APIResponse(
            code=StatusCode.NO_INVOICE_DETECTED.code,
            message=StatusCode.NO_INVOICE_DETECTED.message,
            data=None
        )
    # 逐张识别并封装简化模型
    for idx, cropped_img in enumerate(cropped_imgs, 1):
        try:
            # 出租车发票是经过YOLO裁剪的，单张图片就是一张发票
            ocr_result = taxi_invoice_extractor.extract_info([cv2_to_pil(cropped_img)])
            ocr_result['sequence'] = idx
            info = TaxiInvoiceResponse(**ocr_result)
            result_list.append(info)
            # result_list.append(ocr_result)
        except Exception as e:
            if invoice_count == 1:
                return APIResponse(
                    code=StatusCode.INVOICE_PROCESS_ERROR.code,
                    message=f"发票处理失败：{str(e)}",
                    data=None
                )
            logger.warning(f"第{idx}张发票处理失败：{str(e)}")
            # 可选：添加失败标记的结果到列表
            result_list.append(TaxiInvoiceResponse(sequence=idx))

    # 5. 封装响应
    return APIResponse(
        code=StatusCode.SUCCESS.code,
        message=f"{StatusCode.SUCCESS.message},共识别 {len(result_list)} 张出租车发票",
        data=result_list
    )


# 健康检查接口（监控用）
@router.get("/health", description="API健康检查")
async def health_check():
    return {"status": "healthy", "message": "发票识别API运行正常"}


@router.post(
    "/vat_invoice",
    response_model=APIResponse,
    responses={400: {"model": APIErrorResponse}, 500: {"model": APIErrorResponse}},
    description="增值税发票识别接口（支持文件上传）"
)
@time_it
@handle_api_exception
async def recognize_vat_invoice(
        input_file: UploadFile = File(..., description="支持图片（JPG/JPEG/PNG）和pdf文件")
) -> APIResponse:
    """
    增值税发票识别流程：
    1. 接收图片输入（文件）验证文件格式
    2. 加载图片(pdf文件)为PIL格式
    3. 使用OCR提取信息并封装对象返回
    """
    logger.info("接收增值税发票识别请求，加载图片/文件")
    # 1. 验证文件格式
    file_ext = os.path.splitext(input_file.filename)[-1].lower()
    if file_ext not in vat_config.SUPPORTED_FORMATS:
        return APIResponse(
            code=StatusCode.PARAM_ERROR.code,
            message=f"{StatusCode.PARAM_ERROR.message}！仅支持 {vat_config.SUPPORTED_FORMATS}",
            data=None
        )

    # 2. 加载为PIL格式（获取发票的图片）
    file_bytes = await input_file.read()
    images = []
    if file_ext == ".pdf":
        images = pdf_to_pil(file_bytes, vat_config.PDF_PAGE_RANGE, vat_config.PDF_DPI, save_images=False)
        if not images:
            return APIResponse(
                code=StatusCode.PDF_PROCESS_ERROR.code,
                message=f"{StatusCode.PDF_PROCESS_ERROR.message}：无有效页面",
                data=None
            )
    else:
        pil_img = load_image_to_pil(file_bytes)
        images.append(pil_img)

    # 3. 提取增值税发票信息(一张发票可能包含多张图片)
    # logger.info("成功提取到图片，准备开始识别")
    ocr_result = vat_invoice_extractor.extract_info(images)
    # logger.info("识别结束，封装返回数据")
    # json_str = json.dumps(ocr_result, ensure_ascii=False, indent=2)
    # logger.info(f"{json_str}")
    vat_invoice = VATInvoiceResponse(**ocr_result)
    # logger.info("封装返回数据成功")
    # 4. 封装响应
    return APIResponse(
        code=StatusCode.SUCCESS.code,
        message=f"{StatusCode.SUCCESS.message},识别出一张增值税发票",
        data=vat_invoice
    )



@router.post(
    "/quota_invoice",
    response_model=APIResponse,
    responses={400: {"model": APIErrorResponse}, 500: {"model": APIErrorResponse}},
    description="定额发票识别接口（支持文件上传）"
)
@time_it
@handle_api_exception
async def recognize_quota_invoice(
        image_file: UploadFile = File(..., description="支持图片（JPG/JPEG/PNG）")
) -> APIResponse:
    """
    定额发票识别流程：
    1. 接收图片输入（文件）验证文件格式
    2. 使用OCR提取信息并封装对象返回
    """
    # 1. 验证文件格式

    file_ext = os.path.splitext(image_file.filename)[-1].lower()
    if file_ext not in quota_config.SUPPORTED_FORMATS:
        return APIResponse(
            code=StatusCode.PARAM_ERROR.code,
            message=f"{StatusCode.PARAM_ERROR.message}！仅支持 {quota_config.SUPPORTED_FORMATS}",
            data=None
        )

    # 2. 加载为PIL格式（获取发票的图片）
    logger.info("准备加载定额发票图片")
    file_bytes = await image_file.read()
    pil_img = load_image_to_pil(file_bytes)
    # logger.info("发票加载成功")

    # 3. 提取定额发票信息
    ocr_result = quota_invoice_extractor.extract_info([pil_img])
    # logger.info("准备封装返回数据")
    quota_invoice = QuotaInvoiceResponse(**ocr_result)
    # logger.info(f"封装返回数据成功{quota_invoice}")
    # 4. 封装响应
    return APIResponse(
        code=StatusCode.SUCCESS.code,
        message=f"{StatusCode.SUCCESS.message},识别出一张定额发票",
        data=quota_invoice
    )


@router.post(
    "/air_ticket",
    response_model=APIResponse,
    responses={400: {"model": APIErrorResponse}, 500: {"model": APIErrorResponse}},
    description="飞机行程单识别接口（支持文件上传）"
)
@time_it
@handle_api_exception
async def recognize_air_ticket(
        input_file: UploadFile = File(..., description="支持图片（JPG/JPEG/PNG）和pdf文件"),
        multi_detect: bool = Form(False, description="是否开启多航班信息识别功能（True/False，默认False）")
) -> APIResponse:
    """
    飞机行程单识别流程：
    1. 接收图片输入（文件）验证文件格式
    2. 加载图片(pdf文件)为PIL格式
    3. 使用OCR提取信息并封装对象返回
    """
    logger.info("接收到飞机行程单识别请求，准备加载图片/文件")
    # 1. 验证文件格式
    file_ext = os.path.splitext(input_file.filename)[-1].lower()
    if file_ext not in air_config.SUPPORTED_FORMATS:
        return APIResponse(
            code=StatusCode.PARAM_ERROR.code,
            message=f"{StatusCode.PARAM_ERROR.message}！仅支持 {air_config.SUPPORTED_FORMATS}",
            data=None
        )

    # 2. 加载为PIL格式（获取行程单的图片）
    file_bytes = await input_file.read()
    images = []
    if file_ext == ".pdf":
        images = pdf_to_pil(file_bytes, vat_config.PDF_PAGE_RANGE, vat_config.PDF_DPI, save_images=False)
        if not images:
            return APIResponse(
                code=StatusCode.PDF_PROCESS_ERROR.code,
                message=f"{StatusCode.PDF_PROCESS_ERROR.message}：无有效页面",
                data=None
            )
    else:
        pil_img = load_image_to_pil(file_bytes)
        images.append(pil_img)

    # 3. 提取增值税发票信息(一张发票可能包含多张图片)
    # logger.info("成功提取到图片，准备开始识别")
    ocr_result = air_ticket_extractor.extract(images, multi_detect)
    # logger.info("识别结束，封装返回数据")
    air_ticket = AirTicketResponse(**ocr_result)
    # logger.info("封装返回数据成功")
    # 4. 封装响应
    return APIResponse(
        code=StatusCode.SUCCESS.code,
        message=f"{StatusCode.SUCCESS.message},识别出一张飞机行程单",
        data=air_ticket
    )


@router.post(
    "/train_ticket",
    response_model=APIResponse,
    responses={400: {"model": APIErrorResponse}, 500: {"model": APIErrorResponse}},
    description="火车票识别接口（支持文件上传）"
)
@time_it
@handle_api_exception
async def recognize_train_ticket(
        input_file: UploadFile = File(..., description="支持图片（JPG/JPEG/PNG）和pdf文件")
) -> APIResponse:
    """
    火车票识别流程：
    1. 接收图片输入（文件）验证文件格式
    2. 使用OCR提取信息并封装对象返回
    """
    logger.info("接收到火车票识别请求，准备加载图片/文件")
    # 1. 验证文件格式
    file_ext = os.path.splitext(input_file.filename)[-1].lower()
    if file_ext not in train_config.SUPPORTED_FORMATS:
        return APIResponse(
            code=StatusCode.PARAM_ERROR.code,
            message=f"{StatusCode.PARAM_ERROR.message}！仅支持 {train_config.SUPPORTED_FORMATS}",
            data=None
        )

    # 2. 加载为PIL格式（获取火车票的图片）
    file_bytes = await input_file.read()
    images = []
    if file_ext == ".pdf":
        images = pdf_to_pil(file_bytes, vat_config.PDF_PAGE_RANGE, train_config.PDF_DPI, save_images=False)
        if not images:
            return APIResponse(
                code=StatusCode.PDF_PROCESS_ERROR.code,
                message=f"{StatusCode.PDF_PROCESS_ERROR.message}：无有效页面",
                data=None
            )
    else:
        pil_img = load_image_to_pil(file_bytes)
        images.append(pil_img)

    # 3. 提取增值税发票信息(一张发票可能包含多张图片)
    logger.info("成功提取到图片，准备开始识别火车票信息")
    ocr_result = train_ticket_extractor.extract_info(images)
    logger.info("识别火车票结束，封装返回数据")
    train_ticket = TrainTicketResponse(**ocr_result)
    # logger.info("封装返回数据成功")
    # 4. 封装响应
    return APIResponse(
        code=StatusCode.SUCCESS.code,
        message=f"{StatusCode.SUCCESS.message},识别出一张飞机行程单",
        data=train_ticket
    )