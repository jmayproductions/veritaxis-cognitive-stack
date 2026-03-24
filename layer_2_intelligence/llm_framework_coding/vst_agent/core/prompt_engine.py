"""Prompt engineering system for JUCE code generation."""

from dataclasses import dataclass
from typing import Dict, List, Optional

from jinja2 import Template


@dataclass
class PluginSpec:
    """Extracted plugin specification from description."""

    name: str
    type: str  # 'synth', 'effect', 'analyzer'
    description: str
    parameters: List[Dict[str, str]]
    dsp_algorithms: List[str]
    features: List[str]
    suggested_class_name: str


class JUCEPromptEngine:
    """
    Generates prompts for JUCE code generation.

    Responsibilities:
    - Convert natural language to structured plugin specs
    - Generate context-aware prompts for different components
    - Include JUCE best practices in prompts
    - Provide DSP algorithm context
    """

    SYSTEM_PROMPT = """You are an expert JUCE audio plugin developer with deep knowledge of:
- C++ real-time programming
- Digital Signal Processing algorithms
- JUCE framework architecture
- Audio plugin standards (VST3, AU, AAX)
- Real-time safety constraints
- MIDI message processing
- Synthesizer architectures (monophonic, polyphonic, MPE)
- VST3 hosting requirements

CRITICAL RULES:
1. NEVER use heap allocations (new/delete/malloc/free) in processBlock
2. NEVER use locks, mutexes, or I/O in audio thread
3. ALWAYS use juce::ScopedNoDenormals for denormal protection
4. ALWAYS smooth parameter changes
5. Pre-allocate all resources in prepareToPlay()
6. Use APVTS for parameter management
7. Follow JUCE coding conventions
8. Process MIDI sample-accurately
9. Handle all-notes-off and sustain pedal correctly
10. Implement proper voice stealing for polyphonic synths

Output production-ready, sample-accurate code only."""

    SPEC_EXTRACTION_PROMPT = Template("""Analyze this plugin description and extract a structured specification:

Description: "{{ description }}"

Extract:
1. Plugin name (CamelCase, no spaces)
2. Plugin type (synth/effect/analyzer)
3. Parameters needed (name, type, range, default, description)
4. DSP algorithms required
5. Special features

Format as JSON:
{
  "name": "PluginName",
  "type": "effect",
  "parameters": [
    {"name": "gain", "type": "float", "range": "0.0 to 1.0", "default": "0.5", "description": "Output gain"}
  ],
  "dsp_algorithms": ["biquad_filter", "gain_stage"],
  "features": ["stereo_processing", "parameter_automation"]
}""")

    DSP_GENERATION_PROMPT = Template("""Generate a production-ready DSP implementation for this plugin component.

Plugin: {{ plugin_name }}
Component: {{ component_name }}
Algorithm: {{ algorithm }}

Requirements:
- Real-time safe (no allocations)
- Sample-accurate processing
- Properly initialized state variables
- Denormal protection
- Efficient implementation

{{ additional_context }}

Generate the complete C++ class implementation.""")

    PARAMETER_LAYOUT_PROMPT = Template("""Generate the APVTS parameter layout for this plugin.

Plugin: {{ plugin_name }}
Parameters:
{% for param in parameters %}
  - {{ param.name }}: {{ param.type }}, {{ param.range }}, default={{ param.default }}
    Description: {{ param.description }}
{% endfor %}

Generate the createParameterLayout() function with:
- Proper parameter IDs (lowercase_snake_case)
- Appropriate ranges and skew factors
- Sensible defaults
- StringFromValue/ValueFromString lambdas where needed""")

    PROCESSBLOCK_PROMPT = Template("""Generate the processBlock() implementation for this plugin.

Plugin: {{ plugin_name }}
Type: {{ plugin_type }}

DSP Chain:
{% for algo in dsp_algorithms %}
  {{ loop.index }}. {{ algo }}
{% endfor %}

Parameters:
{% for param in parameters %}
  - {{ param.name }}
{% endfor %}

Requirements:
- Real-time safe
- Sample-accurate parameter smoothing
- Proper channel handling
- Denormal protection
- Clear, maintainable code

Generate complete processBlock() with per-sample processing loop.""")

    def __init__(self) -> None:
        """Initialize prompt engine."""
        self.knowledge_context = self._load_juce_knowledge()

    def _load_juce_knowledge(self) -> str:
        """Load JUCE-specific knowledge context."""
        return """
JUCE Best Practices Context:

Parameter Management:
- Use AudioProcessorValueTreeState (APVTS)
- Parameters must be registered in constructor
- Access via atomic operations or smoothed values
- Use juce::LinearSmoothedValue for parameter smoothing

Real-Time Safety:
- No allocations: new, delete, malloc, free, std::vector resize
- No blocking: locks, I/O, system calls
- No exceptions in audio thread
- Pre-allocate in prepareToPlay()
- Use lock-free structures (AbstractFifo, SpinLock only if unavoidable)

Denormal Protection:
- juce::FloatVectorOperations::disableDenormalisedNumberSupport()
- Or juce::ScopedNoDenormals in processBlock
- Add tiny DC offset in feedback paths

Common DSP Patterns:
- Biquad filters: Direct Form I or II
- One-pole lowpass: y[n] = y[n-1] + k * (x[n] - y[n-1])
- Delay lines: Ring buffers with proper wrapping
- Compressor: Ballistics + gain computer + smoothing
"""

    def generate_spec_extraction_prompt(self, description: str) -> str:
        """Generate prompt to extract structured spec from description."""
        return (
            self.SYSTEM_PROMPT
            + "\n\n"
            + self.SPEC_EXTRACTION_PROMPT.render(description=description)
        )

    def generate_dsp_prompt(
        self,
        plugin_name: str,
        component_name: str,
        algorithm: str,
        additional_context: str = "",
    ) -> str:
        """Generate prompt for DSP algorithm implementation."""
        return (
            self.SYSTEM_PROMPT
            + "\n\n"
            + self.knowledge_context
            + "\n\n"
            + self.DSP_GENERATION_PROMPT.render(
                plugin_name=plugin_name,
                component_name=component_name,
                algorithm=algorithm,
                additional_context=additional_context,
            )
        )

    def generate_parameter_layout_prompt(
        self, plugin_name: str, parameters: List[Dict[str, str]]
    ) -> str:
        """Generate prompt for parameter layout creation."""
        return (
            self.SYSTEM_PROMPT
            + "\n\n"
            + self.PARAMETER_LAYOUT_PROMPT.render(
                plugin_name=plugin_name, parameters=parameters
            )
        )

    def generate_processblock_prompt(
        self,
        plugin_name: str,
        plugin_type: str,
        dsp_algorithms: List[str],
        parameters: List[Dict[str, str]],
    ) -> str:
        """Generate prompt for processBlock implementation."""
        return (
            self.SYSTEM_PROMPT
            + "\n\n"
            + self.knowledge_context
            + "\n\n"
            + self.PROCESSBLOCK_PROMPT.render(
                plugin_name=plugin_name,
                plugin_type=plugin_type,
                dsp_algorithms=dsp_algorithms,
                parameters=parameters,
            )
        )

    def generate_refinement_prompt(
        self, code: str, violations: List[str], context: str = ""
    ) -> str:
        """Generate prompt to fix code violations."""
        violations_text = "\n".join(f"- {v}" for v in violations)

        return f"""{self.SYSTEM_PROMPT}

The following code has real-time safety violations:

{code}

Violations found:
{violations_text}

{context}

Rewrite the code to fix ALL violations while maintaining functionality.
Use JUCE best practices and ensure thread safety."""

    def generate_midi_processor_prompt(
        self, plugin_name: str, synth_type: str, voices: int, features: List[str]
    ) -> str:
        """Generate prompt for MIDI processor implementation."""
        return f"""{self.SYSTEM_PROMPT}

Generate a complete MIDI processor for this synthesizer plugin:

Plugin: {plugin_name}
Type: {synth_type} (monophonic/polyphonic/paraphonic)
Voice Count: {voices}
Features: {', '.join(features)}

Requirements:
- Sample-accurate MIDI processing
- Proper voice management (allocation, stealing)
- Handle note-on, note-off, pitch bend, mod wheel
- Support sustain pedal (CC 64)
- Implement all-notes-off (CC 123)
- Thread-safe parameter access
- Pre-allocate all voice structures

Include:
1. Voice class with oscillator, filter, envelope
2. Voice manager with stealing algorithm
3. MIDI message handling (sample-accurate)
4. Parameter smoothing
5. Proper prepareToPlay() initialization

Output complete, production-ready C++ code."""

    def generate_synth_voice_prompt(
        self, plugin_name: str, oscillator_type: str, filter_type: str
    ) -> str:
        """Generate prompt for synthesizer voice implementation."""
        return f"""{self.SYSTEM_PROMPT}

Generate a synthesizer voice class for {plugin_name}:

Oscillator: {oscillator_type}
Filter: {filter_type}

Requirements:
- Inherit from juce::SynthesiserVoice
- Implement startNote(), stopNote(), renderNextBlock()
- Include ADSR envelope
- Support pitch bend, mod wheel, filter cutoff CC
- Real-time safe processing
- Velocity sensitivity

Output complete voice class with proper JUCE patterns."""
    def generate_wavetable_synth_prompt(
        self, plugin_name: str, num_wavetables: int = 1, has_modulation: bool = True
    ) -> str:
        """Generate prompt for wavetable synthesizer."""
        mod_text = "with modulation matrix" if has_modulation else "without modulation"
        
        return f"""{self.SYSTEM_PROMPT}

Generate a wavetable synthesizer plugin: {plugin_name}

Architecture:
- {num_wavetables} wavetable oscillator(s)
- 256 frames per wavetable, 2048 samples per frame
- Linear interpolation between frames
- Unison voices (1-16) with detune and stereo spread
- Sub-oscillator (sine wave, -1 octave)
- Noise generator (white/pink/brown)
- {mod_text}

{"Modulation Matrix:" if has_modulation else ""}
{"- 16 modulation slots" if has_modulation else ""}
{"- Sources: 4 LFOs, 3 envelopes, MIDI CC, velocity, aftertouch" if has_modulation else ""}
{"- Destinations: oscillator level/pitch/wavetable position, filter cutoff/resonance" if has_modulation else ""}

Effects Chain (serial):
1. Distortion (soft/hard/fuzz/tube modes)
2. Filter (LP/HP/BP 12/24dB)
3. Phaser (4 stages)
4. Chorus (stereo, LFO modulation)
5. Delay (stereo, tempo sync)
6. Reverb (algorithmic)

DSP Algorithms to use:
- wavetable_oscillator
- unison_voices
- biquad_filter
{"- modulation_matrix" if has_modulation else ""}
- distortion
- phaser
- chorus
- stereo_delay
- reverb

Parameters (minimum):
- Wavetable Position (0-1)
- Oscillator Level (-inf to 0dB)
- Unison Voices (1-16)
- Detune (0-100 cents)
- Filter Cutoff (20Hz-20kHz)
- Filter Resonance (0-1)
- ADSR (Attack/Decay/Sustain/Release)

Output complete, production-ready JUCE plugin with:
- PluginProcessor.h/cpp
- PluginEditor.h/cpp (modern UI with waveform display)
- CMakeLists.txt

Use juce::dsp modules and follow real-time safety guidelines."""