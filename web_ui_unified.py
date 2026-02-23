#!/usr/bin/env python3
"""
统一Web界面 - 支持图片上传、拍照和实时检测
Unified Web UI - Upload, Snapshot and Real-time Detection
"""

import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
import time

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

import gradio as gr
from detectors.poker_detector import PokerDetector
from detectors.mahjong_detector import MahjongDetector
from detectors.chess_detector import ChessDetector


class UnifiedGameVisionUI:
    """统一游戏视觉识别Web界面"""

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

        # 性能优化参数
        self.frame_skip = 0
        self.skip_frames = 2
        self.max_resolution = 640

        # 缓存上一次的结果
        self.last_poker_result = (None, "等待图像输入...", "", "")
        self.last_mahjong_result = (None, "等待图像输入...", "", "")
        self.last_chess_result = (None, "等待图像输入...", "", "")

    def resize_image(self, image):
        """调整图像大小以提高处理速度"""
        h, w = image.shape[:2]
        if max(h, w) <= self.max_resolution:
            return image

        scale = self.max_resolution / max(h, w)
        new_w = int(w * scale)
        new_h = int(h * scale)
        resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        return resized

    # ========== 扑克牌检测 ==========

    def detect_poker(self, image, confidence):
        """检测扑克牌（图片上传/拍照模式）"""
        if image is None:
            return None, "请上传图片或使用摄像头拍照", "", ""

        self.poker_detector.confidence = confidence

        # 转换图像格式
        if isinstance(image, np.ndarray):
            img_cv = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # 检测
        self.poker_detector.load_frame(img_cv)
        detections = self.poker_detector.detect()
        state = self.poker_detector.extract_game_state()

        # 绘制结果
        annotated = self.poker_detector.draw_detections()
        annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

        # 生成结果
        result_text = self._format_poker_results(state)
        json_repr = self.poker_detector.get_game_representation()

        return Image.fromarray(annotated_rgb), result_text, json_repr, ""

    def detect_poker_realtime(self, image, confidence):
        """实时检测扑克牌（摄像头流模式）"""
        if image is None:
            return None, "等待图像输入...", "", "FPS: 0"

        # 帧跳过优化
        self.frame_skip += 1
        if self.frame_skip <= self.skip_frames:
            return self.last_poker_result

        self.frame_skip = 0
        start_time = time.time()

        self.poker_detector.confidence = confidence

        # 转换并缩放图像
        if isinstance(image, np.ndarray):
            img_cv = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        img_cv = self.resize_image(img_cv)

        # 检测
        self.poker_detector.load_frame(img_cv)
        detections = self.poker_detector.detect()
        state = self.poker_detector.extract_game_state()

        # 绘制结果
        annotated = self.poker_detector.draw_detections()
        annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

        # 生成结果
        result_text = self._format_poker_results(state)
        json_repr = self.poker_detector.get_game_representation()

        # 计算FPS
        process_time = time.time() - start_time
        fps = 1.0 / process_time if process_time > 0 else 0
        fps_text = f"FPS: {fps:.1f} | 处理时间: {process_time*1000:.0f}ms | 跳帧: {self.skip_frames}"

        # 缓存结果
        self.last_poker_result = (annotated_rgb, result_text, json_repr, fps_text)

        return annotated_rgb, result_text, json_repr, fps_text

    # ========== 麻将检测 ==========

    def detect_mahjong(self, image, confidence):
        """检测麻将（图片上传/拍照模式）"""
        if image is None:
            return None, "请上传图片或使用摄像头拍照", "", ""

        self.mahjong_detector.confidence = confidence

        # 转换图像
        if isinstance(image, np.ndarray):
            img_cv = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # 检测
        self.mahjong_detector.load_frame(img_cv)
        detections = self.mahjong_detector.detect()
        state = self.mahjong_detector.extract_game_state()

        # 绘制结果
        annotated = self.mahjong_detector.draw_detections()
        annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

        # 生成结果
        result_text = self._format_mahjong_results(state)
        json_repr = self.mahjong_detector.get_game_representation()

        return Image.fromarray(annotated_rgb), result_text, json_repr, ""

    def detect_mahjong_realtime(self, image, confidence):
        """实时检测麻将（摄像头流模式）"""
        if image is None:
            return None, "等待图像输入...", "", "FPS: 0"

        # 帧跳过优化
        self.frame_skip += 1
        if self.frame_skip <= self.skip_frames:
            return self.last_mahjong_result

        self.frame_skip = 0
        start_time = time.time()

        self.mahjong_detector.confidence = confidence

        # 转换并缩放图像
        if isinstance(image, np.ndarray):
            img_cv = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        img_cv = self.resize_image(img_cv)

        # 检测
        self.mahjong_detector.load_frame(img_cv)
        detections = self.mahjong_detector.detect()
        state = self.mahjong_detector.extract_game_state()

        # 绘制结果
        annotated = self.mahjong_detector.draw_detections()
        annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

        # 生成结果
        result_text = self._format_mahjong_results(state)
        json_repr = self.mahjong_detector.get_game_representation()

        # 计算FPS
        process_time = time.time() - start_time
        fps = 1.0 / process_time if process_time > 0 else 0
        fps_text = f"FPS: {fps:.1f} | 处理时间: {process_time*1000:.0f}ms | 跳帧: {self.skip_frames}"

        # 缓存结果
        self.last_mahjong_result = (annotated_rgb, result_text, json_repr, fps_text)

        return annotated_rgb, result_text, json_repr, fps_text

    # ========== 象棋检测 ==========

    def detect_chess(self, image, confidence):
        """检测象棋（图片上传/拍照模式）"""
        if image is None:
            return None, "请上传图片或使用摄像头拍照", "", ""

        self.chess_detector.confidence = confidence

        # 转换图像
        if isinstance(image, np.ndarray):
            img_cv = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # 检测
        self.chess_detector.load_frame(img_cv)
        detections = self.chess_detector.detect()
        state = self.chess_detector.extract_game_state()

        # 绘制结果
        annotated = self.chess_detector.draw_detections()
        annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

        # 生成结果
        result_text = self._format_chess_results(state)
        fen = self.chess_detector.get_game_representation()

        return Image.fromarray(annotated_rgb), result_text, fen, ""

    def detect_chess_realtime(self, image, confidence):
        """实时检测象棋（摄像头流模式）"""
        if image is None:
            return None, "等待图像输入...", "", "FPS: 0"

        # 帧跳过优化
        self.frame_skip += 1
        if self.frame_skip <= self.skip_frames:
            return self.last_chess_result

        self.frame_skip = 0
        start_time = time.time()

        self.chess_detector.confidence = confidence

        # 转换并缩放图像
        if isinstance(image, np.ndarray):
            img_cv = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        img_cv = self.resize_image(img_cv)

        # 检测
        self.chess_detector.load_frame(img_cv)
        detections = self.chess_detector.detect()
        state = self.chess_detector.extract_game_state()

        # 绘制结果
        annotated = self.chess_detector.draw_detections()
        annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

        # 生成结果
        result_text = self._format_chess_results(state)
        fen = self.chess_detector.get_game_representation()

        # 计算FPS
        process_time = time.time() - start_time
        fps = 1.0 / process_time if process_time > 0 else 0
        fps_text = f"FPS: {fps:.1f} | 处理时间: {process_time*1000:.0f}ms | 跳帧: {self.skip_frames}"

        # 缓存结果
        self.last_chess_result = (annotated_rgb, result_text, fen, fps_text)

        return annotated_rgb, result_text, fen, fps_text

    # ========== 结果格式化 ==========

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

        def update_skip_frames(value):
            """更新跳帧设置"""
            self.skip_frames = int(value)
            return f"跳帧设置: {int(value)} (数值越大，FPS越高但画面越不连续)"

        with gr.Blocks(title="通用棋牌视觉识别系统", theme=gr.themes.Soft()) as demo:
            gr.Markdown(
                """
                # 🎮 通用棋牌视觉识别系统
                ## Universal Game Vision System

                支持**图片上传**、**摄像头拍照**和**实时检测**三种模式
                """
            )

            # 全局性能控制
            with gr.Accordion("⚙️ 性能设置（仅实时检测模式）", open=False):
                with gr.Row():
                    skip_slider = gr.Slider(
                        minimum=0,
                        maximum=5,
                        value=2,
                        step=1,
                        label="⚡ 跳帧数",
                        info="仅影响实时检测模式。0=不跳帧（最流畅但慢），5=跳5帧（最快但不连续）"
                    )
                    skip_info = gr.Textbox(
                        value="跳帧设置: 2",
                        label="当前设置",
                        interactive=False
                    )

            skip_slider.change(
                fn=update_skip_frames,
                inputs=[skip_slider],
                outputs=[skip_info]
            )

            with gr.Tabs():
                # ========== 扑克牌 ==========
                with gr.Tab("🃏 扑克牌"):
                    with gr.Tabs():
                        # 图片上传/拍照模式
                        with gr.Tab("📤 上传/拍照"):
                            with gr.Row():
                                with gr.Column():
                                    poker_upload_input = gr.Image(
                                        label="上传图片或使用摄像头拍照",
                                        type="pil",
                                        sources=["upload", "webcam"]
                                    )
                                    poker_upload_confidence = gr.Slider(
                                        minimum=0.1,
                                        maximum=1.0,
                                        value=0.5,
                                        step=0.05,
                                        label="置信度阈值"
                                    )
                                    poker_upload_btn = gr.Button("🔍 开始识别", variant="primary", size="lg")

                                with gr.Column():
                                    poker_upload_output = gr.Image(label="检测结果")

                            with gr.Row():
                                with gr.Column():
                                    poker_upload_text = gr.Markdown(label="识别详情")
                                with gr.Column():
                                    poker_upload_json = gr.Code(
                                        label="JSON格式",
                                        language="json",
                                        lines=10
                                    )

                            poker_upload_btn.click(
                                fn=self.detect_poker,
                                inputs=[poker_upload_input, poker_upload_confidence],
                                outputs=[poker_upload_output, poker_upload_text, poker_upload_json, gr.Textbox(visible=False)]
                            )

                        # 实时检测模式
                        with gr.Tab("📹 实时检测"):
                            with gr.Row():
                                with gr.Column(scale=1):
                                    poker_stream_input = gr.Image(
                                        label="摄像头实时流",
                                        sources=["webcam"],
                                        streaming=True,
                                        type="numpy"
                                    )
                                    poker_stream_confidence = gr.Slider(
                                        minimum=0.1,
                                        maximum=1.0,
                                        value=0.5,
                                        step=0.05,
                                        label="置信度阈值"
                                    )
                                    poker_fps = gr.Textbox(
                                        label="⚡ 性能统计",
                                        value="FPS: 0",
                                        interactive=False
                                    )

                                with gr.Column(scale=1):
                                    poker_stream_output = gr.Image(label="检测结果")
                                    poker_stream_text = gr.Markdown(label="识别详情")

                            with gr.Row():
                                poker_stream_json = gr.Code(
                                    label="JSON格式",
                                    language="json",
                                    lines=8
                                )

                            poker_stream_input.stream(
                                fn=self.detect_poker_realtime,
                                inputs=[poker_stream_input, poker_stream_confidence],
                                outputs=[poker_stream_output, poker_stream_text, poker_stream_json, poker_fps],
                                show_progress="hidden"
                            )

                # ========== 麻将 ==========
                with gr.Tab("🀄 麻将"):
                    with gr.Tabs():
                        # 图片上传/拍照模式
                        with gr.Tab("📤 上传/拍照"):
                            with gr.Row():
                                with gr.Column():
                                    mahjong_upload_input = gr.Image(
                                        label="上传图片或使用摄像头拍照",
                                        type="pil",
                                        sources=["upload", "webcam"]
                                    )
                                    mahjong_upload_confidence = gr.Slider(
                                        minimum=0.1,
                                        maximum=1.0,
                                        value=0.5,
                                        step=0.05,
                                        label="置信度阈值"
                                    )
                                    mahjong_upload_btn = gr.Button("🔍 开始识别", variant="primary", size="lg")

                                with gr.Column():
                                    mahjong_upload_output = gr.Image(label="检测结果")

                            with gr.Row():
                                with gr.Column():
                                    mahjong_upload_text = gr.Markdown(label="识别详情")
                                with gr.Column():
                                    mahjong_upload_json = gr.Code(
                                        label="mjai格式",
                                        language="json",
                                        lines=10
                                    )

                            mahjong_upload_btn.click(
                                fn=self.detect_mahjong,
                                inputs=[mahjong_upload_input, mahjong_upload_confidence],
                                outputs=[mahjong_upload_output, mahjong_upload_text, mahjong_upload_json, gr.Textbox(visible=False)]
                            )

                        # 实时检测模式
                        with gr.Tab("📹 实时检测"):
                            with gr.Row():
                                with gr.Column(scale=1):
                                    mahjong_stream_input = gr.Image(
                                        label="摄像头实时流",
                                        sources=["webcam"],
                                        streaming=True,
                                        type="numpy"
                                    )
                                    mahjong_stream_confidence = gr.Slider(
                                        minimum=0.1,
                                        maximum=1.0,
                                        value=0.5,
                                        step=0.05,
                                        label="置信度阈值"
                                    )
                                    mahjong_fps = gr.Textbox(
                                        label="⚡ 性能统计",
                                        value="FPS: 0",
                                        interactive=False
                                    )

                                with gr.Column(scale=1):
                                    mahjong_stream_output = gr.Image(label="检测结果")
                                    mahjong_stream_text = gr.Markdown(label="识别详情")

                            with gr.Row():
                                mahjong_stream_json = gr.Code(
                                    label="mjai格式",
                                    language="json",
                                    lines=8
                                )

                            mahjong_stream_input.stream(
                                fn=self.detect_mahjong_realtime,
                                inputs=[mahjong_stream_input, mahjong_stream_confidence],
                                outputs=[mahjong_stream_output, mahjong_stream_text, mahjong_stream_json, mahjong_fps],
                                show_progress="hidden"
                            )

                # ========== 象棋 ==========
                with gr.Tab("♟️ 象棋"):
                    with gr.Tabs():
                        # 图片上传/拍照模式
                        with gr.Tab("📤 上传/拍照"):
                            with gr.Row():
                                with gr.Column():
                                    chess_upload_input = gr.Image(
                                        label="上传图片或使用摄像头拍照",
                                        type="pil",
                                        sources=["upload", "webcam"]
                                    )
                                    chess_upload_confidence = gr.Slider(
                                        minimum=0.1,
                                        maximum=1.0,
                                        value=0.5,
                                        step=0.05,
                                        label="置信度阈值"
                                    )
                                    chess_upload_btn = gr.Button("🔍 开始识别", variant="primary", size="lg")

                                with gr.Column():
                                    chess_upload_output = gr.Image(label="检测结果")

                            with gr.Row():
                                with gr.Column():
                                    chess_upload_text = gr.Markdown(label="识别详情")
                                with gr.Column():
                                    chess_upload_fen = gr.Textbox(
                                        label="FEN格式",
                                        lines=5,
                                        max_lines=10
                                    )

                            chess_upload_btn.click(
                                fn=self.detect_chess,
                                inputs=[chess_upload_input, chess_upload_confidence],
                                outputs=[chess_upload_output, chess_upload_text, chess_upload_fen, gr.Textbox(visible=False)]
                            )

                        # 实时检测模式
                        with gr.Tab("📹 实时检测"):
                            with gr.Row():
                                with gr.Column(scale=1):
                                    chess_stream_input = gr.Image(
                                        label="摄像头实时流",
                                        sources=["webcam"],
                                        streaming=True,
                                        type="numpy"
                                    )
                                    chess_stream_confidence = gr.Slider(
                                        minimum=0.1,
                                        maximum=1.0,
                                        value=0.5,
                                        step=0.05,
                                        label="置信度阈值"
                                    )
                                    chess_fps = gr.Textbox(
                                        label="⚡ 性能统计",
                                        value="FPS: 0",
                                        interactive=False
                                    )

                                with gr.Column(scale=1):
                                    chess_stream_output = gr.Image(label="检测结果")
                                    chess_stream_text = gr.Markdown(label="识别详情")

                            with gr.Row():
                                chess_stream_fen = gr.Textbox(
                                    label="FEN格式",
                                    lines=3,
                                    max_lines=5
                                )

                            chess_stream_input.stream(
                                fn=self.detect_chess_realtime,
                                inputs=[chess_stream_input, chess_stream_confidence],
                                outputs=[chess_stream_output, chess_stream_text, chess_stream_fen, chess_fps],
                                show_progress="hidden"
                            )

            # 底部说明
            gr.Markdown(
                """
                ---
                ## 💡 使用说明

                ### 三种检测模式

                #### 📤 上传/拍照模式
                - **上传图片**: 点击上传区域选择本地图片文件
                - **摄像头拍照**: 点击摄像头图标，拍照后点击"开始识别"按钮
                - **适用场景**: 静态图片分析、批量处理

                #### 📹 实时检测模式
                - **启动摄像头**: 点击摄像头输入区域，允许浏览器访问
                - **自动检测**: 摄像头启动后自动实时检测，无需点击按钮
                - **适用场景**: 实时游戏分析、动态场景识别
                - **性能调优**: 使用顶部的跳帧设置调整性能

                ### ⚙️ 参数调节

                - **置信度阈值**: 0.1-1.0，值越高检测越严格，漏检越多；值越低检测越宽松，误检越多
                - **跳帧数**: 仅实时模式有效，跳过更多帧可提高FPS，但画面更新不连续

                ### 📊 输出格式

                - **🃏 扑克牌**: JSON格式，包含牌名、置信度、牌型判断
                - **🀄 麻将**: mjai协议格式，支持Unicode符号显示
                - **♟️ 象棋**: FEN格式（国际标准棋局记录）

                ### 🚀 性能说明

                - **上传/拍照模式**: 单张图片处理，速度较慢但准确度高
                - **实时检测模式**: 连续帧处理，有帧跳过优化，FPS可达12-24

                ### 🔧 支持的功能

                - 🃏 **扑克牌**: 52张标准牌 + 智能去重 + 牌型判断
                - 🀄 **麻将**: 38种牌（万筒条字+红五）+ Unicode显示 + 牌型分析
                - ♟️ **象棋**: 12种棋子 + FEN格式 + 棋盘可视化

                ---
                **版本**: v1.2.0 | **更新**: 2026-02-23 | **模式**: 统一界面（上传+拍照+实时）
                """
            )

        return demo


def main():
    """主函数"""
    print("=" * 70)
    print("  启动统一Web界面 - Universal Game Vision Unified UI")
    print("=" * 70)
    print("\n📋 支持的模式:")
    print("  ✓ 图片上传")
    print("  ✓ 摄像头拍照")
    print("  ✓ 实时检测")
    print("\n🎮 支持的游戏:")
    print("  ✓ 扑克牌")
    print("  ✓ 麻将")
    print("  ✓ 象棋")
    print("\n" + "=" * 70)

    # 创建界面
    ui = UnifiedGameVisionUI()
    demo = ui.create_interface()

    # 启动服务器
    print("\n✓ 界面创建成功！")
    print("\n正在启动Web服务器...")
    print("=" * 70)
    print("\n💡 使用提示:")
    print("  - 服务器启动后会自动打开浏览器")
    print("  - 访问地址: http://localhost:7860")
    print("  - 选择游戏类型，然后选择检测模式")
    print("  - 按 Ctrl+C 停止服务器")
    print("\n" + "=" * 70 + "\n")

    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        inbrowser=True,
        show_error=True
    )


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✓ 服务器已停止")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
