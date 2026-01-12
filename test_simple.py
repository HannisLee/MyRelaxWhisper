# -*- coding: utf-8 -*-
"""
Simple test for the transcription service
"""
import sys
import os

# Set UTF-8 encoding for Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

print("=" * 50)
print("Testing Transcription System")
print("=" * 50)

try:
    print("\n[1/4] Importing modules...")
    import torch
    print(f"  PyTorch version: {torch.__version__}")
    print(f"  CUDA available: {torch.cuda.is_available()}")

    from audio_capture import AudioCapture
    print("  audio_capture: OK")

    from transcription_service import TranscriptionService, ClipboardManager
    print("  transcription_service: OK")

    print("\n[2/4] Initializing audio capture...")
    audio = AudioCapture()
    devices = audio.list_devices()
    print(f"  Found {len(devices)} audio devices")
    for i, dev in enumerate(devices):
        print(f"    [{i}] {dev['name']}")

    print("\n[3/4] Testing transcription service (tiny model)...")
    transcriber = TranscriptionService(model_size="tiny", language="zh")
    print("  Transcription service: OK")

    print("\n[4/4] Testing clipboard manager...")
    clipboard = ClipboardManager()
    clipboard.append_text("Test ")
    clipboard.append_text("message")
    text = clipboard.get_text()
    print(f"  Clipboard text: '{text}'")
    assert text == "Test message", "Clipboard test failed!"
    print("  Clipboard manager: OK")

    print("\n" + "=" * 50)
    print("All tests passed!")
    print("=" * 50)
    print("\nYou can now start the server with:")
    print("  python api.py")
    print("\nOr use the web interface at:")
    print("  http://localhost:8000")

except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
