"""Wispr - Main application entry point."""

import logging
import sys
from pathlib import Path

import wx

from ui.main_window import MainWindow
from storage.database import Database
from utils.config import Config

# Configure logging
def setup_logging():
    """Set up application logging."""
    log_dir = Path.home() / ".wispr"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "wispr.log"

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout),
        ]
    )

    return logging.getLogger(__name__)


class WisprApp(wx.App):
    """Wispr application class."""

    def OnInit(self):
        """Initialize the application."""
        self.logger = setup_logging()
        self.logger.info("Wispr starting...")

        try:
            # Load configuration
            self.config = Config.load()
            self.logger.info(f"Config loaded: backend={self.config.backend}, model={self.config.model_name}")

            # Initialize database
            self.db = Database()
            self.logger.info(f"Database initialized at {self.db.db_path}")

            # Create and show main window
            self.main_window = MainWindow(self.config, self.db)
            self.main_window.Show()

            self.logger.info("Wispr started successfully")
            return True

        except Exception as e:
            self.logger.error(f"Failed to start Wispr: {e}", exc_info=True)
            wx.MessageBox(
                f"启动 Wispr 失败:\n{e}\n\n请检查日志文件获取更多信息。",
                "启动错误",
                wx.ICON_ERROR,
            )
            return False

    def OnExit(self):
        """Handle application exit."""
        self.logger.info("Wispr shutting down...")
        return 0


def main():
    """Main entry point."""
    app = WisprApp()
    app.MainLoop()


if __name__ == "__main__":
    main()
