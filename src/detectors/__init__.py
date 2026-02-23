"""
游戏检测器实现模块
"""

# 兼容的导入方式
try:
    from poker_detector import PokerDetector
    from mahjong_detector import MahjongDetector
    from chess_detector import ChessDetector
except ImportError:
    from .poker_detector import PokerDetector
    from .mahjong_detector import MahjongDetector
    from .chess_detector import ChessDetector

__all__ = ['PokerDetector', 'MahjongDetector', 'ChessDetector']
