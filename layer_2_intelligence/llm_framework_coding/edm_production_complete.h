/*
    EDM Production Complete - Master Include File
    Based on Berklee Electronic Music Production Handbook
    
    This file includes all EDM production modules:
    - Bass Synthesis (Sub, Reese, FM, Wobble)
    - Lead Synthesis (Supersaw, Pluck, Trance, Acid)
    - Pad Synthesis (Ambient, String, Vocal Chop)
    - Percussion (Kick, Snare, Hi-Hat, Clap)
    - Arrangement (House, Techno, Dubstep, Trance)
    - Sidechain (Compression, Ducking, Pump)
    - Mixing (Multiband, Stereo, Mastering)
    
    Author: Generated from Berklee EDM Handbook
    License: MIT
    
    USAGE EXAMPLE:
    
    #include "edm_production_complete.h"
    
    using namespace BerkleeEDM;
    
    // Create bass synth
    BassSynthesisEngine bassEngine;
    bassEngine.prepare(44100.0, 512);
    bassEngine.setBassType(BassSynthesisEngine::BassType::WobbleBass);
    bassEngine.noteOn(36, 0.8f); // MIDI note C1, velocity 0.8
    
    // Create arrangement
    ArrangementManager arrangement;
    arrangement.loadArrangement(ArrangementManager::Genre::Dubstep140);
    
    // Create sidechain
    SidechainManager sidechain;
    int bassTarget = sidechain.addTarget("Bass", false);
    sidechain.triggerDucker(bassTarget); // Trigger on kick
    
    // Create mastering chain
    EDMMasteringChain master;
    master.prepare(44100.0, 512);
    
    // Process audio
    float left, right;
    bassEngine.getNextStereoSample(left, right);
    master.processStereo(left, right);
*/

#pragma once

// JUCE Framework
#include <JuceHeader.h>

// EDM Production Modules
#include "edm_bass_synthesis.h"
#include "edm_lead_synthesis.h"
#include "edm_pad_synthesis.h"
#include "edm_percussion.h"
#include "edm_arrangement.h"
#include "edm_sidechain.h"
#include "edm_mixing.h"

namespace BerkleeEDM {

//==============================================================================
/**
    Complete EDM Production System
    
    Integrates all modules into a unified production environment
    Based on Berklee College of Music EDM curriculum
*/
class EDMProductionSystem
{
public:
    EDMProductionSystem() = default;
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        this->sampleRate = sampleRate;
        this->samplesPerBlock = samplesPerBlock;
        
        // Prepare all synthesis engines
        bassEngine.prepare(sampleRate, samplesPerBlock);
        leadEngine.prepare(sampleRate, samplesPerBlock);
        padEngine.prepare(sampleRate, samplesPerBlock);
        percussionEngine.prepare(sampleRate, samplesPerBlock);
        
        // Prepare sidechain system
        sidechainManager.prepare(sampleRate, 2);
        bassTarget = sidechainManager.addTarget("Bass", false);
        leadTarget = sidechainManager.addTarget("Lead", false);
        padTarget = sidechainManager.addTarget("Pad", false);
        
        // Prepare mixing chain
        masteringChain.prepare(sampleRate, samplesPerBlock);
        
        // Load default arrangement
        arrangementManager.loadArrangement(ArrangementManager::Genre::HouseProgressive);
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages)
    {
        int numSamples = buffer.getNumSamples();
        buffer.clear();
        
        // Process MIDI
        for (const auto metadata : midiMessages)
        {
            auto message = metadata.getMessage();
            
            if (message.isNoteOn())
            {
                int note = message.getNoteNumber();
                float velocity = message.getVelocity() / 127.0f;
                
                // Route to appropriate engine based on note range
                if (note < 48)
                {
                    bassEngine.noteOn(note, velocity);
                    
                    // Trigger sidechain ducking
                    sidechainManager.triggerDucker(leadTarget);
                    sidechainManager.triggerDucker(padTarget);
                }
                else if (note >= 48 && note < 72)
                {
                    padEngine.noteOn(note, velocity);
                }
                else
                {
                    leadEngine.noteOn(note, velocity);
                }
            }
            else if (message.isNoteOff())
            {
                bassEngine.noteOff();
                leadEngine.noteOff();
                padEngine.noteOff();
            }
        }
        
        // Process audio
        float* leftChannel = buffer.getWritePointer(0);
        float* rightChannel = buffer.getWritePointer(1);
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Generate synthesis
            float bassL = 0.0f, bassR = 0.0f;
            float leadL = 0.0f, leadR = 0.0f;
            float padL = 0.0f, padR = 0.0f;
            
            bassL = bassR = bassEngine.getNextSample();
            leadEngine.getNextStereoSample(leadL, leadR);
            padEngine.getNextStereoSample(padL, padR);
            
            float percussion = percussionEngine.getNextSample();
            
            // Apply sidechain
            sidechainManager.processSample(bassTarget, bassL, percussion);
            sidechainManager.processSample(bassTarget, bassR, percussion);
            sidechainManager.processSample(leadTarget, leadL, percussion);
            sidechainManager.processSample(leadTarget, leadR, percussion);
            sidechainManager.processSample(padTarget, padL, percussion);
            sidechainManager.processSample(padTarget, padR, percussion);
            
            // Mix
            float mixL = bassL * 0.6f + leadL * 0.5f + padL * 0.4f + percussion * 0.8f;
            float mixR = bassR * 0.6f + leadR * 0.5f + padR * 0.4f + percussion * 0.8f;
            
            // Master
            masteringChain.processStereo(mixL, mixR);
            
            // Output
            leftChannel[sample] = mixL;
            rightChannel[sample] = mixR;
        }
    }
    
    // Access to individual components
    BassSynthesisEngine& getBassEngine() { return bassEngine; }
    LeadSynthesisEngine& getLeadEngine() { return leadEngine; }
    PadSynthesisEngine& getPadEngine() { return padEngine; }
    PercussionEngine& getPercussionEngine() { return percussionEngine; }
    ArrangementManager& getArrangementManager() { return arrangementManager; }
    SidechainManager& getSidechainManager() { return sidechainManager; }
    EDMMasteringChain& getMasteringChain() { return masteringChain; }
    
private:
    // Synthesis Engines
    BassSynthesisEngine bassEngine;
    LeadSynthesisEngine leadEngine;
    PadSynthesisEngine padEngine;
    PercussionEngine percussionEngine;
    
    // Production Tools
    ArrangementManager arrangementManager;
    SidechainManager sidechainManager;
    EDMMasteringChain masteringChain;
    
    // Sidechain targets
    int bassTarget = 0;
    int leadTarget = 0;
    int padTarget = 0;
    
    double sampleRate = 44100.0;
    int samplesPerBlock = 512;
};

//==============================================================================
/**
    Production Presets - Factory presets for common EDM sounds
*/
namespace Presets
{
    // Bass presets
    inline void setupClassicReeseBass(ReeseBassGenerator& reese)
    {
        reese.setDetune(12.0f);
        reese.setFilterCutoff(800.0f);
        reese.setFilterResonance(1.2f);
        reese.setChorusAmount(0.7f);
    }
    
    inline void setupDubstepWobble(WobbleBassGenerator& wobble)
    {
        wobble.setLFORate(4.0f);
        wobble.setLFOWaveform(WobbleBassGenerator::LFOWaveform::Sine);
        wobble.setFilterMin(300.0f);
        wobble.setFilterMax(3000.0f);
        wobble.setResonance(4.0f);
        wobble.setDistortion(0.6f);
    }
    
    // Lead presets
    inline void setupTranceLeadSaw(SupersawLeadGenerator& supersaw)
    {
        supersaw.setDetuneAmount(15.0f);
        supersaw.setUnisonSpread(0.9f);
        supersaw.setFilterCutoff(8000.0f);
        supersaw.setFilterEnvAmount(5000.0f);
    }
    
    inline void setupAcidLead(AcidLeadGenerator& acid)
    {
        acid.setCutoff(1200.0f);
        acid.setResonance(6.0f);
        acid.setEnvMod(8000.0f);
        acid.setDecay(0.4f);
        acid.setDistortion(0.7f);
    }
    
    // Pad presets
    inline void setupLushAmbientPad(AmbientPadGenerator& ambient)
    {
        ambient.setDetuneAmount(0.03f);
        ambient.setFilterCutoff(4000.0f);
        ambient.setBrightness(0.6f);
        ambient.setReverbAmount(0.8f);
        ambient.setLFODepth(0.4f);
    }
    
    inline void setupVocalChopPad(VocalChopPadGenerator& vocal)
    {
        vocal.setVowelMorphRate(0.3f);
        vocal.setVowelMorphDepth(1.0f);
        vocal.setFormantShift(0.0f);
        vocal.setResonance(10.0f);
    }
    
    // Drum presets
    inline void setup808Kick(KickDrumSynthesizer& kick)
    {
        kick.setBodyFrequency(45.0f);
        kick.setPitchEnvAmount(18.0f);
        kick.setDecayTime(0.6f);
        kick.setClickAmount(0.2f);
        kick.setDistortion(0.1f);
    }
    
    inline void setup909Snare(SnareDrumSynthesizer& snare)
    {
        snare.setToneFrequency(200.0f);
        snare.setToneDecay(0.12f);
        snare.setNoiseDecay(0.15f);
        snare.setNoiseFilterFrequency(4000.0f);
        snare.setToneNoiseBalance(0.55f);
        snare.setSnap(0.7f);
    }
}

} // namespace BerkleeEDM

/*
    BERKLEE EDM PRODUCTION TECHNIQUES SUMMARY
    =========================================
    
    1. BASS SYNTHESIS
       - Sub Bass: Pure sine at 40-60Hz for club systems
       - Reese Bass: Dual detuned saws (10-20 cents) with chorus
       - FM Bass: Carrier + modulator (2:1 ratio typical) with feedback
       - Wobble Bass: LFO to filter (2-8Hz) with high resonance (Q=3-8)
    
    2. LEAD SYNTHESIS
       - Supersaw: 7-9 detuned saws (10-20 cents) with stereo spread
       - Pluck: Karplus-Strong + resonant filter, fast decay
       - Trance Lead: Saw stack with long filter sweep, portamento
       - Acid: Single saw, 24dB filter, accent/slide, high resonance
    
    3. PAD SYNTHESIS
       - Ambient: 12+ voices, slow attack (2-3s), heavy reverb
       - String: Saw+pulse mix, ensemble chorus, medium attack (0.8s)
       - Vocal Chop: Formant filters, vowel morphing (A-E-I-O-U)
    
    4. PERCUSSION
       - Kick: Pitch envelope (12-24 semitones), body tone + click
       - Snare: Dual tone (200Hz, 300Hz) + filtered noise (3kHz)
       - Hi-Hat: 6 inharmonic oscillators, high-pass 7kHz+
       - Clap: Multiple noise bursts (7 layers), bandpass 1.2-2.8kHz
    
    5. ARRANGEMENT STRUCTURES
       - House: Intro(16) -> Verse(32) -> Build(16) -> Drop(32) -> Break(16) -> Drop(32) -> Outro(16)
       - Techno: Long sections (32-64 bars), minimal changes, hypnotic
       - Dubstep: Short sections (8-16 bars), heavy drops, half-time drums
       - Trance: Long buildups (32 bars), euphoric drops, 138 BPM
    
    6. SIDECHAIN TECHNIQUES
       - Compression: Threshold -18dB, Ratio 4:1, Attack 1ms, Release 100ms
       - Ducking: Attack 5ms, Release 200ms, Amount 70%
       - Pump: Synced to beat grid, exponential curve
    
    7. MIXING FUNDAMENTALS
       - Multiband: Split at 250Hz and 4kHz
       - Stereo: Mono below 120Hz, width 1.5-2.0 above
       - Bus Compression: Ratio 2-3:1, slow attack/release for glue
       - Mastering: Multiband -> Saturation -> Stereo -> Limiter
       - Limiting: -0.3dB threshold, -0.1dB ceiling, 5ms look-ahead
    
    FREQUENCY RANGES (EDM specific)
    - Sub Bass: 20-60 Hz (mono, sine wave)
    - Bass: 60-250 Hz (mono below 120Hz)
    - Low Mids: 250-500 Hz (reduce mud)
    - Mids: 500-2kHz (body and presence)
    - High Mids: 2-6kHz (clarity and definition)
    - Highs: 6-12kHz (air and brilliance)
    - Air: 12-20kHz (stereo width)
    
    TYPICAL BPM RANGES
    - House: 120-130 BPM
    - Techno: 125-135 BPM
    - Dubstep: 140 BPM (70 BPM half-time feel)
    - Trance: 130-145 BPM (138 typical)
    - Drum & Bass: 160-180 BPM
    
    MIXING LEVELS (rough guide)
    - Kick: -6 to -3 dBFS
    - Bass: -12 to -9 dBFS
    - Snare: -12 to -9 dBFS
    - Hi-Hats: -18 to -15 dBFS
    - Leads: -9 to -6 dBFS
    - Pads: -15 to -12 dBFS
    - Master: -0.3 to -0.1 dBFS (with limiting)
*/
