"""
Solfeggio CLI
=============

Command-line interface for the frequency generator.
Can be run standalone or integrated with the zen CLI.

Usage:
    python -m audio_shield tone 528 --duration 60 --output meditation.wav
    python -m audio_shield binaural 200 --beat 10 --duration 300
    python -m audio_shield preset deep_focus --output focus_session.wav
    python -m audio_shield list-presets
    python -m audio_shield list-frequencies
    python -m audio_shield compose --config my_session.yaml
"""

from __future__ import annotations

import argparse
import sys
import os
from pathlib import Path
from datetime import datetime


def _resolve_output_path(output: str, default_name: str = "output") -> Path:
    """
    Resolve and normalize an output path for WAV export.

    Rules:
    - Expands ~ and ~user paths
    - If path is a directory (or ends with /), generates a deterministic filename inside it
    - Ensures .wav extension
    - Creates parent directories
    - Returns an absolute Path

    Args:
        output: Raw output path from CLI argument
        default_name: Base filename to use when output is a directory

    Returns:
        Resolved Path object
    """
    path = Path(output).expanduser()

    # If it looks like a directory (ends with / or is an existing dir), put a file inside it
    if output.endswith(os.sep) or output.endswith("/") or (path.exists() and path.is_dir()):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = path / f"{default_name}_{timestamp}.wav"

    # Ensure .wav extension
    if path.suffix.lower() != ".wav":
        path = path.with_suffix(path.suffix + ".wav")

    # Create parent directories
    path.parent.mkdir(parents=True, exist_ok=True)

    return path


def _create_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="audio-shield",
        description="Audio Shield -- solfeggio and entrainment generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate a 528 Hz tone for 5 minutes
  %(prog)s tone 528 --duration 300 --output healing.wav

  # Generate binaural beats (10 Hz alpha) with 200 Hz carrier
  %(prog)s binaural 200 --beat 10 --duration 600 --output alpha.wav

  # Use a preset
  %(prog)s preset deep_focus --duration 1800 --output focus.wav

  # List all presets
  %(prog)s list-presets

  # List all frequencies
  %(prog)s list-frequencies --category solfeggio

  # Custom composition from YAML config
  %(prog)s compose --config session.yaml --output custom.wav
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # --- tone command ---
    tone_parser = subparsers.add_parser("tone", help="Generate a pure tone")
    tone_parser.add_argument("frequency", type=float, help="Frequency in Hz")
    tone_parser.add_argument("-d", "--duration", type=float, default=60.0, help="Duration in seconds (default: 60)")
    tone_parser.add_argument("-a", "--amplitude", type=float, default=0.5, help="Amplitude 0.0-1.0 (default: 0.5)")
    tone_parser.add_argument("-w", "--waveform", choices=["sine", "triangle", "square", "sawtooth"], default="sine")
    tone_parser.add_argument("-o", "--output", type=str, default="output/tone.wav", help="Output WAV file path")
    tone_parser.add_argument("--sample-rate", type=int, default=44100, help="Sample rate (default: 44100)")
    tone_parser.add_argument("--bit-depth", type=int, choices=[16, 24], default=16, help="Bit depth (default: 16)")
    tone_parser.add_argument("--fade-in", type=float, default=2.0, help="Fade in seconds (default: 2.0)")
    tone_parser.add_argument("--fade-out", type=float, default=3.0, help="Fade out seconds (default: 3.0)")
    tone_parser.add_argument("--harmonics", type=int, default=0, help="Number of harmonics (0 = pure tone)")

    # --- binaural command ---
    binaural_parser = subparsers.add_parser("binaural", help="Generate binaural beats")
    binaural_parser.add_argument("base_frequency", type=float, help="Carrier frequency in Hz")
    binaural_parser.add_argument("-b", "--beat", type=float, required=True, help="Beat frequency in Hz (the difference)")
    binaural_parser.add_argument("-d", "--duration", type=float, default=300.0, help="Duration in seconds (default: 300)")
    binaural_parser.add_argument("-a", "--amplitude", type=float, default=0.5, help="Amplitude 0.0-1.0")
    binaural_parser.add_argument("-o", "--output", type=str, default="output/binaural.wav", help="Output WAV file path")
    binaural_parser.add_argument("--sample-rate", type=int, default=44100)
    binaural_parser.add_argument("--bit-depth", type=int, choices=[16, 24], default=16)
    binaural_parser.add_argument("--fade-in", type=float, default=3.0)
    binaural_parser.add_argument("--fade-out", type=float, default=5.0)

    # --- isochronal command ---
    iso_parser = subparsers.add_parser("isochronal", help="Generate isochronal tones")
    iso_parser.add_argument("frequency", type=float, help="Carrier frequency in Hz")
    iso_parser.add_argument("-p", "--pulse-rate", type=float, required=True, help="Pulse rate in Hz")
    iso_parser.add_argument("-d", "--duration", type=float, default=300.0)
    iso_parser.add_argument("-a", "--amplitude", type=float, default=0.5)
    iso_parser.add_argument("--duty-cycle", type=float, default=0.5, help="Duty cycle 0.0-1.0 (default: 0.5)")
    iso_parser.add_argument("-o", "--output", type=str, default="output/isochronal.wav")
    iso_parser.add_argument("--sample-rate", type=int, default=44100)
    iso_parser.add_argument("--bit-depth", type=int, choices=[16, 24], default=16)
    iso_parser.add_argument("--fade-in", type=float, default=3.0)
    iso_parser.add_argument("--fade-out", type=float, default=5.0)

    # --- preset command ---
    preset_parser = subparsers.add_parser("preset", help="Generate from a named preset")
    preset_parser.add_argument("name", type=str, help="Preset name (use 'list-presets' to see options)")
    preset_parser.add_argument("-d", "--duration", type=float, default=None, help="Override duration (seconds)")
    preset_parser.add_argument("-o", "--output", type=str, default=None, help="Output WAV file path")
    preset_parser.add_argument("--sample-rate", type=int, default=44100)
    preset_parser.add_argument("--bit-depth", type=int, choices=[16, 24], default=16)
    preset_parser.add_argument("--fade-in", type=float, default=3.0)
    preset_parser.add_argument("--fade-out", type=float, default=5.0)
    preset_parser.add_argument("--mono", action="store_true", help="Also export mono version")

    # --- compose command ---
    compose_parser = subparsers.add_parser("compose", help="Create a custom composition from YAML config")
    compose_parser.add_argument("-c", "--config", type=str, required=True, help="YAML configuration file")
    compose_parser.add_argument("-o", "--output", type=str, default=None, help="Output WAV file path")
    compose_parser.add_argument("--sample-rate", type=int, default=44100)
    compose_parser.add_argument("--bit-depth", type=int, choices=[16, 24], default=16)

    # --- list-presets command ---
    list_presets_parser = subparsers.add_parser("list-presets", help="List all available presets")
    list_presets_parser.add_argument("--tag", type=str, default=None, help="Filter by tag")
    list_presets_parser.add_argument("--verbose", "-v", action="store_true", help="Show full details")

    # --- list-frequencies command ---
    list_freq_parser = subparsers.add_parser("list-frequencies", help="List all known frequencies")
    list_freq_parser.add_argument("--category", type=str, default=None,
                                  choices=["solfeggio", "chakra", "planetary", "schumann", "special", "brainwave"],
                                  help="Filter by category")

    # --- info command ---
    info_parser = subparsers.add_parser("info", help="Show info about a specific frequency or preset")
    info_parser.add_argument("name", type=str, help="Frequency key or preset name")

    return parser


def _print_header():
    """Print a nice header."""
    print()
    print("  ♫ Solfeggio Frequency Generator")
    print("  ═══════════════════════════════")
    print("  Part of zenOS | v0.1.0")
    print()


def cmd_tone(args):
    """Handle the 'tone' command."""
    from audio_shield.engine import ToneEngine, Waveform
    from audio_shield.export import export_wav

    engine = ToneEngine(sample_rate=args.sample_rate)
    waveform = Waveform(args.waveform)
    output_path = _resolve_output_path(args.output, default_name=f"tone_{int(args.frequency)}hz")

    print(f"  Generating {args.frequency} Hz {args.waveform} tone...")
    print(f"  Duration: {args.duration}s | Amplitude: {args.amplitude}")

    if args.harmonics > 0:
        signal = engine.harmonic_series(
            args.frequency,
            num_harmonics=args.harmonics,
            duration=args.duration,
            amplitude=args.amplitude,
        )
        print(f"  Harmonics: {args.harmonics}")
    else:
        signal = engine.tone(
            args.frequency,
            duration=args.duration,
            amplitude=args.amplitude,
            waveform=waveform,
        )

    signal = engine.fade(signal, fade_in=args.fade_in, fade_out=args.fade_out)

    path = export_wav(signal, str(output_path), sample_rate=args.sample_rate, bit_depth=args.bit_depth)
    print(f"  Exported: {path}")
    print(f"  File size: {path.stat().st_size / 1024:.1f} KB")


def cmd_binaural(args):
    """Handle the 'binaural' command."""
    from audio_shield.engine import ToneEngine
    from audio_shield.export import export_stereo_wav

    engine = ToneEngine(sample_rate=args.sample_rate)
    output_path = _resolve_output_path(args.output, default_name=f"binaural_{int(args.base_frequency)}hz_{args.beat}hz")

    print(f"  Generating binaural beat...")
    print(f"  Carrier: {args.base_frequency} Hz | Beat: {args.beat} Hz")
    print(f"  Left ear: {args.base_frequency - args.beat / 2:.1f} Hz")
    print(f"  Right ear: {args.base_frequency + args.beat / 2:.1f} Hz")
    print(f"  Duration: {args.duration}s")

    left, right = engine.binaural(
        args.base_frequency,
        args.beat,
        duration=args.duration,
        amplitude=args.amplitude,
    )

    left = engine.fade(left, fade_in=args.fade_in, fade_out=args.fade_out)
    right = engine.fade(right, fade_in=args.fade_in, fade_out=args.fade_out)

    path = export_stereo_wav(left, right, str(output_path), sample_rate=args.sample_rate, bit_depth=args.bit_depth)
    print(f"  Exported: {path}")
    print(f"  File size: {path.stat().st_size / 1024:.1f} KB")
    print(f"  Note: Use headphones for binaural beats!")


def cmd_isochronal(args):
    """Handle the 'isochronal' command."""
    from audio_shield.engine import ToneEngine
    from audio_shield.export import export_wav

    engine = ToneEngine(sample_rate=args.sample_rate)
    output_path = _resolve_output_path(args.output, default_name=f"iso_{int(args.frequency)}hz_{args.pulse_rate}hz")

    print(f"  Generating isochronal tone...")
    print(f"  Carrier: {args.frequency} Hz | Pulse rate: {args.pulse_rate} Hz")
    print(f"  Duty cycle: {args.duty_cycle} | Duration: {args.duration}s")

    signal = engine.isochronal(
        args.frequency,
        args.pulse_rate,
        duration=args.duration,
        amplitude=args.amplitude,
        duty_cycle=args.duty_cycle,
    )

    signal = engine.fade(signal, fade_in=args.fade_in, fade_out=args.fade_out)

    path = export_wav(signal, str(output_path), sample_rate=args.sample_rate, bit_depth=args.bit_depth)
    print(f"  Exported: {path}")
    print(f"  File size: {path.stat().st_size / 1024:.1f} KB")


def cmd_preset(args):
    """Handle the 'preset' command."""
    from audio_shield.presets import get_preset, list_presets
    from audio_shield.mixer import PresetMixer
    from audio_shield.export import export_session

    preset = get_preset(args.name)
    if preset is None:
        print(f"  Unknown preset: '{args.name}'")
        print(f"  Available presets: {', '.join(list_presets())}")
        sys.exit(1)

    print(f"  Preset: {preset.name}")
    print(f"  {preset.description}")
    print(f"  Tags: {', '.join(preset.tags)}")

    duration = args.duration or preset.duration
    print(f"  Duration: {duration}s ({duration / 60:.1f} min)")

    pm = PresetMixer(preset, sample_rate=args.sample_rate)
    left, right = pm.build(duration=duration, fade_in=args.fade_in, fade_out=args.fade_out)

    if args.output:
        output_path = _resolve_output_path(args.output, default_name=args.name)
        from audio_shield.export import export_stereo_wav
        path = export_stereo_wav(left, right, str(output_path), sample_rate=args.sample_rate, bit_depth=args.bit_depth)
        print(f"  Exported: {path}")
        print(f"  File size: {path.stat().st_size / (1024 * 1024):.1f} MB")
    else:
        # Session export (with metadata) to default output dir
        result = export_session(
            left, right,
            name=args.name,
            output_dir=f"output/{args.name}",
            sample_rate=args.sample_rate,
            bit_depth=args.bit_depth,
            also_mono=args.mono,
        )
        print(f"  Files created:")
        for key, filepath in result["files"].items():
            print(f"    {key}: {filepath}")


def cmd_compose(args):
    """Handle the 'compose' command -- build from YAML config."""
    import yaml

    config_path = Path(args.config)
    if not config_path.exists():
        print(f"  Config file not found: {config_path}")
        sys.exit(1)

    with open(config_path) as f:
        config = yaml.safe_load(f)

    from audio_shield.engine import ToneEngine
    from audio_shield.mixer import Mixer
    from audio_shield.export import export_stereo_wav, export_session

    engine = ToneEngine(sample_rate=args.sample_rate)
    mixer = Mixer(sample_rate=args.sample_rate)

    session_name = config.get("name", "custom_session")
    duration = config.get("duration", 300.0)
    fade_in = config.get("fade_in", 3.0)
    fade_out = config.get("fade_out", 5.0)

    print(f"  Composing: {session_name}")
    print(f"  Duration: {duration}s ({duration / 60:.1f} min)")

    # Process layers from config
    for i, layer_config in enumerate(config.get("layers", [])):
        layer_type = layer_config.get("type", "tone")
        freq = layer_config.get("frequency", 440.0)
        amp = layer_config.get("amplitude", 0.3)
        name = layer_config.get("name", f"layer_{i}")
        pan = layer_config.get("pan", 0.0)
        volume = layer_config.get("volume", 1.0)

        if layer_type == "tone":
            waveform_str = layer_config.get("waveform", "sine")
            from audio_shield.engine import Waveform
            wf = Waveform(waveform_str)
            signal = engine.tone(freq, duration=duration, amplitude=amp, waveform=wf)
            mixer.add_layer(name, signal, volume=volume, pan=pan)
            print(f"    + {name}: {freq} Hz {waveform_str} (amp={amp}, vol={volume})")

        elif layer_type == "binaural":
            beat = layer_config.get("beat_frequency", 10.0)
            left, right = engine.binaural(freq, beat, duration=duration, amplitude=amp)
            mixer.add_binaural_layer(name, left, right, volume=volume)
            print(f"    + {name}: binaural {freq} Hz (beat={beat} Hz, amp={amp})")

        elif layer_type == "isochronal":
            pulse_rate = layer_config.get("pulse_rate", 7.83)
            duty = layer_config.get("duty_cycle", 0.5)
            signal = engine.isochronal(freq, pulse_rate, duration=duration, amplitude=amp, duty_cycle=duty)
            mixer.add_layer(name, signal, volume=volume, pan=pan)
            print(f"    + {name}: isochronal {freq} Hz (pulse={pulse_rate} Hz)")

        elif layer_type == "harmonic":
            harmonics = layer_config.get("harmonics", 6)
            decay = layer_config.get("decay", 0.7)
            signal = engine.harmonic_series(freq, num_harmonics=harmonics, duration=duration, amplitude=amp, decay=decay)
            mixer.add_layer(name, signal, volume=volume, pan=pan)
            print(f"    + {name}: harmonic {freq} Hz ({harmonics} overtones)")

        elif layer_type == "noise":
            color = layer_config.get("color", "pink")
            signal = engine.noise(color=color, duration=duration, amplitude=amp)
            mixer.add_layer(name, signal, volume=volume, pan=pan)
            print(f"    + {name}: {color} noise (amp={amp})")

        elif layer_type == "sweep":
            start = layer_config.get("start_frequency", freq)
            end = layer_config.get("end_frequency", freq * 2)
            log_sweep = layer_config.get("logarithmic", True)
            signal = engine.frequency_sweep(start, end, duration=duration, amplitude=amp, logarithmic=log_sweep)
            mixer.add_layer(name, signal, volume=volume, pan=pan)
            print(f"    + {name}: sweep {start}-{end} Hz")

    # Mixdown
    left, right = mixer.mixdown(fade_in=fade_in, fade_out=fade_out)

    if args.output:
        output_path = _resolve_output_path(args.output, default_name=session_name)
        path = export_stereo_wav(left, right, str(output_path), sample_rate=args.sample_rate, bit_depth=args.bit_depth)
        print(f"  Exported: {path}")
        print(f"  File size: {path.stat().st_size / (1024 * 1024):.1f} MB")
    else:
        result = export_session(left, right, name=session_name, output_dir=f"output/{session_name}", sample_rate=args.sample_rate, bit_depth=args.bit_depth)
        print(f"  Files:")
        for key, filepath in result["files"].items():
            print(f"    {key}: {filepath}")


def cmd_list_presets(args):
    """Handle the 'list-presets' command."""
    from audio_shield.presets import COMPOSED_PRESETS, search_presets_by_tag

    if args.tag:
        presets = search_presets_by_tag(args.tag)
        print(f"  Presets tagged '{args.tag}':")
    else:
        presets = COMPOSED_PRESETS
        print("  All available presets:")

    print()
    for key, preset in presets.items():
        duration_min = preset.duration / 60
        print(f"  {key:25s} | {preset.name}")
        if args.verbose:
            print(f"  {'':25s} | {preset.description}")
            print(f"  {'':25s} | Duration: {duration_min:.0f} min | Tags: {', '.join(preset.tags)}")
            if preset.tones:
                freqs = [f"{t['frequency']}Hz" for t in preset.tones]
                print(f"  {'':25s} | Tones: {', '.join(freqs)}")
            if preset.binaural:
                print(f"  {'':25s} | Binaural: {preset.binaural['base_frequency']}Hz carrier, {preset.binaural['beat_frequency']}Hz beat")
            print()
    print()
    print(f"  Total: {len(presets)} presets")


def cmd_list_frequencies(args):
    """Handle the 'list-frequencies' command."""
    from audio_shield.presets import (
        SOLFEGGIO_FREQUENCIES, CHAKRA_FREQUENCIES,
        PLANETARY_FREQUENCIES, SCHUMANN_RESONANCES,
        SPECIAL_FREQUENCIES, BRAINWAVE_BANDS,
    )

    categories = {
        "solfeggio": ("Solfeggio Frequencies", SOLFEGGIO_FREQUENCIES),
        "chakra": ("Chakra Frequencies", CHAKRA_FREQUENCIES),
        "planetary": ("Planetary Frequencies (Cousto)", PLANETARY_FREQUENCIES),
        "schumann": ("Schumann Resonances", SCHUMANN_RESONANCES),
        "special": ("Special Frequencies", SPECIAL_FREQUENCIES),
    }

    to_show = {args.category: categories[args.category]} if args.category and args.category != "brainwave" else categories

    for cat_key, (title, freqs) in to_show.items():
        print(f"\n  {title}")
        print(f"  {'─' * len(title)}")
        for key, info in freqs.items():
            print(f"    {info.frequency:8.2f} Hz | {info.name}")
            print(f"    {'':8s}      {info.description}")

    if args.category is None or args.category == "brainwave":
        print(f"\n  Brainwave Entrainment Bands")
        print(f"  ───────────────────────────")
        for key, band in BRAINWAVE_BANDS.items():
            print(f"    {band.target_freq:5.1f} Hz | {band.name} ({band.min_freq}-{band.max_freq} Hz)")
            print(f"    {'':5s}      {band.description}")
            print(f"    {'':5s}      Uses: {', '.join(band.use_cases)}")


def cmd_info(args):
    """Handle the 'info' command."""
    from audio_shield.presets import get_all_frequencies, get_preset, BRAINWAVE_BANDS

    # Check presets first
    preset = get_preset(args.name)
    if preset:
        print(f"\n  Preset: {preset.name}")
        print(f"  Description: {preset.description}")
        print(f"  Duration: {preset.duration / 60:.0f} min")
        print(f"  Tags: {', '.join(preset.tags)}")
        if preset.tones:
            print(f"  Tones:")
            for t in preset.tones:
                print(f"    - {t['frequency']} Hz ({t.get('type', 'tone')})")
        if preset.binaural:
            print(f"  Binaural: {preset.binaural['base_frequency']} Hz carrier, "
                  f"{preset.binaural['beat_frequency']} Hz beat")
        return

    # Check frequencies
    all_freqs = get_all_frequencies()
    if args.name in all_freqs:
        info = all_freqs[args.name]
        print(f"\n  {info.name}")
        print(f"  Frequency: {info.frequency} Hz")
        print(f"  Category: {info.category}")
        print(f"  Description: {info.description}")
        print(f"  Tags: {', '.join(info.tags)}")
        return

    # Check brainwave bands
    if args.name in BRAINWAVE_BANDS:
        band = BRAINWAVE_BANDS[args.name]
        print(f"\n  {band.name}")
        print(f"  Range: {band.min_freq} - {band.max_freq} Hz")
        print(f"  Target: {band.target_freq} Hz")
        print(f"  Description: {band.description}")
        print(f"  Use cases: {', '.join(band.use_cases)}")
        return

    print(f"  Not found: '{args.name}'")
    print(f"  Try: list-presets, list-frequencies, or use a key like 'solfeggio.mi'")


def main(argv=None):
    """Main entry point."""
    parser = _create_parser()
    args = parser.parse_args(argv)

    if not args.command:
        _print_header()
        parser.print_help()
        return

    _print_header()

    commands = {
        "tone": cmd_tone,
        "binaural": cmd_binaural,
        "isochronal": cmd_isochronal,
        "preset": cmd_preset,
        "compose": cmd_compose,
        "list-presets": cmd_list_presets,
        "list-frequencies": cmd_list_frequencies,
        "info": cmd_info,
    }

    handler = commands.get(args.command)
    if handler:
        handler(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
