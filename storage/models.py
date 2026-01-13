"""Data models for Wispr storage."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from enum import Enum


class TranscriptionLanguage(str, Enum):
    """Supported transcription languages."""
    ZH = "zh"
    EN = "en"
    AUTO = "auto"


class BackendType(str, Enum):
    """Available backend types."""
    WHISPER = "whisper"
    HUGGINGFACE = "huggingface"


@dataclass
class Transcription:
    """Transcription record data model."""

    id: Optional[int]
    text: str
    timestamp: datetime
    duration: float
    model_name: str
    language: str
    backend: BackendType

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "text": self.text,
            "timestamp": self.timestamp.isoformat(),
            "duration": self.duration,
            "model_name": self.model_name,
            "language": self.language,
            "backend": self.backend.value,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Transcription":
        """Create from dictionary."""
        return cls(
            id=data.get("id"),
            text=data["text"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            duration=data["duration"],
            model_name=data["model_name"],
            language=data["language"],
            backend=BackendType(data["backend"]),
        )


@dataclass
class Setting:
    """Application setting data model."""

    key: str
    value: str

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "key": self.key,
            "value": self.value,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Setting":
        """Create from dictionary."""
        return cls(
            key=data["key"],
            value=data["value"],
        )
