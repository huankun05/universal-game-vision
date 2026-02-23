"""
扑克牌检测器 - Poker Detector
基于YOLOv8识别扑克牌并判断牌型
"""

import json
from typing import Dict, List

# 兼容的导入方式
try:
    from core.vision_engine import VisionEngine
    from core.game_detector import GameDetector, GameType
except ImportError:
    from ..core.vision_engine import VisionEngine
    from ..core.game_detector import GameDetector, GameType


class PokerDetector(VisionEngine):
    """扑克牌检测器"""

    # 扑克牌型常量
    POKER_HANDS = {
        'ROYAL_FLUSH': '皇家同花顺',
        'STRAIGHT_FLUSH': '同花顺',
        'FOUR_OF_A_KIND': '四条',
        'FULL_HOUSE': '葫芦',
        'FLUSH': '同花',
        'STRAIGHT': '顺子',
        'THREE_OF_A_KIND': '三条',
        'TWO_PAIR': '两对',
        'ONE_PAIR': '一对',
        'HIGH_CARD': '高牌'
    }

    def __init__(self, model_path: str, confidence: float = 0.5):
        """
        初始化扑克牌检测器

        Args:
            model_path: YOLO模型路径
            confidence: 检测置信度阈值
        """
        super().__init__(model_path, confidence)
        self.detected_cards = []
        self.hand_type = None

    def detect(self):
        """
        执行检测并自动去重

        重写父类方法，在检测后立即对结果进行去重
        """
        # 调用父类的detect方法
        detections = super().detect()

        # 立即对检测结果进行去重（直接修改self.detections）
        self.detections = self._remove_duplicate_detections(self.detections)

        return self.detections

    def _remove_duplicate_detections(self, detections: List[Dict]) -> List[Dict]:
        """
        直接对YOLO检测结果进行去重

        Args:
            detections: 原始检测结果列表

        Returns:
            去重后的检测结果列表
        """
        if len(detections) <= 1:
            return detections

        # 转换为带bbox的格式供去重算法使用
        cards_with_bbox = []
        for det in detections:
            cards_with_bbox.append({
                'name': det['class_name'],
                'confidence': det['confidence'],
                'position': det['center'],
                'bbox': det['bbox']
            })

        # 使用智能去重算法
        deduped_cards = self._remove_duplicate_cards(cards_with_bbox)

        # 转换回检测结果格式
        deduped_detections = []
        for card in deduped_cards:
            # 从原始detections中找到对应的完整检测结果
            for det in detections:
                if (det['class_name'] == card['name'] and
                    det['confidence'] == card['confidence'] and
                    det['center'] == card['position']):
                    deduped_detections.append(det)
                    break

        return deduped_detections

    def extract_game_state(self) -> Dict:
        """
        从检测结果中提取扑克牌状态

        Returns:
            包含检测到的牌和牌型的字典
        """
        self.detected_cards = []

        for det in self.detections:
            card = {
                'name': det['class_name'],
                'confidence': det['confidence'],
                'position': det['center'],
                'bbox': det['bbox']  # 保存边界框用于去重
            }
            self.detected_cards.append(card)

        # 去除重复检测（同一张牌的多个角标）
        self.detected_cards = self._remove_duplicate_cards(self.detected_cards)

        # 判断牌型（简化版本，完整版需要更复杂的逻辑）
        self.hand_type = self._evaluate_hand(self.detected_cards)

        return {
            'cards': self.detected_cards,
            'hand_type': self.hand_type,
            'card_count': len(self.detected_cards)
        }

    def _remove_duplicate_cards(self, cards: List[Dict]) -> List[Dict]:
        """
        去除重复的扑克牌检测（同一张牌的多个角标）

        扑克牌通常在左上角和右下角都有标识，YOLO可能识别为两个对象
        通过多种策略综合判断来合并重复检测：
        1. IoU（交并比）- 检测框重叠度
        2. 中心距离 - 考虑牌的大小动态调整阈值
        3. 水平对齐 - 上下角标X坐标应该接近
        4. 检测框大小相似性 - 同一张牌的角标大小应该相似

        Args:
            cards: 检测到的牌列表

        Returns:
            去重后的牌列表
        """
        if len(cards) <= 1:
            return cards

        import math

        # 计算两个框的IoU（交并比）
        def calculate_iou(box1, box2):
            x1_min, y1_min, x1_max, y1_max = box1
            x2_min, y2_min, x2_max, y2_max = box2

            # 计算交集
            inter_x_min = max(x1_min, x2_min)
            inter_y_min = max(y1_min, y2_min)
            inter_x_max = min(x1_max, x2_max)
            inter_y_max = min(y1_max, y2_max)

            if inter_x_max < inter_x_min or inter_y_max < inter_y_min:
                return 0.0

            inter_area = (inter_x_max - inter_x_min) * (inter_y_max - inter_y_min)

            # 计算并集
            box1_area = (x1_max - x1_min) * (y1_max - y1_min)
            box2_area = (x2_max - x2_min) * (y2_max - y2_min)
            union_area = box1_area + box2_area - inter_area

            return inter_area / union_area if union_area > 0 else 0.0

        # 计算两个中心点的距离
        def calculate_distance(pos1, pos2):
            return math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)

        # 计算检测框的宽度和高度
        def get_bbox_size(bbox):
            x_min, y_min, x_max, y_max = bbox
            width = x_max - x_min
            height = y_max - y_min
            return width, height

        # 判断两个检测是否属于同一张牌的不同角标
        def is_same_card_duplicate(card1, card2):
            """
            综合判断是否为同一张牌的重复检测

            判断依据：
            1. 必须是同名牌
            2. IoU > 阈值（检测框有重叠）
            3. 或者满足以下条件组合：
               - 中心距离在合理范围内（基于牌的大小）
               - X坐标接近（上下角标应该水平对齐）
               - 检测框大小相似
            """
            # 1. 必须是同名牌
            if card1['name'] != card2['name']:
                return False

            bbox1 = card1['bbox']
            bbox2 = card2['bbox']
            pos1 = card1['position']
            pos2 = card2['position']

            # 2. 计算IoU
            iou = calculate_iou(bbox1, bbox2)

            # 如果IoU > 0.3，说明检测框有明显重叠，很可能是同一张牌
            if iou > 0.3:
                return True

            # 3. 获取检测框大小
            width1, height1 = get_bbox_size(bbox1)
            width2, height2 = get_bbox_size(bbox2)

            # 平均大小（用于计算动态阈值）
            avg_width = (width1 + width2) / 2
            avg_height = (height1 + height2) / 2

            # 4. 计算中心距离
            distance = calculate_distance(pos1, pos2)

            # 5. 计算X坐标差异（水平对齐度）
            x_diff = abs(pos1[0] - pos2[0])

            # 6. 计算Y坐标差异（垂直距离）
            y_diff = abs(pos1[1] - pos2[1])

            # 7. 计算大小相似度
            width_ratio = min(width1, width2) / max(width1, width2) if max(width1, width2) > 0 else 0
            height_ratio = min(height1, height2) / max(height1, height2) if max(height1, height2) > 0 else 0

            # 策略A: 基于固定距离阈值（适用于近距离重复）
            if distance < 100:
                return True

            # 策略B: 基于动态阈值（考虑牌的大小）
            # 一张标准扑克牌的长宽比约为 1.53:1 (57mm × 87mm)
            # YOLO通常只检测到角标部分（很小），而非整张牌
            # 所以需要估算整张牌的大小

            # 估算整张牌的大小：
            # 假设检测框是角标（约占牌面积的1/10-1/8）
            # 整张牌的高度约为检测框高度的 5-8 倍
            estimated_card_height = avg_height * 6  # 估算整张牌的高度

            # 动态距离阈值：上下两个角标的距离应该小于整张牌的高度
            # 给予1.2倍的余量以适应不同角度和牌的变形
            dynamic_threshold = estimated_card_height * 1.2

            # 水平对齐阈值：X坐标差异应该很小（上下角标应该垂直对齐）
            x_align_threshold = avg_width * 0.6

            # 大小相似度阈值：宽高比都应该 > 0.6（角标大小应该相似）
            size_similar = width_ratio > 0.6 and height_ratio > 0.6

            # 综合判断
            if (distance < dynamic_threshold and
                x_diff < x_align_threshold and
                size_similar):
                return True

            # 策略C: 特殊情况 - 完全垂直对齐
            # 如果X坐标非常接近（几乎完全对齐），Y坐标相差在合理范围内
            # 即使总距离较大，也认为是同一张牌
            if (x_diff < avg_width * 0.4 and
                y_diff < estimated_card_height * 1.5 and
                size_similar):
                return True

            return False

        # 标记要保留的牌
        keep = [True] * len(cards)

        for i in range(len(cards)):
            if not keep[i]:
                continue

            for j in range(i + 1, len(cards)):
                if not keep[j]:
                    continue

                # 判断是否是同一张牌的重复检测
                if is_same_card_duplicate(cards[i], cards[j]):
                    # 保留置信度更高的那个
                    if cards[i]['confidence'] >= cards[j]['confidence']:
                        keep[j] = False
                    else:
                        keep[i] = False
                        break

        # 返回去重后的结果
        deduped = [cards[i] for i in range(len(cards)) if keep[i]]

        # 调试信息（可选）
        if len(deduped) < len(cards):
            removed_count = len(cards) - len(deduped)
            # print(f"[去重] 原始检测: {len(cards)}张, 去重后: {len(deduped)}张, 移除: {removed_count}张")

        return deduped

    def _evaluate_hand(self, cards: List[Dict]) -> str:
        """
        评估手牌类型（简化版本）

        Args:
            cards: 检测到的牌列表

        Returns:
            牌型名称
        """
        if len(cards) < 5:
            return "INCOMPLETE"

        # 这里需要实现完整的牌型判断逻辑
        # 参考poker-hand-detection项目的PokerHandFunction.py
        # 此处仅作示例
        return "HIGH_CARD"

    def get_game_representation(self) -> str:
        """
        获取扑克牌的JSON表示

        Returns:
            JSON格式的游戏状态
        """
        state = self.extract_game_state()
        return json.dumps(state, ensure_ascii=False, indent=2)

    @staticmethod
    def parse_card_name(card_name: str) -> tuple:
        """
        解析扑克牌名称，提取点数和花色

        Args:
            card_name: 牌名（如 "Ah", "Kd", "10s"）

        Returns:
            (点数, 花色) 元组
        """
        # 示例：Ah -> (A, h), Kd -> (K, d)
        if len(card_name) >= 2:
            suit = card_name[-1]  # 最后一个字符是花色
            rank = card_name[:-1]  # 前面是点数
            return (rank, suit)
        return (None, None)


class PokerGameDetector(GameDetector):
    """扑克游戏状态检测器"""

    def __init__(self):
        super().__init__(GameType.POKER)

    def parse_visual_data(self, detections: List[Dict]) -> Dict:
        """解析扑克牌视觉数据"""
        cards = []
        for det in detections:
            cards.append({
                'card': det['class_name'],
                'confidence': det['confidence']
            })

        self.current_state = {
            'cards': cards,
            'count': len(cards)
        }
        return self.current_state

    def validate_state(self, state: Dict) -> bool:
        """验证扑克牌状态"""
        # 检查是否有重复的牌
        cards = [c['card'] for c in state.get('cards', [])]
        return len(cards) == len(set(cards))

    def format_output(self, state: Dict) -> str:
        """格式化为JSON输出"""
        return json.dumps(state, ensure_ascii=False, indent=2)
