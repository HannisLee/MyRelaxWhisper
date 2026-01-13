"""History panel for viewing transcription history."""

import logging
from typing import Optional
from datetime import datetime

import wx

from ..storage.database import Database
from ..storage.models import Transcription

logger = logging.getLogger(__name__)


class HistoryDialog(wx.Dialog):
    """Dialog for viewing and managing transcription history."""

    def __init__(self, parent, db: Database):
        """Initialize the history dialog.

        Args:
            parent: Parent window
            db: Database instance
        """
        self.db = db
        self.current_transcriptions: list[Transcription] = []

        size = (800, 600)
        super().__init__(
            parent,
            title="转录历史",
            size=size,
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
        )

        self._create_ui()
        self._bind_events()
        self._load_history()

        self.Centre()

    def _create_ui(self):
        """Create the user interface."""
        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Search box
        search_panel = wx.Panel(panel)
        search_sizer = wx.BoxSizer(wx.HORIZONTAL)

        search_label = wx.StaticText(search_panel, label="搜索:")
        self.search_ctrl = wx.SearchCtrl(search_panel, size=(300, -1), style=wx.TE_PROCESS_ENTER)

        clear_btn = wx.Button(search_panel, label="清空历史", size=(100, -1))
        refresh_btn = wx.Button(search_panel, label="刷新", size=(80, -1))

        search_sizer.Add(search_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        search_sizer.Add(self.search_ctrl, 0, wx.ALL, 5)
        search_sizer.AddStretchSpacer()
        search_sizer.Add(clear_btn, 0, wx.ALL, 5)
        search_sizer.Add(refresh_btn, 0, wx.ALL, 5)

        search_panel.SetSizer(search_sizer)

        # History list
        self.list_ctrl = wx.ListCtrl(
            panel,
            style=wx.LC_REPORT | wx.LC_SINGLE_SEL | wx.LC_HRULES | wx.LC_VRULES,
        )

        # Add columns
        self.list_ctrl.AppendColumn("时间", width=150)
        self.list_ctrl.AppendColumn("文本", width=400)
        self.list_ctrl.AppendColumn("模型", width=80)
        self.list_ctrl.AppendColumn("语言", width=60)
        self.list_ctrl.AppendColumn("时长", width=60)

        # Status bar
        self.status_label = wx.StaticText(panel, label="")

        # Button panel
        button_panel = wx.Panel(panel)
        button_sizer = wx.BoxSizer(wx.HORIZONTAL)

        copy_btn = wx.Button(button_panel, label="复制", size=(80, -1))
        delete_btn = wx.Button(button_panel, label="删除", size=(80, -1))
        export_btn = wx.Button(button_panel, label="导出选中", size=(100, -1))
        close_btn = wx.Button(button_panel, id=wx.ID_CLOSE, label="关闭", size=(80, -1))

        button_sizer.AddStretchSpacer()
        button_sizer.Add(copy_btn, 0, wx.ALL, 5)
        button_sizer.Add(delete_btn, 0, wx.ALL, 5)
        button_sizer.Add(export_btn, 0, wx.ALL, 5)
        button_sizer.Add(close_btn, 0, wx.ALL, 5)

        button_panel.SetSizer(button_sizer)

        # Add to main sizer
        main_sizer.Add(search_panel, 0, wx.EXPAND | wx.ALL, 5)
        main_sizer.Add(self.list_ctrl, 1, wx.EXPAND | wx.ALL, 5)
        main_sizer.Add(self.status_label, 0, wx.ALL, 5)
        main_sizer.Add(button_panel, 0, wx.EXPAND | wx.ALL, 5)

        panel.SetSizer(main_sizer)

        # Bind events
        self.Bind(wx.EVT_BUTTON, self.on_clear, clear_btn)
        self.Bind(wx.EVT_BUTTON, self.on_refresh, refresh_btn)
        self.Bind(wx.EVT_BUTTON, self.on_copy, copy_btn)
        self.Bind(wx.EVT_BUTTON, self.on_delete, delete_btn)
        self.Bind(wx.EVT_BUTTON, self.on_export_selected, export_btn)
        self.Bind(wx.EVT_SEARCHCTRL_SEARCH_BTN, self.on_search, self.search_ctrl)
        self.Bind(wx.EVT_TEXT_ENTER, self.on_search, self.search_ctrl)
        self.Bind(wx.EVT_LIST_ITEM_ACTIVATED, self.on_item_activated, self.list_ctrl)
        self.Bind(wx.EVT_LIST_ITEM_SELECTED, self.on_item_selected, self.list_ctrl)

    def _bind_events(self):
        """Bind additional events."""
        self.Bind(wx.EVT_CLOSE, self.on_close)

    def _load_history(self, search_text: Optional[str] = None):
        """Load transcription history.

        Args:
            search_text: Optional search text to filter results
        """
        try:
            # Clear list
            self.list_ctrl.DeleteAllItems()

            # Load from database
            if search_text:
                self.current_transcriptions = self.db.search_transcriptions(search_text)
            else:
                self.current_transcriptions = self.db.get_all_transcriptions(limit=500)

            # Populate list
            for t in self.current_transcriptions:
                index = self.list_ctrl.InsertItem(self.list_ctrl.GetItemCount(), "")
                self.list_ctrl.SetItem(index, 0, t.timestamp.strftime("%Y-%m-%d %H:%M:%S"))

                # Truncate text for display
                display_text = t.text[:100] + "..." if len(t.text) > 100 else t.text
                self.list_ctrl.SetItem(index, 1, display_text)

                self.list_ctrl.SetItem(index, 2, t.model_name)
                self.list_ctrl.SetItem(index, 3, t.language)
                self.list_ctrl.SetItem(index, 4, f"{t.duration:.1f}s")

            # Update status
            self.status_label.SetLabel(f"共 {len(self.current_transcriptions)} 条记录")

        except Exception as e:
            logger.error(f"Failed to load history: {e}")
            wx.MessageBox(f"加载历史记录失败: {e}", "错误", wx.ICON_ERROR)

    def on_search(self, event):
        """Handle search."""
        search_text = self.search_ctrl.GetValue().strip()
        self._load_history(search_text if search_text else None)

    def on_refresh(self, event):
        """Handle refresh button."""
        self.search_ctrl.Clear()
        self._load_history()

    def on_clear(self, event):
        """Handle clear history button."""
        result = wx.MessageBox(
            "确定要清空所有历史记录吗？此操作不可撤销。",
            "确认",
            wx.YES_NO | wx.ICON_WARNING,
        )

        if result == wx.YES:
            try:
                count = self.db.clear_all_transcriptions()
                wx.MessageBox(f"已删除 {count} 条记录", "成功", wx.ICON_INFORMATION)
                self._load_history()
            except Exception as e:
                wx.MessageBox(f"清空失败: {e}", "错误", wx.ICON_ERROR)

    def on_copy(self, event):
        """Handle copy button."""
        selected = self.list_ctrl.GetFirstSelected()
        if selected == -1:
            wx.MessageBox("请先选择一条记录", "提示", wx.ICON_INFORMATION)
            return

        if selected < len(self.current_transcriptions):
            t = self.current_transcriptions[selected]
            if wx.TheClipboard.Open():
                wx.TheClipboard.SetData(wx.TextDataObject(t.text))
                wx.TheClipboard.Close()
                self.status_label.SetLabel("已复制到剪贴板")

    def on_delete(self, event):
        """Handle delete button."""
        selected = self.list_ctrl.GetFirstSelected()
        if selected == -1:
            wx.MessageBox("请先选择一条记录", "提示", wx.ICON_INFORMATION)
            return

        if selected < len(self.current_transcriptions):
            t = self.current_transcriptions[selected]
            result = wx.MessageBox(
                f"确定要删除这条记录吗？\n\n{t.text[:100]}...",
                "确认删除",
                wx.YES_NO | wx.ICON_WARNING,
            )

            if result == wx.YES:
                try:
                    self.db.delete_transcription(t.id)
                    self._load_history()
                    self.status_label.SetLabel("已删除")
                except Exception as e:
                    wx.MessageBox(f"删除失败: {e}", "错误", wx.ICON_ERROR)

    def on_export_selected(self, event):
        """Handle export selected button."""
        selected = self.list_ctrl.GetFirstSelected()
        if selected == -1:
            wx.MessageBox("请先选择一条记录", "提示", wx.ICON_INFORMATION)
            return

        if selected < len(self.current_transcriptions):
            t = self.current_transcriptions[selected]

            # Show file dialog
            with wx.FileDialog(
                self,
                "导出转录",
                wildcard="文本文件 (*.txt)|*.txt",
                style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT,
            ) as dlg:
                if dlg.ShowModal() == wx.ID_OK:
                    path = dlg.GetPath()
                    try:
                        with open(path, "w", encoding="utf-8") as f:
                            f.write(f"# Wispr Transcription\n")
                            f.write(f"# Time: {t.timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n")
                            f.write(f"# Model: {t.model_name}\n")
                            f.write(f"# Language: {t.language}\n")
                            f.write(f"# Duration: {t.duration:.1f}s\n\n")
                            f.write(t.text)
                        wx.MessageBox(f"已导出到: {path}", "成功", wx.ICON_INFORMATION)
                    except Exception as e:
                        wx.MessageBox(f"导出失败: {e}", "错误", wx.ICON_ERROR)

    def on_item_activated(self, event):
        """Handle item double-click."""
        selected = event.GetIndex()
        if selected < len(self.current_transcriptions):
            t = self.current_transcriptions[selected]

            # Show full text dialog
            dlg = wx.Dialog(self, title="转录详情", size=(600, 400))
            panel = wx.Panel(dlg)
            sizer = wx.BoxSizer(wx.VERTICAL)

            # Info
            info_text = (
                f"时间: {t.timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"模型: {t.model_name}\n"
                f"语言: {t.language}\n"
                f"时长: {t.duration:.1f}秒"
            )
            info_label = wx.StaticText(panel, label=info_text)

            # Text
            text_ctrl = wx.TextCtrl(
                panel,
                value=t.text,
                style=wx.TE_MULTILINE | wx.TE_READONLY,
                size=(-1, 250),
            )

            # Buttons
            button_sizer = dlg.CreateButtonSizer(wx.OK)

            sizer.Add(info_label, 0, wx.ALL, 10)
            sizer.Add(text_ctrl, 1, wx.EXPAND | wx.ALL, 10)
            sizer.Add(button_sizer, 0, wx.EXPAND | wx.ALL, 5)

            panel.SetSizer(sizer)
            dlg.ShowModal()
            dlg.Destroy()

    def on_item_selected(self, event):
        """Handle item selection."""
        event.Skip()

    def on_close(self, event):
        """Handle dialog close."""
        self.EndModal(wx.ID_OK)
