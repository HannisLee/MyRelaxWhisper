@echo off
REM 激活 conda 环境并启动 FastAPI 服务
call conda activate whisper
python api.py
