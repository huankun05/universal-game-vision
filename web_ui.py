#!/usr/bin/env python3
"""
可视化Web界面 - 使用Gradio
展示扑克、麻将、象棋的识别结果
"""

import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

import gradio as gr
from detectors.poker_detector import PokerDetector
from detectors.mahjong_detector import MahjongDetector
from detectors.chess_detector import ChessDetector


class GameVisionUI:
    """游戏视觉识别Web界面"""

    def __init__(self):
        """初始化检测器"""
        self.root = Path(__file__).parent

        # 加载模型
        print("正在加载模型...")
        self.poker_detector = PokerDetector(
            str(self.root / 'models' / 'poker' / 'playingCards.pt'),
            confidence=0.5
        )
        self.mahjong_detector = MahjongDetector(
            str(self.root / 'models' / 'mahjong' / 'yolo11s_best.pt'),
            confidence=0.5
        )
        self.chess_detector = ChessDetector(
            str(self.root / 'models' / 'chess' / 'chess-model-yolov8m.pt'),
            confidence=0.5
        )
        print("✓ 模型加载完成！")

    def detect_poker(self, image, confidence):
        """检测扑克牌"""
        if image is None:
            return None, "请上传图片", ""

        # 设置置信度
        self.poker_detector.confidence = confidence

        # 转换PIL图像为OpenCV格式
        img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # 加载并检测
        self.poker_detector.load_frame(img_cv)
        detections = self.poker_detector.detect()

        # 提取游戏状态
        state = self.poker_detector.extract_game_state()

        # 绘制检测结果
        annotated = self.poker_detector.draw_detections()
        annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

        # 生成结果文本
        result_text = self._format_poker_results(state)

        # JSON表示
        json_repr = self.poker_detector.get_game_representation()

        return Image.fromarray(annotated_rgb), result_text, json_repr

    def detect_mahjong(self, image, confidence):
        """检测麻将"""
        if image is None:
            return None, "请上传图片", ""

        # 设置置信度
        self.mahjong_detector.confidence = confidence

        # 转换图像
        img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # 检测
        self.mahjong_detector.load_frame(img_cv)
        detections = self.mahjong_detector.detect()

        # 提取状态
        state = self.mahjong_detector.extract_game_state()

        # 绘制结果
        annotated = self.mahjong_detector.draw_detections()
        annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

        # 生成结果
        result_text = self._format_mahjong_results(state)
        json_repr = self.mahjong_detector.get_game_representation()

        return Image.fromarray(annotated_rgb), result_text, json_repr

    def detect_chess(self, image, confidence):
        """检测象棋"""
        if image is None:
            return None, "请上传图片", ""

        # 设置置信度
        self.chess_detector.confidence = confidence

        # 转换图像
        img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # 检测
        self.chess_detector.load_frame(img_cv)
        detections = self.chess_detector.detect()

        # 提取状态
        state = self.chess_detector.extract_game_state()

        # 绘制结果
        annotated = self.chess_detector.draw_detections()
        annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

        # 生成结果
        result_text = self._format_chess_results(state)
        fen = self.chess_detector.get_game_representation()

        return Image.fromarray(annotated_rgb), result_text, fen

    def _format_poker_results(self, state):
        """格式化扑克牌结果"""
        text = f"## 🃏 扑克牌检测结果\n\n"
        text += f"**检测到的牌数**: {state['card_count']} 张\n\n"

        if state['card_count'] > 0:
            text += f"**牌型**: {state['hand_type']}\n\n"
            text += "### 检测到的牌:\n\n"

            # 按花色分组
            hearts = []
            diamonds = []
            clubs = []
            spades = []

            for card in state['cards']:
                name = card['name']
                conf = card['confidence']
                card_info = f"{name} ({conf:.2f})"

                if 'h' in name.lower():
                    hearts.append(card_info)
                elif 'd' in name.lower():
                    diamonds.append(card_info)
                elif 'c' in name.lower():
                    clubs.append(card_info)
                elif 's' in name.lower():
                    spades.append(card_info)

            if hearts:
                text += f"**红桃 ♥**: {', '.join(hearts)}\n\n"
            if diamonds:
                text += f"**方块 ♦**: {', '.join(diamonds)}\n\n"
            if clubs:
                text += f"**梅花 ♣**: {', '.join(clubs)}\n\n"
            if spades:
                text += f"**黑桃 ♠**: {', '.join(spades)}\n\n"
        else:
            text += "*未检测到扑克牌*\n"

        return text

    def _format_mahjong_results(self, state):
        """格式化麻将结果"""
        text = f"## 🀄 麻将检测结果\n\n"
        text += f"**检测到的牌数**: {state['total_tiles']} 张\n\n"

        if state['total_tiles'] > 0:
            text += f"**完整手牌**: {'是' if state['is_complete'] else '否'}\n\n"

            # 显示手牌（带Unicode）
            text += "### 手牌:\n\n"
            hand_str = ""
            for tile in state['hand']:
                symbol = self.mahjong_detector.get_tile_unicode(tile['name'])
                hand_str += f"{symbol} "
            text += f"{hand_str}\n\n"

            # 按类别分组
            text += "### 按类别:\n\n"
            categories = {}
            for tile in state['hand']:
                cat = tile['category']
                if cat not in categories:
                    categories[cat] = []
                symbol = self.mahjong_detector.get_tile_unicode(tile['name'])
                categories[cat].append(f"{tile['name']}{symbol}")

            category_names = {
                'MAN': '万子',
                'PIN': '筒子',
                'SOU': '条子',
                'HONOR': '字牌'
            }

            for cat, tiles in categories.items():
                cat_name = category_names.get(cat, cat)
                text += f"**{cat_name}**: {' '.join(tiles)}\n\n"

            # 显示牌型
            if state['patterns']:
                text += "### 牌型分析:\n\n"
                for pattern in state['patterns']:
                    text += f"- {pattern}\n"
                text += "\n"

            # 统计
            text += "### 牌统计:\n\n"
            for tile_name, count in state['tile_counts'].items():
                symbol = self.mahjong_detector.get_tile_unicode(tile_name)
                text += f"- {tile_name} {symbol}: {count}张\n"
        else:
            text += "*未检测到麻将牌*\n"

        return text

    def _format_chess_results(self, state):
        """格式化象棋结果"""
        text = f"## ♟️ 象棋检测结果\n\n"
        text += f"**检测到的棋子数**: {state['piece_count']} 个\n\n"

        if state['piece_count'] > 0:
            # 分白方和黑方
            white_pieces = []
            black_pieces = []

            for piece in state['pieces']:
                piece_info = f"{piece['type']} (FEN: {piece['fen_symbol']}, {piece['confidence']:.2f})"
                if 'white' in piece['type']:
                    white_pieces.append(piece_info)
                else:
                    black_pieces.append(piece_info)

            if white_pieces:
                text += f"### 白方棋子 ({len(white_pieces)}个):\n\n"
                for p in white_pieces:
                    text += f"- {p}\n"
                text += "\n"

            if black_pieces:
                text += f"### 黑方棋子 ({len(black_pieces)}个):\n\n"
                for p in black_pieces:
                    text += f"- {p}\n"
                text += "\n"

            # 显示棋盘
            text += "### 棋盘状态:\n\n"
            text += "```\n"
            text += self.chess_detector.print_board()
            text += "```\n"
        else:
            text += "*未检测到棋子*\n"

        return text

    def create_interface(self):
        """创建Gradio界面"""

        with gr.Blocks(title="棋牌视觉识别系统") as demo:
            gr.Markdown(
                """
                # 🎮 通用棋牌视觉识别系统
                ## Universal Game Vision System

                上传图片或使用摄像头，自动识别扑克牌、麻将、象棋
                """
            )

            with gr.Tabs():
                # 扑克牌标签页
                with gr.Tab("🃏 扑克牌"):
                    with gr.Row():
                        with gr.Column():
                            poker_input = gr.Image(
                                label="上传扑克牌图片",
                                type="pil",
                                sources=["upload", "webcam"]
                            )
                            poker_confidence = gr.Slider(
                                minimum=0.1,
                                maximum=1.0,
                                value=0.5,
                                step=0.05,
                                label="置信度阈值"
                            )
                            poker_btn = gr.Button("🔍 开始识别", variant="primary")

                        with gr.Column():
                            poker_output_img = gr.Image(label="检测结果")

                    with gr.Row():
                        with gr.Column():
                            poker_output_text = gr.Markdown(label="识别详情")
                        with gr.Column():
                            poker_output_json = gr.Code(
                                label="JSON格式",
                                language="json",
                                lines=10
                            )

                    poker_btn.click(
                        fn=self.detect_poker,
                        inputs=[poker_input, poker_confidence],
                        outputs=[poker_output_img, poker_output_text, poker_output_json]
                    )

                # 麻将标签页
                with gr.Tab("🀄 麻将"):
                    with gr.Row():
                        with gr.Column():
                            mahjong_input = gr.Image(
                                label="上传麻将图片",
                                type="pil",
                                sources=["upload", "webcam"]
                            )
                            mahjong_confidence = gr.Slider(
                                minimum=0.1,
                                maximum=1.0,
                                value=0.5,
                                step=0.05,
                                label="置信度阈值"
                            )
                            mahjong_btn = gr.Button("🔍 开始识别", variant="primary")

                        with gr.Column():
                            mahjong_output_img = gr.Image(label="检测结果")

                    with gr.Row():
                        with gr.Column():
                            mahjong_output_text = gr.Markdown(label="识别详情")
                        with gr.Column():
                            mahjong_output_json = gr.Code(
                                label="mjai格式",
                                language="json",
                                lines=10
                            )

                    mahjong_btn.click(
                        fn=self.detect_mahjong,
                        inputs=[mahjong_input, mahjong_confidence],
                        outputs=[mahjong_output_img, mahjong_output_text, mahjong_output_json]
                    )

                # 象棋标签页
                with gr.Tab("♟️ 象棋"):
                    with gr.Row():
                        with gr.Column():
                            chess_input = gr.Image(
                                label="上传象棋图片",
                                type="pil",
                                sources=["upload", "webcam"]
                            )
                            chess_confidence = gr.Slider(
                                minimum=0.1,
                                maximum=1.0,
                                value=0.5,
                                step=0.05,
                                label="置信度阈值"
                            )
                            chess_btn = gr.Button("🔍 开始识别", variant="primary")

                        with gr.Column():
                            chess_output_img = gr.Image(label="检测结果")

                    with gr.Row():
                        with gr.Column():
                            chess_output_text = gr.Markdown(label="识别详情")
                        with gr.Column():
                            chess_output_fen = gr.Textbox(
                                label="FEN格式",
                                lines=3,
                                max_lines=5
                            )

                    chess_btn.click(
                        fn=self.detect_chess,
                        inputs=[chess_input, chess_confidence],
                        outputs=[chess_output_img, chess_output_text, chess_output_fen]
                    )

            # 底部信息
            gr.Markdown(
                """
                ---
                ### 💡 使用提示

                1. **上传图片**: 点击上传区域选择图片
                2. **使用摄像头**: 点击摄像头图标实时拍照
                3. **调整置信度**: 滑动滑块调整检测灵敏度
                4. **开始识别**: 点击识别按钮查看结果

                ### 📊 输出说明

                - **检测结果图**: 标注了检测框和类别的图像
                - **识别详情**: 检测到的对象列表和统计信息
                - **标准格式**: JSON/FEN/mjai格式的游戏状态

                ### 🔧 支持的功能

                - 🃏 扑克牌: 52张标准牌 + 牌型判断
                - 🀄 麻将: 38种牌 + Unicode显示 + 牌型分析
                - ♟️ 象棋: 12种棋子 + FEN格式 + 棋盘可视化
                """
            )

        return demo


def main():
    """主函数"""
    print("=" * 60)
    print("启动 Universal Game Vision Web UI")
    print("=" * 60)

    # 创建界面
    ui = GameVisionUI()
    demo = ui.create_interface()

    # 启动服务器
    print("\n✓ 界面创建成功！")
    print("\n正在启动Web服务器...")
    print("=" * 60)

    demo.launch(
        server_name="0.0.0.0",  # 允许外部访问
        server_port=7860,       # 端口
        share=False,            # 是否创建公网链接
        inbrowser=True,         # 自动打开浏览器
        show_error=True         # 显示错误信息
    )


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n服务器已停止")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
