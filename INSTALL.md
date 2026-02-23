# 安装和运行指南

## 🔴 遇到 "No module named 'cv2'" 错误？

这是因为没有激活虚拟环境。请按照下面的步骤操作。

---

## ✅ 快速解决方案

### 方法1: 使用批处理文件（最简单）

#### Windows CMD
```cmd
cd F:\Work\Develop\auto-play\universal-game-vision
run.bat check
```

#### Windows PowerShell
```powershell
cd F:\Work\Develop\auto-play\universal-game-vision
.\run.ps1 check
```

### 方法2: 手动激活虚拟环境

#### Windows CMD
```cmd
cd F:\Work\Develop\auto-play\universal-game-vision
venv\Scripts\activate
python check_environment.py
```

#### Windows PowerShell
```powershell
cd F:\Work\Develop\auto-play\universal-game-vision
venv\Scripts\Activate.ps1
python check_environment.py
```

---

## 📋 完整安装步骤

### 1. 确认虚拟环境存在

```bash
cd F:\Work\Develop\auto-play\universal-game-vision
dir venv
```

如果 `venv` 目录存在，继续下一步。

### 2. 激活虚拟环境

**Windows CMD:**
```cmd
venv\Scripts\activate.bat
```

**Windows PowerShell:**
```powershell
venv\Scripts\Activate.ps1
```

**成功标志**：命令行前面会显示 `(venv)`

```
(venv) F:\Work\Develop\auto-play\universal-game-vision>
```

### 3. 确认Python路径

```bash
python --version
where python
```

应该显示虚拟环境的路径：
```
F:\Work\Develop\auto-play\universal-game-vision\venv\Scripts\python.exe
```

### 4. 检查已安装的包

```bash
pip list
```

查看是否有：
- opencv-python
- ultralytics
- pyyaml

### 5. 安装缺失的包

如果缺少包，运行：

```bash
pip install opencv-python ultralytics pyyaml
```

或安装全部依赖：

```bash
pip install -r requirements.txt
```

### 6. 验证安装

```bash
python check_environment.py
```

应该看到所有检查通过 ✓

---

## 🚀 快速运行命令

### 使用批处理文件（推荐）

```cmd
# 环境检查
run.bat check

# 功能演示
run.bat demo

# 导入测试
run.bat test

# 查看帮助
run.bat help

# 识别图片
run.bat python src/main.py poker -i test.jpg
```

### 手动运行

```bash
# 1. 激活虚拟环境
venv\Scripts\activate

# 2. 运行命令
python check_environment.py
python demo.py
python test_import.py
python src/main.py poker -i test.jpg
```

---

## ❓ 常见问题

### Q1: PowerShell无法运行脚本

**错误**：
```
无法加载文件，因为在此系统上禁止运行脚本
```

**解决**：
```powershell
# 以管理员身份运行PowerShell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Q2: 虚拟环境不存在

**创建虚拟环境**：
```bash
cd F:\Work\Develop\auto-play\universal-game-vision
python -m venv venv
```

**激活并安装依赖**：
```bash
venv\Scripts\activate
pip install -r requirements.txt
```

### Q3: 如何退出虚拟环境

```bash
deactivate
```

### Q4: pip安装速度慢

使用国内镜像：
```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple opencv-python ultralytics pyyaml
```

---

## 📊 验证清单

运行以下命令确认一切正常：

```bash
# 1. 激活虚拟环境
venv\Scripts\activate

# 2. 检查Python路径
where python
# 应该显示: F:\Work\Develop\auto-play\universal-game-vision\venv\Scripts\python.exe

# 3. 测试导入
python test_import.py
# 应该看到: ✓ 所有导入测试完成！

# 4. 环境检查
python check_environment.py
# 应该看到所有检查通过

# 5. 功能演示
python demo.py
# 应该看到三种检测器演示
```

---

## 🎯 成功标志

当你看到以下输出，说明安装成功：

```
============================================================
Universal Game Vision - 环境检查
============================================================
检查Python版本...
✓ Python版本: 3.13.7

检查依赖包...
✓ opencv-python: 4.x.x
✓ numpy: 2.3.3
✓ ultralytics: 8.x.x
✓ torch: 2.9.1+cpu
✓ PIL: 12.0.0
✓ yaml: 6.x

检查模型文件...
✓ 扑克牌模型: 83.6 MB
✓ 麻将模型: 18.3 MB
✓ 象棋模型: 49.6 MB

测试项目模块...
✓ VisionEngine导入成功
✓ GameDetector导入成功
✓ PokerDetector导入成功
✓ MahjongDetector导入成功
✓ ChessDetector导入成功
✓ ImageProcessor导入成功
✓ PerspectiveTransform导入成功

============================================================
✓ 所有检查通过！环境配置正确。
============================================================
```

---

## 💪 现在可以开始使用了！

```bash
# 激活虚拟环境
venv\Scripts\activate

# 查看演示
python demo.py

# 查看帮助
python src/main.py -h

# 开始识别
python src/main.py poker -i your_image.jpg
```

---

**提示**：每次打开新的命令行窗口，都需要先激活虚拟环境！

或者直接使用 `run.bat` / `run.ps1` 脚本，它会自动激活虚拟环境。
