"""
麻将检测器 - Mahjong Detector
基于YOLOv11识别麻将牌
"""

import json
from typing import Dict, List
from collections import Counter

# 兼容的导入方式
try:
    from core.vision_engine import VisionEngine
    from core.game_detector import GameDetector, GameType
except ImportError:
    from ..core.vision_engine import VisionEngine
    from ..core.game_detector import GameDetector, GameType


class MahjongDetector(VisionEngine):
    """麻将检测器"""

    # 麻将牌类型分类
    TILE_CATEGORIES = {
        'MAN': ['1m', '2m', '3m', '4m', '5m', '6m', '7m', '8m', '9m', '0m'],  # 万子
        'PIN': ['1p', '2p', '3p', '4p', '5p', '6p', '7p', '8p', '9p', '0p'],  # 筒子
        'SOU': ['1s', '2s', '3s', '4s', '5s', '6s', '7s', '8s', '9s', '0s'],  # 条子
        'HONOR': ['E', 'S', 'W', 'N', 'C', 'F', 'P']  # 字牌（东南西北中发白）
    }

    def __init__(self, model_path: str, confidence: float = 0.5):
        """
        初始化麻将检测器

        Args:
            model_path: YOLO模型路径
            confidence: 检测置信度阈值
        """
        super().__init__(model_path, confidence)
        self.hand_tiles = []
        self.discarded_tiles = []
        self.tile_counts = {}

    def extract_game_state(self) -> Dict:
        """
        从检测结果中提取麻将状态

        Returns:
            包含手牌、弃牌等信息的字典
        """
        self.hand_tiles = []

        for det in self.detections:
            tile = {
                'name': det['class_name'],
                'confidence': det['confidence'],
                'position': det['center'],
                'category': self._get_tile_category(det['class_name'])
            }
            self.hand_tiles.append(tile)

        # 统计牌的数量
        self.tile_counts = self._count_tiles(self.hand_tiles)

        # 分析可能的牌型
        possible_patterns = self._analyze_patterns(self.hand_tiles)

        return {
            'hand': self.hand_tiles,
            'tile_counts': self.tile_counts,
            'total_tiles': len(self.hand_tiles),
            'patterns': possible_patterns,
            'is_complete': self._check_complete_hand(self.hand_tiles)
        }

    def _get_tile_category(self, tile_name: str) -> str:
        """
        获取麻将牌的类别

        Args:
            tile_name: 牌名（如 '1m', '5p', 'E'）

        Returns:
            牌类别（MAN/PIN/SOU/HONOR）
        """
        for category, tiles in self.TILE_CATEGORIES.items():
            if tile_name in tiles:
                return category
        return 'UNKNOWN'

    def _count_tiles(self, tiles: List[Dict]) -> Dict:
        """
        统计各种牌的数量

        Args:
            tiles: 牌列表

        Returns:
            牌计数字典
        """
        tile_names = [tile['name'] for tile in tiles]
        return dict(Counter(tile_names))

    def _analyze_patterns(self, tiles: List[Dict]) -> List[str]:
        """
        分析可能的牌型组合（简化版本）

        Args:
            tiles: 牌列表

        Returns:
            可能的牌型列表
        """
        patterns = []

        # 检查刻子（三张相同的牌）
        for tile_name, count in self.tile_counts.items():
            if count >= 3:
                patterns.append(f"刻子: {tile_name}")

        # 检查对子（两张相同的牌）
        for tile_name, count in self.tile_counts.items():
            if count == 2:
                patterns.append(f"对子: {tile_name}")

        # 这里可以添加更复杂的顺子、杠等判断逻辑

        return patterns

    def _check_complete_hand(self, tiles: List[Dict]) -> bool:
        """
        检查是否为完整手牌（13或14张）

        Args:
            tiles: 牌列表

        Returns:
            是否为完整手牌
        """
        tile_count = len(tiles)
        return tile_count == 13 or tile_count == 14

    def get_game_representation(self) -> str:
        """
        获取麻将的JSON表示（遵循mjai协议）

        Returns:
            JSON格式的游戏状态
        """
        state = self.extract_game_state()

        # 构建符合mjai协议的格式
        mjai_format = {
            'type': 'hand_state',
            'hand': [tile['name'] for tile in self.hand_tiles],
            'tile_counts': self.tile_counts,
            'patterns': state['patterns']
        }

        return json.dumps(mjai_format, ensure_ascii=False, indent=2)

    def get_tile_unicode(self, tile_name: str) -> str:
        """
        获取麻将牌的Unicode符号（用于美化显示）

        Args:
            tile_name: 牌名

        Returns:
            Unicode字符
        """
        # 麻将Unicode映射表（示例）
        unicode_map = {
            '1m': '🀇', '2m': '🀈', '3m': '🀉', '4m': '🀊', '5m': '🀋',
            '6m': '🀌', '7m': '🀍', '8m': '🀎', '9m': '🀏',
            '1p': '🀙', '2p': '🀚', '3p': '🀛', '4p': '🀜', '5p': '🀝',
            '6p': '🀞', '7p': '🀟', '8p': '🀠', '9p': '🀡',
            '1s': '🀐', '2s': '🀑', '3s': '🀒', '4s': '🀓', '5s': '🀔',
            '6s': '🀕', '7s': '🀖', '8s': '🀗', '9s': '🀘',
            'E': '🀀', 'S': '🀁', 'W': '🀂', 'N': '🀃',
            'C': '🀄', 'F': '🀅', 'P': '🀆'
        }
        return unicode_map.get(tile_name, tile_name)


class MahjongGameDetector(GameDetector):
    """麻将游戏状态检测器"""

    def __init__(self):
        super().__init__(GameType.MAHJONG)

    def parse_visual_data(self, detections: List[Dict]) -> Dict:
        """解析麻将视觉数据"""
        tiles = []
        for det in detections:
            tiles.append({
                'tile': det['class_name'],
                'confidence': det['confidence']
            })

        self.current_state = {
            'hand': tiles,
            'count': len(tiles)
        }
        return self.current_state

    def validate_state(self, state: Dict) -> bool:
        """验证麻将状态"""
        # 检查牌数是否合法（每种牌最多4张）
        tile_counts = Counter([t['tile'] for t in state.get('hand', [])])
        return all(count <= 4 for count in tile_counts.values())

    def format_output(self, state: Dict) -> str:
        """格式化为JSON输出"""
        return json.dumps(state, ensure_ascii=False, indent=2)
