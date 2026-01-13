"""Transcriber base class and backend implementations."""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
import numpy as np


class TranscriberBase(ABC):
    """Abstract base class for transcription backends."""

    def __init__(self, model_name: str = "base", language: str = "zh"):
        """Initialize the transcriber.

        Args:
            model_name: Name of the model to use
            language: Language code (e.g., 'zh', 'en')
        """
        self.model_name = model_name
        self.language = language
        self._model = None
        self._is_loaded = False

    @abstractmethod
    def load_model(self) -> None:
        """Load the transcription model."""
        pass

    @abstractmethod
    def transcribe(self, audio: np.ndarray, sample_rate: int = 16000) -> Dict[str, Any]:
        """Transcribe audio data.

        Args:
            audio: Audio data as numpy array
            sample_rate: Sample rate of the audio

        Returns:
            Dictionary containing:
                - text: Transcribed text
                - language: Detected/specified language
                - duration: Audio duration in seconds
        """
        pass

    @abstractmethod
    def unload_model(self) -> None:
        """Unload the model to free memory."""
        pass

    @property
    def is_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._is_loaded

    def __enter__(self):
        """Context manager entry."""
        self.load_model()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.unload_model()
