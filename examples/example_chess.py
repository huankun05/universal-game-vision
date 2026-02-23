"""
象棋识别示例
演示如何使用ChessDetector进行国际象棋检测
"""

import sys
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from detectors.chess_detector import ChessDetector
import cv2


def main():
    """主函数"""
    # 模型路径
    model_path = Path(__file__).parent.parent / 'models' / 'chess' / 'chess-model-yolov8m.pt'

    print("=" * 50)
    print("国际象棋识别示例")
    print("=" * 50)

    # 创建检测器
    print("\n1. 初始化检测器...")
    detector = ChessDetector(
        model_path=str(model_path),
        confidence=0.5
    )
    print("✓ 检测器初始化完成")

    # 处理图像文件
    print("\n2. 处理图像文件...")
    image_path = input("请输入图像路径（直接回车跳过）: ").strip()

    if image_path:
        try:
            # 加载图像
            image = detector.load_image(image_path)
            print(f"✓ 图像加载成功: {image.shape}")

            # 执行检测
            detections = detector.detect()
            print(f"✓ 检测完成，发现 {len(detections)} 个棋子")

            # 提取游戏状态
            game_state = detector.extract_game_state()
            print(f"\n游戏状态:")
            print(f"  - 棋子数: {game_state['piece_count']}")

            # 显示每个棋子
            print(f"\n检测到的棋子:")
            white_pieces = []
            black_pieces = []

            for piece in game_state['pieces']:
                info = f"{piece['type']} (FEN: {piece['fen_symbol']}, " \
                       f"置信度: {piece['confidence']:.2f})"

                if 'white' in piece['type']:
                    white_pieces.append(info)
                else:
                    black_pieces.append(info)

            print("\n白方棋子:")
            for i, piece in enumerate(white_pieces, 1):
                print(f"  {i}. {piece}")

            print("\n黑方棋子:")
            for i, piece in enumerate(black_pieces, 1):
                print(f"  {i}. {piece}")

            # 获取FEN表示
            fen = detector.get_game_representation()
            print(f"\nFEN格式:\n{fen}")

            # 打印棋盘
            print(f"\n棋盘状态:")
            print(detector.print_board())

            # 绘制并显示结果
            annotated = detector.draw_detections()
            cv2.imshow('Chess Detection', annotated)
            print("\n按任意键关闭窗口...")
            cv2.waitKey(0)
            cv2.destroyAllWindows()

        except Exception as e:
            print(f"✗ 错误: {e}")

    # 实时检测
    print("\n3. 实时检测模式")
    use_camera = input("是否使用摄像头实时检测？(y/n): ").strip().lower()

    if use_camera == 'y':
        print("\n启动摄像头...")
        print("按 'q' 退出, 按 'f' 显示FEN")

        try:
            def callback(det):
                """实时检测回调"""
                state = det.extract_game_state()
                if state['piece_count'] > 0:
                    print(f"\r检测到 {state['piece_count']} 个棋子", end='')

            detector.process_video_stream(
                video_source=0,
                callback=callback,
                display=True
            )
        except Exception as e:
            print(f"\n✗ 错误: {e}")

    print("\n" + "=" * 50)
    print("示例结束")
    print("=" * 50)


if __name__ == '__main__':
    main()
