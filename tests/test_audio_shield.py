"""
Tests for the Solfeggio Frequency Generator
============================================

Tests cover:
- ToneEngine: tone generation, binaural beats, isochronal tones
- Presets: data integrity, search functions
- Mixer: layer management, mixdown
- Export: WAV file creation
- CLI: command parsing
"""

import os
import tempfile
import warnings
import wave
from pathlib import Path

import numpy as np
import pytest


# ---------------------------------------------------------------------------
# ToneEngine Tests
# ---------------------------------------------------------------------------

class TestToneEngine:
    """Tests for the core tone generation engine."""

    def setup_method(self):
        from audio_shield.engine import ToneEngine
        self.engine = ToneEngine(sample_rate=44100)

    def test_tone_basic(self):
        """Generate a basic 440 Hz tone."""
        signal = self.engine.tone(440.0, duration=1.0, amplitude=0.5)
        assert len(signal) == 44100
        assert np.max(np.abs(signal)) <= 0.5 + 1e-6
        assert np.max(np.abs(signal)) > 0.0

    def test_tone_frequency_accuracy(self):
        """Verify the generated frequency is correct using FFT."""
        freq = 528.0
        signal = self.engine.tone(freq, duration=1.0, amplitude=1.0)

        # FFT to find dominant frequency
        fft = np.fft.fft(signal)
        freqs = np.fft.fftfreq(len(signal), 1.0 / 44100)
        magnitude = np.abs(fft[: len(fft) // 2])
        dominant_freq = freqs[np.argmax(magnitude)]

        # Should be within 1 Hz of target
        assert abs(dominant_freq - freq) < 1.0, f"Expected ~{freq} Hz, got {dominant_freq} Hz"

    def test_tone_duration(self):
        """Verify the signal has correct duration."""
        duration = 5.0
        signal = self.engine.tone(440.0, duration=duration)
        expected_samples = int(44100 * duration)
        assert len(signal) == expected_samples

    def test_tone_amplitude(self):
        """Verify amplitude is respected."""
        for amp in [0.1, 0.5, 0.8, 1.0]:
            signal = self.engine.tone(440.0, duration=0.5, amplitude=amp)
            assert np.max(np.abs(signal)) <= amp + 1e-6

    def test_tone_invalid_frequency(self):
        """Should reject catastrophic frequency values regardless of validation mode."""
        from audio_shield.engine import ToneParams, ValidationMode
        # Zero and negative always rejected
        with pytest.raises(ValueError):
            ToneParams(frequency=0.0)
        with pytest.raises(ValueError):
            ToneParams(frequency=-100.0)
        # NaN and inf always rejected
        with pytest.raises(ValueError):
            ToneParams(frequency=float('nan'))
        with pytest.raises(ValueError):
            ToneParams(frequency=float('inf'))

    def test_frequency_nyquist_strict(self):
        """Strict mode should reject frequencies above Nyquist."""
        from audio_shield.engine import ToneParams, ValidationMode
        with pytest.raises(ValueError, match="Nyquist"):
            ToneParams(frequency=30000.0, sample_rate=44100, validation_mode=ValidationMode.STRICT)

    def test_frequency_nyquist_warn(self):
        """Warn mode should allow but warn about frequencies above Nyquist."""
        import warnings
        from audio_shield.engine import ToneParams, ValidationMode
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            ToneParams(frequency=30000.0, sample_rate=44100, validation_mode=ValidationMode.WARN)
            assert len(w) == 1
            assert "Nyquist" in str(w[0].message)

    def test_frequency_nyquist_off(self):
        """Off mode should silently allow frequencies above Nyquist."""
        import warnings
        from audio_shield.engine import ToneParams, ValidationMode
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            ToneParams(frequency=30000.0, sample_rate=44100, validation_mode=ValidationMode.OFF)
            assert len(w) == 0

    def test_frequency_high_sample_rate_valid(self):
        """30kHz should be valid at 96kHz sample rate (Nyquist = 48kHz)."""
        from audio_shield.engine import ToneParams, ValidationMode
        # Should not raise even in strict mode
        params = ToneParams(frequency=30000.0, sample_rate=96000, validation_mode=ValidationMode.STRICT)
        assert params.frequency == 30000.0

    def test_engine_validation_mode(self):
        """Engine should pass its validation mode to params."""
        from audio_shield.engine import ToneEngine, ValidationMode
        engine = ToneEngine(sample_rate=44100, validation_mode=ValidationMode.OFF)
        # Should not warn or error for above-Nyquist
        signal = engine.tone(30000.0, duration=0.1)
        assert len(signal) > 0

    def test_tone_waveforms(self):
        """Generate all waveform types without error."""
        from audio_shield.engine import Waveform
        for wf in Waveform:
            signal = self.engine.tone(440.0, duration=0.1, waveform=wf)
            assert len(signal) > 0
            assert not np.any(np.isnan(signal))

    def test_binaural_basic(self):
        """Generate binaural beats and verify stereo output."""
        left, right = self.engine.binaural(200.0, beat_frequency=10.0, duration=1.0)
        assert len(left) == len(right)
        assert len(left) == 44100
        # Left and right should be different (different frequencies)
        assert not np.array_equal(left, right)

    def test_binaural_frequency_difference(self):
        """Verify the frequency difference between channels matches beat frequency."""
        base = 200.0
        beat = 10.0
        left, right = self.engine.binaural(base, beat_frequency=beat, duration=1.0, amplitude=1.0)

        # FFT both channels
        left_fft = np.abs(np.fft.fft(left)[: len(left) // 2])
        right_fft = np.abs(np.fft.fft(right)[: len(right) // 2])
        freqs = np.fft.fftfreq(len(left), 1.0 / 44100)[: len(left) // 2]

        left_peak = freqs[np.argmax(left_fft)]
        right_peak = freqs[np.argmax(right_fft)]

        # The difference should equal the beat frequency
        assert abs(abs(right_peak - left_peak) - beat) < 1.0

    def test_binaural_invalid_params(self):
        """Beat frequency should be less than base frequency."""
        from audio_shield.engine import BinauralParams
        with pytest.raises(ValueError):
            BinauralParams(base_frequency=100.0, beat_frequency=200.0)

    def test_binaural_high_beat_allowed(self):
        """Beat frequencies above 40 Hz should be allowed (no philosophical limits)."""
        from audio_shield.engine import BinauralParams
        # 60 Hz beat on 200 Hz carrier -- previously would have errored
        params = BinauralParams(base_frequency=200.0, beat_frequency=60.0)
        assert params.beat_frequency == 60.0

    def test_binaural_catastrophic_values(self):
        """NaN/inf/negative should always be rejected."""
        from audio_shield.engine import BinauralParams
        with pytest.raises(ValueError):
            BinauralParams(base_frequency=float('nan'), beat_frequency=10.0)
        with pytest.raises(ValueError):
            BinauralParams(base_frequency=200.0, beat_frequency=-5.0)

    def test_isochronal_basic(self):
        """Generate isochronal tones."""
        signal = self.engine.isochronal(528.0, pulse_rate=7.83, duration=1.0)
        assert len(signal) == 44100
        # Signal should have periods of silence (near-zero)
        # due to the pulsing
        assert np.min(np.abs(signal)) < 0.01

    def test_isochronal_smooth_vs_hard(self):
        """Smooth and hard envelopes should differ."""
        smooth = self.engine.isochronal(440.0, pulse_rate=5.0, duration=1.0, smooth=True)
        hard = self.engine.isochronal(440.0, pulse_rate=5.0, duration=1.0, smooth=False)
        # They should be different signals
        assert not np.allclose(smooth, hard, atol=0.01)

    def test_isochronal_invalid_duty_cycle(self):
        """Duty cycle out of range should be rejected."""
        from audio_shield.engine import IsochronalParams
        with pytest.raises(ValueError):
            IsochronalParams(frequency=440.0, pulse_rate=5.0, duty_cycle=0.0)
        with pytest.raises(ValueError):
            IsochronalParams(frequency=440.0, pulse_rate=5.0, duty_cycle=1.5)

    def test_isochronal_invalid_pulse_rate(self):
        """Invalid pulse rate should be rejected."""
        from audio_shield.engine import IsochronalParams
        with pytest.raises(ValueError):
            IsochronalParams(frequency=440.0, pulse_rate=-1.0)
        with pytest.raises(ValueError):
            IsochronalParams(frequency=440.0, pulse_rate=float('nan'))

    def test_harmonic_series(self):
        """Generate harmonic series."""
        signal = self.engine.harmonic_series(440.0, num_harmonics=4, duration=0.5)
        assert len(signal) > 0
        assert not np.any(np.isnan(signal))

    def test_frequency_sweep(self):
        """Generate a frequency sweep."""
        signal = self.engine.frequency_sweep(200.0, 800.0, duration=1.0)
        assert len(signal) == 44100

    def test_frequency_sweep_linear(self):
        """Generate a linear frequency sweep."""
        signal = self.engine.frequency_sweep(200.0, 800.0, duration=1.0, logarithmic=False)
        assert len(signal) == 44100

    def test_noise_colors(self):
        """Generate different noise colors."""
        for color in ["white", "pink", "brown"]:
            signal = self.engine.noise(color=color, duration=0.5)
            assert len(signal) > 0
            assert not np.any(np.isnan(signal))

    def test_noise_invalid_color(self):
        """Should reject unknown noise colors."""
        with pytest.raises(ValueError):
            self.engine.noise(color="purple", duration=0.5)

    def test_amplitude_modulation(self):
        """Apply amplitude modulation to a signal."""
        signal = self.engine.tone(440.0, duration=1.0, amplitude=0.5)
        modulated = self.engine.amplitude_modulation(signal, mod_frequency=5.0, mod_depth=0.5)
        assert len(modulated) == len(signal)
        # Modulated signal should have lower peak than original at some points
        assert np.min(np.abs(modulated)) < np.min(np.abs(signal)) + 0.1

    def test_fade(self):
        """Apply fade in/out."""
        signal = self.engine.tone(440.0, duration=2.0, amplitude=0.5)
        faded = self.engine.fade(signal, fade_in=0.5, fade_out=0.5)
        # Start should be near zero
        assert abs(faded[0]) < 0.01
        # End should be near zero
        assert abs(faded[-1]) < 0.01


# ---------------------------------------------------------------------------
# Presets Tests
# ---------------------------------------------------------------------------

class TestPresets:
    """Tests for frequency presets and data integrity."""

    def test_solfeggio_frequencies_exist(self):
        """All 9 solfeggio frequencies should be present."""
        from audio_shield.presets import SOLFEGGIO_FREQUENCIES
        expected_freqs = {174.0, 285.0, 396.0, 417.0, 528.0, 639.0, 741.0, 852.0, 963.0}
        actual_freqs = {info.frequency for info in SOLFEGGIO_FREQUENCIES.values()}
        assert expected_freqs == actual_freqs

    def test_chakra_frequencies_count(self):
        """Should have 7 chakra frequencies."""
        from audio_shield.presets import CHAKRA_FREQUENCIES
        assert len(CHAKRA_FREQUENCIES) == 7

    def test_brainwave_bands(self):
        """Brainwave bands should cover expected ranges."""
        from audio_shield.presets import BRAINWAVE_BANDS
        assert "delta" in BRAINWAVE_BANDS
        assert "theta" in BRAINWAVE_BANDS
        assert "alpha" in BRAINWAVE_BANDS
        assert "beta" in BRAINWAVE_BANDS
        assert "gamma" in BRAINWAVE_BANDS

    def test_brainwave_band_ranges(self):
        """Brainwave bands should have valid ranges."""
        from audio_shield.presets import BRAINWAVE_BANDS
        for name, band in BRAINWAVE_BANDS.items():
            assert band.min_freq < band.max_freq, f"{name}: min >= max"
            assert band.min_freq <= band.target_freq <= band.max_freq, (
                f"{name}: target {band.target_freq} not in range [{band.min_freq}, {band.max_freq}]"
            )

    def test_schumann_fundamental(self):
        """Schumann fundamental should be ~7.83 Hz."""
        from audio_shield.presets import SCHUMANN_RESONANCES
        assert abs(SCHUMANN_RESONANCES["fundamental"].frequency - 7.83) < 0.01

    def test_list_presets(self):
        """list_presets should return preset names."""
        from audio_shield.presets import list_presets
        presets = list_presets()
        assert len(presets) > 0
        assert "deep_focus" in presets
        assert "deep_sleep" in presets

    def test_get_preset(self):
        """get_preset should return a Preset object."""
        from audio_shield.presets import get_preset
        preset = get_preset("deep_focus")
        assert preset is not None
        assert preset.name == "Deep Focus"
        assert len(preset.tones) > 0

    def test_get_preset_missing(self):
        """get_preset should return None for unknown presets."""
        from audio_shield.presets import get_preset
        assert get_preset("nonexistent_preset") is None

    def test_search_by_tag(self):
        """search_by_tag should find matching frequencies."""
        from audio_shield.presets import search_by_tag
        results = search_by_tag("healing")
        assert len(results) > 0

    def test_get_all_frequencies(self):
        """get_all_frequencies should return all frequencies."""
        from audio_shield.presets import get_all_frequencies
        all_freqs = get_all_frequencies()
        assert len(all_freqs) > 20  # We have many frequencies defined

    def test_composed_presets_valid(self):
        """All composed presets should have valid structure."""
        from audio_shield.presets import COMPOSED_PRESETS
        for name, preset in COMPOSED_PRESETS.items():
            assert preset.name, f"Preset '{name}' has no name"
            assert preset.description, f"Preset '{name}' has no description"
            assert preset.duration > 0, f"Preset '{name}' has invalid duration"
            for tone in preset.tones:
                assert "frequency" in tone, f"Preset '{name}' tone missing frequency"
                assert tone["frequency"] > 0, f"Preset '{name}' has invalid tone frequency"


# ---------------------------------------------------------------------------
# Mixer Tests
# ---------------------------------------------------------------------------

class TestMixer:
    """Tests for the audio mixer."""

    def setup_method(self):
        from audio_shield.engine import ToneEngine
        from audio_shield.mixer import Mixer
        self.engine = ToneEngine(sample_rate=44100)
        self.mixer = Mixer(sample_rate=44100)

    def test_add_layer(self):
        """Add a mono layer."""
        signal = self.engine.tone(440.0, duration=1.0)
        self.mixer.add_layer("test", signal, volume=0.5)
        assert len(self.mixer.layers) == 1
        assert self.mixer.layers[0].name == "test"

    def test_add_binaural_layer(self):
        """Add a stereo binaural layer."""
        left, right = self.engine.binaural(200.0, 10.0, duration=1.0)
        self.mixer.add_binaural_layer("binaural", left, right)
        assert len(self.mixer.layers) == 1
        assert self.mixer.layers[0].is_stereo

    def test_remove_layer(self):
        """Remove a layer by name."""
        signal = self.engine.tone(440.0, duration=1.0)
        self.mixer.add_layer("test", signal)
        assert self.mixer.remove_layer("test") is True
        assert len(self.mixer.layers) == 0

    def test_remove_nonexistent(self):
        """Removing a non-existent layer should return False."""
        assert self.mixer.remove_layer("ghost") is False

    def test_mixdown_mono(self):
        """Mix layers to mono."""
        signal = self.engine.tone(440.0, duration=1.0)
        self.mixer.add_layer("test", signal, volume=0.5)
        mono = self.mixer.mixdown_mono()
        assert len(mono) == 44100

    def test_mixdown_stereo(self):
        """Mix layers to stereo."""
        signal = self.engine.tone(440.0, duration=1.0)
        self.mixer.add_layer("test", signal, volume=0.5)
        left, right = self.mixer.mixdown()
        assert len(left) == len(right) == 44100

    def test_mixdown_multiple_layers(self):
        """Mix multiple layers."""
        s1 = self.engine.tone(440.0, duration=1.0, amplitude=0.3)
        s2 = self.engine.tone(528.0, duration=1.0, amplitude=0.3)
        self.mixer.add_layer("a440", s1)
        self.mixer.add_layer("s528", s2)
        left, right = self.mixer.mixdown()
        assert len(left) == 44100
        # Mixed signal should be different from either individual
        assert not np.array_equal(left, s1)

    def test_mixdown_empty(self):
        """Mixing with no layers should raise."""
        with pytest.raises(ValueError):
            self.mixer.mixdown()

    def test_mixdown_normalization(self):
        """Output should not clip when normalized."""
        s1 = self.engine.tone(440.0, duration=1.0, amplitude=0.8)
        s2 = self.engine.tone(528.0, duration=1.0, amplitude=0.8)
        self.mixer.add_layer("a", s1)
        self.mixer.add_layer("b", s2)
        left, right = self.mixer.mixdown(normalize=True)
        assert np.max(np.abs(left)) <= 1.0 + 1e-6
        assert np.max(np.abs(right)) <= 1.0 + 1e-6

    def test_muted_layer(self):
        """Muted layers should not contribute to mix."""
        signal = self.engine.tone(440.0, duration=1.0, amplitude=0.5)
        layer = self.mixer.add_layer("muted", signal, volume=0.5)
        layer.muted = True
        # Add a non-muted layer too so mixdown works
        silence = np.zeros(44100)
        self.mixer.add_layer("silence", silence)
        left, right = self.mixer.mixdown()
        # Output should be effectively silent
        assert np.max(np.abs(left)) < 1e-10

    def test_panning(self):
        """Panning should shift audio between channels."""
        signal = self.engine.tone(440.0, duration=0.5, amplitude=0.5)

        # Hard left
        from audio_shield.mixer import Mixer
        mixer_l = Mixer()
        mixer_l.add_layer("left", signal, pan=-1.0)
        left, right = mixer_l.mixdown()
        assert np.max(np.abs(left)) > np.max(np.abs(right))

        # Hard right
        mixer_r = Mixer()
        mixer_r.add_layer("right", signal, pan=1.0)
        left, right = mixer_r.mixdown()
        assert np.max(np.abs(right)) > np.max(np.abs(left))


# ---------------------------------------------------------------------------
# Export Tests
# ---------------------------------------------------------------------------

class TestExport:
    """Tests for WAV file export."""

    def setup_method(self):
        from audio_shield.engine import ToneEngine
        self.engine = ToneEngine(sample_rate=44100)

    def test_export_mono_wav(self):
        """Export a mono WAV file."""
        from audio_shield.export import export_wav

        signal = self.engine.tone(440.0, duration=1.0)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            path = export_wav(signal, f.name)

        try:
            assert path.exists()
            with wave.open(str(path), "r") as wf:
                assert wf.getnchannels() == 1
                assert wf.getsampwidth() == 2  # 16-bit
                assert wf.getframerate() == 44100
                assert wf.getnframes() == 44100
        finally:
            os.unlink(path)

    def test_export_stereo_wav(self):
        """Export a stereo WAV file."""
        from audio_shield.export import export_stereo_wav

        left, right = self.engine.binaural(200.0, 10.0, duration=1.0)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            path = export_stereo_wav(left, right, f.name)

        try:
            assert path.exists()
            with wave.open(str(path), "r") as wf:
                assert wf.getnchannels() == 2
                assert wf.getsampwidth() == 2
                assert wf.getframerate() == 44100
        finally:
            os.unlink(path)

    def test_export_24bit(self):
        """Export a 24-bit WAV file."""
        from audio_shield.export import export_wav

        signal = self.engine.tone(440.0, duration=0.5)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            path = export_wav(signal, f.name, bit_depth=24)

        try:
            assert path.exists()
            with wave.open(str(path), "r") as wf:
                assert wf.getsampwidth() == 3  # 24-bit
        finally:
            os.unlink(path)

    def test_export_creates_directories(self):
        """Export should create parent directories."""
        from audio_shield.export import export_wav

        signal = self.engine.tone(440.0, duration=0.1)
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "sub", "dir", "test.wav")
            path = export_wav(signal, output_path)
            assert path.exists()

    def test_export_session(self):
        """Export a complete session with metadata."""
        from audio_shield.export import export_session

        left, right = self.engine.binaural(200.0, 10.0, duration=0.5)
        with tempfile.TemporaryDirectory() as tmpdir:
            result = export_session(left, right, name="test_session", output_dir=tmpdir, also_mono=True)
            assert "stereo" in result["files"]
            assert "mono" in result["files"]
            assert "metadata" in result["files"]
            assert os.path.exists(result["files"]["stereo"])
            assert os.path.exists(result["files"]["mono"])
            assert os.path.exists(result["files"]["metadata"])


# ---------------------------------------------------------------------------
# PresetMixer Tests
# ---------------------------------------------------------------------------

class TestPresetMixer:
    """Tests for the PresetMixer convenience class."""

    def test_build_preset(self):
        """Build a preset into audio."""
        from audio_shield.presets import get_preset
        from audio_shield.mixer import PresetMixer

        preset = get_preset("deep_focus")
        pm = PresetMixer(preset, sample_rate=44100)
        left, right = pm.build(duration=5.0)  # Short duration for testing
        assert len(left) == len(right)
        assert len(left) > 0

    def test_build_all_presets(self):
        """Build all presets to verify they don't error out."""
        from audio_shield.presets import COMPOSED_PRESETS
        from audio_shield.mixer import PresetMixer

        for name, preset in COMPOSED_PRESETS.items():
            pm = PresetMixer(preset, sample_rate=22050)  # Lower sample rate for speed
            left, right = pm.build(duration=2.0)  # Very short for testing
            assert len(left) > 0, f"Preset '{name}' produced empty audio"
            assert not np.any(np.isnan(left)), f"Preset '{name}' produced NaN"
            assert not np.any(np.isnan(right)), f"Preset '{name}' produced NaN"


# ---------------------------------------------------------------------------
# CLI Tests
# ---------------------------------------------------------------------------

class TestCLIPathHandling:
    """Tests for CLI output path resolution."""

    def test_resolve_wav_extension(self):
        """Should ensure .wav extension."""
        from audio_shield.cli import _resolve_output_path
        path = _resolve_output_path("/tmp/test_output")
        assert path.suffix == ".wav"

    def test_resolve_existing_wav(self):
        """Should keep .wav if already present."""
        from audio_shield.cli import _resolve_output_path
        path = _resolve_output_path("/tmp/test.wav")
        assert str(path).endswith(".wav")
        assert not str(path).endswith(".wav.wav")

    def test_resolve_expanduser(self):
        """Should expand ~ in paths."""
        from audio_shield.cli import _resolve_output_path
        path = _resolve_output_path("~/test_solfeggio_output.wav")
        assert "~" not in str(path)

    def test_resolve_directory_creates_file(self):
        """When given a directory, should create a filename inside it."""
        from audio_shield.cli import _resolve_output_path
        with tempfile.TemporaryDirectory() as tmpdir:
            path = _resolve_output_path(tmpdir + "/", default_name="test")
            assert path.parent == Path(tmpdir)
            assert path.suffix == ".wav"
            assert "test_" in path.name

    def test_resolve_creates_parents(self):
        """Should create parent directories that don't exist."""
        from audio_shield.cli import _resolve_output_path
        with tempfile.TemporaryDirectory() as tmpdir:
            path = _resolve_output_path(f"{tmpdir}/deep/nested/dir/output.wav")
            assert path.parent.exists()


class TestCLI:
    """Tests for the CLI command parsing."""

    def test_list_presets_command(self, capsys):
        """list-presets command should work."""
        from audio_shield.cli import main
        main(["list-presets"])
        captured = capsys.readouterr()
        assert "deep_focus" in captured.out
        assert "deep_sleep" in captured.out

    def test_list_frequencies_command(self, capsys):
        """list-frequencies command should work."""
        from audio_shield.cli import main
        main(["list-frequencies"])
        captured = capsys.readouterr()
        assert "528" in captured.out
        assert "Solfeggio" in captured.out

    def test_info_preset(self, capsys):
        """info command for a preset."""
        from audio_shield.cli import main
        main(["info", "deep_focus"])
        captured = capsys.readouterr()
        assert "Deep Focus" in captured.out

    def test_info_frequency(self, capsys):
        """info command for a frequency key."""
        from audio_shield.cli import main
        main(["info", "solfeggio.mi"])
        captured = capsys.readouterr()
        assert "528" in captured.out

    def test_tone_command(self):
        """tone command should generate a WAV file."""
        from audio_shield.cli import main
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            try:
                main(["tone", "528", "--duration", "1", "--output", f.name])
                assert os.path.exists(f.name)
                assert os.path.getsize(f.name) > 0
            finally:
                os.unlink(f.name)

    def test_binaural_command(self):
        """binaural command should generate a WAV file."""
        from audio_shield.cli import main
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            try:
                main(["binaural", "200", "--beat", "10", "--duration", "1", "--output", f.name])
                assert os.path.exists(f.name)
                assert os.path.getsize(f.name) > 0
            finally:
                os.unlink(f.name)
