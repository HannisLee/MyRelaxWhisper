# 实时语音转写系统 - Web 版

## 快速启动指南

### 第一步：激活环境

打开命令行，执行：

```bash
conda activate whisper
```

### 第二步：检查 CUDA（可选）

如果你有 NVIDIA GPU（如 RTX 3080），检查 CUDA 是否可用：

```bash
python check_cuda.py
```

### 第三步：启动服务

#### 方式一：直接运行（推荐）

双击 `start.bat` 文件，或在命令行执行：

```bash
python api.py
```

#### 方式二：使用 uvicorn

```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

### 第四步：打开网页

服务启动后，在浏览器中打开：

```
http://localhost:8000
```

## 使用说明

### 网页界面功能

1. **选择麦克风设备**
   - 在"选择麦克风设备"下拉框中选择你要使用的麦克风
   - 留空则使用系统默认设备

2. **选择模型大小**
   - `Tiny` - 最快，但准确率较低
   - `Base` - 推荐，平衡速度和准确率
   - `Small` - 较准确，速度中等
   - `Medium` - 准确，速度较慢
   - `Large` - 最准确，速度最慢

3. **选择语言**
   - 中文 (zh)
   - 英文 (en)
   - 日语 (ja)
   - 韩语 (ko)

4. **开始录音**
   - 点击"开始录音"按钮
   - 会听到"滴"的提示音
   - 状态会变为"正在录音..."

5. **停止录音**
   - 点击"停止录音"按钮
   - 会听到"滴"的提示音
   - 转写结果会显示在右侧文本框

6. **查看结果**
   - 左侧：实时转写结果（每 5 秒更新）
   - 右侧：完整文本
   - 底部：统计信息（录音时长、字符数、转写次数）

7. **复制文本**
   - 点击"复制到剪贴板"按钮
   - 或点击"复制全部"按钮

8. **清空内容**
   - 点击"清空剪贴板"按钮

## GPU 加速

如果你有 NVIDIA GPU（如 RTX 3080）：

1. 确保已安装 NVIDIA 驱动
2. 安装 CUDA 工具包（可选，PyTorch 会自带）
3. 系统会自动检测并使用 GPU

检查 GPU 是否可用：

```bash
conda activate whisper
python -c "import torch; print('CUDA可用:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A')"
```

## 性能建议

### GPU 加速（推荐配置）
- 模型: `small` 或 `medium`
- 适合长时间转写
- 准确率高

### CPU 运行
- 模型: `tiny` 或 `base`
- 适合快速测试
- 延迟较低

## 常见问题

### 1. 页面无法打开
- 检查服务是否启动
- 检查端口 8000 是否被占用
- 尝试访问 http://127.0.0.1:8000

### 2. 无法找到麦克风
- 检查麦克风是否连接
- 检查系统权限设置
- 尝试以管理员权限运行

### 3. 转写延迟过高
- 使用更小的模型（tiny/base）
- 如果有 GPU，确保 CUDA 正确安装
- 关闭其他占用 GPU 的程序

### 4. 转写准确率低
- 使用更大的模型（small/medium）
- 确保麦克风音质良好
- 减少背景噪音

### 5. 没有提示音
- 检查浏览器是否支持 Web Audio API
- 检查系统音量设置
- 确保浏览器没有静音

## 技术细节

- **前端**: 纯 HTML + JavaScript
- **后端**: FastAPI
- **AI 模型**: OpenAI Whisper
- **音频处理**: PyAudio
- **加速**: CUDA (如果可用)

## 项目结构

```
MyRelaxWhisper/
├── api.py                    # FastAPI 服务（入口）
├── audio_capture.py          # 音频捕获
├── transcription_service.py  # 转写服务
├── static/
│   └── index.html           # 网页界面
├── start.bat                # 启动脚本
├── check_cuda.py            # CUDA 检查
└── QUICK_START.md          # 本文档
```

## 下一步

1. 启动服务: `python api.py`
2. 打开浏览器: http://localhost:8000
3. 选择设备，点击"开始录音"
4. 开始说话，查看实时转写结果！
