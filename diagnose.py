"""
快速诊断脚本 - 检查所有关键组件
"""
import sys

def check_python_version():
    print(f"Python 版本: {sys.version}")

def check_imports():
    """检查所有必需的库"""
    print("\n" + "="*50)
    print("检查依赖库...")
    print("="*50)

    libraries = {
        'torch': 'PyTorch',
        'whisper': 'OpenAI Whisper',
        'pyaudio': 'PyAudio',
        'fastapi': 'FastAPI',
        'uvicorn': 'Uvicorn',
        'numpy': 'NumPy',
    }

    missing = []
    for module, name in libraries.items():
        try:
            if module == 'torch':
                import torch
                print(f"✓ {name}: {torch.__version__}")
                print(f"  CUDA可用: {torch.cuda.is_available()}")
                if torch.cuda.is_available():
                    print(f"  GPU: {torch.cuda.get_device_name(0)}")
            elif module == 'whisper':
                import whisper
                print(f"✓ {name}: 已安装")
            else:
                __import__(module)
                print(f"✓ {name}: 已安装")
        except ImportError as e:
            print(f"✗ {name}: 未安装")
            missing.append(module)

    if missing:
        print(f"\n缺少以下库: {', '.join(missing)}")
        print("安装命令: pip install", ' '.join(missing))
        return False
    return True

def check_audio_devices():
    """检查音频设备"""
    print("\n" + "="*50)
    print("检查音频设备...")
    print("="*50)

    try:
        import pyaudio
        audio = pyaudio.PyAudio()
        device_count = audio.get_device_count()

        print(f"✓ 检测到 {device_count} 个音频设备")

        input_devices = []
        for i in range(device_count):
            info = audio.get_device_info_by_index(i)
            if info['maxInputChannels'] > 0:
                input_devices.append((i, info['name']))

        print(f"✓ 找到 {len(input_devices)} 个输入设备:")
        for idx, name in input_devices[:5]:  # 只显示前5个
            print(f"  [{idx}] {name}")

        if len(input_devices) > 5:
            print(f"  ... 还有 {len(input_devices) - 5} 个设备")

        audio.terminate()
        return len(input_devices) > 0

    except Exception as e:
        print(f"✗ 音频设备检查失败: {e}")
        return False

def check_whisper_model():
    """检查Whisper模型"""
    print("\n" + "="*50)
    print("检查 Whisper 模型...")
    print("="*50)

    try:
        import whisper
        import time

        print("加载 tiny 模型...")
        start = time.time()
        model = whisper.load_model("tiny")
        load_time = time.time() - start
        print(f"✓ 模型加载成功 (耗时: {load_time:.2f}秒)")

        # 测试推理
        import numpy as np
        test_audio = np.zeros(16000, dtype=np.float32)
        start = time.time()
        result = model.transcribe(test_audio)
        infer_time = time.time() - start
        print(f"✓ 推理测试成功 (耗时: {infer_time:.2f}秒)")

        return True

    except Exception as e:
        print(f"✗ Whisper 模型检查失败: {e}")
        return False

def check_api():
    """检查API代码"""
    print("\n" + "="*50)
    print("检查 API 代码...")
    print("="*50)

    import os
    files = {
        'api.py': 'FastAPI 主程序',
        'audio_capture.py': '音频捕获模块',
        'transcription_service.py': '转写服务模块',
        'static/index.html': '前端页面'
    }

    all_exist = True
    for file, desc in files.items():
        if os.path.exists(file):
            size = os.path.getsize(file) / 1024
            print(f"✓ {desc} ({file}): {size:.1f}KB")
        else:
            print(f"✗ {desc} ({file}): 不存在")
            all_exist = False

    return all_exist

def main():
    print("="*50)
    print("语音转写系统 - 诊断工具")
    print("="*50)
    check_python_version()

    results = {
        '依赖库': check_imports(),
        '音频设备': check_audio_devices(),
        'Whisper模型': check_whisper_model(),
        'API代码': check_api()
    }

    print("\n" + "="*50)
    print("诊断结果总结")
    print("="*50)

    for name, passed in results.items():
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"{name}: {status}")

    all_passed = all(results.values())
    if all_passed:
        print("\n✓ 所有检查通过！")
        print("\n启动服务:")
        print("  python api.py")
        print("\n然后访问: http://localhost:8000")
    else:
        print("\n✗ 部分检查失败，请先解决以上问题")
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())
