"""Whisper transcription backend implementation."""

import logging
import gc
from typing import Dict, Any
import numpy as np

from .transcriber import TranscriberBase

logger = logging.getLogger(__name__)


class WhisperBackend(TranscriberBase):
    """OpenAI Whisper transcription backend."""

    # Available model sizes
    MODELS = ["tiny", "base", "small", "medium", "large"]

    def __init__(self, model_name: str = "base", language: str = "zh", device: str = "auto"):
        """Initialize the Whisper backend.

        Args:
            model_name: Model size (tiny/base/small/medium/large)
            language: Language code (default: 'zh' for Chinese)
            device: Device to use ('auto', 'cpu', 'cuda')
        """
        if model_name not in self.MODELS:
            raise ValueError(f"Invalid model name: {model_name}. Must be one of {self.MODELS}")

        super().__init__(model_name, language)
        self.device = self._detect_device(device)

    def _detect_device(self, device: str) -> str:
        """Detect the appropriate device to use.

        Args:
            device: User-specified device preference

        Returns:
            Device string to use
        """
        if device != "auto":
            return device

        try:
            import torch
            return "cuda" if torch.cuda.is_available() else "cpu"
        except ImportError:
            logger.warning("PyTorch not available, using CPU")
            return "cpu"

    def load_model(self) -> None:
        """Load the Whisper model."""
        if self._is_loaded:
            return

        try:
            import whisper
            logger.info(f"Loading Whisper model '{self.model_name}' on {self.device}")
            self._model = whisper.load_model(self.model_name, device=self.device)
            self._is_loaded = True
            logger.info("Model loaded successfully")
        except ImportError as e:
            raise ImportError(
                "Whisper is not installed. Install it with: pip install openai-whisper"
            ) from e
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise

    def transcribe(self, audio: np.ndarray, sample_rate: int = 16000) -> Dict[str, Any]:
        """Transcribe audio using Whisper.

        Args:
            audio: Audio data as numpy array (float32, normalized to [-1, 1])
            sample_rate: Sample rate of the audio (Whisper expects 16000Hz)

        Returns:
            Dictionary with transcription results
        """
        if not self._is_loaded:
            self.load_model()

        try:
            # Whisper expects float32 numpy array
            if audio.dtype != np.float32:
                audio = audio.astype(np.float32)

            # Resample if necessary (basic implementation)
            if sample_rate != 16000:
                logger.warning(f"Audio sample rate is {sample_rate}, Whisper expects 16000Hz")

            # Run transcription
            result = self._model.transcribe(
                audio,
                language=self.language if self.language != "auto" else None,
                fp16=False  # Use fp32 for better compatibility
            )

            duration = len(audio) / sample_rate

            return {
                "text": result["text"].strip(),
                "language": result.get("language", self.language),
                "duration": duration,
                "segments": result.get("segments", [])
            }

        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise

    def unload_model(self) -> None:
        """Unload the model to free memory."""
        if self._model is not None:
            del self._model
            self._model = None
            self._is_loaded = False
            gc.collect()
            logger.info("Model unloaded")

    @classmethod
    def get_model_info(cls, model_name: str) -> Dict[str, Any]:
        """Get information about a model.

        Args:
            model_name: Model size name

        Returns:
            Dictionary with model information
        """
        info = {
            "tiny": {"size": "39M", "memory": "~1GB", "speed": "fastest", "accuracy": "~70%"},
            "base": {"size": "74M", "memory": "~1GB", "speed": "fast", "accuracy": "~85%"},
            "small": {"size": "244M", "memory": "~2GB", "speed": "medium", "accuracy": "~90%"},
            "medium": {"size": "769M", "memory": "~5GB", "speed": "slow", "accuracy": "~93%"},
            "large": {"size": "1.5GB", "memory": "~10GB", "speed": "slowest", "accuracy": "~95%"},
        }
        return info.get(model_name, {})
