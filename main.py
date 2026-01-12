"""
主应用程序 - 实时语音转写到剪贴板
"""
import time
import threading
from audio_capture import AudioCapture
from transcription_service import TranscriptionService, ClipboardManager


def main():
    """主函数"""
    print("=" * 50)
    print("实时语音转写系统 - Whisper")
    print("=" * 50)

    # 初始化组件
    audio_capture = AudioCapture(sample_rate=16000, chunk_duration=5)
    transcription_service = TranscriptionService(model_size="base", language="zh")
    clipboard_manager = ClipboardManager()

    # 列出可用设备
    print("\n可用音频输入设备:")
    devices = audio_capture.list_devices()

    if not devices:
        print("错误: 未找到可用的音频输入设备!")
        return

    for i, device in enumerate(devices):
        print(f"  [{i}] {device['name']} (声道: {device['channels']}, 采样率: {device['sample_rate']}Hz)")

    # 选择设备
    print("\n选择设备 (直接回车使用默认设备):")
    choice = input("> ").strip()

    device_index = None
    if choice.isdigit():
        idx = int(choice)
        if 0 <= idx < len(devices):
            device_index = devices[idx]['index']
        else:
            print("无效的选择，使用默认设备")
    elif choice:
        print("无效的输入，使用默认设备")

    # 转写结果回调
    def on_transcription(text: str):
        print(f"\n[转写] {text}")
        clipboard_manager.append_text(text + " ")
        print(f"[剪贴板] 已更新 (总长度: {len(clipboard_manager.get_text())} 字符)", end="\n> ")

    # 启动服务
    print("\n正在启动服务...")
    transcription_service.start_continuous_transcription(on_transcription)

    print("正在启动录音...")
    if not audio_capture.start_recording(device_index=device_index):
        print("启动录音失败!")
        return

    print("\n" + "=" * 50)
    print("录音已开始! 请开始说话...")
    print("按 Ctrl+C 停止录音")
    print("=" * 50 + "\n")

    # 音频处理线程
    def process_audio():
        while audio_capture.is_active():
            audio_data = audio_capture.get_audio_chunk()
            if audio_data is not None:
                transcription_service.add_audio(audio_data)

    processing_thread = threading.Thread(target=process_audio, daemon=True)
    processing_thread.start()

    # 主循环
    try:
        while audio_capture.is_active():
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\n正在停止...")

    # 清理资源
    print("停止录音...")
    audio_capture.stop_recording()

    print("停止转写...")
    transcription_service.stop_continuous_transcription()

    print("\n" + "=" * 50)
    print(f"完整转写文本:")
    print("=" * 50)
    print(clipboard_manager.get_text())
    print("=" * 50)
    print(f"\n文本已复制到剪贴板 (共 {len(clipboard_manager.get_text())} 字符)")


if __name__ == "__main__":
    main()
