"""
测试服务器启动
"""
import sys
import time

print("=" * 60)
print("正在启动实时语音转写服务...")
print("=" * 60)

# 导入必要的模块
try:
    print("\n[1/5] 导入模块...")
    from audio_capture import AudioCapture
    print("  ✓ audio_capture")
    from transcription_service import TranscriptionService, ClipboardManager
    print("  ✓ transcription_service")
    from fastapi import FastAPI
    import uvicorn
    print("  ✓ fastapi & uvicorn")
except Exception as e:
    print(f"  ✗ 导入失败: {e}")
    sys.exit(1)

# 初始化组件
try:
    print("\n[2/5] 初始化音频捕获...")
    audio_capture = AudioCapture()
    print("  ✓ 音频捕获初始化成功")

    print("\n[3/5] 列出音频设备...")
    devices = audio_capture.list_devices()
    print(f"  ✓ 找到 {len(devices)} 个音频设备:")
    for i, device in enumerate(devices):
        print(f"    [{i}] {device['name']}")

    print("\n[4/5] 初始化转写服务...")
    transcription_service = TranscriptionService(model_size="tiny", language="zh")
    print("  ✓ 转写服务初始化成功")

    print("\n[5/5] 初始化剪贴板管理器...")
    clipboard_manager = ClipboardManager()
    print("  ✓ 剪贴板管理器初始化成功")

except Exception as e:
    print(f"  ✗ 初始化失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("所有组件初始化成功！")
print("=" * 60)

print("\n现在启动 FastAPI 服务器...")
print("访问地址: http://localhost:8000")
print("按 Ctrl+C 停止服务器")
print("=" * 60)

# 导入并启动 API
from api import app
uvicorn.run(app, host="0.0.0.0", port=8000)
