#!/usr/bin/env python3
"""
环境检查脚本
检查所有依赖是否正确安装
"""

import sys
from pathlib import Path


def check_python_version():
    """检查Python版本"""
    print("检查Python版本...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python版本: {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python版本过低: {version.major}.{version.minor}.{version.micro}")
        print("  需要Python 3.8或更高版本")
        return False


def check_dependencies():
    """检查依赖包"""
    print("\n检查依赖包...")
    dependencies = {
        'opencv-python': 'cv2',
        'numpy': 'numpy',
        'ultralytics': 'ultralytics',
        'torch': 'torch',
        'PIL': 'PIL',
        'yaml': 'yaml',
    }

    results = {}
    for package_name, import_name in dependencies.items():
        try:
            module = __import__(import_name)
            version = getattr(module, '__version__', 'unknown')
            print(f"✓ {package_name}: {version}")
            results[package_name] = True
        except ImportError:
            print(f"✗ {package_name}: 未安装")
            results[package_name] = False

    return all(results.values())


def check_models():
    """检查模型文件"""
    print("\n检查模型文件...")
    root = Path(__file__).parent
    models = {
        '扑克牌模型': root / 'models' / 'poker' / 'playingCards.pt',
        '麻将模型': root / 'models' / 'mahjong' / 'yolo11s_best.pt',
        '象棋模型': root / 'models' / 'chess' / 'chess-model-yolov8m.pt',
    }

    results = {}
    for name, path in models.items():
        if path.exists():
            size = path.stat().st_size / (1024 * 1024)  # MB
            print(f"✓ {name}: {size:.1f} MB")
            results[name] = True
        else:
            print(f"✗ {name}: 未找到")
            print(f"  预期路径: {path}")
            results[name] = False

    return all(results.values())


def check_cuda():
    """检查CUDA支持"""
    print("\n检查GPU支持...")
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✓ CUDA可用")
            print(f"  设备数量: {torch.cuda.device_count()}")
            for i in range(torch.cuda.device_count()):
                print(f"  设备{i}: {torch.cuda.get_device_name(i)}")
            return True
        else:
            print("○ CUDA不可用（将使用CPU）")
            return True  # 不强制要求GPU
    except Exception as e:
        print(f"○ 无法检查CUDA: {e}")
        return True


def test_import():
    """测试导入项目模块"""
    print("\n测试项目模块...")
    try:
        sys.path.insert(0, str(Path(__file__).parent / 'src'))

        from src.core.vision_engine import VisionEngine
        print("✓ VisionEngine导入成功")

        from src.core.game_detector import GameDetector, IGameAgent
        print("✓ GameDetector导入成功")

        from src.detectors.poker_detector import PokerDetector
        print("✓ PokerDetector导入成功")

        from src.detectors.mahjong_detector import MahjongDetector
        print("✓ MahjongDetector导入成功")

        from src.detectors.chess_detector import ChessDetector
        print("✓ ChessDetector导入成功")

        from src.utils.image_processing import ImageProcessor
        print("✓ ImageProcessor导入成功")

        from src.utils.perspective_transform import PerspectiveTransform
        print("✓ PerspectiveTransform导入成功")

        return True
    except Exception as e:
        print(f"✗ 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("=" * 60)
    print("Universal Game Vision - 环境检查")
    print("=" * 60)

    checks = [
        ("Python版本", check_python_version),
        ("依赖包", check_dependencies),
        ("模型文件", check_models),
        ("GPU支持", check_cuda),
        ("项目模块", test_import),
    ]

    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ {name}检查失败: {e}")
            results.append((name, False))

    # 总结
    print("\n" + "=" * 60)
    print("检查总结")
    print("=" * 60)

    all_passed = True
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
        if not result:
            all_passed = False

    print("\n" + "=" * 60)
    if all_passed:
        print("✓ 所有检查通过！环境配置正确。")
        print("\n你可以开始使用了:")
        print("  python src/main.py poker -h")
        print("  python examples/example_poker.py")
    else:
        print("✗ 部分检查失败，请先解决问题。")
        print("\n建议:")
        print("  1. 安装缺失的依赖: pip install -r requirements.txt")
        print("  2. 检查模型文件是否正确复制")
        print("  3. 查看 QUICKSTART.md 获取帮助")

    print("=" * 60)

    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())
