"""
象棋检测器 - Chess Detector
基于YOLOv8识别国际象棋棋盘和棋子，输出FEN格式
"""

import json
import numpy as np
from typing import Dict, List, Tuple

# 兼容的导入方式
try:
    from core.vision_engine import VisionEngine
    from core.game_detector import GameDetector, GameType
except ImportError:
    from ..core.vision_engine import VisionEngine
    from ..core.game_detector import GameDetector, GameType


class ChessDetector(VisionEngine):
    """国际象棋检测器"""

    # 棋子映射（YOLO类名 -> FEN符号）
    PIECE_MAP = {
        'white-king': 'K', 'white-queen': 'Q', 'white-rook': 'R',
        'white-bishop': 'B', 'white-knight': 'N', 'white-pawn': 'P',
        'black-king': 'k', 'black-queen': 'q', 'black-rook': 'r',
        'black-bishop': 'b', 'black-knight': 'n', 'black-pawn': 'p'
    }

    def __init__(self, model_path: str, confidence: float = 0.5):
        """
        初始化象棋检测器

        Args:
            model_path: YOLO模型路径
            confidence: 检测置信度阈值
        """
        super().__init__(model_path, confidence)
        self.board_state = [['' for _ in range(8)] for _ in range(8)]
        self.board_corners = None

    def extract_game_state(self) -> Dict:
        """
        从检测结果中提取象棋局面

        Returns:
            包含棋盘状态、FEN等信息的字典
        """
        pieces = []

        for det in self.detections:
            piece = {
                'type': det['class_name'],
                'fen_symbol': self.PIECE_MAP.get(det['class_name'], '?'),
                'confidence': det['confidence'],
                'position': det['center'],
                'bbox': det['bbox']
            }
            pieces.append(piece)

        # 如果检测到了棋盘，将棋子映射到棋盘格子
        if self.board_corners:
            board_state = self._map_pieces_to_board(pieces)
        else:
            board_state = self._estimate_board_from_pieces(pieces)

        return {
            'pieces': pieces,
            'board': board_state,
            'piece_count': len(pieces),
            'fen': self._board_to_fen(board_state)
        }

    def _map_pieces_to_board(self, pieces: List[Dict]) -> List[List[str]]:
        """
        将棋子映射到8x8棋盘格子

        Args:
            pieces: 检测到的棋子列表

        Returns:
            8x8棋盘状态
        """
        board = [['' for _ in range(8)] for _ in range(8)]

        # 这里需要实现透视变换和坐标映射
        # 参考Dynamic-Chess-Board-Piece-Extraction项目
        # 简化版本：按位置估算
        for piece in pieces:
            row, col = self._estimate_square(piece['position'])
            if 0 <= row < 8 and 0 <= col < 8:
                board[row][col] = piece['fen_symbol']

        return board

    def _estimate_board_from_pieces(self, pieces: List[Dict]) -> List[List[str]]:
        """
        从棋子位置估算棋盘状态（无棋盘检测时）

        Args:
            pieces: 检测到的棋子列表

        Returns:
            8x8棋盘状态
        """
        if not pieces:
            return [['' for _ in range(8)] for _ in range(8)]

        # 简化实现：按棋子位置排序分组
        board = [['' for _ in range(8)] for _ in range(8)]

        # 提取所有棋子的中心坐标
        positions = [p['position'] for p in pieces]

        # 计算棋盘边界
        x_coords = [p[0] for p in positions]
        y_coords = [p[1] for p in positions]

        if not x_coords or not y_coords:
            return board

        min_x, max_x = min(x_coords), max(x_coords)
        min_y, max_y = min(y_coords), max(y_coords)

        # 计算每个格子的大小
        square_width = (max_x - min_x) / 7 if len(x_coords) > 1 else 50
        square_height = (max_y - min_y) / 7 if len(y_coords) > 1 else 50

        # 将棋子分配到格子
        for piece in pieces:
            x, y = piece['position']
            col = int((x - min_x) / square_width) if square_width > 0 else 0
            row = int((y - min_y) / square_height) if square_height > 0 else 0

            col = max(0, min(7, col))
            row = max(0, min(7, row))

            board[row][col] = piece['fen_symbol']

        return board

    def _estimate_square(self, position: Tuple[float, float]) -> Tuple[int, int]:
        """
        估算棋子所在的棋盘格子

        Args:
            position: (x, y) 坐标

        Returns:
            (row, col) 格子索引
        """
        # 简化实现，实际需要根据棋盘角点进行透视变换
        # 这里假设已知棋盘大小
        x, y = position
        col = int(x // 100) % 8  # 假设每格100像素
        row = int(y // 100) % 8
        return (row, col)

    def _board_to_fen(self, board: List[List[str]]) -> str:
        """
        将棋盘状态转换为FEN格式

        Args:
            board: 8x8棋盘状态

        Returns:
            FEN格式字符串
        """
        fen_rows = []

        for row in board:
            fen_row = ""
            empty_count = 0

            for square in row:
                if square == '':
                    empty_count += 1
                else:
                    if empty_count > 0:
                        fen_row += str(empty_count)
                        empty_count = 0
                    fen_row += square

            if empty_count > 0:
                fen_row += str(empty_count)

            fen_rows.append(fen_row)

        # FEN格式：棋盘状态 + 轮到谁 + 王车易位权限 + 吃过路兵 + 半回合计数 + 回合数
        # 简化版本只返回棋盘状态
        fen = '/'.join(fen_rows)
        return f"{fen} w KQkq - 0 1"  # 默认白方先行

    def get_game_representation(self) -> str:
        """
        获取象棋的FEN表示

        Returns:
            FEN格式字符串
        """
        state = self.extract_game_state()
        return state['fen']

    def print_board(self) -> str:
        """
        打印棋盘（用于调试）

        Returns:
            棋盘的文字表示
        """
        state = self.extract_game_state()
        board = state['board']

        output = "\n  a b c d e f g h\n"
        for i, row in enumerate(board):
            output += f"{8-i} "
            for square in row:
                output += f"{square if square else '.'} "
            output += f"{8-i}\n"
        output += "  a b c d e f g h\n"

        return output


class ChessGameDetector(GameDetector):
    """象棋游戏状态检测器"""

    def __init__(self):
        super().__init__(GameType.CHESS)

    def parse_visual_data(self, detections: List[Dict]) -> Dict:
        """解析象棋视觉数据"""
        pieces = []
        for det in detections:
            pieces.append({
                'piece': det['class_name'],
                'confidence': det['confidence'],
                'position': det['center']
            })

        self.current_state = {
            'pieces': pieces,
            'count': len(pieces)
        }
        return self.current_state

    def validate_state(self, state: Dict) -> bool:
        """验证象棋状态"""
        # 检查是否有两个王
        pieces = [p['piece'] for p in state.get('pieces', [])]
        has_white_king = any('white-king' in p for p in pieces)
        has_black_king = any('black-king' in p for p in pieces)
        return has_white_king and has_black_king

    def format_output(self, state: Dict) -> str:
        """格式化为FEN输出"""
        # 这里应该调用ChessDetector的_board_to_fen方法
        # 简化版本返回JSON
        return json.dumps(state, ensure_ascii=False, indent=2)
