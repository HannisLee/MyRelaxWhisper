"""Configuration management for Wispr."""

import json
import logging
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional

from ..storage.models import BackendType, TranscriptionLanguage

logger = logging.getLogger(__name__)


@dataclass
class Config:
    """Application configuration."""

    # Transcription settings
    backend: BackendType = BackendType.WHISPER
    model_name: str = "base"  # tiny, base, small, medium, large
    language: str = "zh"  # zh, en, auto
    device: str = "auto"  # auto, cpu, cuda

    # Audio settings
    sample_rate: int = 16000
    chunk_size: int = 1024
    channels: int = 1
    audio_device: Optional[int] = None

    # UI settings
    window_width: int = 800
    window_height: int = 600
    theme: str = "default"

    # Behavior settings
    auto_copy: bool = False  # Auto-copy transcription to clipboard
    save_history: bool = True
    max_history: int = 1000

    # Advanced
    vad_enabled: bool = False  # Voice Activity Detection
    vad_threshold: float = 0.01

    @classmethod
    def get_default_path(cls) -> Path:
        """Get the default configuration file path."""
        return Path.home() / ".wispr" / "config.json"

    @classmethod
    def load(cls, config_path: Optional[str] = None) -> "Config":
        """Load configuration from file.

        Args:
            config_path: Path to config file. If None, uses default.

        Returns:
            Config object (with defaults if file doesn't exist)
        """
        if config_path is None:
            config_path = cls.get_default_path()
        else:
            config_path = Path(config_path)

        if config_path.exists():
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                # Convert backend string to enum
                if "backend" in data:
                    data["backend"] = BackendType(data["backend"])

                logger.info(f"Loaded config from {config_path}")
                return cls(**data)

            except Exception as e:
                logger.warning(f"Failed to load config: {e}, using defaults")

        return cls()

    def save(self, config_path: Optional[str] = None) -> None:
        """Save configuration to file.

        Args:
            config_path: Path to config file. If None, uses default.
        """
        if config_path is None:
            config_path = self.get_default_path()
        else:
            config_path = Path(config_path)

        # Ensure directory exists
        config_path.parent.mkdir(parents=True, exist_ok=True)

        # Convert to dict and handle enum
        data = asdict(self)
        data["backend"] = self.backend.value

        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved config to {config_path}")

    def update(self, **kwargs) -> None:
        """Update configuration values.

        Args:
            **kwargs: Key-value pairs to update
        """
        for key, value in kwargs.items():
            if hasattr(self, key):
                # Handle BackendType conversion
                if key == "backend" and isinstance(value, str):
                    value = BackendType(value)
                setattr(self, key, value)
            else:
                logger.warning(f"Unknown config key: {key}")
