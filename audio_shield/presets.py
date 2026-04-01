"""
Frequency Presets
=================

Curated collections of frequencies based on publicly available research,
ancient traditions, and psychoacoustic science.

All frequencies and their associations are sourced from:
- Historical solfeggio scale documentation
- Published psychoacoustic research on brainwave entrainment
- Publicly available planetary frequency calculations (Hans Cousto)
- Schumann resonance measurements
- Traditional chakra/energy systems

No proprietary data or algorithms from any commercial application.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class FrequencyInfo:
    """Information about a specific frequency."""

    frequency: float  # Hz
    name: str
    description: str
    category: str
    tags: List[str] = field(default_factory=list)


# =============================================================================
# SOLFEGGIO FREQUENCIES
# Ancient six-tone scale + extended frequencies
# =============================================================================

SOLFEGGIO_FREQUENCIES: Dict[str, FrequencyInfo] = {
    "ut": FrequencyInfo(
        frequency=396.0,
        name="UT - Liberation",
        description="Liberating guilt and fear. Associated with turning grief into joy.",
        category="solfeggio",
        tags=["grounding", "release", "root"],
    ),
    "re": FrequencyInfo(
        frequency=417.0,
        name="RE - Resonance",
        description="Undoing situations and facilitating change.",
        category="solfeggio",
        tags=["change", "cleansing", "sacral"],
    ),
    "mi": FrequencyInfo(
        frequency=528.0,
        name="MI - Miracle",
        description="Transformation and miracles. DNA repair frequency (per alternative research).",
        category="solfeggio",
        tags=["transformation", "love", "healing", "solar_plexus"],
    ),
    "fa": FrequencyInfo(
        frequency=639.0,
        name="FA - Family",
        description="Connecting and relationships. Harmonizing interpersonal bonds.",
        category="solfeggio",
        tags=["connection", "relationships", "heart"],
    ),
    "sol": FrequencyInfo(
        frequency=741.0,
        name="SOL - Solve",
        description="Awakening intuition. Expression and solutions.",
        category="solfeggio",
        tags=["intuition", "expression", "throat"],
    ),
    "la": FrequencyInfo(
        frequency=852.0,
        name="LA - Awe",
        description="Returning to spiritual order. Awakening inner strength.",
        category="solfeggio",
        tags=["spiritual", "awareness", "third_eye"],
    ),
    # Extended solfeggio (below and above the original six)
    "174": FrequencyInfo(
        frequency=174.0,
        name="Foundation",
        description="Natural anesthetic. Reduces pain physically and energetically.",
        category="solfeggio_extended",
        tags=["pain_relief", "grounding", "foundation"],
    ),
    "285": FrequencyInfo(
        frequency=285.0,
        name="Quantum Cognition",
        description="Influences energy fields. Assists in restructuring damaged organs.",
        category="solfeggio_extended",
        tags=["healing", "tissue", "cellular"],
    ),
    "963": FrequencyInfo(
        frequency=963.0,
        name="Divine Connection",
        description="Awakening to the perfect state. Connected to the pineal gland.",
        category="solfeggio_extended",
        tags=["enlightenment", "crown", "pineal"],
    ),
}


# =============================================================================
# CHAKRA FREQUENCIES
# Traditional associations with additional tuning frequencies
# =============================================================================

CHAKRA_FREQUENCIES: Dict[str, FrequencyInfo] = {
    "root": FrequencyInfo(
        frequency=256.0,
        name="Root Chakra (Muladhara)",
        description="Grounding, survival, stability. Base of the spine.",
        category="chakra",
        tags=["grounding", "red", "earth"],
    ),
    "sacral": FrequencyInfo(
        frequency=288.0,
        name="Sacral Chakra (Svadhisthana)",
        description="Creativity, sexuality, emotions. Lower abdomen.",
        category="chakra",
        tags=["creativity", "orange", "water"],
    ),
    "solar_plexus": FrequencyInfo(
        frequency=320.0,
        name="Solar Plexus Chakra (Manipura)",
        description="Personal power, confidence, will. Upper abdomen.",
        category="chakra",
        tags=["power", "yellow", "fire"],
    ),
    "heart": FrequencyInfo(
        frequency=341.3,
        name="Heart Chakra (Anahata)",
        description="Love, compassion, balance. Center of chest.",
        category="chakra",
        tags=["love", "green", "air"],
    ),
    "throat": FrequencyInfo(
        frequency=384.0,
        name="Throat Chakra (Vishuddha)",
        description="Communication, truth, self-expression. Throat area.",
        category="chakra",
        tags=["expression", "blue", "ether"],
    ),
    "third_eye": FrequencyInfo(
        frequency=426.7,
        name="Third Eye Chakra (Ajna)",
        description="Intuition, insight, imagination. Between eyebrows.",
        category="chakra",
        tags=["intuition", "indigo", "light"],
    ),
    "crown": FrequencyInfo(
        frequency=480.0,
        name="Crown Chakra (Sahasrara)",
        description="Spiritual connection, consciousness. Top of head.",
        category="chakra",
        tags=["spiritual", "violet", "thought"],
    ),
}


# =============================================================================
# BRAINWAVE ENTRAINMENT BANDS
# Based on published EEG/neuroscience research
# =============================================================================

@dataclass
class BrainwaveBand:
    """A brainwave frequency band with typical range and target frequency."""

    name: str
    min_freq: float  # Hz
    max_freq: float  # Hz
    target_freq: float  # Hz - sweet spot
    description: str
    use_cases: List[str]


BRAINWAVE_BANDS: Dict[str, BrainwaveBand] = {
    "delta": BrainwaveBand(
        name="Delta",
        min_freq=0.5,
        max_freq=4.0,
        target_freq=2.0,
        description="Deep sleep, healing, unconscious mind.",
        use_cases=["deep_sleep", "healing", "regeneration"],
    ),
    "theta": BrainwaveBand(
        name="Theta",
        min_freq=4.0,
        max_freq=8.0,
        target_freq=6.0,
        description="Deep meditation, creativity, REM sleep, hypnagogic state.",
        use_cases=["meditation", "creativity", "dreaming", "insight"],
    ),
    "alpha": BrainwaveBand(
        name="Alpha",
        min_freq=8.0,
        max_freq=13.0,
        target_freq=10.0,
        description="Relaxed awareness, calm focus, light meditation.",
        use_cases=["relaxation", "focus", "learning", "stress_relief"],
    ),
    "beta": BrainwaveBand(
        name="Beta",
        min_freq=13.0,
        max_freq=30.0,
        target_freq=18.0,
        description="Active thinking, concentration, alertness.",
        use_cases=["focus", "concentration", "problem_solving", "alertness"],
    ),
    "gamma": BrainwaveBand(
        name="Gamma",
        min_freq=30.0,
        max_freq=100.0,
        target_freq=40.0,
        description="Higher consciousness, peak performance, information processing.",
        use_cases=["peak_performance", "insight", "memory", "processing"],
    ),
    # Sub-bands for more precise targeting
    "smr": BrainwaveBand(
        name="SMR (Sensorimotor Rhythm)",
        min_freq=12.0,
        max_freq=15.0,
        target_freq=13.5,
        description="Calm focus without drowsiness. Sweet spot for ADHD.",
        use_cases=["adhd_focus", "calm_alertness", "body_awareness"],
    ),
    "low_beta": BrainwaveBand(
        name="Low Beta",
        min_freq=13.0,
        max_freq=18.0,
        target_freq=15.0,
        description="Relaxed but focused attention.",
        use_cases=["studying", "reading", "sustained_attention"],
    ),
    "high_beta": BrainwaveBand(
        name="High Beta",
        min_freq=18.0,
        max_freq=30.0,
        target_freq=22.0,
        description="Complex thought, anxiety, excitement.",
        use_cases=["complex_tasks", "high_alertness"],
    ),
}


# =============================================================================
# PLANETARY FREQUENCIES (Hans Cousto's Cosmic Octave)
# Based on orbital periods scaled to audible range
# =============================================================================

PLANETARY_FREQUENCIES: Dict[str, FrequencyInfo] = {
    "earth_day": FrequencyInfo(
        frequency=194.18,
        name="Earth Day (Synodic)",
        description="24-hour rotation period octaved up. Grounding frequency.",
        category="planetary",
        tags=["grounding", "earth", "stability"],
    ),
    "earth_year": FrequencyInfo(
        frequency=136.10,
        name="Earth Year (Om)",
        description="Annual orbit octaved up. The 'Om' frequency in Indian tradition.",
        category="planetary",
        tags=["om", "meditation", "yearly_cycle"],
    ),
    "sun": FrequencyInfo(
        frequency=126.22,
        name="Sun",
        description="Solar frequency. Vitality and energy.",
        category="planetary",
        tags=["vitality", "energy", "warmth"],
    ),
    "moon": FrequencyInfo(
        frequency=210.42,
        name="Moon (Synodic)",
        description="Lunar synodic period. Emotions and intuition.",
        category="planetary",
        tags=["emotions", "intuition", "cycles"],
    ),
    "mercury": FrequencyInfo(
        frequency=141.27,
        name="Mercury",
        description="Communication, intellect, speed of thought.",
        category="planetary",
        tags=["communication", "intellect", "speed"],
    ),
    "venus": FrequencyInfo(
        frequency=221.23,
        name="Venus",
        description="Love, beauty, harmony, aesthetics.",
        category="planetary",
        tags=["love", "beauty", "harmony"],
    ),
    "mars": FrequencyInfo(
        frequency=144.72,
        name="Mars",
        description="Action, energy, courage, drive.",
        category="planetary",
        tags=["action", "energy", "courage"],
    ),
    "jupiter": FrequencyInfo(
        frequency=183.58,
        name="Jupiter",
        description="Growth, expansion, abundance, optimism.",
        category="planetary",
        tags=["growth", "abundance", "optimism"],
    ),
    "saturn": FrequencyInfo(
        frequency=147.85,
        name="Saturn",
        description="Structure, discipline, responsibility, limits.",
        category="planetary",
        tags=["structure", "discipline", "boundaries"],
    ),
}


# =============================================================================
# SCHUMANN RESONANCES
# Earth's electromagnetic resonant frequencies
# =============================================================================

SCHUMANN_RESONANCES: Dict[str, FrequencyInfo] = {
    "fundamental": FrequencyInfo(
        frequency=7.83,
        name="Schumann Fundamental",
        description="Earth's primary electromagnetic resonance. The 'heartbeat' of the planet.",
        category="schumann",
        tags=["earth", "grounding", "natural", "healing"],
    ),
    "second": FrequencyInfo(
        frequency=14.3,
        name="Schumann 2nd Harmonic",
        description="Second Schumann resonance. Near alpha-beta border.",
        category="schumann",
        tags=["earth", "awareness"],
    ),
    "third": FrequencyInfo(
        frequency=20.8,
        name="Schumann 3rd Harmonic",
        description="Third Schumann resonance. Beta range.",
        category="schumann",
        tags=["earth", "alertness"],
    ),
    "fourth": FrequencyInfo(
        frequency=27.3,
        name="Schumann 4th Harmonic",
        description="Fourth Schumann resonance. High beta range.",
        category="schumann",
        tags=["earth", "processing"],
    ),
    "fifth": FrequencyInfo(
        frequency=33.8,
        name="Schumann 5th Harmonic",
        description="Fifth Schumann resonance. Low gamma range.",
        category="schumann",
        tags=["earth", "gamma"],
    ),
}


# =============================================================================
# SPECIAL / ALTERNATIVE FREQUENCIES
# Various frequencies from different traditions and research
# =============================================================================

SPECIAL_FREQUENCIES: Dict[str, FrequencyInfo] = {
    "a432": FrequencyInfo(
        frequency=432.0,
        name="Verdi A / Concert Pitch A432",
        description="Alternative tuning standard. Often described as more 'natural' than A440.",
        category="special",
        tags=["tuning", "natural", "verdi"],
    ),
    "a440": FrequencyInfo(
        frequency=440.0,
        name="Standard Concert Pitch A440",
        description="Modern international standard tuning pitch.",
        category="special",
        tags=["tuning", "standard"],
    ),
    "rife_wellness": FrequencyInfo(
        frequency=727.5,
        name="Rife Wellness Frequency",
        description="From Royal Rife's frequency research (historical/alternative).",
        category="special",
        tags=["alternative", "wellness", "historical"],
    ),
    "angel_111": FrequencyInfo(
        frequency=111.0,
        name="111 Hz - Megalithic Frequency",
        description="Found in ancient temples. Associated with altered states of consciousness.",
        category="special",
        tags=["ancient", "temple", "consciousness"],
    ),
    "fibonacci_89": FrequencyInfo(
        frequency=89.0,
        name="Fibonacci 89 Hz",
        description="Fibonacci sequence frequency. Mathematical harmony.",
        category="special",
        tags=["fibonacci", "math", "harmony"],
    ),
    "fibonacci_144": FrequencyInfo(
        frequency=144.0,
        name="Fibonacci 144 Hz",
        description="Fibonacci sequence frequency. Also near Mars planetary.",
        category="special",
        tags=["fibonacci", "math", "harmony"],
    ),
    "fibonacci_233": FrequencyInfo(
        frequency=233.0,
        name="Fibonacci 233 Hz",
        description="Fibonacci sequence frequency.",
        category="special",
        tags=["fibonacci", "math", "harmony"],
    ),
}


# =============================================================================
# COMPOSED PRESETS (Multi-frequency recipes)
# =============================================================================

@dataclass
class Preset:
    """A composed preset combining multiple frequencies and parameters."""

    name: str
    description: str
    tones: List[Dict]  # List of tone configurations
    binaural: Optional[Dict] = None  # Optional binaural beat config
    duration: float = 300.0  # Default 5 minutes
    tags: List[str] = field(default_factory=list)


COMPOSED_PRESETS: Dict[str, Preset] = {
    # === FOCUS & PRODUCTIVITY ===
    "deep_focus": Preset(
        name="Deep Focus",
        description="Sustained concentration blend. SMR + low beta entrainment with 528 Hz carrier.",
        tones=[
            {"frequency": 528.0, "amplitude": 0.3, "type": "tone"},
        ],
        binaural={"base_frequency": 200.0, "beat_frequency": 14.0},
        duration=1800.0,
        tags=["focus", "productivity", "adhd"],
    ),
    "flow_state": Preset(
        name="Flow State",
        description="Alpha-theta border for creative flow. 432 Hz base with theta entrainment.",
        tones=[
            {"frequency": 432.0, "amplitude": 0.25, "type": "tone"},
            {"frequency": 136.1, "amplitude": 0.15, "type": "tone"},  # Om
        ],
        binaural={"base_frequency": 180.0, "beat_frequency": 8.0},
        duration=3600.0,
        tags=["flow", "creativity", "focus"],
    ),
    "adhd_helper": Preset(
        name="ADHD Helper",
        description=(
            "Specifically designed for ADHD brains. SMR band (12-15 Hz) entrainment "
            "has shown promise in neurofeedback research for improving sustained attention."
        ),
        tones=[
            {"frequency": 528.0, "amplitude": 0.2, "type": "tone"},
            {"frequency": 396.0, "amplitude": 0.1, "type": "tone"},
        ],
        binaural={"base_frequency": 200.0, "beat_frequency": 13.5},  # SMR
        duration=1800.0,
        tags=["adhd", "focus", "smr", "attention"],
    ),

    # === RELAXATION & SLEEP ===
    "deep_sleep": Preset(
        name="Deep Sleep",
        description="Delta wave entrainment with solfeggio 174 Hz for deep, restorative sleep.",
        tones=[
            {"frequency": 174.0, "amplitude": 0.2, "type": "tone"},
        ],
        binaural={"base_frequency": 150.0, "beat_frequency": 2.0},
        duration=3600.0,
        tags=["sleep", "delta", "healing"],
    ),
    "calm_down": Preset(
        name="Calm Down",
        description="Alpha entrainment with Earth Om for anxiety relief.",
        tones=[
            {"frequency": 136.1, "amplitude": 0.25, "type": "tone"},
            {"frequency": 639.0, "amplitude": 0.15, "type": "tone"},
        ],
        binaural={"base_frequency": 200.0, "beat_frequency": 10.0},
        duration=1200.0,
        tags=["relaxation", "anxiety", "alpha", "calm"],
    ),
    "schumann_ground": Preset(
        name="Schumann Grounding",
        description="Earth's heartbeat. 7.83 Hz isochronal with solfeggio 396 Hz carrier.",
        tones=[
            {"frequency": 396.0, "amplitude": 0.3, "type": "isochronal", "pulse_rate": 7.83},
        ],
        duration=1200.0,
        tags=["grounding", "earth", "schumann", "stability"],
    ),

    # === MEDITATION ===
    "deep_meditation": Preset(
        name="Deep Meditation",
        description="Theta entrainment with Om frequency. Drop into deep meditative states.",
        tones=[
            {"frequency": 136.1, "amplitude": 0.3, "type": "tone"},
            {"frequency": 852.0, "amplitude": 0.1, "type": "tone"},
        ],
        binaural={"base_frequency": 136.1, "beat_frequency": 6.0},
        duration=1800.0,
        tags=["meditation", "theta", "om", "spiritual"],
    ),
    "third_eye": Preset(
        name="Third Eye Activation",
        description="852 Hz solfeggio with gamma entrainment for heightened awareness.",
        tones=[
            {"frequency": 852.0, "amplitude": 0.25, "type": "tone"},
            {"frequency": 963.0, "amplitude": 0.15, "type": "tone"},
        ],
        binaural={"base_frequency": 200.0, "beat_frequency": 40.0},
        duration=1200.0,
        tags=["spiritual", "awareness", "gamma", "third_eye"],
    ),

    # === HEALING ===
    "dna_repair": Preset(
        name="528 Hz DNA Repair",
        description="528 Hz miracle tone with theta entrainment for cellular healing.",
        tones=[
            {"frequency": 528.0, "amplitude": 0.35, "type": "tone"},
            {"frequency": 285.0, "amplitude": 0.15, "type": "tone"},
        ],
        binaural={"base_frequency": 264.0, "beat_frequency": 7.83},
        duration=1800.0,
        tags=["healing", "528", "dna", "miracle"],
    ),
    "full_solfeggio": Preset(
        name="Full Solfeggio Sweep",
        description="All 9 solfeggio frequencies layered at low amplitude. Sonic bath.",
        tones=[
            {"frequency": 174.0, "amplitude": 0.08, "type": "tone"},
            {"frequency": 285.0, "amplitude": 0.08, "type": "tone"},
            {"frequency": 396.0, "amplitude": 0.08, "type": "tone"},
            {"frequency": 417.0, "amplitude": 0.08, "type": "tone"},
            {"frequency": 528.0, "amplitude": 0.10, "type": "tone"},
            {"frequency": 639.0, "amplitude": 0.08, "type": "tone"},
            {"frequency": 741.0, "amplitude": 0.08, "type": "tone"},
            {"frequency": 852.0, "amplitude": 0.08, "type": "tone"},
            {"frequency": 963.0, "amplitude": 0.08, "type": "tone"},
        ],
        duration=1800.0,
        tags=["solfeggio", "healing", "complete", "bath"],
    ),

    # === ENERGY & MOTIVATION ===
    "morning_boost": Preset(
        name="Morning Energy Boost",
        description="Beta entrainment with Sun frequency for waking up energized.",
        tones=[
            {"frequency": 126.22, "amplitude": 0.25, "type": "tone"},  # Sun
            {"frequency": 417.0, "amplitude": 0.2, "type": "tone"},  # Change
        ],
        binaural={"base_frequency": 200.0, "beat_frequency": 18.0},
        duration=600.0,
        tags=["energy", "morning", "beta", "motivation"],
    ),
    "gamma_peak": Preset(
        name="Gamma Peak Performance",
        description="40 Hz gamma entrainment for peak cognitive performance.",
        tones=[
            {"frequency": 432.0, "amplitude": 0.2, "type": "isochronal", "pulse_rate": 40.0},
        ],
        binaural={"base_frequency": 200.0, "beat_frequency": 40.0},
        duration=1200.0,
        tags=["peak", "gamma", "performance", "cognitive"],
    ),
}


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================


def get_all_frequencies() -> Dict[str, FrequencyInfo]:
    """Get all individual frequencies from all categories."""
    all_freqs = {}
    for prefix, collection in [
        ("solfeggio", SOLFEGGIO_FREQUENCIES),
        ("chakra", CHAKRA_FREQUENCIES),
        ("planetary", PLANETARY_FREQUENCIES),
        ("schumann", SCHUMANN_RESONANCES),
        ("special", SPECIAL_FREQUENCIES),
    ]:
        for key, info in collection.items():
            all_freqs[f"{prefix}.{key}"] = info
    return all_freqs


def get_preset(name: str) -> Optional[Preset]:
    """Get a composed preset by name."""
    return COMPOSED_PRESETS.get(name)


def list_presets() -> List[str]:
    """List all available preset names."""
    return list(COMPOSED_PRESETS.keys())


def search_by_tag(tag: str) -> Dict[str, FrequencyInfo]:
    """Search all frequencies by tag."""
    results = {}
    for key, info in get_all_frequencies().items():
        if tag.lower() in [t.lower() for t in info.tags]:
            results[key] = info
    return results


def search_presets_by_tag(tag: str) -> Dict[str, Preset]:
    """Search composed presets by tag."""
    results = {}
    for key, preset in COMPOSED_PRESETS.items():
        if tag.lower() in [t.lower() for t in preset.tags]:
            results[key] = preset
    return results


def get_brainwave_band(name: str) -> Optional[BrainwaveBand]:
    """Get brainwave band info by name."""
    return BRAINWAVE_BANDS.get(name.lower())
