"""Knowledge base package for VST agent.

Contains:
- JUCE framework knowledge
- DSP algorithm patterns (audio + MIDI)
- MIDI specification and best practices
- VST3 plugin requirements
- Synthesizer architectures (Serum, Sylenth1)
- Best practices and common patterns
"""

from . import dsp_library
from .juce_kb import JUCEKnowledgeBase
from .midi_kb import MIDIKnowledgeBase, MIDIMessageType, MIDIControlChange
from .vst_kb import VSTKnowledgeBase
from .synth_kb import SynthesizerKnowledgeBase
from .juce_development_kb import JUCEDevelopmentKnowledgeBase
from .dsp_theory_kb import DSPTheoryKnowledgeBase
from .effects_kb import EffectsKnowledgeBase
from .glitch_fx_kb import GlitchEffectsKnowledgeBase
from .edm_production_kb import EDMProductionKnowledgeBase
from .mixing_kb import MixingKnowledgeBase
from .mastering_kb import MasteringKnowledgeBase
from .sampler_kb import SamplerKnowledgeBase
from .gui_kb import GUIKnowledgeBase
from .vintage_kb import VintageKnowledgeBase
from .fm_synthesis_kb import FMSynthesisKnowledgeBase
from .granular_kb import GranularSynthesisKnowledgeBase
from .physical_modeling_kb import PhysicalModelingKnowledgeBase
from .additive_synthesis_kb import AdditiveSynthesisKnowledgeBase
from .spectral_processing_kb import SpectralProcessingKnowledgeBase
from .vocoder_formant_kb import VocoderFormantKnowledgeBase
from .modulation_systems_kb import ModulationSystemsKnowledgeBase
from .distortion_saturation_kb import DistortionSaturationKnowledgeBase
from .filter_designs_kb import FilterDesignsKnowledgeBase
from .composition_theory_kb import CompositionTheoryKnowledgeBase
from .daw_workflows_kb import DAWWorkflowsKnowledgeBase
from .sidechain_techniques_kb import SidechainTechniquesKnowledgeBase
from .dynamics_processing_kb import DynamicsProcessingKnowledgeBase
from .wavetable_synthesis_kb import WavetableSynthesisKnowledgeBase
from .oscillator_designs_kb import OscillatorDesignsKnowledgeBase
from .audio_analysis_kb import AudioAnalysisKnowledgeBase
from .reverb_algorithms_kb import ReverbAlgorithmsKnowledgeBase
from .delay_techniques_kb import DelayTechniquesKnowledgeBase
from .stereo_imaging_kb import StereoImagingKnowledgeBase
from .midi_effects_kb import MIDIEffectsKnowledgeBase
from .latin_music_theory_kb import LatinMusicTheoryKnowledgeBase
from .advanced_synthesis_kb import AdvancedSynthesisKnowledgeBase
from .audio_routing_kb import AudioRoutingKnowledgeBase
from .performance_optimization_kb import PerformanceOptimizationKnowledgeBase
from .preset_management_kb import PresetManagementKnowledgeBase
from .ui_components_kb import UIComponentsKnowledgeBase
from .plugin_formats_kb import PluginFormatsKnowledgeBase
from .spatial_audio_kb import SpatialAudioKnowledgeBase
from .genre_production_kb import GenreProductionKnowledgeBase
from .automation_systems_kb import AutomationSystemsKnowledgeBase
from .sound_design_kb import SoundDesignKnowledgeBase
from .performance_profiling_kb import PerformanceProfilingKnowledgeBase
from .testing_qa_kb import TestingQAKnowledgeBase
from .cross_platform_kb import CrossPlatformDevelopmentKnowledgeBase
from .distribution_licensing_kb import DistributionLicensingKnowledgeBase
from .tr808_emulation_kb import TR808EmulationKnowledgeBase
from .mpc3000_emulation_kb import MPC3000EmulationKnowledgeBase
from .ssl_e_channel_kb import SSLEChannelKnowledgeBase
from .ssl_g_comp_kb import SSLGCompKnowledgeBase
from .akai_mmp2_phaser_kb import AkaiMMP2PhaserKnowledgeBase
from .sony_dps_v77_kb import SonyDPSV77KnowledgeBase
from .soundcraft_genesys_kb import SoundcraftGenesysKnowledgeBase
from .sylenth1_synth_kb import Sylenth1KnowledgeBase
from .xfer_serum_kb import XferSerumKnowledgeBase
from .illformed_glitch2_kb import IllformedGlitch2KnowledgeBase
from .ableton_live12_kb import AbletonLive12KnowledgeBase
from .bob_katz_mastering_kb import BobKatzMasteringKnowledgeBase
from .mixing_techniques_kb import MixingTechniquesKnowledgeBase
from .art_of_mastering_kb import ArtOfMasteringKnowledgeBase
from .mastering_handbook_kb import MasteringEngineersHandbookKnowledgeBase
from .sound_system_engineering_kb import SoundSystemEngineeringKnowledgeBase
from .handbook_sound_engineers_kb import HandbookForSoundEngineersKnowledgeBase
from .microphone_noise_kb import MicrophoneNoiseAnalysisKnowledgeBase
from .midi_protocol_kb import MIDIProtocolKnowledgeBase
from .music_theory_kb import MusicTheoryCompositionKnowledgeBase
from .latin_rhythms_kb import LatinRhythmsKnowledgeBase
from .vst_live_performance_kb import VSTLivePerformanceKnowledgeBase
from .berklee_electronic_music_kb import BerkleeElectronicMusicKnowledgeBase
from .ableton_live_kb import AbletonLive12KnowledgeBase
from .serum_wavetable_kb import SerumWavetableSynthKnowledgeBase
from .sylenth_synth_kb import Sylenth1SynthKnowledgeBase
from .akai_mpc_kb import AkaiMPCKnowledgeBase
from .dsp_fundamentals_kb import DSPFundamentalsKnowledgeBase
from .mixing_techniques_kb import MixingTechniquesKnowledgeBase
from .edm_arrangement_kb import EDMArrangementKnowledgeBase
from .glitch_effects_kb import GlitchEffectsKnowledgeBase
from .latin_rhythms_kb import LatinRhythmsKnowledgeBase
from .classical_composition_kb import ClassicalCompositionKnowledgeBase
from .midi_fundamentals_kb import MIDIFundamentalsKnowledgeBase
from .juce_framework_kb import JUCEFrameworkKnowledgeBase
from .daw_workflow_kb import DAWWorkflowKnowledgeBase

__all__ = [
    "JUCEKnowledgeBase",
    "MIDIKnowledgeBase",
    "VSTKnowledgeBase",
    "SynthesizerKnowledgeBase",
    "JUCEDevelopmentKnowledgeBase",
    "DSPTheoryKnowledgeBase",
    "EffectsKnowledgeBase",
    "GlitchEffectsKnowledgeBase",
    "EDMProductionKnowledgeBase",
    "MixingKnowledgeBase",
    "MasteringKnowledgeBase",
    "SamplerKnowledgeBase",
    "GUIKnowledgeBase",
    "VintageKnowledgeBase",
    "FMSynthesisKnowledgeBase",
    "GranularSynthesisKnowledgeBase",
    "PhysicalModelingKnowledgeBase",
    "AdditiveSynthesisKnowledgeBase",
    "SpectralProcessingKnowledgeBase",
    "VocoderFormantKnowledgeBase",
    "ModulationSystemsKnowledgeBase",
    "DistortionSaturationKnowledgeBase",
    "FilterDesignsKnowledgeBase",
    "CompositionTheoryKnowledgeBase",
    "DAWWorkflowsKnowledgeBase",
    "SidechainTechniquesKnowledgeBase",
    "DynamicsProcessingKnowledgeBase",
    "WavetableSynthesisKnowledgeBase",
    "OscillatorDesignsKnowledgeBase",
    "AudioAnalysisKnowledgeBase",
    "ReverbAlgorithmsKnowledgeBase",
    "DelayTechniquesKnowledgeBase",
    "StereoImagingKnowledgeBase",
    "MIDIEffectsKnowledgeBase",
    "LatinMusicTheoryKnowledgeBase",
    "AdvancedSynthesisKnowledgeBase",
    "AudioRoutingKnowledgeBase",
    "PerformanceOptimizationKnowledgeBase",
    "PresetManagementKnowledgeBase",
    "UIComponentsKnowledgeBase",
    "PluginFormatsKnowledgeBase",
    "SpatialAudioKnowledgeBase",
    "GenreProductionKnowledgeBase",
    "AutomationSystemsKnowledgeBase",
    "SoundDesignKnowledgeBase",
    "PerformanceProfilingKnowledgeBase",
    "TestingQAKnowledgeBase",
    "CrossPlatformDevelopmentKnowledgeBase",
    "DistributionLicensingKnowledgeBase",
    "TR808EmulationKnowledgeBase",
    "MPC3000EmulationKnowledgeBase",
    "SSLEChannelKnowledgeBase",
    "SSLGCompKnowledgeBase",
    "AkaiMMP2PhaserKnowledgeBase",
    "SonyDPSV77KnowledgeBase",
    "SoundcraftGenesysKnowledgeBase",
    "Sylenth1KnowledgeBase",
    "XferSerumKnowledgeBase",
    "IllformedGlitch2KnowledgeBase",
    "AbletonLive12KnowledgeBase",
    "BobKatzMasteringKnowledgeBase",
    "MixingTechniquesKnowledgeBase",
    "ArtOfMasteringKnowledgeBase",
    "MasteringEngineersHandbookKnowledgeBase",
    "SoundSystemEngineeringKnowledgeBase",
    "HandbookForSoundEngineersKnowledgeBase",
    "MicrophoneNoiseAnalysisKnowledgeBase",
    "MIDIProtocolKnowledgeBase",
    "MusicTheoryCompositionKnowledgeBase",
    "LatinRhythmsKnowledgeBase",
    "VSTLivePerformanceKnowledgeBase",
    "BerkleeElectronicMusicKnowledgeBase",
    "AbletonLive12KnowledgeBase",
    "SerumWavetableSynthKnowledgeBase",
    "Sylenth1SynthKnowledgeBase",
    "AkaiMPCKnowledgeBase",
    "DSPFundamentalsKnowledgeBase",
    "MixingTechniquesKnowledgeBase",
    "EDMArrangementKnowledgeBase",
    "GlitchEffectsKnowledgeBase",
    "LatinRhythmsKnowledgeBase",
    "ClassicalCompositionKnowledgeBase",
    "MIDIFundamentalsKnowledgeBase",
    "JUCEFrameworkKnowledgeBase",
    "DAWWorkflowKnowledgeBase",
    "MIDIMessageType",
    "MIDIControlChange",
    "dsp_library",
]
