"""
通用棋牌视觉识别系统 - 主程序
Universal Game Vision System - Main Entry Point
"""

import os
import sys
import argparse
import cv2
from pathlib import Path

# 添加src目录到Python路径
sys.path.append(str(Path(__file__).parent))

from detectors.poker_detector import PokerDetector
from detectors.mahjong_detector import MahjongDetector
from detectors.chess_detector import ChessDetector


class UniversalGameVision:
    """通用游戏视觉识别系统"""

    def __init__(self, game_type: str, model_path: str = None,
                 confidence: float = 0.5):
        """
        初始化系统

        Args:
            game_type: 游戏类型 ('poker', 'mahjong', 'chess')
            model_path: 模型路径，如果为None则使用默认路径
            confidence: 检测置信度阈值
        """
        self.game_type = game_type.lower()
        self.confidence = confidence

        # 获取项目根目录
        self.root_dir = Path(__file__).parent.parent

        # 确定模型路径
        if model_path is None:
            model_path = self._get_default_model_path()

        # 创建对应的检测器
        self.detector = self._create_detector(model_path)

    def _get_default_model_path(self) -> str:
        """获取默认模型路径"""
        model_paths = {
            'poker': self.root_dir / 'models' / 'poker' / 'playingCards.pt',
            'mahjong': self.root_dir / 'models' / 'mahjong' / 'yolo11s_best.pt',
            'chess': self.root_dir / 'models' / 'chess' / 'chess-model-yolov8m.pt'
        }

        path = model_paths.get(self.game_type)
        if path is None or not path.exists():
            raise ValueError(f"未找到游戏类型 '{self.game_type}' 的模型文件")

        return str(path)

    def _create_detector(self, model_path: str):
        """创建检测器实例"""
        detectors = {
            'poker': PokerDetector,
            'mahjong': MahjongDetector,
            'chess': ChessDetector
        }

        detector_class = detectors.get(self.game_type)
        if detector_class is None:
            raise ValueError(f"不支持的游戏类型: {self.game_type}")

        return detector_class(model_path, self.confidence)

    def process_image(self, image_path: str, output_path: str = None,
                     show: bool = True) -> dict:
        """
        处理单张图像

        Args:
            image_path: 输入图像路径
            output_path: 输出图像路径
            show: 是否显示结果

        Returns:
            检测结果字典
        """
        print(f"正在处理图像: {image_path}")

        # 加载并检测
        image = self.detector.load_image(image_path)
        detections = self.detector.detect()

        # 提取游戏状态
        game_state = self.detector.extract_game_state()

        # 获取标准表示
        representation = self.detector.get_game_representation()

        # 打印结果
        print(f"\n检测到 {len(detections)} 个对象")
        print(f"\n游戏状态:\n{representation}")

        # 绘制检测结果
        annotated_image = self.detector.draw_detections()

        # 保存结果
        if output_path:
            cv2.imwrite(output_path, annotated_image)
            print(f"\n结果已保存到: {output_path}")

        # 显示结果
        if show:
            cv2.imshow(f'{self.game_type.capitalize()} Detection', annotated_image)
            print("\n按任意键关闭窗口...")
            cv2.waitKey(0)
            cv2.destroyAllWindows()

        return {
            'detections': detections,
            'game_state': game_state,
            'representation': representation
        }

    def process_video(self, video_source: int = 0):
        """
        处理视频流

        Args:
            video_source: 视频源（0为默认摄像头，或视频文件路径）
        """
        print(f"正在处理视频流: {video_source}")
        print("按 'q' 退出，按 's' 保存当前状态")

        def callback(detector):
            """视频帧处理回调"""
            state = detector.extract_game_state()
            representation = detector.get_game_representation()

            # 在终端显示简要信息
            print(f"\r检测到 {len(detector.detections)} 个对象", end='')

        self.detector.process_video_stream(
            video_source=video_source,
            callback=callback,
            display=True
        )


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='通用棋牌视觉识别系统',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  # 识别扑克牌图像
  python main.py poker -i test.jpg

  # 识别麻将牌并保存结果
  python main.py mahjong -i test.jpg -o result.jpg

  # 实时识别象棋（使用摄像头）
  python main.py chess -v 0

  # 使用自定义模型
  python main.py poker -m custom_model.pt -i test.jpg
        """
    )

    parser.add_argument('game_type',
                       choices=['poker', 'mahjong', 'chess'],
                       help='游戏类型')

    parser.add_argument('-i', '--image',
                       help='输入图像路径')

    parser.add_argument('-o', '--output',
                       help='输出图像路径')

    parser.add_argument('-v', '--video',
                       type=int,
                       nargs='?',
                       const=0,
                       help='视频源（默认: 0 = 摄像头）')

    parser.add_argument('-m', '--model',
                       help='自定义模型路径')

    parser.add_argument('-c', '--confidence',
                       type=float,
                       default=0.5,
                       help='检测置信度阈值 (默认: 0.5)')

    parser.add_argument('--no-show',
                       action='store_true',
                       help='不显示检测结果')

    args = parser.parse_args()

    # 创建系统实例
    try:
        system = UniversalGameVision(
            game_type=args.game_type,
            model_path=args.model,
            confidence=args.confidence
        )

        # 处理图像或视频
        if args.image:
            system.process_image(
                image_path=args.image,
                output_path=args.output,
                show=not args.no_show
            )
        elif args.video is not None:
            system.process_video(video_source=args.video)
        else:
            parser.print_help()
            print("\n错误: 请指定 -i (图像) 或 -v (视频)")
            sys.exit(1)

    except Exception as e:
        print(f"\n错误: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
