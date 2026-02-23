#!/usr/bin/env python3
"""
实时检测Web界面 - 支持摄像头实时流
Real-time Detection Web UI
"""

import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
import base64
import io
import time

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

import gradio as gr
from detectors.poker_detector import PokerDetector
from detectors.mahjong_detector import MahjongDetector
from detectors.chess_detector import ChessDetector


class RealtimeGameVision:
    """实时游戏视觉识别系统"""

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

        # 性能统计
        self.last_process_time = 0
        self.fps = 0

        # 性能优化参数
        self.frame_skip = 0  # 帧跳过计数器
        self.skip_frames = 2  # 每隔N帧处理一次（0=每帧都处理，1=跳过1帧处理1帧，2=跳过2帧处理1帧）
        self.max_resolution = 640  # 最大处理分辨率

        # 缓存上一次的结果
        self.last_poker_result = (None, "等待图像输入...", "", "FPS: 0")
        self.last_mahjong_result = (None, "等待图像输入...", "", "FPS: 0")
        self.last_chess_result = (None, "等待图像输入...", "", "FPS: 0")

    def resize_image(self, image):
        """
        调整图像大小以提高处理速度

        Args:
            image: 输入图像

        Returns:
            调整大小后的图像
        """
        h, w = image.shape[:2]

        # 如果图像已经很小，不需要调整
        if max(h, w) <= self.max_resolution:
            return image

        # 计算缩放比例
        scale = self.max_resolution / max(h, w)
        new_w = int(w * scale)
        new_h = int(h * scale)

        # 使用快速的INTER_LINEAR插值
        resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        return resized

    def image_to_base64(self, image_array):
        """将numpy数组转换为base64字符串"""
        # 确保是RGB格式
        if len(image_array.shape) == 3 and image_array.shape[2] == 3:
            # OpenCV BGR to RGB
            image_rgb = cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB)
        else:
            image_rgb = image_array

        # 转换为PIL Image
        pil_image = Image.fromarray(image_rgb.astype('uint8'))

        # 编码为JPEG
        buffered = io.BytesIO()
        pil_image.save(buffered, format="JPEG", quality=85)

        # 转换为base64
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return f"data:image/jpeg;base64,{img_str}"

    def detect_poker_realtime(self, image, confidence):
        """实时检测扑克牌"""
        if image is None:
            return None, "等待图像输入...", "", "FPS: 0"

        # 帧跳过优化 - 不是每一帧都处理
        self.frame_skip += 1
        if self.frame_skip <= self.skip_frames:
            # 返回上一次的结果
            return self.last_poker_result

        self.frame_skip = 0  # 重置计数器

        start_time = time.time()

        # 设置置信度
        self.poker_detector.confidence = confidence

        # 转换图像格式
        if isinstance(image, np.ndarray):
            img_cv = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # 调整图像大小以提高速度
        img_cv = self.resize_image(img_cv)

        # 检测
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

        # 计算FPS
        process_time = time.time() - start_time
        self.fps = 1.0 / process_time if process_time > 0 else 0
        fps_text = f"FPS: {self.fps:.1f} | 处理时间: {process_time*1000:.0f}ms | 跳帧: {self.skip_frames}"

        # 缓存结果
        self.last_poker_result = (annotated_rgb, result_text, json_repr, fps_text)

        return annotated_rgb, result_text, json_repr, fps_text

    def detect_mahjong_realtime(self, image, confidence):
        """实时检测麻将"""
        if image is None:
            return None, "等待图像输入...", "", "FPS: 0"

        # 帧跳过优化
        self.frame_skip += 1
        if self.frame_skip <= self.skip_frames:
            return self.last_mahjong_result

        self.frame_skip = 0

        start_time = time.time()

        # 设置置信度
        self.mahjong_detector.confidence = confidence

        # 转换图像
        if isinstance(image, np.ndarray):
            img_cv = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # 调整图像大小以提高速度
        img_cv = self.resize_image(img_cv)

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

        # 计算FPS
        process_time = time.time() - start_time
        self.fps = 1.0 / process_time if process_time > 0 else 0
        fps_text = f"FPS: {self.fps:.1f} | 处理时间: {process_time*1000:.0f}ms | 跳帧: {self.skip_frames}"

        # 缓存结果
        self.last_mahjong_result = (annotated_rgb, result_text, json_repr, fps_text)

        return annotated_rgb, result_text, json_repr, fps_text

    def detect_chess_realtime(self, image, confidence):
        """实时检测象棋"""
        if image is None:
            return None, "等待图像输入...", "", "FPS: 0"

        # 帧跳过优化
        self.frame_skip += 1
        if self.frame_skip <= self.skip_frames:
            return self.last_chess_result

        self.frame_skip = 0

        start_time = time.time()

        # 设置置信度
        self.chess_detector.confidence = confidence

        # 转换图像
        if isinstance(image, np.ndarray):
            img_cv = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # 调整图像大小以提高速度
        img_cv = self.resize_image(img_cv)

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

        # 计算FPS
        process_time = time.time() - start_time
        self.fps = 1.0 / process_time if process_time > 0 else 0
        fps_text = f"FPS: {self.fps:.1f} | 处理时间: {process_time*1000:.0f}ms | 跳帧: {self.skip_frames}"

        # 缓存结果
        self.last_chess_result = (annotated_rgb, result_text, fen, fps_text)

        return annotated_rgb, result_text, fen, fps_text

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

        # 创建一个更新跳帧数的函数
        def update_skip_frames(value):
            self.skip_frames = int(value)
            return f"跳帧设置: {int(value)} (数值越大，FPS越高但画面越不连续)"

        with gr.Blocks(title="实时棋牌视觉识别系统") as demo:
            gr.Markdown(
                """
                # 🎮 实时棋牌视觉识别系统
                ## Real-time Universal Game Vision System

                支持摄像头实时检测，自动识别扑克牌、麻将、象棋
                """
            )

            # 全局性能控制
            with gr.Row():
                skip_slider = gr.Slider(
                    minimum=0,
                    maximum=5,
                    value=2,
                    step=1,
                    label="⚡ 性能模式（跳帧数）",
                    info="0=最流畅但慢, 5=最快但不连续"
                )
                skip_info = gr.Textbox(
                    value="跳帧设置: 2 (数值越大，FPS越高但画面越不连续)",
                    label="当前设置",
                    interactive=False
                )

            skip_slider.change(
                fn=update_skip_frames,
                inputs=[skip_slider],
                outputs=[skip_info]
            )

            with gr.Tabs():
                # 扑克牌标签页
                with gr.Tab("🃏 扑克牌"):
                    with gr.Row():
                        with gr.Column(scale=1):
                            poker_input = gr.Image(
                                label="摄像头输入",
                                sources=["webcam"],
                                streaming=True,  # 启用流式传输
                                type="numpy"
                            )
                            poker_confidence = gr.Slider(
                                minimum=0.1,
                                maximum=1.0,
                                value=0.5,
                                step=0.05,
                                label="置信度阈值"
                            )
                            poker_fps = gr.Textbox(
                                label="性能统计",
                                value="FPS: 0",
                                interactive=False
                            )

                        with gr.Column(scale=1):
                            poker_output_img = gr.Image(label="检测结果")
                            poker_output_text = gr.Markdown(label="识别详情")

                    with gr.Row():
                        poker_output_json = gr.Code(
                            label="JSON格式",
                            language="json",
                            lines=10
                        )

                    # 实时检测
                    poker_input.stream(
                        fn=self.detect_poker_realtime,
                        inputs=[poker_input, poker_confidence],
                        outputs=[poker_output_img, poker_output_text, poker_output_json, poker_fps],
                        show_progress="hidden"
                    )

                # 麻将标签页
                with gr.Tab("🀄 麻将"):
                    with gr.Row():
                        with gr.Column(scale=1):
                            mahjong_input = gr.Image(
                                label="摄像头输入",
                                sources=["webcam"],
                                streaming=True,
                                type="numpy"
                            )
                            mahjong_confidence = gr.Slider(
                                minimum=0.1,
                                maximum=1.0,
                                value=0.5,
                                step=0.05,
                                label="置信度阈值"
                            )
                            mahjong_fps = gr.Textbox(
                                label="性能统计",
                                value="FPS: 0",
                                interactive=False
                            )

                        with gr.Column(scale=1):
                            mahjong_output_img = gr.Image(label="检测结果")
                            mahjong_output_text = gr.Markdown(label="识别详情")

                    with gr.Row():
                        mahjong_output_json = gr.Code(
                            label="mjai格式",
                            language="json",
                            lines=10
                        )

                    # 实时检测
                    mahjong_input.stream(
                        fn=self.detect_mahjong_realtime,
                        inputs=[mahjong_input, mahjong_confidence],
                        outputs=[mahjong_output_img, mahjong_output_text, mahjong_output_json, mahjong_fps],
                        show_progress="hidden"
                    )

                # 象棋标签页
                with gr.Tab("♟️ 象棋"):
                    with gr.Row():
                        with gr.Column(scale=1):
                            chess_input = gr.Image(
                                label="摄像头输入",
                                sources=["webcam"],
                                streaming=True,
                                type="numpy"
                            )
                            chess_confidence = gr.Slider(
                                minimum=0.1,
                                maximum=1.0,
                                value=0.5,
                                step=0.05,
                                label="置信度阈值"
                            )
                            chess_fps = gr.Textbox(
                                label="性能统计",
                                value="FPS: 0",
                                interactive=False
                            )

                        with gr.Column(scale=1):
                            chess_output_img = gr.Image(label="检测结果")
                            chess_output_text = gr.Markdown(label="识别详情")

                    with gr.Row():
                        chess_output_fen = gr.Textbox(
                            label="FEN格式",
                            lines=3,
                            max_lines=5
                        )

                    # 实时检测
                    chess_input.stream(
                        fn=self.detect_chess_realtime,
                        inputs=[chess_input, chess_confidence],
                        outputs=[chess_output_img, chess_output_text, chess_output_fen, chess_fps],
                        show_progress="hidden"
                    )

            # 底部信息
            gr.Markdown(
                """
                ---
                ### 💡 使用提示

                1. **启动摄像头**: 点击摄像头输入区域，允许浏览器访问摄像头
                2. **实时检测**: 摄像头启动后自动开始实时检测，无需点击按钮
                3. **调整置信度**: 拖动滑块实时调整检测灵敏度
                4. **查看结果**: 右侧实时显示检测结果和性能统计

                ### 🚀 性能说明

                - **FPS**: 每秒处理帧数，越高越流畅
                - **处理时间**: 每帧处理耗时，越低越好
                - **自动节流**: 系统会自动控制处理速度，避免过载

                ### 🎯 支持的功能

                - 🃏 扑克牌: 52张标准牌 + 牌型判断 + 按花色分组
                - 🀄 麻将: 38种牌 + Unicode显示 + 牌型分析
                - ♟️ 象棋: 12种棋子 + FEN格式 + 棋盘可视化
                """
            )

        return demo


def main():
    """主函数"""
    print("=" * 60)
    print("启动实时检测Web界面")
    print("Real-time Universal Game Vision Web UI")
    print("=" * 60)

    # 创建界面
    ui = RealtimeGameVision()
    demo = ui.create_interface()

    # 启动服务器
    print("\n✓ 界面创建成功！")
    print("\n正在启动Web服务器...")
    print("=" * 60)
    print("\n💡 提示:")
    print("  - 服务器启动后会自动打开浏览器")
    print("  - 如果没有自动打开，请访问: http://localhost:7860")
    print("  - 点击摄像头输入区域启动实时检测")
    print("  - 按 Ctrl+C 停止服务器")
    print("\n" + "=" * 60 + "\n")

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
        print("\n\n服务器已停止")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
