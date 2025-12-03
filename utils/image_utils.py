import base64
import cv2
import numpy as np
from io import BytesIO
from PIL import Image
from pathlib import Path
from typing import Union
from utils.error_utils import ImageProcessError


def load_image_to_cv2(img_bytes: Union[str, bytes]) -> np.ndarray:
    """从字节流读取图片（支持JPG/PNG/BMP）"""
    np_arr = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("图片读取失败，可能是损坏的文件或不支持的格式")
    return img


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
