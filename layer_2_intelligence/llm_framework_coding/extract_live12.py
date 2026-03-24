#!/usr/bin/env python3
"""Extract key DAW workflow knowledge from Ableton Live 12 manual."""

import PyPDF2
import re
import sys

def extract_live12_knowledge(pdf_path, output_path):
    """Extract and structure Ableton Live 12 knowledge for VST development."""
    
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            total_pages = len(pdf_reader.pages)
            
            print(f"[INFO] Processing {total_pages} pages from Live 12 manual...")
            
            # Initialize content stores
            session_arrangement = []
            warping_timestretch = []
            max_for_live = []
            midi_automation = []
            racks_macros = []
            
            # Keywords for each category
            keywords = {
                'session_arrangement': [
                    'session view', 'arrangement view', 'clip', 'scene', 
                    'launch', 'record', 'overdub', 'loop', 'slot'
                ],
                'warping': [
                    'warp', 'time-stretch', 'tempo', 'beat', 'transient',
                    'complex', 'beats mode', 'texture mode', 'tones mode',
                    're-pitch', 'elastic audio'
                ],
                'max_for_live': [
                    'max for live', 'm4l', 'max device', 'gen~', 'jitter',
                    'max patch', 'device', 'instrument', 'audio effect', 'midi effect'
                ],
                'midi_automation': [
                    'midi', 'automation', 'mapping', 'controller', 'cc',
                    'modulation', 'envelope', 'parameter', 'remote'
                ],
                'racks_macros': [
                    'rack', 'macro', 'chain', 'drum rack', 'instrument rack',
                    'audio effect rack', 'midi effect rack', 'macro control'
                ]
            }
            
            # Process each page
            for page_num in range(total_pages):
                try:
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    
                    if not text:
                        continue
                    
                    # Clean text
                    text_lower = text.lower()
                    
                    # Categorize content
                    if any(kw in text_lower for kw in keywords['session_arrangement']):
                        session_arrangement.append((page_num + 1, text))
                    
                    if any(kw in text_lower for kw in keywords['warping']):
                        warping_timestretch.append((page_num + 1, text))
                    
                    if any(kw in text_lower for kw in keywords['max_for_live']):
                        max_for_live.append((page_num + 1, text))
                    
                    if any(kw in text_lower for kw in keywords['midi_automation']):
                        midi_automation.append((page_num + 1, text))
                    
                    if any(kw in text_lower for kw in keywords['racks_macros']):
                        racks_macros.append((page_num + 1, text))
                    
                    if (page_num + 1) % 50 == 0:
                        print(f"[INFO] Processed {page_num + 1}/{total_pages} pages...")
                
                except Exception as e:
                    print(f"[WARN] Error on page {page_num + 1}: {e}")
                    continue
            
            # Generate structured header file
            print(f"[INFO] Generating structured header file...")
            generate_header_file(
                output_path,
                session_arrangement,
                warping_timestretch,
                max_for_live,
                midi_automation,
                racks_macros
            )
            
            print(f"[OK] Extraction complete: {output_path}")
            
    except Exception as e:
        print(f"[ERROR] Failed to process PDF: {e}")
        sys.exit(1)


def generate_header_file(output_path, session_arr, warp, m4l, midi_auto, racks):
    """Generate C++ header file with extracted knowledge."""
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("""/*
  ==============================================================================
   ABLETON LIVE 12 DAW WORKFLOW KNOWLEDGE
   Extracted for VST Plugin Integration Context
  ==============================================================================
*/

#pragma once

#include <string>
#include <vector>
#include <map>

namespace AbletonLive12 {

//==============================================================================
/** SESSION VIEW VS ARRANGEMENT VIEW WORKFLOW
    
    Key Concepts for VST Development:
    - Non-linear clip-based composition (Session View)
    - Linear timeline-based arrangement (Arrangement View)
    - Real-time clip launching and performance recording
    - Seamless transition between improvisation and arrangement
    
    Implementation Patterns for VST Integration:
*/
namespace SessionArrangement {
    
    struct ClipProperties {
        // Clip launch modes
        enum LaunchMode {
            Trigger,        // One-shot playback
            Gate,           // Hold to play
            Toggle,         // Toggle on/off
            Repeat          // Retriggering
        };
        
        // Clip launch quantization
        enum Quantization {
            None,
            Quarter,
            Half,
            Bar,
            TwoBars,
            FourBars,
            Global
        };
        
        double loopStart;
        double loopEnd;
        bool loopEnabled;
        LaunchMode launchMode;
        Quantization quantization;
        bool legato;
        double fadeTime;
    };
    
    struct SceneProperties {
        std::string name;
        int tempo;
        std::vector<int> clipIndices;
        bool followAction;
        double followTime;
    };
    
    // VST Implementation: Support clip-like regions
    class ClipRegionManager {
    public:
        void setLoopPoints(double start, double end);
        void setQuantization(ClipProperties::Quantization q);
        void setLaunchMode(ClipProperties::LaunchMode mode);
        void handleLaunchTrigger(double currentTime);
    };
    
    // Key findings from manual:
""")
        
        # Add session/arrangement insights
        f.write("    /*\n")
        f.write("     Session View Workflow Insights:\n\n")
        
        seen_concepts = set()
        for page, text in session_arr[:20]:  # Limit to first 20 relevant pages
            lines = text.split('\n')
            for line in lines:
                if any(kw in line.lower() for kw in ['session', 'clip', 'scene', 'launch']):
                    clean = line.strip()
                    if clean and len(clean) > 20 and clean not in seen_concepts:
                        seen_concepts.add(clean)
                        f.write(f"     - [p.{page}] {clean[:120]}\n")
                        if len(seen_concepts) >= 15:
                            break
            if len(seen_concepts) >= 15:
                break
        
        f.write("    */\n}\n\n")
        
        # Warping and time-stretching
        f.write("""//==============================================================================
/** WARPING AND TIME-STRETCHING ALGORITHMS
    
    Critical for DAW Integration:
    - Real-time time-stretching without pitch shift
    - Tempo synchronization across all tracks
    - Transient detection and preservation
    - Multiple warping algorithms for different content types
    
    Implementation Patterns:
*/
namespace WarpingTimeStretch {
    
    enum WarpMode {
        Beats,          // Best for drums and rhythmic material
        Tones,          // Best for monophonic/melodic material
        Texture,        // Best for pads, atmospheres
        RePitch,        // Classic tape-style speed change
        Complex,        // High-quality polyphonic (CPU intensive)
        ComplexPro      // Formant-preserving (most CPU intensive)
    };
    
    struct WarpMarker {
        double samplePosition;
        double beatPosition;
        bool isManual;
    };
    
    struct TimeStretchParams {
        WarpMode mode;
        double sourceTempo;
        double targetTempo;
        double transientPreservation;  // 0.0 - 1.0
        double transientLoopMode;      // For Beats mode
        double granularResolution;     // For Complex modes
        double formantShift;           // For ComplexPro
        double fluxAmount;             // Texture mode parameter
    };
    
    // VST Implementation: Tempo-sync capabilities
    class TempoSyncEngine {
    public:
        void setHostTempo(double bpm);
        void setWarpMode(WarpMode mode);
        void addWarpMarker(double samplePos, double beatPos);
        void autoDetectBeats(const float* audioData, int numSamples);
        double getSamplePositionForBeat(double beatTime);
    };
    
    // Algorithm details from manual:
""")
        
        f.write("    /*\n")
        f.write("     Warping Algorithm Insights:\n\n")
        
        seen_warp = set()
        for page, text in warp[:25]:
            lines = text.split('\n')
            for line in lines:
                if any(kw in line.lower() for kw in ['warp', 'stretch', 'tempo', 'beat', 'algorithm']):
                    clean = line.strip()
                    if clean and len(clean) > 25 and clean not in seen_warp:
                        seen_warp.add(clean)
                        f.write(f"     - [p.{page}] {clean[:120]}\n")
                        if len(seen_warp) >= 20:
                            break
            if len(seen_warp) >= 20:
                break
        
        f.write("    */\n}\n\n")
        
        # Max for Live
        f.write("""//==============================================================================
/** MAX FOR LIVE INTEGRATION ARCHITECTURE
    
    Extensibility Model:
    - Custom device creation framework
    - Real-time parameter modulation
    - Visual programming for audio/MIDI processing
    - Integration with Live's audio engine
    
    VST Development Insights:
*/
namespace MaxForLive {
    
    enum DeviceType {
        MidiEffect,
        AudioEffect,
        Instrument,
        VideoEffect
    };
    
    struct DeviceParameter {
        std::string name;
        float minValue;
        float maxValue;
        float defaultValue;
        bool automatable;
        bool modulated;
        std::string unit;
    };
    
    // Max for Live device structure insights
    class M4LIntegrationPattern {
    public:
        // Parameter exposure
        void exposeParameter(const std::string& name, float min, float max);
        
        // Modulation handling
        void registerModulationSource(int paramId);
        void handleModulationData(int paramId, float value);
        
        // Real-time audio/MIDI callbacks
        virtual void processAudio(float** inputs, float** outputs, int numSamples) = 0;
        virtual void processMidi(const uint8_t* data, int length) = 0;
    };
    
    // Architecture insights from manual:
""")
        
        f.write("    /*\n")
        f.write("     Max for Live Architecture Insights:\n\n")
        
        seen_m4l = set()
        for page, text in m4l[:15]:
            lines = text.split('\n')
            for line in lines:
                if any(kw in line.lower() for kw in ['max', 'device', 'parameter', 'modulation']):
                    clean = line.strip()
                    if clean and len(clean) > 20 and clean not in seen_m4l:
                        seen_m4l.add(clean)
                        f.write(f"     - [p.{page}] {clean[:120]}\n")
                        if len(seen_m4l) >= 12:
                            break
            if len(seen_m4l) >= 12:
                break
        
        f.write("    */\n}\n\n")
        
        # MIDI Mapping and Automation
        f.write("""//==============================================================================
/** MIDI MAPPING AND AUTOMATION SYSTEM
    
    Host Integration Requirements:
    - Parameter automation with breakpoint editing
    - MIDI CC to parameter mapping
    - Multi-parameter modulation from single source
    - Automation recording and editing modes
    
    Implementation for VST Hosts:
*/
namespace MidiAutomation {
    
    enum AutomationMode {
        Off,
        Read,
        Write,
        Touch,
        Latch
    };
    
    struct AutomationLane {
        int parameterId;
        std::vector<std::pair<double, float>> breakpoints;
        bool isRecording;
        AutomationMode mode;
    };
    
    struct MidiMapping {
        int ccNumber;
        int channel;
        int parameterId;
        float minRange;
        float maxRange;
        bool relative;
        bool takeover;  // Value takeover mode
    };
    
    // VST Host Communication
    class AutomationManager {
    public:
        void beginAutomationGesture(int parameterId);
        void setParameterAutomated(int parameterId, float value);
        void endAutomationGesture(int parameterId);
        
        void mapMidiCC(int cc, int channel, int parameterId);
        void handleMidiCC(int cc, int channel, int value);
        
        void setAutomationMode(AutomationMode mode);
        void recordAutomation(int parameterId, double time, float value);
    };
    
    // Mapping insights from manual:
""")
        
        f.write("    /*\n")
        f.write("     MIDI Mapping & Automation Insights:\n\n")
        
        seen_midi = set()
        for page, text in midi_auto[:20]:
            lines = text.split('\n')
            for line in lines:
                if any(kw in line.lower() for kw in ['midi', 'automat', 'map', 'controller', 'parameter']):
                    clean = line.strip()
                    if clean and len(clean) > 25 and clean not in seen_midi:
                        seen_midi.add(clean)
                        f.write(f"     - [p.{page}] {clean[:120]}\n")
                        if len(seen_midi) >= 18:
                            break
            if len(seen_midi) >= 18:
                break
        
        f.write("    */\n}\n\n")
        
        # Racks and Macros
        f.write("""//==============================================================================
/** AUDIO/MIDI EFFECT RACKS AND MACRO CONTROLS
    
    Modular Architecture Concepts:
    - Parallel/serial effect chain processing
    - Macro controls for grouped parameters
    - Chain selection and key/velocity zones
    - Nested rack architectures
    
    VST Plugin Architecture Patterns:
*/
namespace RacksMacros {
    
    enum ChainMode {
        Serial,         // Sequential processing
        Parallel        // Parallel processing with mixing
    };
    
    struct EffectChain {
        std::string name;
        std::vector<void*> effects;  // Plugin instances
        float volume;
        float pan;
        bool muted;
        bool solo;
        
        // Key/velocity zones for Drum Racks
        int keyMin;
        int keyMax;
        int velMin;
        int velMax;
    };
    
    struct MacroControl {
        std::string name;
        float value;
        float minValue;
        float maxValue;
        
        // Mapped parameters
        struct Mapping {
            int effectIndex;
            int parameterIndex;
            float minRange;
            float maxRange;
            bool inverted;
        };
        std::vector<Mapping> mappings;
    };
    
    // Rack architecture implementation
    class EffectRackProcessor {
    public:
        void addChain(const EffectChain& chain);
        void setChainMode(ChainMode mode);
        void addMacroControl(const MacroControl& macro);
        
        void setMacroValue(int macroIndex, float value);
        void updateMappedParameters(int macroIndex);
        
        void processAudio(float** inputs, float** outputs, int numSamples);
        void routeToChains(float** buffers, int numChains);
        void mixFromChains(float** buffers, int numChains);
    };
    
    // Multi-layer design patterns
    class DrumRackArchitecture {
    public:
        void setPadChain(int padIndex, const EffectChain& chain);
        void setKeyZone(int padIndex, int minKey, int maxKey);
        void setVelocityZone(int padIndex, int minVel, int maxVel);
        
        int routeMidiNote(int note, int velocity);
        void processChainAudio(int chainIndex, float** io, int numSamples);
    };
    
    // Rack insights from manual:
""")
        
        f.write("    /*\n")
        f.write("     Rack & Macro Control Insights:\n\n")
        
        seen_racks = set()
        for page, text in racks[:20]:
            lines = text.split('\n')
            for line in lines:
                if any(kw in line.lower() for kw in ['rack', 'macro', 'chain', 'drum', 'effect']):
                    clean = line.strip()
                    if clean and len(clean) > 20 and clean not in seen_racks:
                        seen_racks.add(clean)
                        f.write(f"     - [p.{page}] {clean[:120]}\n")
                        if len(seen_racks) >= 18:
                            break
            if len(seen_racks) >= 18:
                break
        
        f.write("    */\n}\n\n")
        
        # Implementation patterns summary
        f.write("""//==============================================================================
/** VST PLUGIN INTEGRATION IMPLEMENTATION PATTERNS
    
    Based on Ableton Live 12 workflow analysis:
*/
namespace VSTIntegrationPatterns {
    
    // Pattern 1: Clip-like region management
    struct ClipBasedPlayback {
        // Support non-linear, loop-based playback regions
        // Implement launch quantization for rhythmic accuracy
        // Provide seamless loop transitions
        // Support follow actions for automatic progression
    };
    
    // Pattern 2: Tempo-sync and warping
    struct TempoAwareProcessing {
        // Always query host tempo and time signature
        // Implement warp markers for flexible timing
        // Provide multiple time-stretch algorithms
        // Support beat-synchronous parameter modulation
    };
    
    // Pattern 3: Modular parameter architecture
    struct MacroLikeParameterGrouping {
        // Group related parameters under macro controls
        // Support one-to-many parameter mapping
        // Implement parameter range scaling
        // Enable nested grouping for complex effects
    };
    
    // Pattern 4: Real-time automation
    struct AutomationIntegration {
        // Implement gesture-based automation recording
        // Support multiple automation modes (read/write/touch)
        // Handle MIDI CC mapping flexibly
        // Provide smooth parameter interpolation
    };
    
    // Pattern 5: Modular effect chain architecture
    struct RackLikeArchitecture {
        // Support serial and parallel processing chains
        // Implement chain selection (key/velocity zones)
        // Allow nested rack structures
        // Provide per-chain volume/pan/mute/solo
    };
}

//==============================================================================
/** PRACTICAL IMPLEMENTATION CHECKLIST
    
    For VST plugins targeting Ableton Live compatibility:
    
    1. Tempo Synchronization:
       - Always read host tempo and time signature
       - Support fractional tempo values (e.g., 120.5 BPM)
       - Handle tempo changes smoothly during playback
    
    2. Parameter Automation:
       - Implement proper automation gesture begin/end
       - Support sample-accurate parameter changes
       - Handle parameter smoothing internally
    
    3. MIDI Handling:
       - Support MIDI learn for all automatable parameters
       - Handle MIDI CC with proper value scaling
       - Implement note-on/off for triggered effects
    
    4. Preset Management:
       - Use standard VST preset formats
       - Support Live's macro control mapping
       - Implement proper state serialization
    
    5. CPU Optimization:
       - Implement efficient buffer processing
       - Support variable buffer sizes
       - Profile and optimize for real-time constraints
    
    6. UI Considerations:
       - Design for both windowed and embedded modes
       - Support high-DPI displays
       - Implement resizable interfaces when possible
       - Ensure consistent visual feedback
*/

} // namespace AbletonLive12
""")
    
    print("[OK] Header file generated successfully")


if __name__ == "__main__":
    pdf_path = "live12-manual-en.pdf"
    output_path = "ableton_live12_workflow_vst_patterns.h"
    
    extract_live12_knowledge(pdf_path, output_path)
