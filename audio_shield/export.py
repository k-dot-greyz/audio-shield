"""
Audio Export
============

Export generated audio to WAV files using Python's built-in wave module.
No external dependencies required for basic WAV export.

Optional scipy integration for additional formats.
"""

from __future__ import annotations

import struct
import wave
import numpy as np
from pathlib import Path
from typing import Optional, Tuple


def _float_to_int16(signal: np.ndarray) -> np.ndarray:
    """Convert float audio signal [-1.0, 1.0] to 16-bit integer."""
    # Clip to prevent overflow
    clipped = np.clip(signal, -1.0, 1.0)
    return (clipped * 32767).astype(np.int16)


def _float_to_int24(signal: np.ndarray) -> bytes:
    """Convert float audio signal to 24-bit packed bytes."""
    clipped = np.clip(signal, -1.0, 1.0)
    int32_data = (clipped * 8388607).astype(np.int32)
    # Pack each sample as 3 bytes (little-endian)
    result = bytearray()
    for sample in int32_data:
        packed = struct.pack("<i", sample)
        result.extend(packed[:3])
    return bytes(result)


def export_wav(
    signal: np.ndarray,
    filepath: str,
    sample_rate: int = 44100,
    bit_depth: int = 16,
) -> Path:
    """
    Export a mono signal to a WAV file.

    Args:
        signal: Audio signal as numpy array (float, -1.0 to 1.0)
        filepath: Output file path
        sample_rate: Sample rate in Hz
        bit_depth: Bit depth (16 or 24)

    Returns:
        Path to the created file
    """
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    if bit_depth == 16:
        int_signal = _float_to_int16(signal)
        sample_width = 2
        data = int_signal.tobytes()
    elif bit_depth == 24:
        sample_width = 3
        data = _float_to_int24(signal)
    else:
        raise ValueError(f"Unsupported bit depth: {bit_depth}. Use 16 or 24.")

    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(sample_width)
        wf.setframerate(sample_rate)
        wf.writeframes(data)

    return path


def export_stereo_wav(
    left: np.ndarray,
    right: np.ndarray,
    filepath: str,
    sample_rate: int = 44100,
    bit_depth: int = 16,
) -> Path:
    """
    Export a stereo signal to a WAV file.

    Args:
        left: Left channel signal (float, -1.0 to 1.0)
        right: Right channel signal (float, -1.0 to 1.0)
        filepath: Output file path
        sample_rate: Sample rate in Hz
        bit_depth: Bit depth (16 or 24)

    Returns:
        Path to the created file
    """
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    if len(left) != len(right):
        # Pad the shorter channel
        max_len = max(len(left), len(right))
        left = np.pad(left, (0, max_len - len(left)))
        right = np.pad(right, (0, max_len - len(right)))

    if bit_depth == 16:
        left_int = _float_to_int16(left)
        right_int = _float_to_int16(right)
        sample_width = 2

        # Interleave channels: L, R, L, R, ...
        stereo = np.empty(len(left_int) + len(right_int), dtype=np.int16)
        stereo[0::2] = left_int
        stereo[1::2] = right_int
        data = stereo.tobytes()

    elif bit_depth == 24:
        sample_width = 3
        left_bytes = _float_to_int24(left)
        right_bytes = _float_to_int24(right)
        # Interleave 3-byte samples
        result = bytearray()
        for i in range(len(left)):
            result.extend(left_bytes[i * 3 : (i + 1) * 3])
            result.extend(right_bytes[i * 3 : (i + 1) * 3])
        data = bytes(result)
    else:
        raise ValueError(f"Unsupported bit depth: {bit_depth}. Use 16 or 24.")

    with wave.open(str(path), "w") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(sample_width)
        wf.setframerate(sample_rate)
        wf.writeframes(data)

    return path


def export_session(
    left: np.ndarray,
    right: np.ndarray,
    name: str,
    output_dir: str = "output",
    sample_rate: int = 44100,
    bit_depth: int = 16,
    also_mono: bool = False,
) -> dict:
    """
    Export a complete session with metadata.

    Creates:
    - {name}_stereo.wav (stereo mix)
    - {name}_mono.wav (optional mono mixdown)

    Args:
        left: Left channel
        right: Right channel
        name: Session name (used for filenames)
        output_dir: Output directory
        sample_rate: Sample rate
        bit_depth: Bit depth
        also_mono: Also export a mono version

    Returns:
        Dict with file paths and metadata
    """
    import json
    from datetime import datetime

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    result = {
        "name": name,
        "created": datetime.now().isoformat(),
        "sample_rate": sample_rate,
        "bit_depth": bit_depth,
        "duration_seconds": len(left) / sample_rate,
        "files": {},
    }

    # Export stereo
    stereo_path = export_stereo_wav(
        left, right,
        str(output_path / f"{name}_stereo.wav"),
        sample_rate=sample_rate,
        bit_depth=bit_depth,
    )
    result["files"]["stereo"] = str(stereo_path)

    # Optional mono export
    if also_mono:
        mono_signal = (left + right) / 2.0
        mono_path = export_wav(
            mono_signal,
            str(output_path / f"{name}_mono.wav"),
            sample_rate=sample_rate,
            bit_depth=bit_depth,
        )
        result["files"]["mono"] = str(mono_path)

    # Write metadata
    meta_path = output_path / f"{name}_meta.json"
    with open(meta_path, "w") as f:
        json.dump(result, f, indent=2)
    result["files"]["metadata"] = str(meta_path)

    return result
