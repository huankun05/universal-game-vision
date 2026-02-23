"""
麻将牌识别示例
演示如何使用MahjongDetector进行麻将牌检测
"""

import sys
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from detectors.mahjong_detector import MahjongDetector
import cv2


def main():
    """主函数"""
    # 模型路径
    model_path = Path(__file__).parent.parent / 'models' / 'mahjong' / 'yolo11s_best.pt'

    print("=" * 50)
    print("麻将牌识别示例")
    print("=" * 50)

    # 创建检测器
    print("\n1. 初始化检测器...")
    detector = MahjongDetector(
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
            print(f"✓ 检测完成，发现 {len(detections)} 张牌")

            # 提取游戏状态
            game_state = detector.extract_game_state()
            print(f"\n游戏状态:")
            print(f"  - 手牌数: {game_state['total_tiles']}")
            print(f"  - 完整手牌: {'是' if game_state['is_complete'] else '否'}")

            # 显示每张牌（带Unicode符号）
            print(f"\n检测到的牌:")
            for i, tile in enumerate(game_state['hand'], 1):
                unicode_tile = detector.get_tile_unicode(tile['name'])
                print(f"  {i}. {tile['name']} {unicode_tile} "
                      f"[{tile['category']}] (置信度: {tile['confidence']:.2f})")

            # 显示牌的统计
            print(f"\n牌统计:")
            for tile_name, count in game_state['tile_counts'].items():
                unicode_tile = detector.get_tile_unicode(tile_name)
                print(f"  {tile_name} {unicode_tile}: {count}张")

            # 显示可能的牌型
            if game_state['patterns']:
                print(f"\n可能的牌型:")
                for pattern in game_state['patterns']:
                    print(f"  - {pattern}")

            # 获取mjai格式
            mjai_repr = detector.get_game_representation()
            print(f"\nmjai协议格式:\n{mjai_repr}")

            # 绘制并显示结果
            annotated = detector.draw_detections()
            cv2.imshow('Mahjong Detection', annotated)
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
        print("按 'q' 退出")

        try:
            def callback(det):
                """实时检测回调"""
                state = det.extract_game_state()
                if state['total_tiles'] > 0:
                    # 显示手牌（Unicode符号）
                    tiles_str = ' '.join([
                        det.get_tile_unicode(t['name'])
                        for t in state['hand']
                    ])
                    print(f"\r手牌: {tiles_str} ({state['total_tiles']}张)", end='')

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
