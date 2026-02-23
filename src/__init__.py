"""
Universal Game Vision System
通用棋牌视觉识别系统

一个基于深度学习的多游戏视觉识别框架
支持扑克、麻将、象棋等棋牌游戏的实时识别与分析
"""

__version__ = '0.1.0'
__author__ = 'Universal Game Vision Team'

from .core.vision_engine import VisionEngine
from .core.game_detector import GameDetector, GameType, IGameAgent
from .detectors.poker_detector import PokerDetector
from .detectors.mahjong_detector import MahjongDetector
from .detectors.chess_detector import ChessDetector

__all__ = [
    'VisionEngine',
    'GameDetector',
    'GameType',
    'IGameAgent',
    'PokerDetector',
    'MahjongDetector',
    'ChessDetector',
]
