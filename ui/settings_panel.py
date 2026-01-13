"""Settings panel for configuring Wispr."""

import logging
from typing import Optional

import wx
import wx.propgrid as wxpg

from ..core.audio_capture import AudioCapture
from ..core.whisper_backend import WhisperBackend
from ..storage.database import Database
from ..storage.models import BackendType
from ..utils.config import Config

logger = logging.getLogger(__name__)


class SettingsDialog(wx.Dialog):
    """Settings configuration dialog."""

    def __init__(self, parent, config: Config, db: Database):
        """Initialize the settings dialog.

        Args:
            parent: Parent window
            config: Current configuration
            db: Database instance
        """
        self.config = config
        self.db = db

        size = (600, 500)
        super().__init__(
            parent,
            title="设置",
            size=size,
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
        )

        self._create_ui()
        self._load_settings()
        self.Centre()

    def _create_ui(self):
        """Create the user interface."""
        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Create notebook for tabbed interface
        self.notebook = wx.Notebook(panel)

        # Transcription tab
        trans_page = self._create_transcription_tab()
        self.notebook.AddPage(trans_page, "转录设置")

        # Audio tab
        audio_page = self._create_audio_tab()
        self.notebook.AddPage(audio_page, "音频设置")

        # Behavior tab
        behavior_page = self._create_behavior_tab()
        self.notebook.AddPage(behavior_page, "行为设置")

        # Advanced tab
        advanced_page = self._create_advanced_tab()
        self.notebook.AddPage(advanced_page, "高级设置")

        # Button panel
        button_panel = wx.Panel(panel)
        button_sizer = wx.BoxSizer(wx.HORIZONTAL)

        save_btn = wx.Button(button_panel, id=wx.ID_SAVE, label="保存")
        cancel_btn = wx.Button(button_panel, id=wx.ID_CANCEL, label="取消")
        reset_btn = wx.Button(button_panel, label="重置默认")

        button_sizer.AddStretchSpacer()
        button_sizer.Add(reset_btn, 0, wx.ALL, 5)
        button_sizer.Add(save_btn, 0, wx.ALL, 5)
        button_sizer.Add(cancel_btn, 0, wx.ALL, 5)

        button_panel.SetSizer(button_sizer)

        # Add to main sizer
        main_sizer.Add(self.notebook, 1, wx.EXPAND | wx.ALL, 5)
        main_sizer.Add(button_panel, 0, wx.EXPAND | wx.ALL, 5)

        panel.SetSizer(main_sizer)

        # Bind events
        self.Bind(wx.EVT_BUTTON, self.on_save, id=wx.ID_SAVE)
        self.Bind(wx.EVT_BUTTON, self.on_reset, reset_btn)

    def _create_transcription_tab(self) -> wx.Panel:
        """Create transcription settings tab."""
        panel = wx.Panel(self.notebook)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Backend selection
        backend_label = wx.StaticText(panel, label="转录后端:")
        self.backend_choice = wx.Choice(panel, choices=["Whisper", "Hugging Face"])

        # Model selection
        model_label = wx.StaticText(panel, label="Whisper 模型:")
        self.model_choice = wx.Choice(panel, choices=WhisperBackend.MODELS)

        # Language selection
        language_label = wx.StaticText(panel, label="语言:")
        self.language_choice = wx.Choice(panel, choices=["zh (中文)", "en (English)", "auto (自动检测)"])

        # Device selection
        device_label = wx.StaticText(panel, label="计算设备:")
        self.device_choice = wx.Choice(panel, choices=["auto (自动)", "cpu", "cuda"])

        # Model info
        info_text = (
            "\n模型说明:\n"
            "• tiny - 最快, 准确率 ~70%\n"
            "• base - 快速, 准确率 ~85% (推荐)\n"
            "• small - 中等, 准确率 ~90%\n"
            "• medium - 较慢, 准确率 ~93%\n"
            "• large - 最慢, 准确率 ~95%"
        )
        info_label = wx.StaticText(panel, label=info_text)
        info_label.SetFont(wx.Font(9, wx.FONTFAMILY_TELETYPE, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))

        # Add to sizer
        sizer.Add(backend_label, 0, wx.ALL, 5)
        sizer.Add(self.backend_choice, 0, wx.EXPAND | wx.ALL, 5)
        sizer.AddSpacer(10)

        sizer.Add(model_label, 0, wx.ALL, 5)
        sizer.Add(self.model_choice, 0, wx.EXPAND | wx.ALL, 5)
        sizer.AddSpacer(10)

        sizer.Add(language_label, 0, wx.ALL, 5)
        sizer.Add(self.language_choice, 0, wx.EXPAND | wx.ALL, 5)
        sizer.AddSpacer(10)

        sizer.Add(device_label, 0, wx.ALL, 5)
        sizer.Add(self.device_choice, 0, wx.EXPAND | wx.ALL, 5)
        sizer.AddSpacer(10)

        sizer.Add(info_label, 0, wx.ALL, 10)

        panel.SetSizer(sizer)
        return panel

    def _create_audio_tab(self) -> wx.Panel:
        """Create audio settings tab."""
        panel = wx.Panel(self.notebook)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Audio device selection
        device_label = wx.StaticText(panel, label="音频设备:")
        self.audio_device_choice = wx.Choice(panel)

        # Refresh devices button
        refresh_btn = wx.Button(panel, label="刷新设备列表")

        # Sample rate
        rate_label = wx.StaticText(panel, label="采样率 (Hz):")
        self.sample_rate_choice = wx.Choice(panel, choices=["8000", "16000", "44100", "48000"])

        # Chunk size
        chunk_label = wx.StaticText(panel, label="缓冲区大小:")
        self.chunk_choice = wx.Choice(panel, choices=["512", "1024", "2048", "4096"])

        # Audio info
        info_text = "\n提示: 16000Hz 是 Whisper 的推荐采样率"
        info_label = wx.StaticText(panel, label=info_text)
        info_label.SetFont(wx.Font(9, wx.FONTFAMILY_TELETYPE, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))

        # Add to sizer
        sizer.Add(device_label, 0, wx.ALL, 5)
        device_sizer = wx.BoxSizer(wx.HORIZONTAL)
        device_sizer.Add(self.audio_device_choice, 1, wx.ALL, 5)
        device_sizer.Add(refresh_btn, 0, wx.ALL, 5)
        sizer.Add(device_sizer, 0, wx.EXPAND | wx.ALL, 5)
        sizer.AddSpacer(10)

        sizer.Add(rate_label, 0, wx.ALL, 5)
        sizer.Add(self.sample_rate_choice, 0, wx.EXPAND | wx.ALL, 5)
        sizer.AddSpacer(10)

        sizer.Add(chunk_label, 0, wx.ALL, 5)
        sizer.Add(self.chunk_choice, 0, wx.EXPAND | wx.ALL, 5)
        sizer.AddSpacer(10)

        sizer.Add(info_label, 0, wx.ALL, 10)

        panel.SetSizer(sizer)

        # Bind refresh button
        self.Bind(wx.EVT_BUTTON, self.on_refresh_devices, refresh_btn)

        return panel

    def _create_behavior_tab(self) -> wx.Panel:
        """Create behavior settings tab."""
        panel = wx.Panel(self.notebook)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Auto copy to clipboard
        self.auto_copy_checkbox = wx.CheckBox(panel, label="自动复制转录文本到剪贴板")

        # Save history
        self.save_history_checkbox = wx.CheckBox(panel, label="保存转录历史")

        # Max history
        history_label = wx.StaticText(panel, label="最大历史记录数:")
        self.max_history_spin = wx.SpinCtrl(panel, min=100, max=10000, initial=1000)

        # Add to sizer
        sizer.Add(self.auto_copy_checkbox, 0, wx.ALL, 10)
        sizer.Add(self.save_history_checkbox, 0, wx.ALL, 10)
        sizer.AddSpacer(10)
        sizer.Add(history_label, 0, wx.ALL, 5)
        sizer.Add(self.max_history_spin, 0, wx.ALL, 5)

        panel.SetSizer(sizer)
        return panel

    def _create_advanced_tab(self) -> wx.Panel:
        """Create advanced settings tab."""
        panel = wx.Panel(self.notebook)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # VAD enabled
        self.vad_checkbox = wx.CheckBox(panel, label="启用语音活动检测 (VAD)")

        # VAD threshold
        vad_label = wx.StaticText(panel, label="VAD 阈值:")
        self.vad_threshold_spin = wx.SpinCtrlDouble(panel, min=0.001, max=0.1, initial=0.01, increment=0.001)

        # VAD info
        info_text = (
            "\n语音活动检测可以自动识别语音片段，"
            "减少对静音的转录。\n"
            "较低的阈值会检测更多声音，"
            "较高的阈值只检测较响的声音。"
        )
        info_label = wx.StaticText(panel, label=info_text)
        info_label.SetFont(wx.Font(9, wx.FONTFAMILY_TELETYPE, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))

        # Add to sizer
        sizer.Add(self.vad_checkbox, 0, wx.ALL, 10)
        sizer.AddSpacer(5)
        sizer.Add(vad_label, 0, wx.ALL, 5)
        sizer.Add(self.vad_threshold_spin, 0, wx.ALL, 5)
        sizer.AddSpacer(10)
        sizer.Add(info_label, 0, wx.ALL, 10)

        panel.SetSizer(sizer)
        return panel

    def _load_settings(self):
        """Load current settings into UI."""
        # Transcription settings
        backend_index = 0 if self.config.backend == BackendType.WHISPER else 1
        self.backend_choice.SetSelection(backend_index)

        if self.config.model_name in WhisperBackend.MODELS:
            self.model_choice.SetSelection(WhisperBackend.MODELS.index(self.config.model_name))

        lang_map = {"zh": 0, "en": 1, "auto": 2}
        self.language_choice.SetSelection(lang_map.get(self.config.language, 0))

        device_map = {"auto": 0, "cpu": 1, "cuda": 2}
        self.device_choice.SetSelection(device_map.get(self.config.device, 0))

        # Audio settings
        self._load_audio_devices()

        rate_map = {8000: 0, 16000: 1, 44100: 2, 48000: 3}
        self.sample_rate_choice.SetSelection(rate_map.get(self.config.sample_rate, 1))

        chunk_map = {512: 0, 1024: 1, 2048: 2, 4096: 3}
        self.chunk_choice.SetSelection(chunk_map.get(self.config.chunk_size, 1))

        # Behavior settings
        self.auto_copy_checkbox.SetValue(self.config.auto_copy)
        self.save_history_checkbox.SetValue(self.config.save_history)
        self.max_history_spin.SetValue(self.config.max_history)

        # Advanced settings
        self.vad_checkbox.SetValue(self.config.vad_enabled)
        self.vad_threshold_spin.SetValue(self.config.vad_threshold)

    def _load_audio_devices(self):
        """Load available audio devices."""
        self.audio_device_choice.Clear()
        self.audio_device_choice.Append("默认设备", None)

        try:
            devices = AudioCapture.list_devices()
            for device in devices:
                label = f"{device['name']} ({device['channels']} ch)"
                self.audio_device_choice.Append(label, device['index'])

            # Select current device
            if self.config.audio_device is not None:
                for i in range(self.audio_device_choice.GetCount()):
                    data = self.audio_device_choice.GetClientData(i)
                    if data == self.config.audio_device:
                        self.audio_device_choice.SetSelection(i)
                        break
            else:
                self.audio_device_choice.SetSelection(0)

        except Exception as e:
            logger.warning(f"Failed to load audio devices: {e}")

    def on_refresh_devices(self, event):
        """Handle refresh devices button."""
        self._load_audio_devices()

    def on_save(self, event):
        """Handle save button."""
        try:
            # Transcription settings
            backend_index = self.backend_choice.GetSelection()
            self.config.backend = BackendType.WHISPER if backend_index == 0 else BackendType.HUGGINGFACE

            self.config.model_name = self.model_choice.GetString(self.model_choice.GetSelection())

            lang_selection = self.language_choice.GetSelection()
            lang_map = {0: "zh", 1: "en", 2: "auto"}
            self.config.language = lang_map[lang_selection]

            device_selection = self.device_choice.GetSelection()
            device_map = {0: "auto", 1: "cpu", 2: "cuda"}
            self.config.device = device_map[device_selection]

            # Audio settings
            device_selection = self.audio_device_choice.GetSelection()
            self.config.audio_device = self.audio_device_choice.GetClientData(device_selection)

            rate_selection = self.sample_rate_choice.GetSelection()
            rate_map = {0: 8000, 1: 16000, 2: 44100, 3: 48000}
            self.config.sample_rate = rate_map[rate_selection]

            chunk_selection = self.chunk_choice.GetSelection()
            chunk_map = {0: 512, 1: 1024, 2: 2048, 3: 4096}
            self.config.chunk_size = chunk_map[chunk_selection]

            # Behavior settings
            self.config.auto_copy = self.auto_copy_checkbox.GetValue()
            self.config.save_history = self.save_history_checkbox.GetValue()
            self.config.max_history = self.max_history_spin.GetValue()

            # Advanced settings
            self.config.vad_enabled = self.vad_checkbox.GetValue()
            self.config.vad_threshold = self.vad_threshold_spin.GetValue()

            # Save to file
            self.config.save()

            # Save to database
            self.db.set_setting("backend", self.config.backend.value)
            self.db.set_setting("model_name", self.config.model_name)
            self.db.set_setting("language", self.config.language)

            wx.MessageBox("设置已保存", "成功", wx.ICON_INFORMATION)
            self.EndModal(wx.ID_OK)

        except Exception as e:
            logger.error(f"Failed to save settings: {e}")
            wx.MessageBox(f"保存设置失败: {e}", "错误", wx.ICON_ERROR)

    def on_reset(self, event):
        """Handle reset button."""
        result = wx.MessageBox(
            "确定要重置为默认设置吗？",
            "确认",
            wx.YES_NO | wx.ICON_WARNING,
        )

        if result == wx.YES:
            self.config = Config()
            self._load_settings()
            wx.MessageBox("已重置为默认设置", "提示", wx.ICON_INFORMATION)
