"""Main application window for Wispr."""

import logging
import threading
import time
from typing import Optional

import wx

from ..core.whisper_backend import WhisperBackend
from ..core.audio_capture import AudioCapture, VADAudioCapture
from ..storage.database import Database
from ..storage.models import BackendType
from ..utils.config import Config

logger = logging.getLogger(__name__)


class TranscriptionThread(threading.Thread):
    """Background thread for continuous transcription."""

    def __init__(self, audio_capture: AudioCapture, transcriber: WhisperBackend,
                 on_result: callable, chunk_duration: float = 5.0):
        """Initialize the transcription thread.

        Args:
            audio_capture: Audio capture instance
            transcriber: Transcriber backend
            on_result: Callback function for transcription results
            chunk_duration: Duration of audio per transcription (seconds)
        """
        super().__init__(daemon=True)
        self.audio_capture = audio_capture
        self.transcriber = transcriber
        self.on_result = on_result
        self.chunk_duration = chunk_duration
        self._running = False
        self._stop_event = threading.Event()

    def run(self):
        """Run the transcription loop."""
        self._running = True

        while not self._stop_event.is_set():
            try:
                # Collect audio for the specified duration
                audio_buffer = self.audio_capture.get_audio_buffer(self.chunk_duration)

                if len(audio_buffer) == 0:
                    continue

                # Transcribe the audio
                result = self.transcriber.transcribe(audio_buffer)

                # Call the callback with the result
                if result and result.get("text"):
                    wx.CallAfter(self.on_result, result)

            except Exception as e:
                logger.error(f"Transcription error: {e}")
                wx.CallAfter(self.on_result, {"error": str(e)})

    def stop(self):
        """Stop the transcription thread."""
        self._stop_event.set()
        self._running = False


class MainWindow(wx.Frame):
    """Main application window."""

    def __init__(self, config: Config, db: Database):
        """Initialize the main window.

        Args:
            config: Application configuration
            db: Database instance
        """
        self.config = config
        self.db = db

        # Initialize UI
        size = (config.window_width, config.window_height)
        super().__init__(
            None,
            title="Wispr - 语音转录",
            size=size,
            style=wx.DEFAULT_FRAME_STYLE,
        )

        # State
        self.is_recording = False
        self.transcriber: Optional[WhisperBackend] = None
        self.audio_capture: Optional[AudioCapture] = None
        self.transcription_thread: Optional[TranscriptionThread] = None

        # Build UI
        self._create_ui()
        self._create_menu()
        self._create_status_bar()
        self._bind_events()

        # Load settings from database
        self._load_settings()

        # Center window
        self.Centre()

        logger.info("Main window initialized")

    def _create_ui(self):
        """Create the user interface."""
        panel = wx.Panel(self)

        # Main sizer
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Toolbar
        toolbar_panel = wx.Panel(panel)
        toolbar_sizer = wx.BoxSizer(wx.HORIZONTAL)

        # Start/Stop button
        self.record_btn = wx.Button(toolbar_panel, label="开始录制", size=(100, 35))
        self.record_btn.SetFont(wx.Font(11, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))

        # Settings button
        settings_btn = wx.Button(toolbar_panel, label="设置", size=(80, 35))

        # History button
        history_btn = wx.Button(toolbar_panel, label="历史记录", size=(80, 35))

        # Export button
        export_btn = wx.Button(toolbar_panel, label="导出", size=(80, 35))

        toolbar_sizer.Add(self.record_btn, 0, wx.ALL, 5)
        toolbar_sizer.Add(settings_btn, 0, wx.ALL, 5)
        toolbar_sizer.Add(history_btn, 0, wx.ALL, 5)
        toolbar_sizer.Add(export_btn, 0, wx.ALL, 5)
        toolbar_sizer.AddStretchSpacer()

        toolbar_panel.SetSizer(toolbar_sizer)

        # Transcription display area
        display_label = wx.StaticText(panel, label="实时转录:")
        display_label.SetFont(wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))

        self.text_ctrl = wx.TextCtrl(
            panel,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2,
            size=(-1, 300),
        )
        self.text_ctrl.SetFont(wx.Font(12, wx.FONTFAMILY_TELETYPE, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))

        # Status info
        info_panel = wx.Panel(panel)
        info_sizer = wx.BoxSizer(wx.HORIZONTAL)

        self.model_label = wx.StaticText(info_panel, label=f"模型: {self.config.model_name}")
        self.backend_label = wx.StaticText(info_panel, label=f"后端: {self.config.backend.value}")
        self.language_label = wx.StaticText(info_panel, label=f"语言: {self.config.language}")

        info_sizer.Add(self.model_label, 0, wx.ALL, 5)
        info_sizer.Add(self.backend_label, 0, wx.ALL, 5)
        info_sizer.Add(self.language_label, 0, wx.ALL, 5)
        info_sizer.AddStretchSpacer()

        info_panel.SetSizer(info_sizer)

        # Add to main sizer
        main_sizer.Add(toolbar_panel, 0, wx.EXPAND | wx.ALL, 5)
        main_sizer.Add(display_label, 0, wx.ALL, 5)
        main_sizer.Add(self.text_ctrl, 1, wx.EXPAND | wx.ALL, 5)
        main_sizer.Add(info_panel, 0, wx.EXPAND | wx.ALL, 5)

        panel.SetSizer(main_sizer)

        # Bind button events
        self.Bind(wx.EVT_BUTTON, self.on_record, self.record_btn)
        self.Bind(wx.EVT_BUTTON, self.on_settings, settings_btn)
        self.Bind(wx.EVT_BUTTON, self.on_history, history_btn)
        self.Bind(wx.EVT_BUTTON, self.on_export, export_btn)

    def _create_menu(self):
        """Create the menu bar."""
        menubar = wx.MenuBar()

        # File menu
        file_menu = wx.Menu()
        file_menu.Append(wx.ID_NEW, "新建会话\tCtrl+N")
        file_menu.Append(wx.ID_OPEN, "打开配置\tCtrl+O")
        file_menu.Append(wx.ID_SAVE, "保存配置\tCtrl+S")
        file_menu.AppendSeparator()
        file_menu.Append(wx.ID_EXIT, "退出\tCtrl+Q")

        # Edit menu
        edit_menu = wx.Menu()
        edit_menu.Append(wx.ID_COPY, "复制\tCtrl+C")
        edit_menu.Append(wx.ID_CLEAR, "清空显示")

        # View menu
        view_menu = wx.Menu()
        view_menu.AppendCheckItem(wx.ID_ANY, "历史记录面板\tCtrl+H")
        view_menu.AppendCheckItem(wx.ID_ANY, "设置面板\tCtrl+,")

        # Help menu
        help_menu = wx.Menu()
        help_menu.Append(wx.ID_HELP, "帮助文档")
        help_menu.Append(wx.ID_ABOUT, "关于 Wispr")

        menubar.Append(file_menu, "文件")
        menubar.Append(edit_menu, "编辑")
        menubar.Append(view_menu, "视图")
        menubar.Append(help_menu, "帮助")

        self.SetMenuBar(menubar)

        # Bind menu events
        self.Bind(wx.EVT_MENU, self.on_new_session, id=wx.ID_NEW)
        self.Bind(wx.EVT_MENU, self.on_exit, id=wx.ID_EXIT)
        self.Bind(wx.EVT_MENU, self.on_copy, id=wx.ID_COPY)
        self.Bind(wx.EVT_MENU, self.on_clear, id=wx.ID_CLEAR)
        self.Bind(wx.EVT_MENU, self.on_about, id=wx.ID_ABOUT)

    def _create_status_bar(self):
        """Create the status bar."""
        self.statusbar = self.CreateStatusBar(2)
        self.statusbar.SetStatusWidths([-2, -1])
        self.SetStatusText("就绪", 0)
        self.SetStatusText("", 1)

    def _bind_events(self):
        """Bind window events."""
        self.Bind(wx.EVT_CLOSE, self.on_close)
        self.Bind(wx.EVT_SIZE, self.on_size)

    def _load_settings(self):
        """Load settings from database."""
        # Override config with database settings if they exist
        backend = self.db.get_setting("backend")
        if backend:
            self.config.backend = BackendType(backend)

        model = self.db.get_setting("model_name")
        if model:
            self.config.model_name = model

        language = self.db.get_setting("language")
        if language:
            self.config.language = language

        # Update UI labels
        self._update_status_labels()

    def _update_status_labels(self):
        """Update status information labels."""
        self.model_label.SetLabel(f"模型: {self.config.model_name}")
        self.backend_label.SetLabel(f"后端: {self.config.backend.value}")
        self.language_label.SetLabel(f"语言: {self.config.language}")
        self.Layout()

    # ==================== Recording ====================

    def on_record(self, event):
        """Handle record button click."""
        if self.is_recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self):
        """Start audio recording and transcription."""
        try:
            # Initialize audio capture
            if self.config.vad_enabled:
                self.audio_capture = VADAudioCapture(
                    sample_rate=self.config.sample_rate,
                    chunk_size=self.config.chunk_size,
                    device_index=self.config.audio_device,
                    energy_threshold=self.config.vad_threshold,
                )
            else:
                self.audio_capture = AudioCapture(
                    sample_rate=self.config.sample_rate,
                    chunk_size=self.config.chunk_size,
                    device_index=self.config.audio_device,
                )

            # Initialize transcriber
            self.transcriber = WhisperBackend(
                model_name=self.config.model_name,
                language=self.config.language,
                device=self.config.device,
            )
            self.transcriber.load_model()

            # Start audio capture
            self.audio_capture.start()

            # Start transcription thread
            self.transcription_thread = TranscriptionThread(
                audio_capture=self.audio_capture,
                transcriber=self.transcriber,
                on_result=self.on_transcription_result,
            )
            self.transcription_thread.start()

            # Update UI
            self.is_recording = True
            self.record_btn.SetLabel("停止录制")
            self.record_btn.SetBackgroundColour(wx.Colour(200, 50, 50))
            self.SetStatusText("正在录制...", 0)
            self.SetStatusText("● REC", 1)

            logger.info("Recording started")

        except Exception as e:
            logger.error(f"Failed to start recording: {e}")
            wx.MessageBox(f"启动录制失败: {e}", "错误", wx.ICON_ERROR)

    def stop_recording(self):
        """Stop audio recording and transcription."""
        try:
            # Stop transcription thread
            if self.transcription_thread:
                self.transcription_thread.stop()
                self.transcription_thread = None

            # Stop audio capture
            if self.audio_capture:
                self.audio_capture.stop()
                self.audio_capture = None

            # Unload transcriber
            if self.transcriber:
                self.transcriber.unload_model()
                self.transcriber = None

            # Update UI
            self.is_recording = False
            self.record_btn.SetLabel("开始录制")
            self.record_btn.SetBackgroundColour(wx.NullColour)
            self.SetStatusText("录制已停止", 0)
            self.SetStatusText("", 1)

            logger.info("Recording stopped")

        except Exception as e:
            logger.error(f"Failed to stop recording: {e}")

    def on_transcription_result(self, result: dict):
        """Handle transcription result.

        Args:
            result: Transcription result dictionary
        """
        if "error" in result:
            self.SetStatusText(f"错误: {result['error']}", 0)
            return

        text = result.get("text", "").strip()
        if not text:
            return

        # Update display
        current_text = self.text_ctrl.GetValue()
        if current_text:
            self.text_ctrl.SetValue(current_text + " " + text)
        else:
            self.text_ctrl.SetValue(text)

        # Scroll to end
        self.text_ctrl.SetInsertionPointEnd()

        # Save to database if enabled
        if self.config.save_history:
            self.db.add_transcription(
                text=text,
                duration=result.get("duration", 0),
                model_name=self.config.model_name,
                language=result.get("language", self.config.language),
                backend=self.config.backend,
            )

        # Auto-copy to clipboard if enabled
        if self.config.auto_copy:
            if wx.TheClipboard.Open():
                wx.TheClipboard.SetData(wx.TextDataObject(text))
                wx.TheClipboard.Close()

        # Update status
        language = result.get("language", "??")
        duration = result.get("duration", 0)
        self.SetStatusText(f"检测到语言: {language}, 时长: {duration:.1f}s", 1)

    # ==================== Menu Handlers ====================

    def on_new_session(self, event):
        """Handle new session menu."""
        self.on_clear(event)

    def on_clear(self, event):
        """Handle clear display."""
        self.text_ctrl.Clear()

    def on_copy(self, event):
        """Handle copy menu."""
        text = self.text_ctrl.GetSelectionText()
        if not text:
            text = self.text_ctrl.GetValue()

        if text and wx.TheClipboard.Open():
            wx.TheClipboard.SetData(wx.TextDataObject(text))
            wx.TheClipboard.Close()
            self.SetStatusText("已复制到剪贴板", 0)

    def on_settings(self, event):
        """Handle settings button."""
        from .settings_panel import SettingsDialog
        dlg = SettingsDialog(self, self.config, self.db)
        if dlg.ShowModal() == wx.ID_OK:
            self._update_status_labels()
        dlg.Destroy()

    def on_history(self, event):
        """Handle history button."""
        from .history_panel import HistoryDialog
        dlg = HistoryDialog(self, self.db)
        dlg.ShowModal()
        dlg.Destroy()

    def on_export(self, event):
        """Handle export button."""
        # Show file dialog
        with wx.FileDialog(
            self,
            "导出历史记录",
            wildcard="文本文件 (*.txt)|*.txt|JSON 文件 (*.json)|*.json",
            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT,
        ) as dlg:
            if dlg.ShowModal() == wx.ID_OK:
                path = dlg.GetPath()
                try:
                    if path.endswith(".json"):
                        self.db.export_to_json(path)
                    else:
                        self.db.export_to_txt(path)
                    wx.MessageBox(f"已导出到: {path}", "导出成功", wx.ICON_INFORMATION)
                except Exception as e:
                    wx.MessageBox(f"导出失败: {e}", "错误", wx.ICON_ERROR)

    def on_about(self, event):
        """Handle about menu."""
        info = wx.adv.AboutDialogInfo()
        info.SetName("Wispr")
        info.SetVersion("1.0.0")
        info.SetDescription("基于 OpenAI Whisper 的实时语音转录工具")
        info.SetWebSite("https://github.com/openai/whisper")
        info.AddDeveloper("Wispr Team")
        wx.adv.AboutBox(info)

    def on_exit(self, event):
        """Handle exit menu."""
        self.Close()

    def on_close(self, event):
        """Handle window close."""
        # Stop recording if active
        if self.is_recording:
            self.stop_recording()

        # Save window size
        self.config.window_width = self.GetSize().width
        self.config.window_height = self.GetSize().height
        self.config.save()

        event.Skip()

    def on_size(self, event):
        """Handle window resize."""
        event.Skip()
