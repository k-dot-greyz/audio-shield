# Audio Shield

A standalone tone generation engine for solfeggio frequencies, binaural beats, isochronal tones, brainwave entrainment, and custom frequency compositions. Extracted from the zenOS ecosystem for clean reuse as a dedicated audio tool.

## What This Does (vs. Endel)

[Endel](https://endel.io/) creates adaptive, AI-driven soundscapes. Their core IP is in their *adaptive algorithms* and specific sound engine. We don't touch any of that.

What we **do** build (all from public domain science):

| Feature | Description | Legal Status |
|---------|-------------|--------------|
| Solfeggio frequencies | Ancient 9-tone scale (174-963 Hz) | Public domain / ancient knowledge |
| Binaural beats | Two frequencies creating perceived third | Well-documented psychoacoustics |
| Isochronal tones | Rhythmic tone pulses for entrainment | Standard audio technique |
| Brainwave entrainment | Delta/theta/alpha/beta/gamma targeting | Published neuroscience research |
| Planetary frequencies | Hans Cousto's cosmic octave calculations | Published mathematical derivations |
| Schumann resonances | Earth's EM resonant frequencies | Measured physical constants |
| Custom compositions | YAML-defined multi-layer sessions | Original implementation |

## Quick Start

```bash
# List all available presets
python3 -m audio_shield list-presets --verbose

# Generate a 528 Hz healing tone (5 minutes)
python3 -m audio_shield tone 528 --duration 300 --output healing_528.wav

# Generate alpha binaural beats (10 Hz) for relaxation
python3 -m audio_shield binaural 200 --beat 10 --duration 600 --output alpha_relax.wav

# Use the ADHD focus preset
python3 -m audio_shield preset adhd_helper --output adhd_focus.wav

# Full solfeggio sonic bath
python3 -m audio_shield preset full_solfeggio --output solfeggio_bath.wav

# Custom session from YAML
python3 -m audio_shield compose --config examples/deep_focus_session.yaml
```

## Architecture

```
audio-shield/
├── audio_shield/
│   ├── __init__.py      # Package entry point
│   ├── __main__.py      # python -m audio_shield
│   ├── engine.py        # Core tone generation (ToneEngine)
│   ├── presets.py       # Frequency databases & composed presets
│   ├── mixer.py         # Multi-layer audio mixing
│   ├── export.py        # WAV file export (16/24-bit)
│   └── cli.py           # Command-line interface
├── examples/
│   ├── deep_focus_session.yaml
│   ├── sleep_session.yaml
│   └── meditation_session.yaml
├── webapp/              # Static PWA experiment assets
├── tests/
│   └── test_audio_shield.py
├── pyproject.toml
└── README.md
```

## Frequency Database

### Solfeggio Frequencies (Ancient Scale)

| Frequency | Name | Traditional Association |
|-----------|------|----------------------|
| 174 Hz | Foundation | Pain relief, grounding |
| 285 Hz | Quantum Cognition | Cellular healing |
| 396 Hz | UT - Liberation | Release guilt & fear |
| 417 Hz | RE - Resonance | Facilitate change |
| 528 Hz | MI - Miracle | Transformation, "DNA repair" |
| 639 Hz | FA - Family | Relationships, connection |
| 741 Hz | SOL - Solve | Intuition, expression |
| 852 Hz | LA - Awe | Spiritual awakening |
| 963 Hz | Divine Connection | Pineal gland, enlightenment |

### Brainwave Entrainment Bands

| Band | Range | Target | Use Case |
|------|-------|--------|----------|
| Delta | 0.5-4 Hz | 2 Hz | Deep sleep, healing |
| Theta | 4-8 Hz | 6 Hz | Meditation, creativity, dreams |
| Alpha | 8-13 Hz | 10 Hz | Relaxation, calm focus |
| **SMR** | **12-15 Hz** | **13.5 Hz** | **ADHD focus, calm alertness** |
| Low Beta | 13-18 Hz | 15 Hz | Studying, reading |
| Beta | 13-30 Hz | 18 Hz | Active thinking, concentration |
| High Beta | 18-30 Hz | 22 Hz | Complex tasks |
| Gamma | 30-100 Hz | 40 Hz | Peak performance, insight |

> **ADHD Note**: The SMR (Sensorimotor Rhythm) band at 12-15 Hz has shown promise in neurofeedback research for improving sustained attention. The `adhd_helper` preset targets this range.

### Also Included

- **Chakra frequencies** (7 chakras, traditional tunings)
- **Planetary frequencies** (Hans Cousto's cosmic octave -- Earth, Sun, Moon, planets)
- **Schumann resonances** (Earth's EM heartbeat: 7.83 Hz fundamental + harmonics)
- **Special frequencies** (A432 tuning, 111 Hz megalithic, Fibonacci series)

## Composed Presets

| Preset | Duration | What It Does |
|--------|----------|-------------|
| `deep_focus` | 30 min | 528 Hz + SMR binaural for concentration |
| `flow_state` | 60 min | 432 Hz + Om + theta for creative flow |
| `adhd_helper` | 30 min | 528 Hz + 396 Hz + SMR binaural (13.5 Hz) |
| `deep_sleep` | 60 min | 174 Hz + delta binaural (2 Hz) |
| `calm_down` | 20 min | Om + 639 Hz + alpha binaural (10 Hz) |
| `schumann_ground` | 20 min | 396 Hz isochronal at 7.83 Hz |
| `deep_meditation` | 30 min | Om + 852 Hz + theta binaural (6 Hz) |
| `third_eye` | 20 min | 852 Hz + 963 Hz + gamma binaural (40 Hz) |
| `dna_repair` | 30 min | 528 Hz + 285 Hz + Schumann binaural |
| `full_solfeggio` | 30 min | All 9 solfeggio frequencies layered |
| `morning_boost` | 10 min | Sun freq + 417 Hz + beta binaural (18 Hz) |
| `gamma_peak` | 20 min | 432 Hz isochronal + gamma binaural (40 Hz) |

## Custom Compositions (YAML)

Create your own sessions with YAML config files:

```yaml
name: my_custom_session
duration: 1800  # 30 minutes
fade_in: 5.0
fade_out: 8.0

layers:
  - name: carrier
    type: tone
    frequency: 528.0
    amplitude: 0.25
    waveform: sine

  - name: binaural
    type: binaural
    frequency: 200.0
    beat_frequency: 14.0
    amplitude: 0.3

  - name: pulse
    type: isochronal
    frequency: 396.0
    pulse_rate: 7.83
    amplitude: 0.15

  - name: overtones
    type: harmonic
    frequency: 136.1
    harmonics: 6
    decay: 0.6
    amplitude: 0.2

  - name: background
    type: noise
    color: pink  # white, pink, or brown
    amplitude: 0.04

  - name: transition
    type: sweep
    start_frequency: 200.0
    end_frequency: 800.0
    amplitude: 0.1
    logarithmic: true
```

### Layer Types

| Type | Description | Extra Params |
|------|-------------|-------------|
| `tone` | Pure waveform | `waveform` (sine/triangle/square/sawtooth) |
| `binaural` | Stereo binaural beat | `beat_frequency` |
| `isochronal` | Pulsing tone | `pulse_rate`, `duty_cycle` |
| `harmonic` | Overtone series | `harmonics`, `decay` |
| `noise` | Colored noise | `color` (white/pink/brown) |
| `sweep` | Frequency glissando | `start_frequency`, `end_frequency`, `logarithmic` |

## Python API

```python
from audio_shield.engine import ToneEngine
from audio_shield.mixer import Mixer, PresetMixer
from audio_shield.presets import get_preset, SOLFEGGIO_FREQUENCIES
from audio_shield.export import export_stereo_wav

# Create engine
engine = ToneEngine(sample_rate=44100)

# Generate individual tones
tone_528 = engine.tone(528.0, duration=300, amplitude=0.3)
left, right = engine.binaural(200.0, beat_frequency=10.0, duration=300)
iso = engine.isochronal(396.0, pulse_rate=7.83, duration=300)

# Mix them together
mixer = Mixer()
mixer.add_layer("528hz", tone_528, volume=0.8)
mixer.add_binaural_layer("alpha_beat", left, right, volume=0.6)
mixer.add_layer("schumann_pulse", iso, volume=0.4, pan=0.0)

# Export
final_left, final_right = mixer.mixdown(fade_in=3.0, fade_out=5.0)
export_stereo_wav(final_left, final_right, "my_session.wav")

# Or use a preset directly
preset = get_preset("adhd_helper")
pm = PresetMixer(preset)
left, right = pm.build(duration=1800)  # 30 minutes
export_stereo_wav(left, right, "adhd_focus.wav")
```

## Dependencies

- **Required**: `numpy` (tone generation math)
- **Optional**: `scipy` (advanced filtering, future features)
- **Optional**: `pyyaml` (YAML compose configs)
- **Built-in**: `wave` (WAV export -- no extra deps needed)

## How Binaural Beats Work

Binaural beats require **headphones**. Different frequencies are played in each ear, and the brain perceives a "phantom" beat at the difference frequency.

```
Left ear:  195 Hz  ─────────────────────────
Right ear: 205 Hz  ─────────────────────────
Brain:     10 Hz perceived beat (alpha range)
```

Isochronal tones work through speakers too -- they pulse the tone on and off at the target frequency.

## Running Tests

```bash
python3 -m pytest tests/test_solfeggio.py -v
```

53 tests covering engine, presets, mixer, export, and CLI.

## Disclaimer

This tool generates audio tones based on publicly available frequency data and psychoacoustic research. It is not a medical device. The associations between specific frequencies and health/mental states come from various traditions and alternative research -- peer-reviewed evidence varies. Use as a complement to, not a replacement for, professional medical advice.

That said, binaural beats and brainwave entrainment *do* have published research supporting their effects on relaxation and focus. And worst case, you get some nice ambient tones to code to. Win-win.

---

*Part of the zenOS ecosystem. Made with frequencies and good vibes.*
