"""Hugging Face transcription backend interface.

This module provides an interface for implementing Hugging Face transcription models.
Users can extend this class to implement specific models like Wav2Vec2, SpeechT5, etc.
"""

import logging
from typing import Dict, Any, Optional
import numpy as np

from .transcriber import TranscriberBase

logger = logging.getLogger(__name__)


class HFBackend(TranscriberBase):
    """Hugging Face transcription backend.

    This is a base implementation for Hugging Face models.
    Users can extend this class or modify it to use specific models.
    """

    def __init__(self, model_name: str = "base", language: str = "zh", device: str = "auto"):
        """Initialize the HF backend.

        Args:
            model_name: Model identifier (can be HF model ID or custom name)
            language: Language code
            device: Device to use ('auto', 'cpu', 'cuda')
        """
        super().__init__(model_name, language)
        self.device = self._detect_device(device)
        self._processor = None
        self._pipeline = None

    def _detect_device(self, device: str) -> str:
        """Detect the appropriate device to use.

        Args:
            device: User-specified device preference

        Returns:
            Device string to use (-1 for CPU, 0+ for CUDA)
        """
        if device != "auto":
            return device

        try:
            import torch
            return 0 if torch.cuda.is_available() else -1
        except ImportError:
            logger.warning("PyTorch not available, using CPU")
            return -1

    def load_model(self) -> None:
        """Load the Hugging Face model.

        Note: This is a placeholder implementation.
        Users should implement this based on their specific model requirements.

        Example implementation:
            from transformers import AutoProcessor, AutoModelForCTC, Wav2Vec2Processor

            self._processor = AutoProcessor.from_pretrained(self.model_name)
            self._model = AutoModelForCTC.from_pretrained(self.model_name)
        """
        if self._is_loaded:
            return

        raise NotImplementedError(
            "HFBackend is an interface class. Please implement the load_model() method "
            "with your specific Hugging Face model. Example models:\n"
            "  - facebook/wav2vec2-large-xlsr-53-chinese-zh-cn\n"
            "  - alibaba-damo-academic/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch\n"
            "  - Damo-Speech/\n\n"
            "You can also use the pipeline API:\n"
            "  from transformers import pipeline\n"
            "  self._pipeline = pipeline('automatic-speech-recognition', model=your_model_id)"
        )

    def transcribe(self, audio: np.ndarray, sample_rate: int = 16000) -> Dict[str, Any]:
        """Transcribe audio using the Hugging Face model.

        Args:
            audio: Audio data as numpy array
            sample_rate: Sample rate of the audio

        Returns:
            Dictionary with transcription results

        Note: This is a placeholder implementation.
        """
        if not self._is_loaded:
            self.load_model()

        raise NotImplementedError(
            "HFBackend is an interface class. Please implement the transcribe() method "
            "based on your specific model requirements."
        )

    def unload_model(self) -> None:
        """Unload the model to free memory."""
        if self._pipeline is not None:
            del self._pipeline
            self._pipeline = None

        if self._processor is not None:
            del self._processor
            self._processor = None

        self._is_loaded = False
        logger.info("Model unloaded")


# Example implementation for Wav2Vec2 (commented out, user can use as reference)
"""
class Wav2Vec2Backend(HFBackend):
    \"\"\"Wav2Vec2 transcription backend example implementation.\"\"\"

    def __init__(self, model_id: str = "facebook/wav2vec2-base-960h", language: str = "en"):
        super().__init__(model_id, language)
        self.model_id = model_id

    def load_model(self) -> None:
        if self._is_loaded:
            return

        try:
            from transformers import Wav2Vec2Processor, Wav2Vec2ForCTC
            import torch

            logger.info(f"Loading Wav2Vec2 model '{self.model_id}'")
            self._processor = Wav2Vec2Processor.from_pretrained(self.model_id)
            self._model = Wav2Vec2ForCTC.from_pretrained(self.model_id)

            if isinstance(self.device, int) and self.device >= 0:
                self._model.to(f"cuda:{self.device}")

            self._is_loaded = True
            logger.info("Model loaded successfully")
        except ImportError as e:
            raise ImportError(
                "transformers is not installed. Install it with: pip install transformers"
            ) from e

    def transcribe(self, audio: np.ndarray, sample_rate: int = 16000) -> Dict[str, Any]:
        if not self._is_loaded:
            self.load_model()

        # Preprocess audio
        inputs = self._processor(audio, sampling_rate=sample_rate, return_tensors="pt")

        if isinstance(self.device, int) and self.device >= 0:
            inputs = inputs.to(f"cuda:{self.device}")

        # Run inference
        with torch.no_grad():
            logits = self._model(inputs.input_values).logits

        # Get predicted IDs
        predicted_ids = torch.argmax(logits, dim=-1)

        # Decode
        transcription = self._processor.batch_decode(predicted_ids)[0]

        duration = len(audio) / sample_rate

        return {
            "text": transcription.strip(),
            "language": self.language,
            "duration": duration
        }
"""


# Recommended Chinese ASR models from Hugging Face
RECOMMENDED_MODELS = {
    "wav2vec2-xlsr-chinese": {
        "model_id": "facebook/wav2vec2-large-xlsr-53-chinese-zh-cn",
        "description": "Wav2Vec2 XLSR-53 Chinese model",
        "languages": ["zh"],
    },
    "paraformer": {
        "model_id": "alibaba-damo-academic/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch",
        "description": "Alibaba Paraformer, state-of-the-art Chinese ASR",
        "languages": ["zh"],
    },
    "funasr": {
        "model_id": "damo-speech/funasr",
        "description": "Damo Speech FunASR",
        "languages": ["zh", "en"],
    },
}
