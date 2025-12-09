import os
from datetime import datetime

import fitz
import cv2
import numpy as np
from PIL import Image
from pathlib import Path
from typing import Union, List, Optional, Tuple
from utils.error_utils import ImageProcessError
import io


def load_image_to_cv2(img_bytes: Union[str, bytes]) -> np.ndarray:
    """从字节流读取图片（支持JPG/PNG/BMP）"""
    np_arr = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("图片读取失败，可能是损坏的文件或不支持的格式")
    return img


def load_image_to_pil(img_bytes: Union[str, bytes]) -> Image.Image:
    """
    从字节流/文件路径读取图片（支持JPG/PNG/BMP等PIL兼容格式）
    :param img_bytes: 图片字节流 或 图片文件路径（字符串）
    :return: PIL Image对象（RGB格式）
    :raises ValueError: 图片读取失败（损坏/不支持格式/路径无效）
    """
    try:
        # 场景1：输入是文件路径（字符串）
        if isinstance(img_bytes, str):
            with Image.open(img_bytes) as img:
                # 转为RGB格式（统一格式，避免RGBA/灰度等格式问题）
                pil_img = img.convert("RGB")
        # 场景2：输入是字节流
        elif isinstance(img_bytes, bytes):
            # 将字节流转为BytesIO，供PIL读取
            img_buffer = io.BytesIO(img_bytes)
            with Image.open(img_buffer) as img:
                pil_img = img.convert("RGB")
        else:
            raise TypeError(f"输入类型不支持，仅支持字符串（路径）或字节流，当前类型：{type(img_bytes)}")

        # 验证图片是否有效
        if pil_img is None or pil_img.size == (0, 0):
            raise ValueError("读取的图片为空（尺寸为0）")

        return pil_img

    except (IOError, OSError) as e:
        raise ValueError(f"图片读取失败：{str(e)}，可能是损坏的文件、不支持的格式或无效路径")
    except Exception as e:
        raise ValueError(f"图片读取异常：{str(e)}")


def cv2_to_pil(cv2_img: np.ndarray) -> Image.Image:
    """
    OpenCV图像（BGR）转为PIL图像（RGB），适配HunyuanOCR输入
    :param cv2_img: OpenCV图像（BGR）
    :return: PIL.Image对象（RGB）
    """
    try:
        # BGR → RGB 格式转换
        rgb_img = cv2.cvtColor(cv2_img, cv2.COLOR_BGR2RGB)
        return Image.fromarray(rgb_img)
    except Exception as e:
        raise ImageProcessError(f"OpenCV→PIL格式转换失败：{str(e)}") from e


def save_cv2_image(cv2_img: np.ndarray, save_path: Union[str, Path]) -> None:
    """保存OpenCV图像（调试用）"""
    try:
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(save_path), cv2_img)
    except Exception as e:
        raise ImageProcessError(f"图片保存失败：{str(e)}") from e


def pdf_to_pil(
        pdf_bytes: bytes,
        pdf_page_range: Optional[Tuple[int, int]] = None,
        pdf_dpi: int = 72,
        save_images: bool = False,  # 新增：是否保存图片
        save_dir: str = "./pdf_images",  # 新增：图片保存目录
        file_prefix: str = None,  # 新增：保存文件前缀（默认自动生成）
        image_format: str = "PNG"  # 新增：保存的图片格式（PNG/JPG等）
) -> List[Image.Image]:
    """
    PDF文件转图片（支持多页），可选保存图片到本地
    :param pdf_dpi: PDF转图片的分辨率（越高越清晰，占用资源越多）
    :param pdf_bytes: PDF字节流
    :param pdf_page_range: 转换的页码范围（1-based），格式为 (start_page, end_page)，None 表示处理全部页
    :param save_images: 是否将转换后的图片保存到本地
    :param save_dir: 图片保存目录（不存在则自动创建）
    :param file_prefix: 保存文件前缀，默认格式：pdf_YYYYMMDD_HHMMSS
    :param image_format: 保存的图片格式（支持PNG/JPG/JPEG/BMP等，PIL支持的格式）
    :return: 列表，每个元素为PIL图像对象，按PDF页码顺序排列
    :raises ValueError: 页码范围无效/图片保存失败/PDF转换失败时抛出异常
    """
    images = []
    pdf_doc = None  # 初始化PDF文档对象，方便异常时关闭
    try:
        # 打开PDF字节流
        pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        total_pages = pdf_doc.page_count

        # 处理页码范围（兼容配置项，无配置则处理全部页）
        start_page = 0 if pdf_page_range is None else pdf_page_range[0] - 1
        end_page = total_pages if pdf_page_range is None else pdf_page_range[1]
        start_page = max(0, start_page)  # 避免负数页码
        end_page = min(total_pages, end_page)  # 避免超出总页数

        if start_page >= end_page:
            raise ValueError("PDF页码范围无效（起始页码≥结束页码）")

        # 初始化保存相关参数（如果开启保存）
        if save_images:
            # 创建保存目录（不存在则创建）
            os.makedirs(save_dir, exist_ok=True)
            # 生成默认文件前缀（时间戳，避免重名）
            if file_prefix is None:
                file_prefix = f"pdf_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            # 校验图片格式
            valid_formats = ["PNG", "JPG", "JPEG", "BMP", "TIFF"]
            if image_format.upper() not in valid_formats:
                raise ValueError(f"不支持的图片格式：{image_format}，支持格式：{valid_formats}")

        # 逐页转换为图片（转为PIL格式）
        for page_idx in range(start_page, end_page):
            # 计算原始PDF页码（1-based）
            pdf_page_num = page_idx + 1
            page = pdf_doc[page_idx]

            # 设置转换参数（按配置的DPI调整分辨率，RGB颜色模式）
            mat = fitz.Matrix(pdf_dpi / 72, pdf_dpi / 72)  # 72是PDF默认DPI
            pix = page.get_pixmap(matrix=mat, colorspace=fitz.csRGB)  # 生成RGB格式像素图

            # 将Pixmap转为PIL图像
            pil_img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            images.append(pil_img)

            # 保存图片到本地（如果开启保存）
            if save_images:
                # 构造文件名：前缀_页码.格式（如 pdf_20251208_100000_1.png）
                file_name = f"{file_prefix}_{pdf_page_num}.{image_format.lower()}"
                save_path = os.path.join(save_dir, file_name)
                # 保存图片（JPG需要处理RGB转RGB，避免报错）
                if image_format.upper() in ["JPG", "JPEG"]:
                    pil_img.save(save_path, format=image_format, quality=95)  # quality：1-95，越高越清晰
                else:
                    pil_img.save(save_path, format=image_format)
                # print(f"📸 第 {pdf_page_num} 页图片已保存：{save_path}")

        # 校验转换结果
        if not images:
            raise ValueError("PDF文件无有效页面可转换（页码范围无匹配页面）")

        # print(f"✅ PDF转图片完成，共生成 {len(images)} 张PIL图片")
        return images

    except Exception as e:
        # 保证异常时关闭PDF文档，避免资源泄漏
        if pdf_doc and not pdf_doc.is_closed:
            pdf_doc.close()
        raise ValueError(f"PDF转图片失败：{str(e)}")
