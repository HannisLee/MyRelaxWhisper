# 实时语音转写系统 (MyRelaxWhisper)

基于 Whisper 和 FastAPI 的实时语音转写系统，可以将麦克风输入实时转换为文字并自动复制到剪贴板。

## 功能特性

- 实时语音转写 (使用 OpenAI Whisper 模型)
- 自动复制转写文本到剪贴板
- 支持多种音频输入设备选择
- 提供 FastAPI RESTful API
- 支持多种 Whisper 模型大小 (tiny/base/small/medium/large)
- 支持中英文等多种语言

## 环境要求

- Python 3.10+
- Conda 环境
- Windows 系统 (PyAudio 支持)

## 安装步骤

### 1. 创建 Conda 环境

```bash
conda create -n whisper python=3.10 -y
conda activate whisper
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. Windows 下 PyAudio 安装

如果 PyAudio 安装失败，可以从预编译 wheel 安装:

```bash
pip pip install pipwin
pipwin install pyaudio
```

## 使用方法

### 方式一: 命令行模式

直接运行主程序，使用交互式命令行界面:

```bash
conda activate whisper
python main.py
```

使用说明:
1. 程序会列出所有可用的音频输入设备
2. 输入设备编号或直接回车使用默认设备
3. 开始说话，转写结果会实时显示并自动复制到剪贴板
4. 按 Ctrl+C 停止录音

### 方式二: FastAPI 服务模式

启动 FastAPI 服务，通过 API 控制转写:

```bash
conda activate whisper
python api.py
```

或使用 uvicorn:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

API 文档访问: http://localhost:8000/docs

## API 端点

### 获取音频设备列表

```bash
GET /api/devices
```

响应示例:
```json
[
  {
    "index": 0,
    "name": "麦克风 (Realtek High Definition Audio)",
    "channels": 2,
    "sample_rate": 48000
  }
]
```

### 开始录音和转写

```bash
POST /api/start
Content-Type: application/json

{
  "device_index": 0,
  "model_size": "base",
  "language": "zh"
}
```

参数说明:
- `device_index`: 音频设备索引 (可选，默认使用默认设备)
- `model_size`: Whisper 模型大小 (可选，默认 "base")
  - 可选值: tiny, base, small, medium, large
  - 模型越大，转写越准确，但速度越慢
- `language`: 语言代码 (可选，默认 "zh")
  - zh: 中文
  - en: 英文

### 停止录音和转写

```bash
POST /api/stop
```

### 获取状态

```bash
GET /api/status
```

响应示例:
```json
{
  "is_recording": true,
  "is_transcribing": true,
  "current_text": "这是转写的文本内容..."
}
```

### 获取剪贴板内容

```bash
GET /api/clipboard
```

### 清空剪贴板

```bash
POST /api/clipboard/clear
```

## 项目结构

```
MyRelaxWhisper/
├── main.py                      # 主程序入口
├── api.py                       # FastAPI 服务
├── audio_capture.py             # 音频捕获模块
├── transcription_service.py     # 转写服务模块
├── requirements.txt             # 依赖列表
└── README.md                    # 项目说明
```

## 模型说明

Whisper 提供多种规模的模型:

| 模型 | 参数量 | 内存需求 | 速度 | 准确率 |
|------|--------|----------|------|--------|
| tiny | 39M | ~1GB | 最快 | 较低 |
| base | 74M | ~1GB | 快 | 中等 |
| small | 244M | ~2GB | 中等 | 较高 |
| medium | 769M | ~5GB | 慢 | 高 |
| large | 1550M | ~10GB | 最慢 | 最高 |

推荐:
- 一般使用: `base` 或 `small`
- 追求准确率: `medium` 或 `large`
- 低配置设备: `tiny`

## 配置建议

### 音频参数

在 `audio_capture.py` 中可以调整:
- `sample_rate`: 采样率 (Whisper 推荐 16000Hz)
- `chunk_duration`: 音频块持续时间 (默认 5 秒)
  - 越短延迟越低，但可能影响准确率
  - 越长准确率越高，但延迟增加

### 转写参数

在 `transcription_service.py` 中可以调整:
- `model_size`: 模型大小
- `language`: 语言设置

## 常见问题

### 1. 无法找到音频设备

- 检查系统麦克风是否正常工作
- 确认 PyAudio 正确安装
- 尝试以管理员权限运行

### 2. 转写延迟过高

- 使用更小的模型 (tiny/base)
- 减小 `chunk_duration` 参数
- 如果有 GPU，确保 CUDA 正确安装

### 3. 转写准确率低

- 使用更大的模型 (small/medium)
- 确保麦克风音质良好
- 减少背景噪音

### 4. 剪贴板无法更新

- Windows 下可能需要安装 `pywin32`:
  ```bash
  pip install pywin32
  ```

## 技术栈

- **语音识别**: OpenAI Whisper
- **Web 框架**: FastAPI
- **音频处理**: PyAudio
- **深度学习**: PyTorch
- **剪贴板**: pyperclip

## 许可证

MIT License

## 致谢

- OpenAI Whisper: https://github.com/openai/whisper
- FastAPI: https://fastapi.tiangolo.com
