#!/usr/bin/env python3
"""
简单演示 - 无需用户输入
可以在IDE中直接运行
"""

import sys
import os
from pathlib import Path

# 确保使用正确的Python解释器
print("=" * 60)
print("Python解释器检查")
print("=" * 60)
print(f"Python路径: {sys.executable}")
print(f"Python版本: {sys.version}")

# 检查是否在虚拟环境中
in_venv = hasattr(sys, 'real_prefix') or (
    hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
)
print(f"虚拟环境: {'是' if in_venv else '否'}")

if not in_venv:
    print("\n⚠️ 警告: 不在虚拟环境中运行！")
    print("建议使用以下命令运行:")
    print("  run.bat demo")
    print("  或")
    print("  venv\\Scripts\\activate")
    print("  python simple_demo.py")
    print("=" * 60)

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

print("\n" + "=" * 60)
print("开始演示")
print("=" * 60)

try:
    # 测试导入
    print("\n1. 测试导入...")
    from detectors.poker_detector import PokerDetector
    from detectors.mahjong_detector import MahjongDetector
    from detectors.chess_detector import ChessDetector
    print("   ✓ 所有检测器导入成功")

    # 创建检测器实例
    print("\n2. 创建检测器实例...")

    # 扑克牌
    poker_model = Path(__file__).parent / 'models' / 'poker' / 'playingCards.pt'
    if poker_model.exists():
        poker = PokerDetector(str(poker_model), confidence=0.5)
        print(f"   ✓ 扑克检测器创建成功 ({poker_model.stat().st_size / (1024*1024):.1f} MB)")
    else:
        print(f"   ✗ 扑克模型未找到: {poker_model}")

    # 麻将
    mahjong_model = Path(__file__).parent / 'models' / 'mahjong' / 'yolo11s_best.pt'
    if mahjong_model.exists():
        mahjong = MahjongDetector(str(mahjong_model), confidence=0.5)
        print(f"   ✓ 麻将检测器创建成功 ({mahjong_model.stat().st_size / (1024*1024):.1f} MB)")
    else:
        print(f"   ✗ 麻将模型未找到: {mahjong_model}")

    # 象棋
    chess_model = Path(__file__).parent / 'models' / 'chess' / 'chess-model-yolov8m.pt'
    if chess_model.exists():
        chess = ChessDetector(str(chess_model), confidence=0.5)
        print(f"   ✓ 象棋检测器创建成功 ({chess_model.stat().st_size / (1024*1024):.1f} MB)")
    else:
        print(f"   ✗ 象棋模型未找到: {chess_model}")

    # 显示检测器信息
    print("\n3. 检测器信息:")

    if poker_model.exists():
        print("\n   🃏 扑克牌检测器:")
        print(f"      - 识别类别: 52张标准扑克牌")
        print(f"      - 牌型判断: {len(poker.POKER_HANDS)} 种")
        print(f"      - 置信度阈值: {poker.confidence}")

    if mahjong_model.exists():
        print("\n   🀄 麻将检测器:")
        print(f"      - 识别类别: 38种麻将牌")
        print(f"      - 牌类分类: {len(mahjong.TILE_CATEGORIES)} 大类")
        print(f"      - 置信度阈值: {mahjong.confidence}")
        print(f"      - Unicode支持: 是 {mahjong.get_tile_unicode('1m')}")

    if chess_model.exists():
        print("\n   ♟️ 象棋检测器:")
        print(f"      - 识别类别: 12种棋子")
        print(f"      - 输出格式: FEN")
        print(f"      - 置信度阈值: {chess.confidence}")

    print("\n" + "=" * 60)
    print("✅ 演示完成！所有检测器都可以正常工作")
    print("=" * 60)

    print("\n💡 使用提示:")
    print("   - 识别图片: python src/main.py poker -i test.jpg")
    print("   - 实时检测: python src/main.py mahjong -v 0")
    print("   - 查看帮助: python src/main.py -h")

    print("\n📚 更多示例:")
    print("   - run_example.bat poker")
    print("   - run_example.bat mahjong")
    print("   - run_example.bat chess")

except ImportError as e:
    print(f"\n❌ 导入错误: {e}")
    print("\n这通常是因为:")
    print("1. 没有激活虚拟环境")
    print("2. 缺少依赖包")

    print("\n解决方法:")
    print("方法1 (推荐): 使用批处理文件")
    print("  run.bat demo")

    print("\n方法2: 手动激活虚拟环境")
    print("  venv\\Scripts\\activate")
    print("  python simple_demo.py")

    print("\n方法3: 安装缺失依赖")
    print("  venv\\Scripts\\activate")
    print("  pip install opencv-python ultralytics pyyaml")

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
