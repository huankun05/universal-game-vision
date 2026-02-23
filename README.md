# 通用棋牌视觉识别系统
## Universal Game Vision System

一个基于深度学习的通用棋牌视觉识别系统，支持扑克、麻将、象棋等多种游戏的实时识别与分析。

## 项目概述

本项目实现了构想.md中提到的 **A. 感知层：视觉识别 (CV)** 部分，作为全能棋牌AR辅助系统的视觉引擎基础。

### 核心特性

- 多游戏支持：扑克、麻将、国际象棋
- 实时检测：支持图像和视频流处理
- 标准化输出：FEN（象棋）、JSON（扑克/麻将）
- 模块化设计：易于扩展新的游戏类型
- 高性能：基于YOLOv8/v11，支持GPU加速

## 技术栈

### 核心技术
- **深度学习框架**: PyTorch + Ultralytics YOLO
- **计算机视觉**: OpenCV
- **目标检测**: YOLOv8 / YOLOv11
- **图像处理**: 透视变换、CLAHE增强

### 模型信息

| 游戏类型 | 模型 | 大小 | 识别对象 | 性能 |
|---------|------|------|---------|------|
| 扑克牌 | YOLOv8 | ~11MB | 52张标准扑克牌 | 快速 |
| 麻将 | YOLOv11s | 18.3MB | 38种麻将牌 | mAP50: 0.881 |
| 象棋 | YOLOv8m | ~50MB | 12种棋子 | 中等 |

## 项目结构

```
universal-game-vision/
├── models/                     # 训练好的模型
│   ├── poker/                 # 扑克牌模型
│   │   └── playingCards.pt
│   ├── mahjong/               # 麻将模型
│   │   └── yolo11s_best.pt
│   └── chess/                 # 象棋模型
│       └── chess-model-yolov8m.pt
├── src/                       # 源代码
│   ├── core/                  # 核心模块
│   │   ├── vision_engine.py  # 视觉引擎基类
│   │   └── game_detector.py  # 游戏检测器基类
│   ├── detectors/             # 各游戏检测器
│   │   ├── poker_detector.py
│   │   ├── mahjong_detector.py
│   │   └── chess_detector.py
│   ├── utils/                 # 工具类
│   │   ├── image_processing.py
│   │   └── perspective_transform.py
│   └── main.py                # 主程序入口
├── config/                    # 配置文件
│   └── model_config.yaml
├── examples/                  # 示例代码
├── tests/                     # 测试文件
├── requirements.txt           # 依赖列表
└── README.md                  # 本文件
```

## 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 启动Web界面（推荐）⭐

```bash
# Windows
run.bat web

# 浏览器自动打开 http://localhost:7860
# 支持三种模式：图片上传、摄像头拍照、实时检测
```

### 3. 命令行使用

#### 识别图像

```bash
# 识别扑克牌
python src/main.py poker -i test_poker.jpg

# 识别麻将牌并保存结果
python src/main.py mahjong -i test_mahjong.jpg -o result.jpg

# 识别象棋棋盘
python src/main.py chess -i test_chess.jpg
```

#### 实时视频识别

```bash
# 使用默认摄像头
python src/main.py poker -v 0

# 使用视频文件
python src/main.py mahjong -v path/to/video.mp4
```

#### 调整参数

```bash
# 自定义置信度阈值
python src/main.py poker -i test.jpg -c 0.7

# 使用自定义模型
python src/main.py chess -m custom_model.pt -i test.jpg

# 不显示结果窗口
python src/main.py mahjong -i test.jpg --no-show
```

### 4. Web界面功能

统一Web界面支持三种检测模式：

#### 📤 图片上传模式
- 上传本地图片文件
- 支持JPG、PNG等常见格式
- 一次处理，结果准确

#### 📸 摄像头拍照模式
- 使用摄像头拍摄静态照片
- 点击"开始识别"按钮处理
- 适合现场拍照识别

#### 📹 实时检测模式
- 摄像头实时流处理
- 自动连续检测，无需按钮
- FPS优化，支持12-24帧/秒
- 性能调节（跳帧设置）

​	**效果展示**

![Snipaste_2026-02-23_09-08-00](F:\Work\Develop\auto-play\universal-game-vision\pic\Snipaste_2026-02-23_09-08-00.png)

![Snipaste_2026-02-23_10-03-44](F:\Work\Develop\auto-play\universal-game-vision\pic\Snipaste_2026-02-23_10-03-44.png)

![Snipaste_2026-02-23_10-07-36](F:\Work\Develop\auto-play\universal-game-vision\pic\Snipaste_2026-02-23_10-07-36.png)

### 5. Python API 使用

```python
from src.detectors.poker_detector import PokerDetector

# 创建检测器
detector = PokerDetector(
    model_path='models/poker/playingCards.pt',
    confidence=0.5
)

# 加载图像
image = detector.load_image('test.jpg')

# 执行检测
detections = detector.detect()

# 提取游戏状态
game_state = detector.extract_game_state()

# 获取标准表示
representation = detector.get_game_representation()
print(representation)

# 绘制结果
annotated = detector.draw_detections()
```

## 功能详解

### 扑克牌检测 (Poker Detector)

- 识别52张标准扑克牌
- **智能去重**: 自动处理上下角标重复识别问题
- 判断牌型（皇家同花顺、同花顺、四条等）
- JSON格式输出

**智能去重算法**:
- 多策略综合判断（IoU + 动态距离 + 水平对齐 + 大小相似）
- 自适应不同牌的尺寸和距离
- 避免误删真正不同的牌
- 详见: `扑克牌去重算法说明.md`

**示例输出**:
```json
{
  "cards": [
    {"name": "Ah", "confidence": 0.95},
    {"name": "Kh", "confidence": 0.92}
  ],
  "hand_type": "HIGH_CARD",
  "card_count": 2
}
```

### 麻将检测 (Mahjong Detector)

- 识别38种麻将牌（万、筒、条、字牌）
- 统计牌型组合（刻子、对子、顺子）
- 支持mjai协议格式
- Unicode符号显示

**识别的牌类**:
- 万子：1m-9m, 0m（红五）
- 筒子：1p-9p, 0p（红五）
- 条子：1s-9s, 0s（红五）
- 字牌：东(E)、南(S)、西(W)、北(N)、中(C)、发(F)、白(P)

**示例输出**:
```json
{
  "type": "hand_state",
  "hand": ["1m", "2m", "3m", "E", "E"],
  "tile_counts": {"1m": 1, "2m": 1, "3m": 1, "E": 2},
  "patterns": ["对子: E"]
}
```

### 象棋检测 (Chess Detector)

- 识别12种棋子（6种x2色）
- 输出FEN格式棋局
- 支持透视矫正
- 自动棋盘网格映射

**示例输出**:
```
rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1
```

## 架构设计

### 抽象层设计

遵循构想.md中的 **IGameAgent** 接口设计：

```python
class IGameAgent(ABC):
    @abstractmethod
    def init_game(self, config: Dict) -> None:
        """初始化游戏状态"""
        pass

    @abstractmethod
    def update_state_from_vision(self, visual_elements: List[Dict]) -> bool:
        """从视觉识别结果更新游戏状态"""
        pass

    @abstractmethod
    def get_legal_moves(self) -> List[str]:
        """获取合法动作"""
        pass

    @abstractmethod
    def get_best_move(self) -> Dict[str, Any]:
        """获取最佳决策（需接入AI引擎）"""
        pass
```

### 扩展新游戏

添加新游戏只需3步：

1. **训练YOLO模型**
2. **继承VisionEngine类**
3. **实现抽象方法**

```python
from src.core.vision_engine import VisionEngine

class MyGameDetector(VisionEngine):
    def extract_game_state(self) -> Dict:
        # 实现游戏状态提取
        pass

    def get_game_representation(self) -> str:
        # 实现标准格式输出
        pass
```

## 性能优化

### GPU加速

```python
# 自动选择最佳设备
detector = PokerDetector(model_path, confidence=0.5)

# 手动指定设备
import torch
device = 'cuda' if torch.cuda.is_available() else 'cpu'
```

### 模型量化

支持ONNX格式以提升推理速度：

```bash
# 导出ONNX模型
yolo export model=models/poker/playingCards.pt format=onnx
```

## 未来规划

### 短期目标
- [ ] 完善牌型判断逻辑
- [ ] 添加中国象棋支持
- [ ] 实现透视变换自动矫正
- [ ] 优化实时检测性能

### 中期目标
- [ ] 接入决策引擎（Stockfish、KataGo）
- [ ] 实现AR叠加显示
- [ ] 支持多人游戏识别
- [ ] Android端移植

### 长期目标
- [ ] Rokid AR眼镜集成
- [ ] 云端计算卸载
- [ ] 教学模式与解说
- [ ] 支持更多棋牌游戏

## 与构想.md的对应关系

本项目实现了以下模块：

| 构想.md模块 | 实现状态 | 说明 |
|-----------|---------|------|
| **A. 感知层** | ✅ 已完成 | VisionEngine + 三种游戏检测器 |
| **B. 决策层** | 🔄 待实现 | 接口已设计，待接入AI引擎 |
| **C. 抽象层** | ✅ 已完成 | IGameAgent接口 + 通用协议 |
| **D. 部署层** | ⏳ 计划中 | 需要Rokid设备测试 |

## 参考项目

本项目整合了以下开源项目的模型：

- **poker-hand-detection**: 扑克牌检测模型
- **Mahjong-YOLO**: 麻将牌检测模型（YOLOv11）
- **Dynamic-Chess-Board-Piece-Extraction**: 国际象棋检测模型

## 技术支持

- 问题反馈：提交Issue
- 功能建议：提交Feature Request
- 贡献代码：提交Pull Request

## 许可证

本项目仅供学习研究使用。

## 致谢

感谢以上开源项目提供的训练好的模型，为本项目的快速开发提供了基础。

---

**开发状态**: 🚀 核心功能已完成

**当前版本**: v1.2.0 - 统一Web界面（上传+拍照+实时）

**最后更新**: 2026-02-23
