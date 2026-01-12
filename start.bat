@echo off
echo ======================================
echo   实时语音转写系统 - Web 版
echo ======================================
echo.
echo 正在启动服务...
echo.

REM 激活 conda 环境
call conda activate whisper

REM 检查 CUDA 是否可用
python -c "import torch; print('CUDA 可用:', torch.cuda.is_available()); print('CUDA 版本:', torch.version.cuda if torch.cuda.is_available() else 'N/A'); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A')"

echo.
echo 服务启动成功!
echo.
echo 请在浏览器中打开: http://localhost:8000
echo.
echo 按 Ctrl+C 停止服务
echo ======================================
echo.

REM 启动 FastAPI 服务
python api.py

pause
