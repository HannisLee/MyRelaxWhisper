"""
检查 CUDA 和 GPU 可用性
"""
import torch

print("=" * 50)
print("CUDA 环境检查")
print("=" * 50)

print(f"\nPyTorch 版本: {torch.__version__}")
print(f"CUDA 可用: {torch.cuda.is_available()}")

if torch.cuda.is_available():
    print(f"CUDA 版本: {torch.version.cuda}")
    print(f"GPU 数量: {torch.cuda.device_count()}")
    print(f"当前 GPU: {torch.cuda.current_device()}")
    print(f"GPU 名称: {torch.cuda.get_device_name(0)}")
    print(f"GPU 显存: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")

    # 测试 GPU
    print("\n测试 GPU 计算...")
    x = torch.randn(1000, 1000).cuda()
    y = torch.randn(1000, 1000).cuda()
    z = torch.matmul(x, y)
    print("GPU 测试成功!")
else:
    print("\n未检测到 CUDA，将使用 CPU")

print("=" * 50)
