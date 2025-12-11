import numpy as np
from ultralytics import YOLO
from typing import List, Tuple
from config import yolo_config
from utils.error_utils import ModelLoadError
from utils.log_utils import logger


class YOLOInvoiceDetector:
    """发票专用YOLO检测器"""

    def __init__(self):
        self.model = self._load_model()
        self.conf_threshold = yolo_config.CONF_THRESHOLD
        self.min_invoice_area = yolo_config.MIN_INVOICE_AREA

    def _load_model(self) -> YOLO:
        """加载YOLO模型"""
        try:
            logger.info(f"加载YOLO模型：{yolo_config.MODEL_PATH}")
            model = YOLO(yolo_config.MODEL_PATH)
            return model
        except Exception as e:
            logger.error(f"YOLO模型加载失败：{str(e)}")
            raise ModelLoadError(f"YOLO模型加载失败：{str(e)}") from e

    def sort_boxes(self, boxes: np.ndarray, img_height: int) -> List[Tuple[float, float, float, float]]:
        """
        按「从左到右、从上到下」排序检测框
        :param boxes: YOLO输出的xyxy格式检测框（N,4）
        :param img_height: 图片高度（用于判定同一行）
        :return: 排序后的检测框列表
        """
        if len(boxes) == 0:
            return []

        # 计算每个框的中心坐标和面积
        box_info = []
        for x1, y1, x2, y2 in boxes:
            x_center = (x1 + x2) / 2
            y_center = (y1 + y2) / 2
            area = (x2 - x1) * (y2 - y1)
            box_info.append([x1, y1, x2, y2, x_center, y_center, area])

        # 按y坐标分组（同一行），再按x坐标排序
        row_threshold = img_height * 0.05
        box_info.sort(key=lambda x: x[5])  # 先按y_center排序（上下）
        sorted_boxes = []
        current_row = [box_info[0]]

        for box in box_info[1:]:
            if box[5] - current_row[0][5] < row_threshold:
                current_row.append(box)
            else:
                current_row.sort(key=lambda x: x[4])  # 同一行按x_center排序（左右）
                sorted_boxes.extend(current_row)
                current_row = [box]
        current_row.sort(key=lambda x: x[4])
        sorted_boxes.extend(current_row)

        # 只返回xyxy坐标
        return [(b[0], b[1], b[2], b[3]) for b in sorted_boxes]

    def segment_invoice(self, img: np.ndarray) -> List[np.ndarray]:
        """
        对单张图片执行发票分割
        :param img: OpenCV格式图片（BGR）
        :return: 分割后的发票图片列表（按顺序排列）
        """
        logger.info("正在裁剪出租车发票")
        H, W = img.shape[:2]
        # 模型推理
        results = self.model(img, task="segment", conf=yolo_config.CONF_THRESHOLD)
        result = results[0]

        # 检查检测结果
        if result.boxes is None or len(result.boxes) == 0:
            return []

        # 提取检测框（xyxy格式）
        boxes = result.boxes.xyxy.cpu().numpy().astype(np.float32)
        # 排序检测框
        sorted_boxes = self.sort_boxes(boxes, H)
        if not sorted_boxes:
            return []

        # 裁剪发票（过滤过小的框）
        cropped_imgs = []
        for x1, y1, x2, y2 in sorted_boxes:
            # 边界检查
            x1 = max(0, int(round(x1)))
            y1 = max(0, int(round(y1)))
            x2 = min(W - 1, int(round(x2)))
            y2 = min(H - 1, int(round(y2)))

            # 过滤过小的框
            box_area = (x2 - x1) * (y2 - y1)
            if box_area < self.min_invoice_area:
                continue

            # 裁剪图片
            cropped_img = img[y1:y2, x1:x2]
            cropped_imgs.append(cropped_img)
        logger.info(f"出租车发票裁剪成功，共裁剪出{len(cropped_imgs)}张发票")

        return cropped_imgs


# 全局单例检测器（API启动时初始化一次，避免重复加载模型）
invoice_detector = YOLOInvoiceDetector()
