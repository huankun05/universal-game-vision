"""
图像处理工具类
提供常用的图像预处理功能
"""

import cv2
import numpy as np
from typing import Tuple, Optional


class ImageProcessor:
    """图像处理工具类"""

    @staticmethod
    def resize_image(image: np.ndarray, width: Optional[int] = None,
                    height: Optional[int] = None,
                    keep_aspect_ratio: bool = True) -> np.ndarray:
        """
        调整图像大小

        Args:
            image: 输入图像
            width: 目标宽度
            height: 目标高度
            keep_aspect_ratio: 是否保持宽高比

        Returns:
            调整后的图像
        """
        if width is None and height is None:
            return image

        h, w = image.shape[:2]

        if keep_aspect_ratio:
            if width is not None:
                ratio = width / w
                new_width = width
                new_height = int(h * ratio)
            else:
                ratio = height / h
                new_height = height
                new_width = int(w * ratio)
        else:
            new_width = width if width is not None else w
            new_height = height if height is not None else h

        return cv2.resize(image, (new_width, new_height))

    @staticmethod
    def enhance_contrast(image: np.ndarray, alpha: float = 1.5,
                        beta: int = 0) -> np.ndarray:
        """
        增强图像对比度

        Args:
            image: 输入图像
            alpha: 对比度增益
            beta: 亮度增益

        Returns:
            增强后的图像
        """
        return cv2.convertScaleAbs(image, alpha=alpha, beta=beta)

    @staticmethod
    def apply_clahe(image: np.ndarray, clip_limit: float = 2.0,
                   tile_grid_size: Tuple[int, int] = (8, 8)) -> np.ndarray:
        """
        应用自适应直方图均衡化（CLAHE）

        Args:
            image: 输入图像
            clip_limit: 对比度限制
            tile_grid_size: 网格大小

        Returns:
            处理后的图像
        """
        if len(image.shape) == 3:
            # 彩色图像：转换到LAB色彩空间
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)

            clahe = cv2.createCLAHE(clipLimit=clip_limit,
                                   tileGridSize=tile_grid_size)
            l = clahe.apply(l)

            lab = cv2.merge([l, a, b])
            return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        else:
            # 灰度图像
            clahe = cv2.createCLAHE(clipLimit=clip_limit,
                                   tileGridSize=tile_grid_size)
            return clahe.apply(image)

    @staticmethod
    def remove_glare(image: np.ndarray, threshold: int = 240) -> np.ndarray:
        """
        去除图像中的眩光

        Args:
            image: 输入图像
            threshold: 亮度阈值

        Returns:
            处理后的图像
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)

        # 使用inpainting修复眩光区域
        result = cv2.inpaint(image, mask, 3, cv2.INPAINT_TELEA)
        return result

    @staticmethod
    def detect_edges(image: np.ndarray, low_threshold: int = 50,
                    high_threshold: int = 150) -> np.ndarray:
        """
        Canny边缘检测

        Args:
            image: 输入图像
            low_threshold: 低阈值
            high_threshold: 高阈值

        Returns:
            边缘图像
        """
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image

        edges = cv2.Canny(gray, low_threshold, high_threshold)
        return edges

    @staticmethod
    def denoise(image: np.ndarray, strength: int = 10) -> np.ndarray:
        """
        图像降噪

        Args:
            image: 输入图像
            strength: 降噪强度

        Returns:
            降噪后的图像
        """
        return cv2.fastNlMeansDenoisingColored(image, None, strength,
                                               strength, 7, 21)

    @staticmethod
    def crop_roi(image: np.ndarray, bbox: Tuple[int, int, int, int]) -> np.ndarray:
        """
        裁剪感兴趣区域（ROI）

        Args:
            image: 输入图像
            bbox: 边界框 (x1, y1, x2, y2)

        Returns:
            裁剪后的图像
        """
        x1, y1, x2, y2 = map(int, bbox)
        return image[y1:y2, x1:x2]

    @staticmethod
    def rotate_image(image: np.ndarray, angle: float) -> np.ndarray:
        """
        旋转图像

        Args:
            image: 输入图像
            angle: 旋转角度（度）

        Returns:
            旋转后的图像
        """
        h, w = image.shape[:2]
        center = (w // 2, h // 2)

        matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(image, matrix, (w, h))

        return rotated
