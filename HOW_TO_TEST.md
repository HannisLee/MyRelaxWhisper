# 如何测试运行

## 方法一：使用批处理文件（推荐）

### 1. 双击启动
直接双击项目根目录下的以下文件之一：

- **test_and_start.bat** - 测试环境并启动（推荐）
- **start.bat** - 直接启动服务

### 2. 手动命令行启动

打开命令提示符（CMD）或 PowerShell：

```cmd
# 激活环境
conda activate whisper

# 进入项目目录
cd d:\Dev\MyRelaxWhisper

# 启动服务
python api.py
```

或者使用 uvicorn：

```cmd
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

## 方法二：使用 PowerShell

右键点击 `start.ps1`，选择"使用 PowerShell 运行"

或者：

```powershell
cd d:\Dev\MyRelaxWhisper
.\start.ps1
```

## 启动成功的标志

当看到以下输出时，说明启动成功：

```
========================================
  实时语音转写系统
========================================

正在激活 conda 环境...
Python 版本: 3.10.19
PyTorch 版本: 2.9.1+cpu
CUDA 可用: False (如果有GPU会显示 True)

加载 Whisper 模型: base (设备: cpu)
服务初始化完成

========================================
服务启动成功!
========================================

INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

## 访问网页界面

服务启动后，打开浏览器访问：

```
http://localhost:8000
```

或者：

```
http://127.0.0.1:8000
```

## 测试功能

### 1. 测试设备选择
- 打开网页后，查看"选择麦克风设备"下拉框
- 应该能看到你的麦克风设备列表
- 例如："麦克风 (Realtek High Definition Audio)"

### 2. 测试录音
1. 选择一个麦克风设备（或留空使用默认）
2. 选择模型大小：推荐 "base"
3. 选择语言：中文
4. 点击"▶️ 开始录音"按钮
5. 应该听到"滴"的提示音
6. 状态显示变为红色闪烁"正在录音..."

### 3. 测试转写
1. 对着麦克风说话，例如："你好，这是一个测试"
2. 等 5 秒钟
3. 左侧"实时转写结果"应该显示转写的文字
4. 右侧"完整文本"应该显示所有转写内容
5. 每次转写完成会听到"滴"的提示音

### 4. 测试停止
1. 点击"⏹️ 停止录音"按钮
2. 听到"滴"的提示音
3. 状态恢复为"等待开始"

### 5. 测试复制
1. 点击"📋 复制到剪贴板"
2. 粘贴到记事本，应该能看到转写的文本

## 常见启动问题

### 问题 1: conda 命令找不到

**错误**: `'conda' 不是内部或外部命令`

**解决**:
1. 确保已安装 Miniconda 或 Anaconda
2. 重新打开命令提示符
3. 或使用 Anaconda Prompt

### 问题 2: 环境未找到

**错误**: `EnvironmentLocationNotFound: Not a conda environment: ...`

**解决**:
```cmd
# 重新创建环境
conda create -n whisper python=3.10 -y
conda activate whisper
pip install -r requirements.txt
```

### 问题 3: 端口被占用

**错误**: `Address already in use`

**解决**:
```cmd
# 查找占用端口的进程
netstat -ano | findstr :8000

# 结束该进程（用实际的 PID 替换 xxxxx）
taskkill /PID xxxxx /F
```

### 问题 4: 模块导入失败

**错误**: `ModuleNotFoundError: No module named 'xxx'`

**解决**:
```cmd
# 重新安装依赖
conda activate whisper
pip install -r requirements.txt
```

### 问题 5: PyAudio 错误

**错误**: `ImportError: DLL load failed`

**解决**:
```cmd
# 尝试使用预编译的 wheel
pip uninstall pyaudio
pip install pipwin
pipwin install pyaudio
```

## 性能测试

### CPU 模式测试
- 模型: base
- 预期延迟: 3-5 秒
- 准确率: 80-85%

### GPU 模式测试（如果有 RTX 3080）
1. 先检查 CUDA:
```cmd
python check_cuda.py
```

2. 如果显示 CUDA 不可用，安装 GPU 版本的 PyTorch:
```cmd
pip uninstall torch
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

3. 重启服务，应该看到:
```
加载 Whisper 模型: base (设备: cuda)
```

4. 性能提升:
   - 延迟降低到 1-2 秒
   - 可以使用 larger 模型 (small/medium)

## 调试模式

如果遇到问题，启用详细日志：

```cmd
# 设置环境变量
set DEBUG=1

# 启动服务
python api.py
```

或使用 uvicorn 的详细模式：

```cmd
uvicorn api:app --host 0.0.0.0 --port 8000 --log-level debug
```

## API 测试

使用浏览器访问 API 文档：

```
http://localhost:8000/docs
```

或者使用 curl 测试：

```cmd
# 获取设备列表
curl http://localhost:8000/api/devices

# 查看状态
curl http://localhost:8000/api/status

# 开始录音
curl -X POST http://localhost:8000/api/start -H "Content-Type: application/json" -d "{\"model_size\":\"base\",\"language\":\"zh\"}"

# 停止录音
curl -X POST http://localhost:8000/api/stop
```

## 成功标志

✅ 系统正常工作的标志：

1. 命令行看到 "Uvicorn running on http://0.0.0.0:8000"
2. 浏览器能看到网页界面
3. 能看到麦克风设备列表
4. 点击开始录音后状态变为红色
5. 能听到提示音
6. 转写文字出现在界面上
7. 剪贴板能复制文本

## 需要帮助？

如果遇到问题：

1. 检查 Python 版本: `python --version` (应该是 3.10+)
2. 检查 conda 环境: `conda info --envs` (应该有 whisper)
3. 检查依赖安装: `pip list` (应该有 fastapi, whisper, torch 等)
4. 查看错误日志
5. 查看 README.md 和 DEMO.md 获取更多信息

## 下一步

测试成功后，你可以：

1. 试试不同的模型大小 (tiny/base/small/medium/large)
2. 试试不同的语言 (中文/英文/日语/韩语)
3. 测试长时间录音（会议记录）
4. 优化参数设置
