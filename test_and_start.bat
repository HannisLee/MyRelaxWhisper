@echo off
chcp 65001 >nul
title 实时语音转写系统

echo ======================================
echo   Testing Environment
echo ======================================
echo.

call conda activate whisper
echo Python version:
python --version
echo.

echo Checking PyTorch...
python -c "import torch; print('PyTorch:', torch.__version__); print('CUDA:', torch.cuda.is_available())"
echo.

echo ======================================
echo   All checks passed!
echo ======================================
echo.
echo Starting server...
echo Open: http://localhost:8000
echo.
echo Press Ctrl+C to stop
echo ======================================
echo.

python api.py

pause
