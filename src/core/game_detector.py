"""
游戏检测器基类 - Game Detector
定义通用游戏检测接口
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any
from enum import Enum


class GameType(Enum):
    """游戏类型枚举"""
    POKER = "poker"
    MAHJONG = "mahjong"
    CHESS = "chess"
    GO = "go"
    UNKNOWN = "unknown"


class IGameAgent(ABC):
    """
    通用游戏代理接口
    按照构想.md中的抽象层设计
    """

    @abstractmethod
    def init_game(self, config: Dict[str, Any]) -> None:
        """
        初始化游戏状态

        Args:
            config: 游戏配置参数
        """
        pass

    @abstractmethod
    def update_state_from_vision(self, visual_elements: List[Dict]) -> bool:
        """
        从视觉识别结果更新游戏状态

        Args:
            visual_elements: 视觉识别到的元素列表

        Returns:
            更新是否成功
        """
        pass

    @abstractmethod
    def get_legal_moves(self) -> List[str]:
        """
        获取当前状态下的所有合法动作

        Returns:
            合法动作列表
        """
        pass

    @abstractmethod
    def get_best_move(self) -> Dict[str, Any]:
        """
        获取最佳决策（需要接入AI引擎）

        Returns:
            包含以下字段的字典:
            - best_move: 最佳走法
            - win_rate: 胜率（如果适用）
            - explanation: 教学解释
        """
        pass

    @abstractmethod
    def get_game_type(self) -> GameType:
        """
        获取游戏类型

        Returns:
            游戏类型枚举
        """
        pass


class GameDetector(ABC):
    """
    游戏检测器抽象基类
    每种游戏需要实现自己的检测器
    """

    def __init__(self, game_type: GameType):
        """
        初始化游戏检测器

        Args:
            game_type: 游戏类型
        """
        self.game_type = game_type
        self.current_state = {}

    @abstractmethod
    def parse_visual_data(self, detections: List[Dict]) -> Dict:
        """
        解析视觉检测数据，转换为游戏状态

        Args:
            detections: YOLO检测结果列表

        Returns:
            解析后的游戏状态
        """
        pass

    @abstractmethod
    def validate_state(self, state: Dict) -> bool:
        """
        验证游戏状态是否合法

        Args:
            state: 游戏状态

        Returns:
            状态是否合法
        """
        pass

    @abstractmethod
    def format_output(self, state: Dict) -> str:
        """
        将游戏状态格式化为标准表示
        - 象棋: FEN格式
        - 围棋: SGF格式
        - 麻将/扑克: JSON格式

        Args:
            state: 游戏状态

        Returns:
            标准格式字符串
        """
        pass

    def get_state_summary(self) -> str:
        """
        获取当前状态摘要（用于调试和显示）

        Returns:
            状态摘要字符串
        """
        return f"[{self.game_type.value}] State: {self.current_state}"
