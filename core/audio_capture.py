"""Audio capture module for real-time microphone input."""

import logging
import queue
import threading
from typing import Optional, Callable, List, Dict, Any
import numpy as np

logger = logging.getLogger(__name__)


class AudioCapture:
    """Real-time audio capture using PyAudio.

    This class handles continuous audio capture from a microphone,
    buffering audio chunks for transcription.
    """

    # Standard audio configurations
    SAMPLE_RATES = [8000, 16000, 44100, 48000]
    CHUNK_SIZES = [512, 1024, 2048, 4096]

    def __init__(
        self,
        sample_rate: int = 16000,
        chunk_size: int = 1024,
        channels: int = 1,
        device_index: Optional[int] = None,
    ):
        """Initialize the audio capture.

        Args:
            sample_rate: Sample rate in Hz (16000 recommended for Whisper)
            chunk_size: Number of samples per chunk
            channels: Number of audio channels (1 = mono)
            device_index: Microphone device index (None = default)
        """
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.channels = channels
        self.device_index = device_index

        self._audio = None
        self._stream = None
        self._is_recording = False
        self._audio_queue: queue.Queue[np.ndarray] = queue.Queue()
        self._capture_thread: Optional[threading.Thread] = None
        self._callback: Optional[Callable[[str], None]] = None

    @classmethod
    def list_devices(cls) -> List[Dict[str, Any]]:
        """List all available audio input devices.

        Returns:
            List of device information dictionaries
        """
        devices = []
        try:
            import pyaudio

            p = pyaudio.PyAudio()
            for i in range(p.get_device_count()):
                info = p.get_device_info_by_index(i)
                if info["maxInputChannels"] > 0:
                    devices.append({
                        "index": i,
                        "name": info["name"],
                        "channels": info["maxInputChannels"],
                        "sample_rate": int(info["defaultSampleRate"]),
                    })
            p.terminate()
        except ImportError:
            logger.warning("PyAudio not available")
        except Exception as e:
            logger.error(f"Failed to list devices: {e}")

        return devices

    def _audio_callback(self, in_data, frame_count, time_info, status):
        """PyAudio callback for incoming audio data.

        Args:
            in_data: Raw audio data
            frame_count: Number of frames
            time_info: Timing information
            status: Stream status

        Returns:
            Tuple of (out_data, flag)
        """
        if status:
            logger.warning(f"Audio callback status: {status}")

        # Convert bytes to numpy array
        audio_data = np.frombuffer(in_data, dtype=np.float32)

        # Normalize to [-1, 1] if needed
        if audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32) / np.iinfo(audio_data.dtype).max

        # Put audio data in queue
        try:
            self._audio_queue.put(audio_data, block=False)
        except queue.Full:
            logger.warning("Audio queue full, dropping chunk")

        return (None, 0)

    def start(self) -> None:
        """Start audio capture."""
        if self._is_recording:
            logger.warning("Already recording")
            return

        try:
            import pyaudio

            if self._audio is None:
                self._audio = pyaudio.PyAudio()

            self._stream = self._audio.open(
                format=pyaudio.paFloat32,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=self.device_index,
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_callback,
            )

            self._is_recording = True
            self._stream.start_stream()
            logger.info(f"Audio capture started on device {self.device_index}")

        except ImportError:
            raise ImportError(
                "PyAudio is not installed. Install it with: pip install PyAudio\n"
                "On Windows, you may need: pip install pipwin && pipwin install pyaudio"
            )
        except Exception as e:
            logger.error(f"Failed to start audio capture: {e}")
            raise

    def stop(self) -> None:
        """Stop audio capture."""
        if not self._is_recording:
            return

        self._is_recording = False

        if self._stream is not None:
            self._stream.stop_stream()
            self._stream.close()
            self._stream = None

        logger.info("Audio capture stopped")

    def get_chunk(self, timeout: float = 1.0) -> Optional[np.ndarray]:
        """Get the next audio chunk from the queue.

        Args:
            timeout: Maximum time to wait for a chunk

        Returns:
            Audio chunk as numpy array, or None if timeout
        """
        try:
            return self._audio_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def get_audio_buffer(self, duration_seconds: float) -> np.ndarray:
        """Collect audio for a specific duration.

        Args:
            duration_seconds: Duration of audio to collect

        Returns:
            Concatenated audio buffer
        """
        num_chunks = int(duration_seconds * self.sample_rate / self.chunk_size)
        chunks = []

        for _ in range(num_chunks):
            chunk = self.get_chunk(timeout=2.0)
            if chunk is not None:
                chunks.append(chunk)

        if chunks:
            return np.concatenate(chunks)
        return np.array([], dtype=np.float32)

    def clear_queue(self) -> None:
        """Clear the audio queue."""
        while not self._audio_queue.empty():
            try:
                self._audio_queue.get_nowait()
            except queue.Empty:
                break

    def is_recording(self) -> bool:
        """Check if currently recording."""
        return self._is_recording

    def close(self) -> None:
        """Close the audio capture and release resources."""
        self.stop()

        if self._audio is not None:
            self._audio.terminate()
            self._audio = None

        logger.info("Audio capture closed")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


class VADAudioCapture(AudioCapture):
    """Audio capture with Voice Activity Detection.

    This extended class adds basic VAD to detect when speech is present,
    reducing unnecessary transcription of silence.
    """

    def __init__(
        self,
        sample_rate: int = 16000,
        chunk_size: int = 1024,
        channels: int = 1,
        device_index: Optional[int] = None,
        energy_threshold: float = 0.01,
    ):
        """Initialize VAD audio capture.

        Args:
            sample_rate: Sample rate in Hz
            chunk_size: Number of samples per chunk
            channels: Number of audio channels
            device_index: Microphone device index
            energy_threshold: Energy threshold for speech detection (0-1)
        """
        super().__init__(sample_rate, chunk_size, channels, device_index)
        self.energy_threshold = energy_threshold
        self._speech_buffer: List[np.ndarray] = []
        self._silence_chunks = 0
        self._min_speech_chunks = 10  # Minimum chunks before considering speech

    def _has_speech(self, audio: np.ndarray) -> bool:
        """Check if audio chunk contains speech.

        Args:
            audio: Audio chunk

        Returns:
            True if speech is detected
        """
        energy = np.sqrt(np.mean(audio ** 2))
        return energy > self.energy_threshold

    def get_speech_segment(self, max_duration: float = 30.0, silence_padding: int = 5) -> Optional[np.ndarray]:
        """Get a complete speech segment.

        Collects audio while speech is detected, with padding before and after.

        Args:
            max_duration: Maximum duration to record (seconds)
            silence_padding: Number of silence chunks to include after speech

        Returns:
            Speech segment as numpy array, or None if no speech detected
        """
        max_chunks = int(max_duration * self.sample_rate / self.chunk_size)
        self._speech_buffer.clear()
        self._silence_chunks = 0
        speech_started = False

        for _ in range(max_chunks):
            chunk = self.get_chunk(timeout=2.0)
            if chunk is None:
                break

            if self._has_speech(chunk):
                self._speech_buffer.append(chunk)
                self._silence_chunks = 0
                speech_started = True
            elif speech_started:
                self._speech_buffer.append(chunk)
                self._silence_chunks += 1

                # End of speech
                if self._silence_chunks >= silence_padding:
                    break

        if self._speech_buffer:
            # Remove padding
            if self._silence_chunks >= silence_padding:
                audio = np.concatenate(self._speech_buffer[:-silence_padding])
            else:
                audio = np.concatenate(self._speech_buffer)

            return audio

        return None
