from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
from api.schemas import APIResponse, APIErrorResponse, TaxiInvoiceResponse
from api.status_enum import StatusCode
from detector.yolo_detector import invoice_detector
from extractor.taxi_invoice_extractor import taxi_invoice_extractor
from utils.image_utils import load_image_to_cv2
from utils.log_utils import logger
import os
from config import yolo_config

router = APIRouter(prefix="/api/invoice", tags=["发票识别"])


@router.post(
    "/taxi",
    response_model=APIResponse,
    responses={400: {"model": APIErrorResponse}, 500: {"model": APIErrorResponse}},
    description="出租车发票识别接口（支持文件上传）"
)
async def recognize_taxi_invoice(
        image_file: UploadFile = File(..., description="支持图片（JPG/PNG/BMP）或PDF文件（含出租车发票）")
) -> APIResponse:
    """
    出租车发票识别流程：
    1. 接收图片输入（文件）
    2. YOLO检测并裁剪发票区域
    3. HunyuanOCR抽取结构化信息
    4. 返回JSON结果
    """
    try:
        # 1. 校验输入（二选一）
        # 1. 验证文件格式
        file_ext = os.path.splitext(image_file.filename)[-1].lower()
        if file_ext not in yolo_config.SUPPORTED_FORMATS:
            return APIResponse(
                code=StatusCode.PARAM_ERROR.code,
                message=f"{StatusCode.PARAM_ERROR.message}！仅支持 {yolo_config.SUPPORTED_FORMATS}",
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
                ocr_result = taxi_invoice_extractor.extract_info(cropped_img)
                ocr_result['sequence'] = idx
                info = TaxiInvoiceResponse(**ocr_result)
                result_list.append(info)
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
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"接口请求失败：{str(e)}")
        # 根据异常类型返回对应状态码
        if "模型" in str(e):
            status = StatusCode.MODEL_LOAD_ERROR
        elif "解析" in str(e):
            status = StatusCode.OCR_PARSE_ERROR
        elif "图片" in str(e):
            status = StatusCode.IMAGE_PROCESS_ERROR
        else:
            status = StatusCode.UNKNOWN_ERROR

        raise HTTPException(
            status_code=status.code,
            detail=f"{status.message}：{str(e)}"
        ) from e


# 健康检查接口（监控用）
@router.get("/health", description="API健康检查")
async def health_check():
    return {"status": "healthy", "message": "发票识别API运行正常"}
