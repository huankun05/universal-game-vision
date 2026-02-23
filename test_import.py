#!/usr/bin/env python3
"""
快速导入测试
验证所有模块是否可以正常导入
"""

import sys
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

print("=" * 60)
print("测试模块导入")
print("=" * 60)

# 测试核心模块
print("\n1. 测试核心模块...")
try:
    from core.vision_engine import VisionEngine
    print("  ✓ VisionEngine 导入成功")
except Exception as e:
    print(f"  ✗ VisionEngine 导入失败: {e}")

try:
    from core.game_detector import GameDetector, IGameAgent, GameType
    print("  ✓ GameDetector 导入成功")
except Exception as e:
    print(f"  ✗ GameDetector 导入失败: {e}")

# 测试检测器
print("\n2. 测试游戏检测器...")
try:
    from detectors.poker_detector import PokerDetector
    print("  ✓ PokerDetector 导入成功")
except Exception as e:
    print(f"  ✗ PokerDetector 导入失败: {e}")

try:
    from detectors.mahjong_detector import MahjongDetector
    print("  ✓ MahjongDetector 导入成功")
except Exception as e:
    print(f"  ✗ MahjongDetector 导入失败: {e}")

try:
    from detectors.chess_detector import ChessDetector
    print("  ✓ ChessDetector 导入成功")
except Exception as e:
    print(f"  ✗ ChessDetector 导入失败: {e}")

# 测试工具类
print("\n3. 测试工具类...")
try:
    from utils.image_processing import ImageProcessor
    print("  ✓ ImageProcessor 导入成功")
except Exception as e:
    print(f"  ✗ ImageProcessor 导入失败: {e}")

try:
    from utils.perspective_transform import PerspectiveTransform
    print("  ✓ PerspectiveTransform 导入成功")
except Exception as e:
    print(f"  ✗ PerspectiveTransform 导入失败: {e}")

# 测试实例化
print("\n4. 测试实例化检测器...")
try:
    model_path = Path(__file__).parent / 'models' / 'poker' / 'playingCards.pt'
    if model_path.exists():
        detector = PokerDetector(str(model_path), confidence=0.5)
        print(f"  ✓ PokerDetector 实例化成功")
        print(f"  ✓ 模型已加载: {model_path.name}")
    else:
        print(f"  ⚠ 模型文件不存在: {model_path}")
except Exception as e:
    print(f"  ✗ PokerDetector 实例化失败: {e}")

print("\n" + "=" * 60)
print("✓ 所有导入测试完成！")
print("=" * 60)
print("\n可以开始使用了:")
print("  python src/main.py poker -h")
print("  python examples/example_poker.py")
