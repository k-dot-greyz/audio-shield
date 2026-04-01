"""
Audio Mixer
============

Combines multiple tone layers into a final stereo or mono mix.
Supports per-layer volume, panning, fade, and effects.
"""

from __future__ import annotations

import numpy as np
from dataclasses import dataclass, field
from typing import List, Optional, Tuple
from enum import Enum

from audio_shield.engine import ToneEngine, Waveform


class PanLaw(Enum):
    """Panning law for stereo distribution."""

    LINEAR = "linear"  # Simple linear panning
    EQUAL_POWER = "equal_power"  # -3dB center, constant power
    SINCOS = "sincos"  # Sine/cosine panning curve


@dataclass
class Layer:
    """
    A single layer in the mix.

    Can be a mono signal or a stereo pair (for binaural beats).
    """

    name: str
    signal_left: np.ndarray
    signal_right: Optional[np.ndarray] = None  # None = mono, duplicate to both channels
    volume: float = 1.0  # 0.0 to 1.0
    pan: float = 0.0  # -1.0 (full left) to 1.0 (full right), 0.0 = center
    muted: bool = False

    @property
    def is_stereo(self) -> bool:
        return self.signal_right is not None

    def get_stereo(self, pan_law: PanLaw = PanLaw.EQUAL_POWER) -> Tuple[np.ndarray, np.ndarray]:
        """Get the stereo output of this layer with volume and panning applied."""
        if self.muted:
            zeros = np.zeros_like(self.signal_left)
            return zeros, zeros

        if self.is_stereo:
            # Already stereo (e.g., binaural beats) -- apply volume only
            left = self.signal_left * self.volume
            right = self.signal_right * self.volume
        else:
            # Mono -- apply panning
            left_gain, right_gain = _pan_gains(self.pan, pan_law)
            left = self.signal_left * self.volume * left_gain
            right = self.signal_left * self.volume * right_gain

        return left, right


def _pan_gains(pan: float, law: PanLaw) -> Tuple[float, float]:
    """Calculate left/right gains for a given pan position."""
    # Normalize pan from [-1, 1] to [0, 1]
    position = (pan + 1.0) / 2.0

    if law == PanLaw.LINEAR:
        return 1.0 - position, position
    elif law == PanLaw.EQUAL_POWER:
        angle = position * np.pi / 2
        return float(np.cos(angle)), float(np.sin(angle))
    elif law == PanLaw.SINCOS:
        angle = position * np.pi / 2
        return float(np.cos(angle)), float(np.sin(angle))
    else:
        return 1.0 - position, position


class Mixer:
    """
    Multi-layer audio mixer.

    Usage:
        engine = ToneEngine()
        mixer = Mixer(sample_rate=44100)

        # Add layers
        tone_528 = engine.tone(528, duration=60)
        mixer.add_layer("528hz", tone_528, volume=0.3)

        left, right = engine.binaural(200, 10, duration=60)
        mixer.add_binaural_layer("alpha_binaural", left, right, volume=0.4)

        # Mix down
        final_left, final_right = mixer.mixdown()
    """

    def __init__(self, sample_rate: int = 44100, pan_law: PanLaw = PanLaw.EQUAL_POWER):
        self.sample_rate = sample_rate
        self.pan_law = pan_law
        self.layers: List[Layer] = []
        self.master_volume: float = 0.8

    def add_layer(
        self,
        name: str,
        signal: np.ndarray,
        volume: float = 1.0,
        pan: float = 0.0,
    ) -> Layer:
        """Add a mono layer to the mix."""
        layer = Layer(name=name, signal_left=signal, volume=volume, pan=pan)
        self.layers.append(layer)
        return layer

    def add_binaural_layer(
        self,
        name: str,
        left: np.ndarray,
        right: np.ndarray,
        volume: float = 1.0,
    ) -> Layer:
        """Add a stereo (binaural) layer to the mix."""
        layer = Layer(name=name, signal_left=left, signal_right=right, volume=volume)
        self.layers.append(layer)
        return layer

    def remove_layer(self, name: str) -> bool:
        """Remove a layer by name."""
        for i, layer in enumerate(self.layers):
            if layer.name == name:
                self.layers.pop(i)
                return True
        return False

    def get_layer(self, name: str) -> Optional[Layer]:
        """Get a layer by name."""
        for layer in self.layers:
            if layer.name == name:
                return layer
        return None

    def clear(self):
        """Remove all layers."""
        self.layers.clear()

    def mixdown(
        self,
        normalize: bool = True,
        fade_in: float = 0.0,
        fade_out: float = 0.0,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Mix all layers down to a stereo pair.

        Args:
            normalize: Normalize the output to prevent clipping
            fade_in: Fade-in duration in seconds
            fade_out: Fade-out duration in seconds

        Returns:
            Tuple of (left_channel, right_channel) numpy arrays
        """
        if not self.layers:
            raise ValueError("No layers to mix!")

        # Find the longest signal
        max_length = max(len(layer.signal_left) for layer in self.layers)

        # Initialize output
        mix_left = np.zeros(max_length)
        mix_right = np.zeros(max_length)

        # Sum all layers
        for layer in self.layers:
            left, right = layer.get_stereo(self.pan_law)

            # Pad shorter signals with zeros
            if len(left) < max_length:
                left = np.pad(left, (0, max_length - len(left)))
                right = np.pad(right, (0, max_length - len(right)))

            mix_left += left
            mix_right += right

        # Apply master volume
        mix_left *= self.master_volume
        mix_right *= self.master_volume

        # Normalize to prevent clipping
        if normalize:
            peak = max(np.max(np.abs(mix_left)), np.max(np.abs(mix_right)))
            if peak > 1.0:
                mix_left /= peak
                mix_right /= peak

        # Apply fades
        if fade_in > 0 or fade_out > 0:
            engine = ToneEngine(self.sample_rate)
            mix_left = engine.fade(mix_left, fade_in=fade_in, fade_out=fade_out)
            mix_right = engine.fade(mix_right, fade_in=fade_in, fade_out=fade_out)

        return mix_left, mix_right

    def mixdown_mono(
        self,
        normalize: bool = True,
        fade_in: float = 0.0,
        fade_out: float = 0.0,
    ) -> np.ndarray:
        """Mix all layers to mono."""
        left, right = self.mixdown(normalize=normalize, fade_in=fade_in, fade_out=fade_out)
        return (left + right) / 2.0


class PresetMixer:
    """
    Convenience class to build a mix from a Preset definition.

    Usage:
        from audio_shield.presets import get_preset
        preset = get_preset("deep_focus")
        pm = PresetMixer(preset)
        left, right = pm.build()
    """

    def __init__(self, preset, sample_rate: int = 44100):
        """
        Args:
            preset: A Preset object from presets.py
            sample_rate: Audio sample rate
        """
        from audio_shield.presets import Preset

        self.preset = preset
        self.sample_rate = sample_rate
        self.engine = ToneEngine(sample_rate=sample_rate)
        self.mixer = Mixer(sample_rate=sample_rate)

    def build(
        self,
        duration: Optional[float] = None,
        fade_in: float = 3.0,
        fade_out: float = 5.0,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Build the preset into a stereo audio signal.

        Args:
            duration: Override preset duration (seconds)
            fade_in: Fade-in duration in seconds
            fade_out: Fade-out duration in seconds

        Returns:
            Tuple of (left_channel, right_channel)
        """
        dur = duration or self.preset.duration

        # Build tone layers
        for i, tone_config in enumerate(self.preset.tones):
            freq = tone_config["frequency"]
            amp = tone_config.get("amplitude", 0.3)
            tone_type = tone_config.get("type", "tone")

            if tone_type == "isochronal":
                pulse_rate = tone_config.get("pulse_rate", 7.83)
                signal = self.engine.isochronal(freq, pulse_rate, duration=dur, amplitude=amp)
            elif tone_type == "harmonic":
                harmonics = tone_config.get("harmonics", 6)
                signal = self.engine.harmonic_series(freq, num_harmonics=harmonics, duration=dur, amplitude=amp)
            else:
                signal = self.engine.tone(freq, duration=dur, amplitude=amp)

            self.mixer.add_layer(f"tone_{i}_{freq}hz", signal, volume=1.0)

        # Build binaural layer if present
        if self.preset.binaural:
            base_freq = self.preset.binaural["base_frequency"]
            beat_freq = self.preset.binaural["beat_frequency"]
            binaural_amp = self.preset.binaural.get("amplitude", 0.3)
            left, right = self.engine.binaural(base_freq, beat_freq, duration=dur, amplitude=binaural_amp)
            self.mixer.add_binaural_layer("binaural", left, right, volume=1.0)

        return self.mixer.mixdown(fade_in=fade_in, fade_out=fade_out)
