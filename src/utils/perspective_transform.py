"""
透视变换工具类
用于矫正倾斜的棋盘图像
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional


class PerspectiveTransform:
    """透视变换工具类"""

    @staticmethod
    def find_board_corners(image: np.ndarray) -> Optional[np.ndarray]:
        """
        查找棋盘的四个角点

        Args:
            image: 输入图像

        Returns:
            四个角点的坐标数组，如果未找到则返回None
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)

        # 查找轮廓
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL,
                                       cv2.CHAIN_APPROX_SIMPLE)

        if not contours:
            return None

        # 找到最大的轮廓（假设是棋盘）
        largest_contour = max(contours, key=cv2.contourArea)

        # 近似轮廓为多边形
        epsilon = 0.02 * cv2.arcLength(largest_contour, True)
        approx = cv2.approxPolyDP(largest_contour, epsilon, True)

        # 如果是四边形，返回角点
        if len(approx) == 4:
            return approx.reshape(4, 2)

        return None

    @staticmethod
    def order_points(pts: np.ndarray) -> np.ndarray:
        """
        对四个角点进行排序：左上、右上、右下、左下

        Args:
            pts: 四个角点

        Returns:
            排序后的角点
        """
        rect = np.zeros((4, 2), dtype=np.float32)

        # 计算点的和与差
        s = pts.sum(axis=1)
        diff = np.diff(pts, axis=1)

        # 左上角点的和最小，右下角点的和最大
        rect[0] = pts[np.argmin(s)]
        rect[2] = pts[np.argmax(s)]

        # 右上角点的差最小，左下角点的差最大
        rect[1] = pts[np.argmin(diff)]
        rect[3] = pts[np.argmax(diff)]

        return rect

    @staticmethod
    def warp_perspective(image: np.ndarray, src_points: np.ndarray,
                        dst_size: Tuple[int, int] = (800, 800)) -> np.ndarray:
        """
        执行透视变换，将倾斜的图像矫正为正视图

        Args:
            image: 输入图像
            src_points: 源图像的四个角点
            dst_size: 目标图像大小 (width, height)

        Returns:
            变换后的图像
        """
        # 排序角点
        src = PerspectiveTransform.order_points(src_points)

        # 目标角点（矩形）
        width, height = dst_size
        dst = np.array([
            [0, 0],
            [width - 1, 0],
            [width - 1, height - 1],
            [0, height - 1]
        ], dtype=np.float32)

        # 计算透视变换矩阵
        matrix = cv2.getPerspectiveTransform(src, dst)

        # 应用透视变换
        warped = cv2.warpPerspective(image, matrix, (width, height))

        return warped

    @staticmethod
    def auto_warp_board(image: np.ndarray,
                       dst_size: Tuple[int, int] = (800, 800)) -> Optional[np.ndarray]:
        """
        自动检测并矫正棋盘

        Args:
            image: 输入图像
            dst_size: 目标图像大小

        Returns:
            矫正后的图像，如果失败返回None
        """
        corners = PerspectiveTransform.find_board_corners(image)

        if corners is None:
            return None

        return PerspectiveTransform.warp_perspective(image, corners, dst_size)

    @staticmethod
    def inverse_warp_point(point: Tuple[float, float],
                          src_points: np.ndarray,
                          dst_size: Tuple[int, int] = (800, 800)) -> Tuple[float, float]:
        """
        将变换后图像中的点映射回原图

        Args:
            point: 变换后图像中的点 (x, y)
            src_points: 原图的四个角点
            dst_size: 变换后图像大小

        Returns:
            原图中的点坐标
        """
        src = PerspectiveTransform.order_points(src_points)

        width, height = dst_size
        dst = np.array([
            [0, 0],
            [width - 1, 0],
            [width - 1, height - 1],
            [0, height - 1]
        ], dtype=np.float32)

        # 计算逆变换矩阵
        matrix = cv2.getPerspectiveTransform(dst, src)

        # 应用逆变换
        point_array = np.array([[[point[0], point[1]]]], dtype=np.float32)
        transformed = cv2.perspectiveTransform(point_array, matrix)

        return tuple(transformed[0][0])

    @staticmethod
    def draw_grid(image: np.ndarray, rows: int = 8, cols: int = 8,
                 color: Tuple[int, int, int] = (0, 255, 0),
                 thickness: int = 1) -> np.ndarray:
        """
        在图像上绘制网格（用于调试）

        Args:
            image: 输入图像
            rows: 行数
            cols: 列数
            color: 线条颜色
            thickness: 线条粗细

        Returns:
            绘制了网格的图像
        """
        h, w = image.shape[:2]
        result = image.copy()

        # 绘制垂直线
        for i in range(cols + 1):
            x = int(i * w / cols)
            cv2.line(result, (x, 0), (x, h), color, thickness)

        # 绘制水平线
        for i in range(rows + 1):
            y = int(i * h / rows)
            cv2.line(result, (0, y), (w, y), color, thickness)

        return result
