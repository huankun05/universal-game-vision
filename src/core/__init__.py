"""
Universal Game Vision - 核心模块
通用棋牌游戏视觉识别系统
"""

# 兼容的导入方式
try:
    from vision_engine import VisionEngine
    from game_detector import GameDetector
except ImportError:
    from .vision_engine import VisionEngine
    from .game_detector import GameDetector

__all__ = ['VisionEngine', 'GameDetector']
