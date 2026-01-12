"""
FastAPI 后端服务 - 提供语音转写API
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn

from audio_capture import AudioCapture
from transcription_service import TranscriptionService, ClipboardManager


app = FastAPI(
    title="实时语音转写服务",
    description="基于 Whisper 的实时语音转写 API",
    version="1.0.0"
)

# 添加CORS支持
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局服务实例
audio_capture = None
transcription_service = None
clipboard_manager = None


class DeviceInfo(BaseModel):
    """设备信息"""
    index: int
    name: str
    channels: int
    sample_rate: int


class StartRecordingRequest(BaseModel):
    """开始录音请求"""
    device_index: Optional[int] = None
    model_size: Optional[str] = "base"
    language: Optional[str] = "zh"


class StatusResponse(BaseModel):
    """状态响应"""
    is_recording: bool
    is_transcribing: bool
    current_text: str


def on_transcription_result(text: str):
    """转写结果回调"""
    print(f"转写结果: {text}")

    # 更新剪贴板
    if clipboard_manager:
        clipboard_manager.append_text(text + " ")


@app.on_event("startup")
async def startup_event():
    """服务启动时初始化"""
    global audio_capture, transcription_service, clipboard_manager

    audio_capture = AudioCapture()
    transcription_service = TranscriptionService()
    clipboard_manager = ClipboardManager()

    print("服务初始化完成")


@app.on_event("shutdown")
async def shutdown_event():
    """服务关闭时清理"""
    global audio_capture, transcription_service

    if audio_capture and audio_capture.is_active():
        audio_capture.stop_recording()

    if transcription_service:
        transcription_service.stop_continuous_transcription()

    print("服务已关闭")


from fastapi.responses import FileResponse
import os

@app.get("/")
async def root():
    """根路径 - 返回前端页面"""
    static_file = os.path.join(os.path.dirname(__file__), "static", "index.html")
    if os.path.exists(static_file):
        return FileResponse(static_file)
    return {
        "message": "实时语音转写服务",
        "version": "1.0.0",
        "endpoints": {
            "devices": "/api/devices",
            "start": "/api/start",
            "stop": "/api/stop",
            "status": "/api/status",
            "clipboard": "/api/clipboard",
            "text": "/api/text"
        }
    }


@app.get("/api/devices", response_model=List[DeviceInfo])
async def get_devices():
    """获取所有可用的音频输入设备"""
    if not audio_capture:
        raise HTTPException(status_code=500, detail="服务未初始化")

    devices = audio_capture.list_devices()
    return devices


@app.post("/api/start")
async def start_recording(request: StartRecordingRequest):
    """开始录音和转写"""
    global audio_capture, transcription_service

    if not audio_capture or not transcription_service:
        raise HTTPException(status_code=500, detail="服务未初始化")

    if audio_capture.is_active():
        raise HTTPException(status_code=400, detail="已经在录音中")

    try:
        # 重新创建转写服务（如果需要更换模型）
        if request.model_size != transcription_service.model_size:
            transcription_service = TranscriptionService(
                model_size=request.model_size,
                language=request.language
            )

        # 开始录音
        success = audio_capture.start_recording(device_index=request.device_index)
        if not success:
            raise HTTPException(status_code=500, detail="启动录音失败")

        # 启动转写
        transcription_service.start_continuous_transcription(on_transcription_result)

        # 启动音频处理线程
        start_audio_processing()

        return {
            "status": "success",
            "message": "开始录音和转写",
            "device_index": request.device_index,
            "model_size": request.model_size
        }

    except Exception as e:
        # 清理资源
        if audio_capture.is_active():
            audio_capture.stop_recording()
        transcription_service.stop_continuous_transcription()

        raise HTTPException(status_code=500, detail=f"启动失败: {str(e)}")


@app.post("/api/stop")
async def stop_recording():
    """停止录音和转写"""
    global audio_capture, transcription_service

    if not audio_capture or not transcription_service:
        raise HTTPException(status_code=500, detail="服务未初始化")

    if not audio_capture.is_active():
        raise HTTPException(status_code=400, detail="当前没有在录音")

    try:
        # 停止录音
        audio_capture.stop_recording()

        # 停止转写
        transcription_service.stop_continuous_transcription()

        return {
            "status": "success",
            "message": "已停止录音和转写"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"停止失败: {str(e)}")


@app.get("/api/status", response_model=StatusResponse)
async def get_status():
    """获取当前状态"""
    global audio_capture, clipboard_manager

    if not audio_capture or not clipboard_manager:
        raise HTTPException(status_code=500, detail="服务未初始化")

    return StatusResponse(
        is_recording=audio_capture.is_active(),
        is_transcribing=transcription_service.is_running if transcription_service else False,
        current_text=clipboard_manager.get_text()
    )


@app.get("/api/clipboard")
async def get_clipboard():
    """获取剪贴板内容"""
    global clipboard_manager

    if not clipboard_manager:
        raise HTTPException(status_code=500, detail="服务未初始化")

    return {
        "text": clipboard_manager.get_text()
    }


@app.post("/api/clipboard/clear")
async def clear_clipboard():
    """清空剪贴板"""
    global clipboard_manager

    if not clipboard_manager:
        raise HTTPException(status_code=500, detail="服务未初始化")

    clipboard_manager.clear()

    return {
        "status": "success",
        "message": "剪贴板已清空"
    }


def process_audio_stream():
    """处理音频流（在后台运行）"""
    global audio_capture, transcription_service

    while audio_capture and audio_capture.is_active():
        try:
            # 获取最新音频
            audio_data = audio_capture.get_audio_chunk()

            if audio_data is not None and transcription_service:
                # 添加到转写队列
                transcription_service.add_audio(audio_data)

        except Exception as e:
            print(f"处理音频流错误: {e}")


# 启动音频处理线程
import threading
def start_audio_processing():
    """启动音频处理线程"""
    thread = threading.Thread(target=process_audio_stream, daemon=True)
    thread.start()


if __name__ == "__main__":
    # 启动服务
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
