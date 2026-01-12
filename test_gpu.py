"""
快速测试GPU加速
运行这个脚本来验证Whisper是否在GPU上运行
"""
import torch
import whisper
import numpy as np
import time

print("=" * 60)
print("Whisper GPU 加速测试")
print("=" * 60)

# 检查CUDA
cuda_available = torch.cuda.is_available()
print(f"\n1. CUDA 可用: {cuda_available}")

if cuda_available:
    print(f"   GPU: {torch.cuda.get_device_name(0)}")
    print(f"   CUDA 版本: {torch.version.cuda}")
else:
    print("   ✗ 警告: CUDA 不可用，将使用 CPU")
    print("   请安装 CUDA 版本的 PyTorch:")
    print("   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118")

# 测试不同设备
devices = []
if cuda_available:
    devices.append(("cuda", True))  # GPU with fp16
    devices.append(("cuda", False))  # GPU without fp16
devices.append(("cpu", False))  # CPU

results = []

print(f"\n2. 性能测试 (使用 tiny 模型):")
print("-" * 60)

# 创建测试音频（5秒）
test_audio = np.random.randn(16000 * 5).astype(np.float32) * 0.1

for device, fp16 in devices:
    fp16_str = "fp16" if fp16 else "fp32"
    print(f"\n测试: {device} + {fp16_str}")

    try:
        # 加载模型
        start = time.time()
        model = whisper.load_model("tiny", device=device)
        load_time = time.time() - start

        # 推理测试
        start = time.time()
        _ = model.transcribe(test_audio, fp16=fp16)
        infer_time = time.time() - start

        results.append({
            "device": device,
            "fp16": fp16,
            "load_time": load_time,
            "infer_time": infer_time
        })

        print(f"  模型加载: {load_time:.2f}秒")
        print(f"  推理时间: {infer_time:.2f}秒")

    except Exception as e:
        print(f"  ✗ 错误: {e}")

# 总结
print("\n" + "=" * 60)
print("性能总结:")
print("-" * 60)

if len(results) >= 2:
    cpu_result = next((r for r in results if r["device"] == "cpu"), None)
    gpu_result = next((r for r in results if r["device"] == "cuda"), None)

    if cpu_result and gpu_result:
        speedup = cpu_result["infer_time"] / gpu_result["infer_time"]
        print(f"GPU 加速比: {speedup:.1f}x")

        if speedup > 2:
            print("✓ GPU 加速正常工作！")
        else:
            print("✗ GPU 加速效果不明显，可能存在问题")

print("=" * 60)
