# PowerShell 启动脚本
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  实时语音转写系统 - Web 版" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# 激活 conda 环境
Write-Host "正在激活 conda 环境..." -ForegroundColor Yellow
& conda activate whisper

# 检查环境
Write-Host "检查 Python 环境..." -ForegroundColor Green
python --version

Write-Host "检查 PyTorch..." -ForegroundColor Green
python -c "import torch; print('PyTorch:', torch.__version__); print('CUDA:', torch.cuda.is_available())"

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "启动服务..." -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "请在浏览器中打开: http://localhost:8000" -ForegroundColor White
Write-Host ""
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Yellow
Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# 启动服务
python api.py
