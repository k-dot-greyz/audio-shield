"""
Core Tone Engine
================

Generates pure tones, binaural beats, isochronal tones, and complex
waveforms using numpy. All frequencies are generated mathematically
from first principles -- no samples, no proprietary algorithms.

Supports:
- Pure sine/triangle/square/sawtooth waveforms
- Binaural beat generation (stereo L/R offset)
- Isochronal tone pulses
- Amplitude modulation (tremolo)
- Frequency sweeps (glissando)
- Harmonic overtone series
- Pink/brown/white noise generation
"""

from __future__ import annotations

import math
import warnings
import numpy as np
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Tuple


class Waveform(Enum):
    """Supported waveform types."""

    SINE = "sine"
    TRIANGLE = "triangle"
    SQUARE = "square"
    SAWTOOTH = "sawtooth"


class ValidationMode(Enum):
    """
    How to handle frequency values that exceed the Nyquist limit.

    - strict: raise ValueError if freq > nyquist
    - warn (default): allow but emit a warning about aliasing
    - off: allow silently (you know what you're doing)
    """

    STRICT = "strict"
    WARN = "warn"
    OFF = "off"


# Module-level default; can be overridden per-engine or per-call
_default_validation_mode = ValidationMode.WARN


def set_validation_mode(mode: ValidationMode | str) -> None:
    """Set the global default validation mode."""
    global _default_validation_mode
    if isinstance(mode, str):
        mode = ValidationMode(mode)
    _default_validation_mode = mode


def _validate_frequency(
    frequency: float,
    sample_rate: int,
    mode: Optional[ValidationMode] = None,
    context: str = "frequency",
) -> None:
    """
    Validate a frequency value against Nyquist for the given sample rate.

    Catastrophic values (NaN, inf, negative, zero) always raise regardless
    of mode. Nyquist violations respect the validation mode.
    """
    effective_mode = mode or _default_validation_mode

    # Hard guardrails: always reject catastrophic values
    if math.isnan(frequency) or math.isinf(frequency):
        raise ValueError(f"{context} must be a finite number, got {frequency}")
    if frequency <= 0:
        raise ValueError(f"{context} must be positive, got {frequency}")

    # Nyquist check: sample-rate-fluid
    nyquist = sample_rate / 2
    if frequency > nyquist:
        if effective_mode == ValidationMode.STRICT:
            raise ValueError(
                f"{context} {frequency} Hz exceeds Nyquist limit ({nyquist} Hz) "
                f"for sample rate {sample_rate}. Will alias. "
                f"Increase sample_rate or reduce frequency."
            )
        elif effective_mode == ValidationMode.WARN:
            warnings.warn(
                f"{context} {frequency} Hz exceeds Nyquist limit ({nyquist} Hz) "
                f"for sample rate {sample_rate}. Output will alias.",
                stacklevel=3,
            )
        # ValidationMode.OFF: allow silently


def _validate_common(
    duration: float,
    amplitude: float,
) -> None:
    """Validate common parameters. Cheap guardrails only."""
    if math.isnan(duration) or math.isinf(duration) or duration <= 0:
        raise ValueError(f"Duration must be a positive finite number, got {duration}")
    if math.isnan(amplitude) or math.isinf(amplitude):
        raise ValueError(f"Amplitude must be a finite number, got {amplitude}")
    if not 0.0 <= amplitude <= 1.0:
        raise ValueError(f"Amplitude must be between 0.0 and 1.0, got {amplitude}")


@dataclass
class ToneParams:
    """Parameters for a single tone."""

    frequency: float  # Hz
    duration: float = 60.0  # seconds
    amplitude: float = 0.5  # 0.0 to 1.0
    waveform: Waveform = Waveform.SINE
    sample_rate: int = 44100
    phase_offset: float = 0.0  # radians
    validation_mode: Optional[ValidationMode] = None

    def __post_init__(self):
        _validate_common(self.duration, self.amplitude)
        _validate_frequency(
            self.frequency, self.sample_rate,
            mode=self.validation_mode, context="Tone frequency",
        )


@dataclass
class BinauralParams:
    """Parameters for binaural beat generation."""

    base_frequency: float  # Hz - the carrier frequency
    beat_frequency: float  # Hz - the perceived binaural beat (difference)
    duration: float = 60.0
    amplitude: float = 0.5
    sample_rate: int = 44100
    validation_mode: Optional[ValidationMode] = None

    def __post_init__(self):
        _validate_common(self.duration, self.amplitude)

        # Hard guardrails for catastrophic values
        for name, val in [("base_frequency", self.base_frequency),
                          ("beat_frequency", self.beat_frequency)]:
            if math.isnan(val) or math.isinf(val):
                raise ValueError(f"{name} must be a finite number, got {val}")
            if val <= 0:
                raise ValueError(f"{name} must be positive, got {val}")

        if self.beat_frequency >= self.base_frequency:
            raise ValueError(
                f"Beat frequency ({self.beat_frequency} Hz) should be less than "
                f"base frequency ({self.base_frequency} Hz)"
            )

        # Nyquist check on the actual generated frequencies (base +/- beat/2)
        highest_freq = self.base_frequency + self.beat_frequency / 2
        _validate_frequency(
            highest_freq, self.sample_rate,
            mode=self.validation_mode, context="Binaural carrier+beat",
        )


@dataclass
class IsochronalParams:
    """Parameters for isochronal tone generation."""

    frequency: float  # Hz - the tone frequency
    pulse_rate: float  # Hz - how many pulses per second
    duty_cycle: float = 0.5  # ratio of on-time to total cycle (0.0-1.0)
    duration: float = 60.0
    amplitude: float = 0.5
    sample_rate: int = 44100
    smooth_envelope: bool = True  # Use smooth (raised cosine) envelope vs hard on/off
    validation_mode: Optional[ValidationMode] = None

    def __post_init__(self):
        _validate_common(self.duration, self.amplitude)
        _validate_frequency(
            self.frequency, self.sample_rate,
            mode=self.validation_mode, context="Isochronal frequency",
        )
        if not 0.0 < self.duty_cycle <= 1.0:
            raise ValueError(f"Duty cycle must be between 0.0 (exclusive) and 1.0, got {self.duty_cycle}")
        if math.isnan(self.pulse_rate) or math.isinf(self.pulse_rate) or self.pulse_rate <= 0:
            raise ValueError(f"Pulse rate must be a positive finite number, got {self.pulse_rate}")


class ToneEngine:
    """
    Core engine for generating audio tones and frequencies.

    All internal processing uses float64 numpy arrays for maximum headroom
    during mixing/summing. Conversion to int16/int24 only happens at export.

    Usage:
        engine = ToneEngine(sample_rate=44100)

        # Pure tone
        signal = engine.tone(440.0, duration=10.0)

        # Binaural beat (returns stereo L, R)
        left, right = engine.binaural(200.0, beat_frequency=10.0, duration=60.0)

        # Isochronal pulses
        signal = engine.isochronal(528.0, pulse_rate=7.83, duration=60.0)

        # For ultrasonic / experimental work:
        engine = ToneEngine(sample_rate=96000, validation_mode='off')
    """

    def __init__(
        self,
        sample_rate: int = 44100,
        validation_mode: Optional[ValidationMode | str] = None,
    ):
        self.sample_rate = sample_rate
        if validation_mode is not None:
            if isinstance(validation_mode, str):
                validation_mode = ValidationMode(validation_mode)
            self.validation_mode = validation_mode
        else:
            self.validation_mode = None  # Use global default

    def _time_array(self, duration: float) -> np.ndarray:
        """Generate a time array for the given duration."""
        return np.linspace(0, duration, int(self.sample_rate * duration), endpoint=False)

    def _generate_waveform(
        self,
        frequency: float,
        t: np.ndarray,
        waveform: Waveform = Waveform.SINE,
        phase_offset: float = 0.0,
    ) -> np.ndarray:
        """Generate a single-cycle waveform at the given frequency."""
        phase = 2 * np.pi * frequency * t + phase_offset

        if waveform == Waveform.SINE:
            return np.sin(phase)
        elif waveform == Waveform.TRIANGLE:
            return 2 * np.abs(2 * (phase / (2 * np.pi) % 1) - 1) - 1
        elif waveform == Waveform.SQUARE:
            return np.sign(np.sin(phase))
        elif waveform == Waveform.SAWTOOTH:
            return 2 * (phase / (2 * np.pi) % 1) - 1
        else:
            raise ValueError(f"Unknown waveform: {waveform}")

    def tone(
        self,
        frequency: float,
        duration: float = 60.0,
        amplitude: float = 0.5,
        waveform: Waveform = Waveform.SINE,
        phase_offset: float = 0.0,
    ) -> np.ndarray:
        """
        Generate a pure tone.

        Args:
            frequency: Tone frequency in Hz
            duration: Duration in seconds
            amplitude: Volume (0.0 to 1.0)
            waveform: Waveform shape
            phase_offset: Phase offset in radians

        Returns:
            numpy array of audio samples (mono)
        """
        params = ToneParams(
            frequency=frequency,
            duration=duration,
            amplitude=amplitude,
            waveform=waveform,
            sample_rate=self.sample_rate,
            phase_offset=phase_offset,
            validation_mode=self.validation_mode,
        )
        t = self._time_array(params.duration)
        signal = self._generate_waveform(params.frequency, t, params.waveform, params.phase_offset)
        return signal * params.amplitude

    def binaural(
        self,
        base_frequency: float,
        beat_frequency: float,
        duration: float = 60.0,
        amplitude: float = 0.5,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate a binaural beat (stereo pair).

        Binaural beats work by playing slightly different frequencies in each ear.
        The brain perceives a "beat" at the difference frequency.

        Example: 200 Hz left + 210 Hz right = perceived 10 Hz beat (alpha range)

        Args:
            base_frequency: The carrier frequency in Hz
            beat_frequency: The desired beat frequency (difference) in Hz
            duration: Duration in seconds
            amplitude: Volume (0.0 to 1.0)

        Returns:
            Tuple of (left_channel, right_channel) numpy arrays
        """
        params = BinauralParams(
            base_frequency=base_frequency,
            beat_frequency=beat_frequency,
            duration=duration,
            amplitude=amplitude,
            sample_rate=self.sample_rate,
            validation_mode=self.validation_mode,
        )
        t = self._time_array(duration)

        # Left ear gets base frequency
        left_freq = params.base_frequency - (params.beat_frequency / 2)
        # Right ear gets base + beat difference
        right_freq = params.base_frequency + (params.beat_frequency / 2)

        left = np.sin(2 * np.pi * left_freq * t) * params.amplitude
        right = np.sin(2 * np.pi * right_freq * t) * params.amplitude

        return left, right

    def isochronal(
        self,
        frequency: float,
        pulse_rate: float,
        duration: float = 60.0,
        amplitude: float = 0.5,
        duty_cycle: float = 0.5,
        smooth: bool = True,
    ) -> np.ndarray:
        """
        Generate an isochronal tone (rhythmically pulsing tone).

        Unlike binaural beats which require headphones, isochronal tones
        work through speakers too. The tone pulses on and off at the
        desired entrainment frequency.

        Args:
            frequency: The carrier tone frequency in Hz
            pulse_rate: Pulses per second (entrainment frequency)
            duration: Duration in seconds
            amplitude: Volume (0.0 to 1.0)
            duty_cycle: On-time ratio (0.0 to 1.0)
            smooth: Use smooth envelope (raised cosine) vs hard on/off

        Returns:
            numpy array of audio samples (mono)
        """
        params = IsochronalParams(
            frequency=frequency,
            pulse_rate=pulse_rate,
            duty_cycle=duty_cycle,
            duration=duration,
            amplitude=amplitude,
            sample_rate=self.sample_rate,
            smooth_envelope=smooth,
            validation_mode=self.validation_mode,
        )
        t = self._time_array(duration)

        # Generate the carrier tone
        carrier = np.sin(2 * np.pi * params.frequency * t)

        # Generate the pulse envelope
        if params.smooth_envelope:
            # Raised cosine envelope -- sounds way nicer than hard on/off
            pulse_phase = (params.pulse_rate * t) % 1.0
            envelope = np.where(
                pulse_phase < params.duty_cycle,
                0.5 * (1 - np.cos(2 * np.pi * pulse_phase / params.duty_cycle)),
                0.0,
            )
        else:
            # Hard on/off (square pulse)
            pulse_phase = (params.pulse_rate * t) % 1.0
            envelope = np.where(pulse_phase < params.duty_cycle, 1.0, 0.0)

        return carrier * envelope * params.amplitude

    def harmonic_series(
        self,
        fundamental: float,
        num_harmonics: int = 8,
        duration: float = 60.0,
        amplitude: float = 0.5,
        decay: float = 0.7,
    ) -> np.ndarray:
        """
        Generate a tone with natural harmonic overtones.

        Each successive harmonic has its amplitude reduced by the decay factor.
        This creates a richer, more "natural" sounding tone compared to a
        pure sine wave.

        Args:
            fundamental: Fundamental frequency in Hz
            num_harmonics: Number of harmonics to include
            duration: Duration in seconds
            amplitude: Base amplitude
            decay: Amplitude decay per harmonic (0.0 to 1.0)

        Returns:
            numpy array of audio samples (mono)
        """
        t = self._time_array(duration)
        signal = np.zeros_like(t)

        for n in range(1, num_harmonics + 1):
            harmonic_freq = fundamental * n
            if harmonic_freq > self.sample_rate / 2:
                break  # Nyquist limit
            harmonic_amp = amplitude * (decay ** (n - 1))
            signal += np.sin(2 * np.pi * harmonic_freq * t) * harmonic_amp

        # Normalize to prevent clipping
        peak = np.max(np.abs(signal))
        if peak > 0:
            signal = signal * (amplitude / peak)

        return signal

    def frequency_sweep(
        self,
        start_freq: float,
        end_freq: float,
        duration: float = 60.0,
        amplitude: float = 0.5,
        logarithmic: bool = True,
    ) -> np.ndarray:
        """
        Generate a frequency sweep (glissando/chirp).

        Useful for scanning through frequency ranges or creating
        transition effects between tones.

        Args:
            start_freq: Starting frequency in Hz
            end_freq: Ending frequency in Hz
            duration: Duration in seconds
            amplitude: Volume
            logarithmic: Use logarithmic sweep (more natural) vs linear

        Returns:
            numpy array of audio samples (mono)
        """
        t = self._time_array(duration)

        if logarithmic:
            # Logarithmic sweep (constant perceived rate of change)
            freq = start_freq * (end_freq / start_freq) ** (t / duration)
            phase = 2 * np.pi * start_freq * duration / np.log(end_freq / start_freq) * (
                (end_freq / start_freq) ** (t / duration) - 1
            )
        else:
            # Linear sweep
            freq = start_freq + (end_freq - start_freq) * t / duration
            phase = 2 * np.pi * (start_freq * t + (end_freq - start_freq) * t**2 / (2 * duration))

        return np.sin(phase) * amplitude

    def noise(
        self,
        color: str = "pink",
        duration: float = 60.0,
        amplitude: float = 0.1,
    ) -> np.ndarray:
        """
        Generate colored noise.

        Args:
            color: 'white', 'pink', or 'brown' noise
            duration: Duration in seconds
            amplitude: Volume

        Returns:
            numpy array of audio samples (mono)
        """
        num_samples = int(self.sample_rate * duration)

        if color == "white":
            signal = np.random.randn(num_samples)
        elif color == "pink":
            # Voss-McCartney algorithm for pink noise
            signal = self._pink_noise(num_samples)
        elif color == "brown":
            # Brownian noise (integrated white noise)
            signal = np.cumsum(np.random.randn(num_samples))
            signal = signal - np.mean(signal)
        else:
            raise ValueError(f"Unknown noise color: {color}. Use 'white', 'pink', or 'brown'")

        # Normalize
        peak = np.max(np.abs(signal))
        if peak > 0:
            signal = signal / peak

        return signal * amplitude

    def _pink_noise(self, num_samples: int) -> np.ndarray:
        """Generate pink noise using the Voss-McCartney algorithm."""
        # Use 16 rows of random values
        num_rows = 16
        array = np.random.randn(num_rows, num_samples)

        # Apply the Voss algorithm
        result = np.zeros(num_samples)
        for i in range(num_rows):
            step = 2**i
            held = np.repeat(array[i, ::step], step)[:num_samples]
            result += held

        return result

    def amplitude_modulation(
        self,
        signal: np.ndarray,
        mod_frequency: float,
        mod_depth: float = 0.5,
    ) -> np.ndarray:
        """
        Apply amplitude modulation (tremolo) to an existing signal.

        Args:
            signal: Input audio signal
            mod_frequency: Modulation frequency in Hz
            mod_depth: Modulation depth (0.0 = none, 1.0 = full)

        Returns:
            Modulated signal
        """
        t = np.linspace(0, len(signal) / self.sample_rate, len(signal), endpoint=False)
        modulator = 1.0 - mod_depth * 0.5 * (1 - np.cos(2 * np.pi * mod_frequency * t))
        return signal * modulator

    def fade(
        self,
        signal: np.ndarray,
        fade_in: float = 2.0,
        fade_out: float = 2.0,
    ) -> np.ndarray:
        """
        Apply fade-in and fade-out to a signal.

        Args:
            signal: Input audio signal
            fade_in: Fade-in duration in seconds
            fade_out: Fade-out duration in seconds

        Returns:
            Signal with fades applied
        """
        result = signal.copy()
        fade_in_samples = int(fade_in * self.sample_rate)
        fade_out_samples = int(fade_out * self.sample_rate)

        if fade_in_samples > 0 and fade_in_samples <= len(result):
            fade_in_curve = np.linspace(0, 1, fade_in_samples) ** 2  # quadratic ease-in
            result[:fade_in_samples] *= fade_in_curve

        if fade_out_samples > 0 and fade_out_samples <= len(result):
            fade_out_curve = np.linspace(1, 0, fade_out_samples) ** 2  # quadratic ease-out
            result[-fade_out_samples:] *= fade_out_curve

        return result
