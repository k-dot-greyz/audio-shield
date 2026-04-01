"""
Solfeggio & Custom Frequency Generator
=======================================

A comprehensive tone generation engine for solfeggio frequencies,
binaural beats, isochronal tones, and custom frequency compositions.

Part of the zenOS ecosystem.

Legal note: This implementation uses publicly available psychoacoustic
science and ancient frequency knowledge. No proprietary algorithms
from any commercial app are used.
"""

from audio_shield.engine import ToneEngine, ValidationMode, set_validation_mode
from audio_shield.presets import (
    SOLFEGGIO_FREQUENCIES,
    CHAKRA_FREQUENCIES,
    BRAINWAVE_BANDS,
    PLANETARY_FREQUENCIES,
    SCHUMANN_RESONANCES,
    get_preset,
    list_presets,
)
from audio_shield.mixer import Mixer, Layer
from audio_shield.export import export_wav, export_stereo_wav

__version__ = "0.1.0"
__all__ = [
    "ToneEngine",
    "ValidationMode",
    "set_validation_mode",
    "Mixer",
    "Layer",
    "SOLFEGGIO_FREQUENCIES",
    "CHAKRA_FREQUENCIES",
    "BRAINWAVE_BANDS",
    "PLANETARY_FREQUENCIES",
    "SCHUMANN_RESONANCES",
    "get_preset",
    "list_presets",
    "export_wav",
    "export_stereo_wav",
]
