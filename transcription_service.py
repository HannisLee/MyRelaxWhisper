"""
语音转写服务 - 使用 Whisper 模型
"""
import whisper
import torch
import numpy as np
from threading import Thread, Lock
from queue import Queue
import time


class TranscriptionService:
    """Whisper 语音转写服务"""

    def __init__(self, model_size="base", device=None, language="zh"):
        """
        初始化转写服务

        Args:
            model_size: Whisper模型大小 (tiny, base, small, medium, large)
            device: 计算设备 (cuda/cpu)，None则自动检测
            language: 语言代码 (zh=中文, en=英文)
        """
        self.model_size = model_size
        self.language = language

        # 详细的CUDA检测
        print("=" * 50)
        print("CUDA 环境检查:")
        print(f"  PyTorch版本: {torch.__version__}")
        print(f"  CUDA可用: {torch.cuda.is_available()}")

        if torch.cuda.is_available():
            print(f"  CUDA版本: {torch.version.cuda}")
            print(f"  GPU数量: {torch.cuda.device_count()}")
            print(f"  GPU名称: {torch.cuda.get_device_name(0)}")
            self.device = device or "cuda"
            print(f"  使用设备: CUDA (GPU)")
        else:
            self.device = device or "cpu"
            print(f"  使用设备: CPU (警告: 推理速度较慢)")
            if device == "cuda":
                print("  ✗ 错误: 请求使用CUDA但CUDA不可用！")
        print("=" * 50)

        print(f"加载 Whisper 模型: {model_size}")
        import time
        start_load = time.time()
        self.model = whisper.load_model(model_size, device=self.device)
        load_time = time.time() - start_load
        print(f"模型加载完成，耗时: {load_time:.2f}秒")

        # 验证模型是否在正确的设备上
        if hasattr(self.model, 'model'):
            for name, param in list(self.model.model.named_parameters())[:1]:
                print(f"模型参数设备: {param.device}")
                break

        # 预热模型（第一次推理较慢）
        print("预热模型...")
        warmup_audio = np.zeros(16000, dtype=np.float32)
        fp16_param = False if self.device == "cpu" else True
        _ = self.model.transcribe(warmup_audio, fp16=fp16_param)
        print("预热完成，模型已就绪！\n")

        self.transcription_queue = Queue(maxsize=5)
        self.is_running = False
        self.result_callback = None
        self.lock = Lock()

        self.transcription_thread = None

    def transcribe_audio(self, audio_data):
        """
        转写音频数据

        Args:
            audio_data: numpy音频数组 (float32, 归一化到[-1, 1])

        Returns:
            转写文本
        """
        try:
            # 确保音频数据格式正确
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32)

            # Whisper转写
            result = self.model.transcribe(
                audio_data,
                language=self.language,
                fp16=False if self.device == "cpu" else True
            )

            text = result['text'].strip()
            return text if text else None

        except Exception as e:
            print(f"转写错误: {e}")
            return None

    def start_continuous_transcription(self, callback):
        """
        启动连续转写

        Args:
            callback: 转写结果回调函数
        """
        if self.is_running:
            return False

        self.result_callback = callback
        self.is_running = True

        def transcribe_loop():
            """转写循环"""
            while self.is_running:
                try:
                    if not self.transcription_queue.empty():
                        audio_data = self.transcription_queue.get(timeout=1)

                        # 执行转写
                        text = self.transcribe_audio(audio_data)

                        if text and self.result_callback:
                            self.result_callback(text)

                    else:
                        time.sleep(0.1)

                except Exception as e:
                    print(f"转写循环错误: {e}")
                    time.sleep(0.5)

        # 启动转写线程
        self.transcription_thread = Thread(target=transcribe_loop, daemon=True)
        self.transcription_thread.start()

        return True

    def stop_continuous_transcription(self):
        """停止连续转写"""
        self.is_running = False

        if self.transcription_thread:
            self.transcription_thread.join(timeout=2)

    def add_audio(self, audio_data):
        """
        添加音频到转写队列

        Args:
            audio_data: numpy音频数组
        """
        try:
            if not self.transcription_queue.full():
                self.transcription_queue.put(audio_data)
            else:
                print("转写队列已满，跳过此音频块")
        except Exception as e:
            print(f"添加音频失败: {e}")

    def is_busy(self):
        """检查转写队列是否繁忙"""
        return not self.transcription_queue.empty()


class ClipboardManager:
    """剪贴板管理器"""

    def __init__(self):
        self.current_text = ""
        self.lock = Lock()

    def append_text(self, text):
        """
        追加文本到剪贴板

        Args:
            text: 要追加的文本
        """
        with self.lock:
            self.current_text += text
            self.update_clipboard()

    def update_clipboard(self):
        """更新系统剪贴板"""
        try:
            import pyperclip
            pyperclip.copy(self.current_text)
        except Exception as e:
            print(f"更新剪贴板失败: {e}")

    def clear(self):
        """清空内容"""
        with self.lock:
            self.current_text = ""
            self.update_clipboard()

    def get_text(self):
        """获取当前文本"""
        with self.lock:
            return self.current_text
