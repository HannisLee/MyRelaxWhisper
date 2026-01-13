# Wispr - 实时语音转录工具

基于 OpenAI Whisper 的 Windows 桌面语音转录应用，支持实时麦克风输入和历史记录管理。

## 功能特性

- **实时转录**: 使用麦克风实时转录语音为文字
- **双后端支持**: OpenAI Whisper (主要) + Hugging Face (可扩展)
- **历史记录**: 自动保存所有转录记录到本地数据库
- **搜索功能**: 在历史记录中搜索特定内容
- **导出功能**: 导出历史记录为 TXT 或 JSON 格式
- **多语言**: 支持中文、英文和自动检测
- **模型选择**: 5 种 Whisper 模型大小可选
- **GPU 加速**: 自动检测并使用 CUDA (如果可用)
- **VAD 支持**: 可选的语音活动检测，减少静音转录

## 项目结构

```
Wispr/
├── main.py                 # 应用入口
├── ui/
│   ├── __init__.py
│   ├── main_window.py      # 主窗口 (wxPython)
│   ├── history_panel.py    # 历史记录面板
│   └── settings_panel.py   # 设置面板
├── core/
│   ├── __init__.py
│   ├── transcriber.py      # 转录引擎基类
│   ├── whisper_backend.py  # Whisper 后端
│   ├── hf_backend.py       # Hugging Face 后端接口
│   └── audio_capture.py    # 音频采集模块
├── storage/
│   ├── __init__.py
│   ├── database.py         # SQLite 数据库管理
│   └── models.py           # 数据模型
├── utils/
│   ├── __init__.py
│   └── config.py           # 配置管理
└── requirements.txt
```

## 安装

### 1. 克隆项目

```bash
git clone <repository-url>
cd Wispr
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 安装 PyAudio (Windows)

```bash
pip install pipwin
pipwin install pyaudio
```

## 使用方法

### 启动应用

```bash
python Wispr/main.py
```

或者使用 Python 模块方式:

```bash
python -m Wispr.main
```

### 基本操作

1. **开始转录**: 点击"开始录制"按钮
2. **停止转录**: 点击"停止录制"按钮
3. **查看历史**: 点击"历史记录"按钮查看所有转录
4. **设置**: 点击"设置"按钮配置模型、语言等
5. **导出**: 点击"导出"按钮将历史记录导出为文件

## 配置

### Whisper 模型选择

| 模型 | 大小 | 内存 | 速度 | 准确率 |
|------|------|------|------|--------|
| tiny | 39M | ~1GB | 最快 | ~70% |
| base | 74M | ~1GB | 快 | ~85% |
| small | 244M | ~2GB | 中等 | ~90% |
| medium | 769M | ~5GB | 慢 | ~93% |
| large | 1.5GB | ~10GB | 最慢 | ~95% |

### 语言设置

- `zh` - 中文
- `en` - 英文
- `auto` - 自动检测

### 设备设置

- `auto` - 自动选择 (CUDA 可用时使用 GPU)
- `cpu` - 强制使用 CPU
- `cuda` - 强制使用 CUDA GPU

## 数据存储

### 数据库位置

```
~/.wispr/wispr.db
```

### 配置文件

```
~/.wispr/config.json
```

### 日志文件

```
~/.wispr/wispr.log
```

## Hugging Face 后端扩展

`core/hf_backend.py` 提供了 Hugging Face 后端的接口。用户可以扩展 `HFBackend` 类来实现自己的模型。

### 推荐的中文 ASR 模型

```python
# Wav2Vec2 XLSR-53 中文
"facebook/wav2vec2-large-xlsr-53-chinese-zh-cn"

# 阿里 Paraformer
"alibaba-damo-academic/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch"

# FunASR
"damo-speech/funasr"
```

## 常见问题

### Q: PyAudio 安装失败

A: 在 Windows 上，使用以下方式安装:

```bash
pip install pipwin
pipwin install pyaudio
```

### Q: CUDA 不可用

A: 确保安装了支持 CUDA 的 PyTorch:

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Q: 转录结果不准确

A: 尝试:
1. 使用更大的模型 (small/medium)
2. 确保音频采样率设置为 16000Hz
3. 在安静环境中使用麦克风

## 开发

### 代码结构

- `TranscriberBase`: 转录引擎抽象基类
- `WhisperBackend`: OpenAI Whisper 实现
- `HFBackend`: Hugging Face 模型接口
- `AudioCapture`: 音频采集 (支持 VAD)
- `Database`: SQLite 数据库管理
- `Config`: 配置文件管理

### 扩展新的转录后端

1. 继承 `TranscriberBase`
2. 实现 `load_model()`, `transcribe()`, `unload_model()` 方法
3. 在设置面板中添加选项

## 许可证

MIT License

## 致谢

- [OpenAI Whisper](https://github.com/openai/whisper) - 强大的语音识别模型
- [wxPython](https://wxpython.org/) - Python GUI 框架
- [PyAudio](https://people.csail.mit.edu/hubert/pyaudio/) - 音频 I/O 库
