"""
视觉引擎基类 - Vision Engine
负责图像输入、目标检测、透视矫正、状态提取
"""

import cv2
import numpy as np
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional
from ultralytics import YOLO


class VisionEngine(ABC):
    """视觉引擎抽象基类"""

    def __init__(self, model_path: str, confidence: float = 0.5):
        """
        初始化视觉引擎

        Args:
            model_path: YOLO模型路径
            confidence: 检测置信度阈值
        """
        self.model = YOLO(model_path)
        self.confidence = confidence
        self.current_frame = None
        self.detections = []

    def load_image(self, image_path: str) -> np.ndarray:
        """
        加载图像文件

        Args:
            image_path: 图像文件路径

        Returns:
            numpy数组格式的图像
        """
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"无法加载图像: {image_path}")
        self.current_frame = image
        return image

    def load_frame(self, frame: np.ndarray):
        """
        加载视频帧

        Args:
            frame: 视频帧
        """
        self.current_frame = frame

    def detect(self, image: Optional[np.ndarray] = None) -> List[Dict]:
        """
        执行目标检测

        Args:
            image: 输入图像，如果为None则使用current_frame

        Returns:
            检测结果列表
        """
        if image is None:
            image = self.current_frame

        if image is None:
            raise ValueError("没有可用的图像进行检测")

        # 执行YOLO检测
        results = self.model(image, conf=self.confidence)

        # 解析检测结果
        self.detections = self._parse_detections(results)

        return self.detections

    def _parse_detections(self, results) -> List[Dict]:
        """
        解析YOLO检测结果

        Args:
            results: YOLO检测结果

        Returns:
            格式化的检测结果列表
        """
        detections = []

        for result in results:
            boxes = result.boxes
            for box in boxes:
                detection = {
                    'class_id': int(box.cls[0]),
                    'class_name': self.model.names[int(box.cls[0])],
                    'confidence': float(box.conf[0]),
                    'bbox': box.xyxy[0].tolist(),  # [x1, y1, x2, y2]
                    'center': self._get_box_center(box.xyxy[0].tolist())
                }
                detections.append(detection)

        return detections

    @staticmethod
    def _get_box_center(bbox: List[float]) -> Tuple[float, float]:
        """
        计算边界框中心点

        Args:
            bbox: [x1, y1, x2, y2]

        Returns:
            (center_x, center_y)
        """
        x1, y1, x2, y2 = bbox
        return ((x1 + x2) / 2, (y1 + y2) / 2)

    def draw_detections(self, image: Optional[np.ndarray] = None) -> np.ndarray:
        """
        在图像上绘制检测结果

        Args:
            image: 输入图像，如果为None则使用current_frame

        Returns:
            绘制了检测框的图像
        """
        if image is None:
            image = self.current_frame.copy()
        else:
            image = image.copy()

        for det in self.detections:
            x1, y1, x2, y2 = map(int, det['bbox'])

            # 绘制边界框
            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)

            # 绘制标签
            label = f"{det['class_name']}: {det['confidence']:.2f}"
            cv2.putText(image, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        return image

    @abstractmethod
    def extract_game_state(self) -> Dict:
        """
        从检测结果中提取游戏状态
        子类必须实现此方法

        Returns:
            游戏状态字典
        """
        pass

    @abstractmethod
    def get_game_representation(self) -> str:
        """
        获取游戏的标准表示格式
        例如：象棋的FEN格式，围棋的SGF格式，麻将/扑克的JSON格式

        Returns:
            标准格式的游戏状态字符串
        """
        pass

    def process_video_stream(self, video_source: int = 0,
                           callback=None, display: bool = True):
        """
        处理视频流（实时检测）

        Args:
            video_source: 视频源（0为默认摄像头）
            callback: 每帧处理后的回调函数
            display: 是否显示检测结果
        """
        cap = cv2.VideoCapture(video_source)

        try:
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                self.load_frame(frame)
                self.detect()

                if callback:
                    callback(self)

                if display:
                    annotated_frame = self.draw_detections()
                    cv2.imshow('Game Detection', annotated_frame)

                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
        finally:
            cap.release()
            cv2.destroyAllWindows()
