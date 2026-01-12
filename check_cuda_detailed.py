"""
详细检查CUDA环境
"""
import sys

print("=" * 60)
print("CUDA 环境详细检查")
print("=" * 60)

# 检查PyTorch
try:
    import torch
    print(f"✓ PyTorch 版本: {torch.__version__}")
    print(f"✓ CUDA 编译版本: {torch.version.cuda}")
    print(f"✓ CUDA 可用: {torch.cuda.is_available()}")

    if torch.cuda.is_available():
        print(f"✓ CUDA 设备数量: {torch.cuda.device_count()}")
        print(f"✓ 当前 CUDA 设备: {torch.cuda.current_device()}")
        print(f"✓ 设备名称: {torch.cuda.get_device_name(0)}")
        print(f"✓ 设备能力: {torch.cuda.get_device_capability(0)}")

        # 测试GPU计算
        print("\n测试GPU计算...")
        device = torch.device("cuda")
        x = torch.randn(1000, 1000).to(device)
        y = torch.randn(1000, 1000).to(device)
        z = torch.matmul(x, y)
        print(f"✓ GPU计算测试成功，结果在设备: {z.device}")
    else:
        print("✗ CUDA 不可用！")
        print("\n可能的原因:")
        print("1. 安装了CPU版本的PyTorch")
        print("2. NVIDIA驱动未正确安装")
        print("3. CUDA toolkit未安装或版本不匹配")

except ImportError as e:
    print(f"✗ PyTorch 未安装: {e}")
    sys.exit(1)

# 检查Whisper
try:
    import whisper
    print(f"\n✓ Whisper 已安装")
    print(f"✓ Whisper 版本: {whisper.__version__ if hasattr(whisper, '__version__') else 'unknown'}")

    # 测试加载模型到GPU
    if torch.cuda.is_available():
        print("\n测试加载 Whisper 模型到 GPU...")
        import time

        start = time.time()
        model = whisper.load_model("tiny", device="cuda")
        load_time = time.time() - start
        print(f"✓ 模型加载时间: {load_time:.2f}秒")

        # 检查模型设备
        if hasattr(model, 'device'):
            print(f"✓ 模型设备: {model.device}")
        elif hasattr(model, 'model'):
            # 检查内部模型的设备
            for name, param in list(model.model.named_parameters())[:1]:
                print(f"✓ 模型参数设备: {param.device}")
                break

        # 测试推理
        print("\n测试 GPU 推理...")
        import numpy as np

        # 创建测试音频（1秒静音）
        audio = np.zeros(16000, dtype=np.float32)

        start = time.time()
        result = model.transcribe(audio, fp16=True)
        inference_time = time.time() - start
        print(f"✓ GPU 推理时间: {inference_time:.2f}秒")

        # 对比CPU
        print("\n对比 CPU 推理...")
        model_cpu = whisper.load_model("tiny", device="cpu")
        start = time.time()
        result_cpu = model_cpu.transcribe(audio, fp16=False)
        cpu_time = time.time() - start
        print(f"✓ CPU 推理时间: {cpu_time:.2f}秒")
        print(f"✓ GPU 加速比: {cpu_time/inference_time:.1f}x")

except ImportError as e:
    print(f"✗ Whisper 未安装: {e}")

# 检查cuDNN
if torch.cuda.is_available():
    print(f"\n✓ cuDNN 可用: {torch.backends.cudnn.is_available()}")
    print(f"✓ cuDNN 版本: {torch.backends.cudnn.version()}")

print("\n" + "=" * 60)
print("检查完成")
print("=" * 60)