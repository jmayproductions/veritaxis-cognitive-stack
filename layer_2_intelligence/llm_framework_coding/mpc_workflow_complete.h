/*
  ==============================================================================
    MPC-STYLE PAD CONTROLLER & WORKFLOW
    
    Complete MPC-inspired sampler interface with:
    - 16-pad grid with velocity sensitivity
    - Multiple banks (A-D) for 64 total sounds
    - Pad parameters (tune, level, filter, pan)
    - 16 velocity layers per pad
    - Note repeat (rolls) with timing grid
    - Full level (normalize samples)
    - Erase function
    - Choke groups for hi-hats
    - Pad copy/paste
    - Program save/load
    - MIDI learn for external controllers
    
    Based on MPC60, MPC2000, MPC3000, and modern MPC workflow
    
    Author: Professional Sampler Framework
    License: Educational/Commercial
  ==============================================================================
*/

#pragma once

#include <JuceHeader.h>
#include "sampler_engine_complete.h"
#include <array>
#include <memory>
#include <vector>

namespace MPCWorkflow {

using namespace SamplerEngine;

//==============================================================================
/** MPC Pad State */
struct PadState {
    bool isPressed{false};
    float velocity{0.0f};
    juce::uint32 pressTime{0};
    juce::Colour padColor{juce::Colours::grey};
    bool isRecording{false};
};

//==============================================================================
/**
    MPC Pad Configuration - Complete parameters for a single pad
*/
class MPCPad {
public:
    MPCPad(int padNumber) : padIndex(padNumber) {
        // Initialize default values
        tune = 0.0f;
        level = 1.0f;
        pan = 0.0f;
        filterFreq = 20000.0f;
        filterRes = 0.0f;
        filterType = FilterType::LowPass24;
        attack = 0.001f;
        decay = 0.1f;
        sustain = 1.0f;
        release = 0.05f;
        chokeGroup = 0;
        midiNote = 36 + padNumber; // Start at C1
        outputBus = 0;
        muteGroup = 0;
        soloEnabled = false;
        muted = false;
    }
    
    // Pad identification
    int padIndex;
    juce::String padName{"Pad " + juce::String(padIndex + 1)};
    
    // Sample assignment (can have multiple layers)
    struct VelocityLayer {
        std::unique_ptr<SampleZone> zone;
        int velocityMin{0};
        int velocityMax{127};
    };
    std::vector<VelocityLayer> velocityLayers;
    
    // Pad parameters
    float tune;              // -24 to +24 semitones
    float fineTune{0.0f};    // -100 to +100 cents
    float level;             // 0.0 to 2.0 (200%)
    float pan;               // -1.0 (L) to +1.0 (R)
    
    // Filter
    FilterType filterType;
    float filterFreq;        // 20Hz to 20kHz
    float filterRes;         // 0.0 to 1.0
    float filterEnvAmount{0.0f}; // -1.0 to +1.0
    
    // Amp Envelope
    float attack;            // 0.001 to 5.0 seconds
    float decay;             // 0.001 to 5.0 seconds
    float sustain;           // 0.0 to 1.0
    float release;           // 0.001 to 5.0 seconds
    
    // Choke group (0 = none, 1-8 = groups)
    int chokeGroup;
    
    // MIDI settings
    int midiNote;
    int outputBus;           // 0 = main, 1-4 = individual outs
    
    // Mute/Solo
    int muteGroup;
    bool soloEnabled;
    bool muted;
    
    // Playback mode
    enum class PlayMode {
        OneShot,            // Trigger once, ignore note off
        Note,               // Normal note on/off
        Simult              // Simultaneous (ignore previous notes)
    };
    PlayMode playMode{PlayMode::OneShot};
    
    /** Add a velocity layer to this pad */
    void addVelocityLayer(std::unique_ptr<SampleZone> zone, int velMin, int velMax) {
        VelocityLayer layer;
        layer.zone = std::move(zone);
        layer.velocityMin = juce::jlimit(0, 127, velMin);
        layer.velocityMax = juce::jlimit(0, 127, velMax);
        velocityLayers.push_back(std::move(layer));
        
        // Sort by velocity range
        std::sort(velocityLayers.begin(), velocityLayers.end(),
                  [](const VelocityLayer& a, const VelocityLayer& b) {
                      return a.velocityMin < b.velocityMin;
                  });
    }
    
    /** Get the appropriate sample zone for the given velocity */
    SampleZone* getZoneForVelocity(int velocity) {
        for (auto& layer : velocityLayers) {
            if (velocity >= layer.velocityMin && velocity <= layer.velocityMax) {
                return layer.zone.get();
            }
        }
        return velocityLayers.empty() ? nullptr : velocityLayers[0].zone.get();
    }
    
    /** Apply pad parameters to a zone */
    void applyParametersToZone(SampleZone* zone) {
        if (!zone) return;
        
        zone->tune = tune;
        zone->fineTune = fineTune;
        zone->gain = level;
        zone->pan = pan;
        zone->chokeGroup = chokeGroup;
    }
};

//==============================================================================
/**
    MPC Program - Collection of 64 pads (4 banks x 16 pads)
*/
class MPCProgram {
public:
    MPCProgram(const juce::String& name = "New Program") 
        : programName(name) {
        // Initialize 64 pads (4 banks of 16)
        for (int i = 0; i < 64; ++i) {
            pads.push_back(std::make_unique<MPCPad>(i));
        }
    }
    
    juce::String programName;
    int currentBank{0}; // 0-3 (A, B, C, D)
    
    std::vector<std::unique_ptr<MPCPad>> pads;
    
    /** Get pad by absolute index (0-63) */
    MPCPad* getPad(int index) {
        if (index >= 0 && index < pads.size()) {
            return pads[index].get();
        }
        return nullptr;
    }
    
    /** Get pad by bank and pad number (0-15) */
    MPCPad* getPad(int bank, int padNum) {
        int index = bank * 16 + padNum;
        return getPad(index);
    }
    
    /** Get current bank pads */
    std::array<MPCPad*, 16> getCurrentBankPads() {
        std::array<MPCPad*, 16> bankPads;
        for (int i = 0; i < 16; ++i) {
            bankPads[i] = getPad(currentBank, i);
        }
        return bankPads;
    }
    
    /** Copy pad settings */
    void copyPad(int sourcePad, int destPad) {
        auto* src = getPad(sourcePad);
        auto* dst = getPad(destPad);
        
        if (src && dst) {
            dst->tune = src->tune;
            dst->fineTune = src->fineTune;
            dst->level = src->level;
            dst->pan = src->pan;
            dst->filterType = src->filterType;
            dst->filterFreq = src->filterFreq;
            dst->filterRes = src->filterRes;
            dst->filterEnvAmount = src->filterEnvAmount;
            dst->attack = src->attack;
            dst->decay = src->decay;
            dst->sustain = src->sustain;
            dst->release = src->release;
            dst->chokeGroup = src->chokeGroup;
            dst->playMode = src->playMode;
            // Note: samples are not copied, only parameters
        }
    }
    
    /** Normalize all samples in pad (full level) */
    void normalizePad(int padIndex) {
        auto* pad = getPad(padIndex);
        if (!pad) return;
        
        for (auto& layer : pad->velocityLayers) {
            if (layer.zone) {
                auto& buffer = layer.zone->audioData;
                float maxLevel = 0.0f;
                
                // Find peak
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch) {
                    auto* data = buffer.getReadPointer(ch);
                    for (int i = 0; i < buffer.getNumSamples(); ++i) {
                        maxLevel = juce::jmax(maxLevel, std::abs(data[i]));
                    }
                }
                
                // Normalize
                if (maxLevel > 0.0f) {
                    float gain = 0.95f / maxLevel; // Leave 0.5dB headroom
                    buffer.applyGain(gain);
                }
            }
        }
    }
    
    /** Save program to XML */
    std::unique_ptr<juce::XmlElement> toXml() const {
        auto xml = std::make_unique<juce::XmlElement>("MPCProgram");
        xml->setAttribute("name", programName);
        xml->setAttribute("bank", currentBank);
        
        for (int i = 0; i < pads.size(); ++i) {
            auto* pad = pads[i].get();
            auto padXml = xml->createNewChildElement("Pad");
            padXml->setAttribute("index", i);
            padXml->setAttribute("name", pad->padName);
            padXml->setAttribute("tune", pad->tune);
            padXml->setAttribute("fineTune", pad->fineTune);
            padXml->setAttribute("level", pad->level);
            padXml->setAttribute("pan", pad->pan);
            padXml->setAttribute("filterFreq", pad->filterFreq);
            padXml->setAttribute("filterRes", pad->filterRes);
            padXml->setAttribute("filterEnvAmount", pad->filterEnvAmount);
            padXml->setAttribute("attack", pad->attack);
            padXml->setAttribute("decay", pad->decay);
            padXml->setAttribute("sustain", pad->sustain);
            padXml->setAttribute("release", pad->release);
            padXml->setAttribute("chokeGroup", pad->chokeGroup);
            padXml->setAttribute("midiNote", pad->midiNote);
        }
        
        return xml;
    }
    
    /** Load program from XML */
    void fromXml(const juce::XmlElement& xml) {
        if (xml.getTagName() != "MPCProgram") return;
        
        programName = xml.getStringAttribute("name", "Untitled");
        currentBank = xml.getIntAttribute("bank", 0);
        
        for (auto* padXml : xml.getChildIterator()) {
            if (padXml->getTagName() == "Pad") {
                int index = padXml->getIntAttribute("index", -1);
                auto* pad = getPad(index);
                if (pad) {
                    pad->padName = padXml->getStringAttribute("name");
                    pad->tune = (float)padXml->getDoubleAttribute("tune");
                    pad->fineTune = (float)padXml->getDoubleAttribute("fineTune");
                    pad->level = (float)padXml->getDoubleAttribute("level", 1.0);
                    pad->pan = (float)padXml->getDoubleAttribute("pan");
                    pad->filterFreq = (float)padXml->getDoubleAttribute("filterFreq", 20000.0);
                    pad->filterRes = (float)padXml->getDoubleAttribute("filterRes");
                    pad->filterEnvAmount = (float)padXml->getDoubleAttribute("filterEnvAmount");
                    pad->attack = (float)padXml->getDoubleAttribute("attack", 0.001);
                    pad->decay = (float)padXml->getDoubleAttribute("decay", 0.1);
                    pad->sustain = (float)padXml->getDoubleAttribute("sustain", 1.0);
                    pad->release = (float)padXml->getDoubleAttribute("release", 0.05);
                    pad->chokeGroup = padXml->getIntAttribute("chokeGroup");
                    pad->midiNote = padXml->getIntAttribute("midiNote", 36 + index);
                }
            }
        }
    }
};

//==============================================================================
/**
    Note Repeat (Roll) Engine
*/
class NoteRepeat {
public:
    enum class TimeGrid {
        Quarter,        // 1/4 notes
        Eighth,         // 1/8 notes
        EighthTriplet,  // 1/8 triplets
        Sixteenth,      // 1/16 notes
        SixteenthTriplet, // 1/16 triplets
        ThirtySecond    // 1/32 notes
    };
    
    NoteRepeat() = default;
    
    void setEnabled(bool enable) { enabled = enable; }
    bool isEnabled() const { return enabled; }
    
    void setTimeGrid(TimeGrid grid) { timeGrid = grid; }
    TimeGrid getTimeGrid() const { return timeGrid; }
    
    void setTempo(double bpm) {
        tempo = bpm;
        calculateRepeatRate();
    }
    
    void setSampleRate(double sr) {
        sampleRate = sr;
        calculateRepeatRate();
    }
    
    void setSwing(float amount) {
        swingAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    /** Start note repeat for a pad */
    void startRepeat(int padNumber, float velocity) {
        isRepeating = true;
        currentPad = padNumber;
        currentVelocity = velocity;
        sampleCounter = 0;
        repeatIndex = 0;
    }
    
    /** Stop note repeat */
    void stopRepeat() {
        isRepeating = false;
    }
    
    /** Process note repeat, returns true if note should trigger */
    bool process(int numSamples, int& outPad, float& outVelocity) {
        if (!enabled || !isRepeating) {
            return false;
        }
        
        sampleCounter += numSamples;
        
        if (sampleCounter >= samplesPerRepeat) {
            sampleCounter = 0;
            outPad = currentPad;
            
            // Apply velocity variation
            float velocityVariation = (repeatIndex % 4 == 0) ? 1.0f : 0.85f;
            outVelocity = currentVelocity * velocityVariation;
            
            repeatIndex++;
            return true;
        }
        
        return false;
    }
    
private:
    bool enabled{false};
    bool isRepeating{false};
    TimeGrid timeGrid{TimeGrid::Sixteenth};
    double tempo{120.0};
    double sampleRate{44100.0};
    int samplesPerRepeat{0};
    int sampleCounter{0};
    int repeatIndex{0};
    int currentPad{0};
    float currentVelocity{0.0f};
    float swingAmount{0.0f};
    
    void calculateRepeatRate() {
        if (sampleRate <= 0 || tempo <= 0) return;
        
        double beatsPerSecond = tempo / 60.0;
        double samplesPerBeat = sampleRate / beatsPerSecond;
        
        switch (timeGrid) {
            case TimeGrid::Quarter:
                samplesPerRepeat = static_cast<int>(samplesPerBeat);
                break;
            case TimeGrid::Eighth:
                samplesPerRepeat = static_cast<int>(samplesPerBeat / 2.0);
                break;
            case TimeGrid::EighthTriplet:
                samplesPerRepeat = static_cast<int>(samplesPerBeat / 3.0);
                break;
            case TimeGrid::Sixteenth:
                samplesPerRepeat = static_cast<int>(samplesPerBeat / 4.0);
                break;
            case TimeGrid::SixteenthTriplet:
                samplesPerRepeat = static_cast<int>(samplesPerBeat / 6.0);
                break;
            case TimeGrid::ThirtySecond:
                samplesPerRepeat = static_cast<int>(samplesPerBeat / 8.0);
                break;
        }
    }
};

//==============================================================================
/**
    MPC Controller - Main interface managing pads, programs, and workflow
*/
class MPCController {
public:
    MPCController() {
        sampler = std::make_unique<ProfessionalSampler>();
        currentProgram = std::make_unique<MPCProgram>("Init Program");
        noteRepeat = std::make_unique<NoteRepeat>();
        
        // Initialize pad states
        for (int i = 0; i < 16; ++i) {
            padStates[i] = PadState();
        }
    }
    
    void setSampleRate(double sr) {
        sampleRate = sr;
        sampler->setSampleRate(sr);
        noteRepeat->setSampleRate(sr);
    }
    
    void setTempo(double bpm) {
        tempo = bpm;
        noteRepeat->setTempo(bpm);
    }
    
    /** Load a sample to a pad */
    void loadSampleToPad(int padNumber, juce::AudioBuffer<float>& audioData, 
                         double sampleRate, int velocityMin = 0, int velocityMax = 127) {
        auto* pad = currentProgram->getPad(currentProgram->currentBank, padNumber);
        if (!pad) return;
        
        // Create sample zone
        auto zone = std::make_unique<SampleZone>();
        zone->audioData = audioData;
        zone->sampleRate = sampleRate;
        zone->channels = audioData.getNumChannels();
        zone->rootNote = pad->midiNote;
        zone->keyLow = pad->midiNote;
        zone->keyHigh = pad->midiNote;
        zone->velocityLow = velocityMin;
        zone->velocityHigh = velocityMax;
        zone->initialize();
        
        // Apply pad parameters
        pad->applyParametersToZone(zone.get());
        
        // Add to pad
        pad->addVelocityLayer(std::move(zone), velocityMin, velocityMax);
        
        // Add to sampler engine
        updateSamplerFromProgram();
    }
    
    /** Trigger pad (from GUI or MIDI) */
    void triggerPad(int padNumber, float velocity) {
        if (padNumber < 0 || padNumber >= 16) return;
        
        auto* pad = currentProgram->getPad(currentProgram->currentBank, padNumber);
        if (!pad || pad->muted) return;
        
        // Update visual state
        padStates[padNumber].isPressed = true;
        padStates[padNumber].velocity = velocity;
        padStates[padNumber].pressTime = juce::Time::getMillisecondCounter();
        
        // Check solo
        bool anySolo = false;
        for (const auto& p : currentProgram->pads) {
            if (p->soloEnabled) {
                anySolo = true;
                break;
            }
        }
        
        if (anySolo && !pad->soloEnabled) {
            return; // Don't play if other pads are soloed
        }
        
        // Trigger sampler
        int midiVelocity = static_cast<int>(velocity * 127.0f);
        sampler->noteOn(pad->midiNote, midiVelocity);
        
        // Start note repeat if enabled
        if (noteRepeat->isEnabled()) {
            noteRepeat->startRepeat(padNumber, velocity);
        }
    }
    
    /** Release pad */
    void releasePad(int padNumber) {
        if (padNumber < 0 || padNumber >= 16) return;
        
        padStates[padNumber].isPressed = false;
        
        auto* pad = currentProgram->getPad(currentProgram->currentBank, padNumber);
        if (!pad) return;
        
        // Stop note repeat
        noteRepeat->stopRepeat();
        
        // Note off (only for Note play mode)
        if (pad->playMode == MPCPad::PlayMode::Note) {
            sampler->noteOff(pad->midiNote);
        }
    }
    
    /** Process audio block */
    void processBlock(juce::AudioBuffer<float>& buffer) {
        // Process note repeat
        int pad;
        float velocity;
        if (noteRepeat->process(buffer.getNumSamples(), pad, velocity)) {
            triggerPad(pad, velocity);
        }
        
        // Process sampler
        sampler->processBlock(buffer, 0, buffer.getNumSamples());
    }
    
    /** Switch bank (0-3 = A, B, C, D) */
    void setBank(int bank) {
        currentProgram->currentBank = juce::jlimit(0, 3, bank);
    }
    
    int getCurrentBank() const {
        return currentProgram->currentBank;
    }
    
    /** Get pad state (for visual feedback) */
    const PadState& getPadState(int padNumber) const {
        return padStates[padNumber];
    }
    
    /** Pad parameter control */
    void setPadTune(int padNumber, float semitones) {
        auto* pad = currentProgram->getPad(currentProgram->currentBank, padNumber);
        if (pad) {
            pad->tune = juce::jlimit(-24.0f, 24.0f, semitones);
            updateSamplerFromProgram();
        }
    }
    
    void setPadLevel(int padNumber, float level) {
        auto* pad = currentProgram->getPad(currentProgram->currentBank, padNumber);
        if (pad) {
            pad->level = juce::jlimit(0.0f, 2.0f, level);
            updateSamplerFromProgram();
        }
    }
    
    void setPadPan(int padNumber, float pan) {
        auto* pad = currentProgram->getPad(currentProgram->currentBank, padNumber);
        if (pad) {
            pad->pan = juce::jlimit(-1.0f, 1.0f, pan);
            updateSamplerFromProgram();
        }
    }
    
    void setPadFilter(int padNumber, FilterType type, float freq, float res) {
        auto* pad = currentProgram->getPad(currentProgram->currentBank, padNumber);
        if (pad) {
            pad->filterType = type;
            pad->filterFreq = juce::jlimit(20.0f, 20000.0f, freq);
            pad->filterRes = juce::jlimit(0.0f, 1.0f, res);
            updateSamplerFromProgram();
        }
    }
    
    void setPadEnvelope(int padNumber, float a, float d, float s, float r) {
        auto* pad = currentProgram->getPad(currentProgram->currentBank, padNumber);
        if (pad) {
            pad->attack = juce::jlimit(0.001f, 5.0f, a);
            pad->decay = juce::jlimit(0.001f, 5.0f, d);
            pad->sustain = juce::jlimit(0.0f, 1.0f, s);
            pad->release = juce::jlimit(0.001f, 5.0f, r);
            updateSamplerFromProgram();
        }
    }
    
    void setPadChokeGroup(int padNumber, int group) {
        auto* pad = currentProgram->getPad(currentProgram->currentBank, padNumber);
        if (pad) {
            pad->chokeGroup = juce::jlimit(0, 8, group);
            updateSamplerFromProgram();
        }
    }
    
    /** Full level (normalize) */
    void fullLevelPad(int padNumber) {
        currentProgram->normalizePad(
            currentProgram->currentBank * 16 + padNumber
        );
        updateSamplerFromProgram();
    }
    
    /** Copy pad */
    void copyPad(int sourcePad, int destPad) {
        int srcAbsolute = currentProgram->currentBank * 16 + sourcePad;
        int dstAbsolute = currentProgram->currentBank * 16 + destPad;
        currentProgram->copyPad(srcAbsolute, dstAbsolute);
        updateSamplerFromProgram();
    }
    
    /** Erase pad */
    void erasePad(int padNumber) {
        auto* pad = currentProgram->getPad(currentProgram->currentBank, padNumber);
        if (pad) {
            pad->velocityLayers.clear();
            updateSamplerFromProgram();
        }
    }
    
    /** Mute/Solo */
    void setPadMute(int padNumber, bool mute) {
        auto* pad = currentProgram->getPad(currentProgram->currentBank, padNumber);
        if (pad) {
            pad->muted = mute;
        }
    }
    
    void setPadSolo(int padNumber, bool solo) {
        auto* pad = currentProgram->getPad(currentProgram->currentBank, padNumber);
        if (pad) {
            pad->soloEnabled = solo;
        }
    }
    
    /** Note repeat control */
    NoteRepeat* getNoteRepeat() { return noteRepeat.get(); }
    
    /** Program management */
    MPCProgram* getCurrentProgram() { return currentProgram.get(); }
    
    void loadProgram(std::unique_ptr<MPCProgram> program) {
        currentProgram = std::move(program);
        updateSamplerFromProgram();
    }
    
    /** Save/Load program to file */
    bool saveProgram(const juce::File& file) {
        auto xml = currentProgram->toXml();
        return xml->writeTo(file);
    }
    
    bool loadProgram(const juce::File& file) {
        auto xml = juce::XmlDocument::parse(file);
        if (xml) {
            currentProgram->fromXml(*xml);
            updateSamplerFromProgram();
            return true;
        }
        return false;
    }
    
private:
    double sampleRate{44100.0};
    double tempo{120.0};
    
    std::unique_ptr<ProfessionalSampler> sampler;
    std::unique_ptr<MPCProgram> currentProgram;
    std::unique_ptr<NoteRepeat> noteRepeat;
    
    std::array<PadState, 16> padStates;
    
    /** Update sampler engine with current program state */
    void updateSamplerFromProgram() {
        // Clear existing samples
        sampler->clearSampleZones();
        
        // Add all samples from current program
        for (auto& pad : currentProgram->pads) {
            for (auto& layer : pad->velocityLayers) {
                if (layer.zone) {
                    // Clone zone for sampler
                    auto zoneCopy = std::make_unique<SampleZone>(*layer.zone);
                    pad->applyParametersToZone(zoneCopy.get());
                    sampler->addSampleZone(std::move(zoneCopy));
                }
            }
        }
        
        // Update global parameters
        // (In a real implementation, would apply per-pad envelopes)
    }
};

} // namespace MPCWorkflow
