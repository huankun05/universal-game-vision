#!/usr/bin/env python3
"""
简单演示脚本 - 无需用户输入
展示如何使用三种游戏检测器
"""

import sys
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from detectors.poker_detector import PokerDetector
from detectors.mahjong_detector import MahjongDetector
from detectors.chess_detector import ChessDetector


def demo_poker():
    """演示扑克牌检测器"""
    print("\n" + "=" * 60)
    print("🃏 扑克牌检测器演示")
    print("=" * 60)

    model_path = Path(__file__).parent / 'models' / 'poker' / 'playingCards.pt'

    print(f"\n1. 加载模型: {model_path.name}")
    detector = PokerDetector(str(model_path), confidence=0.5)
    print("   ✓ 模型加载成功")

    print(f"\n2. 模型信息:")
    print(f"   - 模型类型: YOLOv8")
    print(f"   - 置信度阈值: {detector.confidence}")
    print(f"   - 识别类别数: 52张标准扑克牌")

    print(f"\n3. 支持的牌型:")
    for key, value in detector.POKER_HANDS.items():
        print(f"   - {key}: {value}")

    print(f"\n✓ 扑克牌检测器就绪！")
    print(f"  使用方法: python src/main.py poker -i your_image.jpg")


def demo_mahjong():
    """演示麻将检测器"""
    print("\n" + "=" * 60)
    print("🀄 麻将检测器演示")
    print("=" * 60)

    model_path = Path(__file__).parent / 'models' / 'mahjong' / 'yolo11s_best.pt'

    print(f"\n1. 加载模型: {model_path.name}")
    detector = MahjongDetector(str(model_path), confidence=0.5)
    print("   ✓ 模型加载成功")

    print(f"\n2. 模型信息:")
    print(f"   - 模型类型: YOLOv11")
    print(f"   - 置信度阈值: {detector.confidence}")
    print(f"   - 识别类别数: 38种麻将牌")

    print(f"\n3. 支持的牌类:")
    for category, tiles in detector.TILE_CATEGORIES.items():
        print(f"   - {category}: {len(tiles)}种牌")
        # 显示前5个示例
        examples = tiles[:5]
        symbols = [detector.get_tile_unicode(t) for t in examples]
        print(f"     示例: {' '.join(examples)}")
        print(f"     符号: {' '.join(symbols)}")

    print(f"\n✓ 麻将检测器就绪！")
    print(f"  使用方法: python src/main.py mahjong -i your_image.jpg")


def demo_chess():
    """演示象棋检测器"""
    print("\n" + "=" * 60)
    print("♟️ 国际象棋检测器演示")
    print("=" * 60)

    model_path = Path(__file__).parent / 'models' / 'chess' / 'chess-model-yolov8m.pt'

    print(f"\n1. 加载模型: {model_path.name}")
    detector = ChessDetector(str(model_path), confidence=0.5)
    print("   ✓ 模型加载成功")

    print(f"\n2. 模型信息:")
    print(f"   - 模型类型: YOLOv8 Medium")
    print(f"   - 置信度阈值: {detector.confidence}")
    print(f"   - 识别类别数: 12种棋子（6种x2色）")

    print(f"\n3. 支持的棋子:")
    print(f"   白方棋子:")
    for piece_name, fen_symbol in detector.PIECE_MAP.items():
        if 'white' in piece_name:
            print(f"   - {piece_name}: FEN={fen_symbol}")

    print(f"\n   黑方棋子:")
    for piece_name, fen_symbol in detector.PIECE_MAP.items():
        if 'black' in piece_name:
            print(f"   - {piece_name}: FEN={fen_symbol}")

    print(f"\n4. 输出格式: FEN (Forsyth-Edwards Notation)")
    print(f"   示例: rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR")

    print(f"\n✓ 象棋检测器就绪！")
    print(f"  使用方法: python src/main.py chess -i your_image.jpg")


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("通用棋牌视觉识别系统 - 演示")
    print("Universal Game Vision System - Demo")
    print("=" * 60)

    # 演示三种检测器
    demo_poker()
    demo_mahjong()
    demo_chess()

    # 总结
    print("\n" + "=" * 60)
    print("✅ 演示完成！所有检测器都已就绪")
    print("=" * 60)

    print("\n📖 使用指南:")
    print("  1. 查看帮助: python src/main.py -h")
    print("  2. 识别图像: python src/main.py poker -i test.jpg")
    print("  3. 实时检测: python src/main.py mahjong -v 0")
    print("  4. 测试导入: python test_import.py")

    print("\n📚 文档:")
    print("  - USAGE_GUIDE.md  - 详细使用指南")
    print("  - QUICKSTART.md   - 快速开始")
    print("  - README.md       - 完整文档")

    print("\n💡 提示:")
    print("  如果你有测试图片，可以立即使用命令行工具进行识别")
    print("  如果没有图片，可以使用摄像头实时检测（需要摄像头）")

    print("\n" + "=" * 60)


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
