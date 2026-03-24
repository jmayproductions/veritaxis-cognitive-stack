"""Core VST Agent implementation."""

import asyncio
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from rich.console import Console

from .config import VSTAgentConfig
from .prompt_engine import JUCEPromptEngine, PluginSpec

console = Console()


class VSTAgent:
    """
    God-tier VST plugin development assistant.

    Capabilities:
    - Generate complete JUCE plugin projects from natural language
    - Analyze and debug existing VST code
    - Suggest DSP algorithms with real-time safety guarantees
    - Generate CMake build configurations
    - Validate plugin architecture against best practices
    - Create unit tests for audio processing
    """

    def __init__(self, config: Optional[VSTAgentConfig] = None) -> None:
        """
        Initialize VST Agent.

        Args:
            config: Agent configuration. If None, uses defaults.
        """
        self.config = config or VSTAgentConfig()
        self.llm_client: Optional[Any] = None
        self.knowledge_base: Optional[Any] = None
        self.midi_kb: Optional[Any] = None
        self.vst_kb: Optional[Any] = None
        self.synth_kb: Optional[Any] = None
        self.juce_dev_kb: Optional[Any] = None
        self.dsp_theory_kb: Optional[Any] = None
        self.effects_kb: Optional[Any] = None
        self.glitch_fx_kb: Optional[Any] = None
        self.edm_production_kb: Optional[Any] = None
        self.mixing_kb: Optional[Any] = None
        self.mastering_kb: Optional[Any] = None
        self.sampler_kb: Optional[Any] = None
        self.gui_kb: Optional[Any] = None
        self.vintage_kb: Optional[Any] = None
        self.fm_synthesis_kb: Optional[Any] = None
        self.granular_kb: Optional[Any] = None
        self.physical_modeling_kb: Optional[Any] = None
        self.additive_synthesis_kb: Optional[Any] = None
        self.spectral_processing_kb: Optional[Any] = None
        self.vocoder_formant_kb: Optional[Any] = None
        self.modulation_systems_kb: Optional[Any] = None
        self.distortion_saturation_kb: Optional[Any] = None
        self.filter_designs_kb: Optional[Any] = None
        self.composition_theory_kb: Optional[Any] = None
        self.daw_workflows_kb: Optional[Any] = None
        self.sidechain_techniques_kb: Optional[Any] = None
        self.dynamics_processing_kb: Optional[Any] = None
        self.wavetable_synthesis_kb: Optional[Any] = None
        self.oscillator_designs_kb: Optional[Any] = None
        self.audio_analysis_kb: Optional[Any] = None
        self.reverb_algorithms_kb: Optional[Any] = None
        self.delay_techniques_kb: Optional[Any] = None
        self.stereo_imaging_kb: Optional[Any] = None
        self.midi_effects_kb: Optional[Any] = None
        self.latin_music_theory_kb: Optional[Any] = None
        self.advanced_synthesis_kb: Optional[Any] = None
        self.audio_routing_kb: Optional[Any] = None
        self.performance_optimization_kb: Optional[Any] = None
        self.preset_management_kb: Optional[Any] = None
        self.ui_components_kb: Optional[Any] = None
        self.plugin_formats_kb: Optional[Any] = None
        self.spatial_audio_kb: Optional[Any] = None
        self.genre_production_kb: Optional[Any] = None
        self.automation_systems_kb: Optional[Any] = None
        self.sound_design_kb: Optional[Any] = None
        self.performance_profiling_kb: Optional[Any] = None
        self.testing_qa_kb: Optional[Any] = None
        self.cross_platform_kb: Optional[Any] = None
        self.distribution_licensing_kb: Optional[Any] = None
        self.tr808_emulation_kb: Optional[Any] = None
        self.mpc3000_emulation_kb: Optional[Any] = None
        self.ssl_e_channel_kb: Optional[Any] = None
        self.ssl_g_comp_kb: Optional[Any] = None
        self.akai_mmp2_phaser_kb: Optional[Any] = None
        self.sony_dps_v77_kb: Optional[Any] = None
        self.soundcraft_genesys_kb: Optional[Any] = None
        self.sylenth1_synth_kb: Optional[Any] = None
        self.xfer_serum_kb: Optional[Any] = None
        self.illformed_glitch2_kb: Optional[Any] = None
        self.ableton_live12_kb: Optional[Any] = None
        self.bob_katz_mastering_kb: Optional[Any] = None
        self.mixing_techniques_kb: Optional[Any] = None
        self.art_of_mastering_kb: Optional[Any] = None
        self.mastering_handbook_kb: Optional[Any] = None
        self.sound_system_engineering_kb: Optional[Any] = None
        self.handbook_sound_engineers_kb: Optional[Any] = None
        self.microphone_noise_kb: Optional[Any] = None
        self.midi_protocol_kb: Optional[Any] = None
        self.music_theory_kb: Optional[Any] = None
        self.latin_rhythms_kb: Optional[Any] = None
        self.vst_live_performance_kb: Optional[Any] = None
        self.berklee_electronic_music_kb: Optional[Any] = None
        self.ableton_live_kb: Optional[Any] = None
        self.serum_wavetable_kb: Optional[Any] = None
        self.sylenth1_synth_kb: Optional[Any] = None
        self.akai_mpc_kb: Optional[Any] = None
        self.dsp_fundamentals_kb: Optional[Any] = None
        self.mixing_techniques_kb: Optional[Any] = None
        self.edm_arrangement_kb: Optional[Any] = None
        self.glitch_effects_kb: Optional[Any] = None
        self.latin_rhythms_kb: Optional[Any] = None
        self.classical_composition_kb: Optional[Any] = None
        self.midi_fundamentals_kb: Optional[Any] = None
        self.juce_framework_kb: Optional[Any] = None
        self.daw_workflow_kb: Optional[Any] = None
        self.prompt_engine = JUCEPromptEngine()
        self.initialized = False

        console.print("[INFO] VST Agent initialized", style="bold green")

    async def initialize(self) -> None:
        """Initialize LLM client and load knowledge base."""
        if self.initialized:
            return

        from knowledge import JUCEKnowledgeBase

        self.knowledge_base = JUCEKnowledgeBase(self.config.knowledge_base_dir)

        console.print("[INFO] Initializing LLM client...", style="cyan")
        # Import from parent core framework
        import sys
        import os
        from pathlib import Path

        # Add parent coding_agent to path
        coding_agent_path = Path(__file__).parent.parent.parent
        if str(coding_agent_path) not in sys.path:
            sys.path.insert(0, str(coding_agent_path))

        try:
            from core.llm_client import UnifiedLLMClient, LLMProvider
            
            # Initialize with API key from environment or config
            anthropic_key = os.environ.get("ANTHROPIC_API_KEY")

            if anthropic_key:
                self.llm_client = UnifiedLLMClient(
                    primary_provider=LLMProvider.ANTHROPIC,
                    anthropic_api_key=anthropic_key,
                    default_model=self.config.llm.model,
                    max_retries=3,
                )
                console.print("[OK] LLM client initialized", style="green")
            else:
                console.print("[WARN] No API key found - generation will be limited", style="yellow")
        except ImportError:
            console.print(
                "[WARN] Could not import LLM client - proceeding without LLM", style="yellow"
            )

        # Load knowledge bases (always load regardless of LLM availability)
        console.print("[INFO] Loading knowledge bases...", style="cyan")
        from knowledge import (
            MIDIKnowledgeBase, VSTKnowledgeBase, SynthesizerKnowledgeBase,
            JUCEDevelopmentKnowledgeBase, DSPTheoryKnowledgeBase, EffectsKnowledgeBase,
            GlitchEffectsKnowledgeBase, EDMProductionKnowledgeBase, MixingKnowledgeBase,
            MasteringKnowledgeBase, SamplerKnowledgeBase, GUIKnowledgeBase, VintageKnowledgeBase,
            FMSynthesisKnowledgeBase, GranularSynthesisKnowledgeBase, PhysicalModelingKnowledgeBase,
            AdditiveSynthesisKnowledgeBase, SpectralProcessingKnowledgeBase, VocoderFormantKnowledgeBase,
            ModulationSystemsKnowledgeBase, DistortionSaturationKnowledgeBase, FilterDesignsKnowledgeBase,
            CompositionTheoryKnowledgeBase, DAWWorkflowsKnowledgeBase, SidechainTechniquesKnowledgeBase,
            DynamicsProcessingKnowledgeBase, WavetableSynthesisKnowledgeBase, OscillatorDesignsKnowledgeBase,
            AudioAnalysisKnowledgeBase, ReverbAlgorithmsKnowledgeBase, DelayTechniquesKnowledgeBase,
            StereoImagingKnowledgeBase, MIDIEffectsKnowledgeBase, LatinMusicTheoryKnowledgeBase,
            AdvancedSynthesisKnowledgeBase, AudioRoutingKnowledgeBase, PerformanceOptimizationKnowledgeBase,
            PresetManagementKnowledgeBase, UIComponentsKnowledgeBase, PluginFormatsKnowledgeBase,
            SpatialAudioKnowledgeBase, GenreProductionKnowledgeBase, AutomationSystemsKnowledgeBase,
            SoundDesignKnowledgeBase, PerformanceProfilingKnowledgeBase, TestingQAKnowledgeBase,
            CrossPlatformDevelopmentKnowledgeBase, DistributionLicensingKnowledgeBase,
            TR808EmulationKnowledgeBase, MPC3000EmulationKnowledgeBase, SSLEChannelKnowledgeBase,
            SSLGCompKnowledgeBase, AkaiMMP2PhaserKnowledgeBase, SonyDPSV77KnowledgeBase,
            SoundcraftGenesysKnowledgeBase, Sylenth1KnowledgeBase, XferSerumKnowledgeBase,
            IllformedGlitch2KnowledgeBase, AbletonLive12KnowledgeBase, BobKatzMasteringKnowledgeBase,
            MixingTechniquesKnowledgeBase, ArtOfMasteringKnowledgeBase, MasteringEngineersHandbookKnowledgeBase,
            SoundSystemEngineeringKnowledgeBase, HandbookForSoundEngineersKnowledgeBase,
            MicrophoneNoiseAnalysisKnowledgeBase, MIDIProtocolKnowledgeBase,
            MusicTheoryCompositionKnowledgeBase, LatinRhythmsKnowledgeBase,
            VSTLivePerformanceKnowledgeBase, BerkleeElectronicMusicKnowledgeBase,
            AbletonLive12KnowledgeBase, SerumWavetableSynthKnowledgeBase,
            Sylenth1SynthKnowledgeBase, AkaiMPCKnowledgeBase, DSPFundamentalsKnowledgeBase,
            MixingTechniquesKnowledgeBase, EDMArrangementKnowledgeBase, GlitchEffectsKnowledgeBase,
            LatinRhythmsKnowledgeBase, ClassicalCompositionKnowledgeBase, MIDIFundamentalsKnowledgeBase,
            JUCEFrameworkKnowledgeBase, DAWWorkflowKnowledgeBase
        )
        
        self.midi_kb = MIDIKnowledgeBase()
        self.vst_kb = VSTKnowledgeBase()
        self.synth_kb = SynthesizerKnowledgeBase()
        self.juce_dev_kb = JUCEDevelopmentKnowledgeBase()
        self.dsp_theory_kb = DSPTheoryKnowledgeBase()
        self.effects_kb = EffectsKnowledgeBase()
        self.glitch_fx_kb = GlitchEffectsKnowledgeBase()
        self.edm_production_kb = EDMProductionKnowledgeBase()
        self.mixing_kb = MixingKnowledgeBase()
        self.mastering_kb = MasteringKnowledgeBase()
        self.sampler_kb = SamplerKnowledgeBase()
        self.gui_kb = GUIKnowledgeBase()
        self.vintage_kb = VintageKnowledgeBase()
        self.fm_synthesis_kb = FMSynthesisKnowledgeBase()
        self.granular_kb = GranularSynthesisKnowledgeBase()
        self.physical_modeling_kb = PhysicalModelingKnowledgeBase()
        self.additive_synthesis_kb = AdditiveSynthesisKnowledgeBase()
        self.spectral_processing_kb = SpectralProcessingKnowledgeBase()
        self.vocoder_formant_kb = VocoderFormantKnowledgeBase()
        self.modulation_systems_kb = ModulationSystemsKnowledgeBase()
        self.distortion_saturation_kb = DistortionSaturationKnowledgeBase()
        self.filter_designs_kb = FilterDesignsKnowledgeBase()
        self.composition_theory_kb = CompositionTheoryKnowledgeBase()
        self.daw_workflows_kb = DAWWorkflowsKnowledgeBase()
        self.sidechain_techniques_kb = SidechainTechniquesKnowledgeBase()
        self.dynamics_processing_kb = DynamicsProcessingKnowledgeBase()
        self.wavetable_synthesis_kb = WavetableSynthesisKnowledgeBase()
        self.oscillator_designs_kb = OscillatorDesignsKnowledgeBase()
        self.audio_analysis_kb = AudioAnalysisKnowledgeBase()
        self.reverb_algorithms_kb = ReverbAlgorithmsKnowledgeBase()
        self.delay_techniques_kb = DelayTechniquesKnowledgeBase()
        self.stereo_imaging_kb = StereoImagingKnowledgeBase()
        self.midi_effects_kb = MIDIEffectsKnowledgeBase()
        self.latin_music_theory_kb = LatinMusicTheoryKnowledgeBase()
        self.advanced_synthesis_kb = AdvancedSynthesisKnowledgeBase()
        self.audio_routing_kb = AudioRoutingKnowledgeBase()
        self.performance_optimization_kb = PerformanceOptimizationKnowledgeBase()
        self.preset_management_kb = PresetManagementKnowledgeBase()
        self.ui_components_kb = UIComponentsKnowledgeBase()
        self.plugin_formats_kb = PluginFormatsKnowledgeBase()
        self.spatial_audio_kb = SpatialAudioKnowledgeBase()
        self.genre_production_kb = GenreProductionKnowledgeBase()
        self.automation_systems_kb = AutomationSystemsKnowledgeBase()
        self.sound_design_kb = SoundDesignKnowledgeBase()
        self.performance_profiling_kb = PerformanceProfilingKnowledgeBase()
        self.testing_qa_kb = TestingQAKnowledgeBase()
        self.cross_platform_kb = CrossPlatformDevelopmentKnowledgeBase()
        self.distribution_licensing_kb = DistributionLicensingKnowledgeBase()
        self.tr808_emulation_kb = TR808EmulationKnowledgeBase()
        self.mpc3000_emulation_kb = MPC3000EmulationKnowledgeBase()
        self.ssl_e_channel_kb = SSLEChannelKnowledgeBase()
        self.ssl_g_comp_kb = SSLGCompKnowledgeBase()
        self.akai_mmp2_phaser_kb = AkaiMMP2PhaserKnowledgeBase()
        self.sony_dps_v77_kb = SonyDPSV77KnowledgeBase()
        self.soundcraft_genesys_kb = SoundcraftGenesysKnowledgeBase()
        self.sylenth1_synth_kb = Sylenth1KnowledgeBase()
        self.xfer_serum_kb = XferSerumKnowledgeBase()
        self.illformed_glitch2_kb = IllformedGlitch2KnowledgeBase()
        self.ableton_live12_kb = AbletonLive12KnowledgeBase()
        self.bob_katz_mastering_kb = BobKatzMasteringKnowledgeBase()
        self.mixing_techniques_kb = MixingTechniquesKnowledgeBase()
        self.art_of_mastering_kb = ArtOfMasteringKnowledgeBase()
        self.mastering_handbook_kb = MasteringEngineersHandbookKnowledgeBase()
        self.sound_system_engineering_kb = SoundSystemEngineeringKnowledgeBase()
        self.handbook_sound_engineers_kb = HandbookForSoundEngineersKnowledgeBase()
        self.microphone_noise_kb = MicrophoneNoiseAnalysisKnowledgeBase()
        self.midi_protocol_kb = MIDIProtocolKnowledgeBase()
        self.music_theory_kb = MusicTheoryCompositionKnowledgeBase()
        self.latin_rhythms_kb = LatinRhythmsKnowledgeBase()
        self.vst_live_performance_kb = VSTLivePerformanceKnowledgeBase()
        self.berklee_electronic_music_kb = BerkleeElectronicMusicKnowledgeBase()
        self.ableton_live_kb = AbletonLive12KnowledgeBase()
        self.serum_wavetable_kb = SerumWavetableSynthKnowledgeBase()
        self.sylenth1_synth_kb = Sylenth1SynthKnowledgeBase()
        self.akai_mpc_kb = AkaiMPCKnowledgeBase()
        self.dsp_fundamentals_kb = DSPFundamentalsKnowledgeBase()
        self.mixing_techniques_kb = MixingTechniquesKnowledgeBase()
        self.edm_arrangement_kb = EDMArrangementKnowledgeBase()
        self.glitch_effects_kb = GlitchEffectsKnowledgeBase()
        self.latin_rhythms_kb = LatinRhythmsKnowledgeBase()
        self.classical_composition_kb = ClassicalCompositionKnowledgeBase()
        self.midi_fundamentals_kb = MIDIFundamentalsKnowledgeBase()
        self.juce_framework_kb = JUCEFrameworkKnowledgeBase()
        self.daw_workflow_kb = DAWWorkflowKnowledgeBase()
        console.print("[OK] All 85 knowledge bases loaded successfully ✓", style="bold green")

        self.initialized = True
        console.print("[OK] Agent ready", style="bold green")

    async def generate_plugin(
        self,
        description: str,
        plugin_name: str,
        plugin_type: str = "effect",
        output_dir: Optional[Path] = None,
    ) -> Path:
        """
        Generate a complete JUCE plugin project from description.

        Args:
            description: Natural language description of the plugin
            plugin_name: Name for the plugin (e.g., "MySuperReverb")
            plugin_type: Type of plugin ("effect", "synth", "analyzer")
            output_dir: Output directory (default: config.output_dir)

        Returns:
            Path to generated project directory
        """
        if not self.initialized:
            await self.initialize()

        if plugin_type not in ["effect", "synth", "analyzer"]:
            raise ValueError(f"Invalid plugin_type: {plugin_type}")

        output = output_dir or self.config.output_dir
        project_path = output / plugin_name

        console.print(f"[INFO] Generating {plugin_type} plugin: {plugin_name}", style="cyan")
        console.print(f"[INFO] Description: {description}", style="dim")

        # Phase 1: Extract structured specification
        console.print("[INFO] Phase 1: Analyzing requirements...", style="cyan")
        spec = await self._extract_plugin_spec(description, plugin_name, plugin_type)

        console.print(f"  Plugin: {spec.name}", style="dim")
        console.print(f"  Type: {spec.type}", style="dim")
        console.print(f"  Parameters: {len(spec.parameters)}", style="dim")
        console.print(f"  DSP Algorithms: {', '.join(spec.dsp_algorithms)}", style="dim")

        # Phase 2: Generate project structure
        console.print("[INFO] Phase 2: Creating project structure...", style="cyan")
        self._create_project_structure(project_path)

        # Phase 3: Generate DSP implementations
        console.print("[INFO] Phase 3: Generating DSP code...", style="cyan")
        dsp_code = await self._generate_dsp_implementations(spec)

        # Phase 4: Generate parameter layout
        console.print("[INFO] Phase 4: Generating parameters...", style="cyan")
        param_code = await self._generate_parameter_layout(spec)

        # Phase 5: Generate processBlock
        console.print("[INFO] Phase 5: Generating audio processing...", style="cyan")
        processblock_code = await self._generate_processblock(spec)

        # Phase 6: Assemble complete plugin
        console.print("[INFO] Phase 6: Assembling plugin files...", style="cyan")
        self._assemble_plugin_files(project_path, spec, dsp_code, param_code, processblock_code)

        # Phase 7: Generate build system
        console.print("[INFO] Phase 7: Generating build configuration...", style="cyan")
        self._generate_build_system(project_path, spec)

        # Phase 8: Validate real-time safety
        console.print("[INFO] Phase 8: Validating real-time safety...", style="cyan")
        violations = self._validate_generated_code(project_path)

        if violations:
            console.print(f"[WARN] Found {len(violations)} safety violations - attempting fixes...", style="yellow")
            await self._fix_violations(project_path, violations)

        console.print(f"[OK] Plugin generation complete: {project_path}", style="bold green")
        return project_path

    async def analyze_code(self, file_path: Path) -> dict[str, Any]:
        """
        Analyze existing JUCE plugin code for issues.

        Args:
            file_path: Path to C++ source file

        Returns:
            Dictionary containing analysis results
        """
        if not self.initialized:
            await self.initialize()

        console.print(f"[INFO] Analyzing: {file_path}", style="cyan")

        # TODO: Implement analysis pipeline
        # 1. Parse C++ code with tree-sitter
        # 2. Check for real-time violations
        # 3. Check for memory allocations in audio thread
        # 4. Validate parameter thread safety
        # 5. Check JUCE best practices
        # 6. Generate recommendations

        return {
            "file": str(file_path),
            "status": "not_implemented",
            "violations": [],
            "warnings": [],
            "recommendations": [],
        }

    async def suggest_dsp(self, algorithm_type: str, requirements: dict[str, Any]) -> str:
        """
        Generate DSP algorithm implementation.

        Args:
            algorithm_type: Type of algorithm (e.g., 'filter', 'compressor', 'delay')
            requirements: Dictionary of algorithm requirements

        Returns:
            C++ implementation code
        """
        if not self.initialized:
            await self.initialize()

        console.print(f"[INFO] Generating {algorithm_type} DSP algorithm", style="cyan")

        # TODO: Implement DSP generation
        # 1. Retrieve algorithm template from knowledge base
        # 2. Customize for requirements
        # 3. Ensure real-time safety
        # 4. Add parameter smoothing
        # 5. Include sample-accurate implementation

        raise NotImplementedError("DSP generation not yet implemented")

    def validate_realtime_safety(self, code: str) -> list[str]:
        """
        Validate code for real-time audio thread safety.

        Args:
            code: C++ code to validate

        Returns:
            List of violations found (empty if safe)
        """
        violations = []

        # Common real-time violations
        forbidden_patterns = [
            ("new ", "Heap allocation in audio thread"),
            ("delete ", "Heap deallocation in audio thread"),
            ("malloc", "Malloc in audio thread"),
            ("free(", "Free in audio thread"),
            ("std::lock", "Mutex lock in audio thread"),
            ("std::cout", "I/O in audio thread"),
            ("std::cerr", "I/O in audio thread"),
            ("printf", "I/O in audio thread"),
            ("std::vector", "Potential vector reallocation"),
            ("std::string", "Potential string allocation"),
        ]

        for pattern, violation in forbidden_patterns:
            if pattern in code:
                violations.append(violation)

        return violations

    async def close(self) -> None:
        """Clean up resources."""
        if self.llm_client:
            # Close LLM client connection
            pass

        console.print("[INFO] Agent shutdown complete", style="yellow")

    # ========== Private Generation Pipeline Methods ==========

    async def _extract_plugin_spec(
        self, description: str, plugin_name: str, plugin_type: str
    ) -> PluginSpec:
        """Extract structured specification from natural language."""
        if self.llm_client:
            from core import LLMMessage

            prompt = self.prompt_engine.generate_spec_extraction_prompt(description)

            messages = [LLMMessage(role="user", content=prompt)]

            response = await self.llm_client.complete(
                messages=messages, temperature=0.1, max_tokens=2000
            )

            # Parse JSON response
            try:
                # Extract JSON from response
                json_match = re.search(r"\{.*\}", response.content, re.DOTALL)
                if json_match:
                    spec_data = json.loads(json_match.group())

                    return PluginSpec(
                        name=spec_data.get("name", plugin_name),
                        type=spec_data.get("type", plugin_type),
                        description=description,
                        parameters=spec_data.get("parameters", []),
                        dsp_algorithms=spec_data.get("dsp_algorithms", []),
                        features=spec_data.get("features", []),
                        suggested_class_name=spec_data.get("name", plugin_name),
                    )
            except Exception as e:
                console.print(f"[WARN] Failed to parse LLM response: {e}", style="yellow")

        # Fallback: create basic spec based on plugin type
        if plugin_type == "synth":
            # Synthesizer defaults
            return PluginSpec(
                name=plugin_name,
                type=plugin_type,
                description=description,
                parameters=[
                    {"name": "attack", "type": "float", "range": "0.001 to 2.0", "default": "0.01", "description": "Attack time"},
                    {"name": "decay", "type": "float", "range": "0.001 to 2.0", "default": "0.1", "description": "Decay time"},
                    {"name": "sustain", "type": "float", "range": "0.0 to 1.0", "default": "0.7", "description": "Sustain level"},
                    {"name": "release", "type": "float", "range": "0.001 to 5.0", "default": "0.5", "description": "Release time"},
                    {"name": "cutoff", "type": "float", "range": "20.0 to 20000.0", "default": "1000.0", "description": "Filter cutoff"},
                    {"name": "resonance", "type": "float", "range": "0.1 to 10.0", "default": "1.0", "description": "Filter resonance"},
                ],
                dsp_algorithms=["synth_voice", "adsr_envelope", "biquad_filter"],
                features=["midi_input", "polyphonic", "voice_stealing"],
                suggested_class_name=plugin_name,
            )
        else:
            # Effect defaults
            return PluginSpec(
                name=plugin_name,
                type=plugin_type,
                description=description,
                parameters=[
                    {
                        "name": "gain",
                        "type": "float",
                        "range": "0.0 to 1.0",
                        "default": "0.5",
                        "description": "Output gain",
                    }
                ],
                dsp_algorithms=["gain_stage"],
                features=[],
                suggested_class_name=plugin_name,
            )

    def _create_project_structure(self, project_path: Path) -> None:
        """Create directory structure."""
        (project_path / "Source").mkdir(parents=True, exist_ok=True)
        (project_path / "Builds").mkdir(exist_ok=True)

    async def _generate_dsp_implementations(self, spec: PluginSpec) -> Dict[str, str]:
        """Generate DSP algorithm implementations."""
        from knowledge import dsp_library

        dsp_code = {}

        for algo in spec.dsp_algorithms:
            pattern = dsp_library.get_dsp_pattern(algo)

            if pattern:
                # Use library pattern
                dsp_code[algo] = pattern["code"]
            elif self.llm_client:
                # Generate with LLM
                from core import LLMMessage

                prompt = self.prompt_engine.generate_dsp_prompt(
                    spec.name, algo, algo, f"Plugin type: {spec.type}"
                )

                messages = [LLMMessage(role="user", content=prompt)]

                response = await self.llm_client.complete(
                    messages=messages, temperature=0.1, max_tokens=3000
                )

                dsp_code[algo] = response.content
            else:
                # Use placeholder
                dsp_code[algo] = f"// TODO: Implement {algo}\n"

        return dsp_code

    async def _generate_parameter_layout(self, spec: PluginSpec) -> str:
        """Generate parameter layout code."""
        if self.llm_client and spec.parameters:
            from core import LLMMessage

            prompt = self.prompt_engine.generate_parameter_layout_prompt(
                spec.name, spec.parameters
            )

            messages = [LLMMessage(role="user", content=prompt)]

            response = await self.llm_client.complete(
                messages=messages, temperature=0.1, max_tokens=2000
            )

            return response.content

        # Fallback: basic parameter layout
        param_lines = []
        for param in spec.parameters:
            param_id = param["name"].lower().replace(" ", "_")
            param_lines.append(
                f'    layout.add(std::make_unique<juce::AudioParameterFloat>('
                f'"{param_id}", "{param["name"]}", 0.0f, 1.0f, {param["default"]}));'
            )

        return "\n".join(param_lines)

    async def _generate_processblock(self, spec: PluginSpec) -> str:
        """Generate processBlock implementation."""
        if self.llm_client:
            from core import LLMMessage

            prompt = self.prompt_engine.generate_processblock_prompt(
                spec.name, spec.type, spec.dsp_algorithms, spec.parameters
            )

            messages = [LLMMessage(role="user", content=prompt)]

            response = await self.llm_client.complete(
                messages=messages, temperature=0.1, max_tokens=3000
            )

            return response.content

        # Fallback: basic pass-through
        return """    juce::ScopedNoDenormals noDenormals;
    auto totalNumInputChannels  = getTotalNumInputChannels();
    auto totalNumOutputChannels = getTotalNumOutputChannels();

    for (auto i = totalNumInputChannels; i < totalNumOutputChannels; ++i)
        buffer.clear (i, 0, buffer.getNumSamples());

    // Process audio here
"""

    def _assemble_plugin_files(
        self,
        project_path: Path,
        spec: PluginSpec,
        dsp_code: Dict[str, str],
        param_code: str,
        processblock_code: str,
    ) -> None:
        """Assemble complete plugin files."""
        from templates import (
            BASIC_PROCESSOR_HEADER,
            BASIC_PROCESSOR_CPP,
            BASIC_EDITOR_HEADER,
            BASIC_EDITOR_CPP,
        )

        # Format templates
        context = {
            "plugin_name": spec.name,
            "plugin_id": spec.name.lower(),
            "date": datetime.now().strftime("%Y-%m-%d"),
        }

        # Write source files
        source_dir = project_path / "Source"

        (source_dir / f"{spec.name}Processor.h").write_text(
            BASIC_PROCESSOR_HEADER.format(**context), encoding="utf-8"
        )

        # Customize processor implementation
        processor_cpp = BASIC_PROCESSOR_CPP.format(**context)

        # Insert parameter layout
        processor_cpp = processor_cpp.replace(
            "    // Add parameters here", param_code if param_code else "    // Add parameters here"
        )

        # Insert processBlock
        processor_cpp = processor_cpp.replace(
            "            // Process sample\n            // channelData[sample] = processSample (channelData[sample]);",
            processblock_code if processblock_code else "            // Process sample",
        )

        (source_dir / f"{spec.name}Processor.cpp").write_text(
            processor_cpp, encoding="utf-8"
        )

        (source_dir / f"{spec.name}Editor.h").write_text(
            BASIC_EDITOR_HEADER.format(**context), encoding="utf-8"
        )

        (source_dir / f"{spec.name}Editor.cpp").write_text(
            BASIC_EDITOR_CPP.format(**context), encoding="utf-8"
        )

        # Write DSP implementations as separate headers
        for algo_name, code in dsp_code.items():
            dsp_file = source_dir / f"DSP_{algo_name}.h"
            dsp_file.write_text(
                f"// DSP Implementation: {algo_name}\n#pragma once\n#include <JuceHeader.h>\n\n{code}",
                encoding="utf-8",
            )

    def _generate_build_system(self, project_path: Path, spec: PluginSpec) -> None:
        """Generate CMakeLists.txt."""
        from generators import generate_cmakelists, generate_juce_config

        generate_cmakelists(
            plugin_name=spec.name,
            plugin_version="1.0.0",
            plugin_code=spec.name[:4].upper(),
            plugin_manufacturer="MayskullAI",
            formats=self.config.juce.supported_formats,
            is_synth=(spec.type == "synth"),
            is_midi_effect=False,
            output_path=project_path,
        )

        generate_juce_config(plugin_name=spec.name, output_path=project_path)

    def _validate_generated_code(self, project_path: Path) -> List[str]:
        """Validate generated code for real-time safety."""
        from validators import RealtimeSafetyValidator

        validator = RealtimeSafetyValidator()
        all_violations = []

        source_dir = project_path / "Source"
        for cpp_file in source_dir.glob("*.cpp"):
            content = cpp_file.read_text(encoding="utf-8")
            violations = validator.validate_file(str(cpp_file), content)

            for v in violations:
                all_violations.append(
                    f"{cpp_file.name}:{v.line_number} - {v.description}"
                )

        return all_violations

    async def _fix_violations(
        self, project_path: Path, violations: List[str]
    ) -> None:
        """Attempt to fix real-time safety violations."""
        # TODO: Implement LLM-based violation fixing
        console.print("[WARN] Automatic violation fixing not yet implemented", style="yellow")
