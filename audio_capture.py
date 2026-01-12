"""
音频捕获模块 - 实时麦克风音频流捕获
"""
import pyaudio
import numpy as np
from collections import deque
from threading import Thread, Event
import time


class AudioCapture:
    """实时音频捕获类"""

    def __init__(self, sample_rate=16000, chunk_duration=5, channels=1):
        """
        初始化音频捕获

        Args:
            sample_rate: 采样率 (Whisper推荐16000Hz)
            chunk_duration: 每个音频块的持续时间(秒)
            channels: 声道数
        """
        self.sample_rate = sample_rate
        self.chunk_duration = chunk_duration
        self.channels = channels
        self.chunk_size = int(sample_rate * chunk_duration)

        self.audio = pyaudio.PyAudio()
        self.stream = None
        self.is_recording = Event()
        self.audio_queue = deque(maxlen=10)  # 缓冲最近10个音频块

        self.recording_thread = None

    def list_devices(self):
        """列出所有可用的音频输入设备"""
        devices = []
        for i in range(self.audio.get_device_count()):
            info = self.audio.get_device_info_by_index(i)
            if info['maxInputChannels'] > 0:
                devices.append({
                    'index': i,
                    'name': info['name'],
                    'channels': info['maxInputChannels'],
                    'sample_rate': int(info['defaultSampleRate'])
                })
        return devices

    def start_recording(self, device_index=None):
        """
        开始录音

        Args:
            device_index: 设备索引，None则使用默认设备
        """
        if self.is_recording.is_set():
            return False

        self.is_recording.set()

        def record_audio():
            """录音线程函数"""
            try:
                self.stream = self.audio.open(
                    format=pyaudio.paInt16,
                    channels=self.channels,
                    rate=self.sample_rate,
                    input=True,
                    input_device_index=device_index,
                    frames_per_buffer=1024
                )
                self.stream.start_stream()

                print(f"开始录音 - 设备: {device_index or '默认'}, 采样率: {self.sample_rate}Hz")

                while self.is_recording.is_set():
                    try:
                        # 读取音频数据
                        frames = []
                        for _ in range(0, int(self.sample_rate / 1024 * self.chunk_duration)):
                            data = self.stream.read(1024, exception_on_overflow=False)
                            frames.append(data)

                        # 将字节数据转换为numpy数组
                        audio_data = np.frombuffer(b''.join(frames), dtype=np.int16)
                        audio_data = audio_data.astype(np.float32) / 32768.0  # 归一化

                        # 添加到队列
                        self.audio_queue.append(audio_data)

                    except Exception as e:
                        print(f"录音错误: {e}")
                        break

            except Exception as e:
                print(f"打开音频流失败: {e}")
            finally:
                if self.stream:
                    self.stream.stop_stream()
                    self.stream.close()

        # 启动录音线程
        self.recording_thread = Thread(target=record_audio, daemon=True)
        self.recording_thread.start()

        return True

    def stop_recording(self):
        """停止录音"""
        if not self.is_recording.is_set():
            return False

        self.is_recording.clear()

        if self.recording_thread:
            self.recording_thread.join(timeout=2)

        return True

    def get_audio_chunk(self):
        """获取最新的音频块"""
        if self.audio_queue:
            return self.audio_queue.pop()
        return None

    def get_latest_audio(self):
        """获取最新的音频数据（不删除）"""
        if self.audio_queue:
            return self.audio_queue[-1]
        return None

    def is_active(self):
        """检查是否正在录音"""
        return self.is_recording.is_set()

    def __del__(self):
        """清理资源"""
        self.stop_recording()
        self.audio.terminate()
