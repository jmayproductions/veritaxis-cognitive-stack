#pragma once
#include <JuceHeader.h>
#include <vector>
#include <algorithm>
#include <random>
#include <cmath>

/*
 * MIDI Effects and Processing Complete Implementation
 * Production-ready MIDI processing techniques for JUCE
 * 
 * Sections:
 * 1. MIDI_TRANSFORMERS - Arpeggiators, note repeaters, chord generators, scale quantizers
 * 2. MIDI_MODULATION - CC generators, LFO to CC, velocity curves, humanization
 * 3. MIDI_TIMING - Groove quantization, swing, delay compensation, MIDI clock sync
 * 4. MIDI_UTILITIES - Note filtering, channel mapping, transposition, velocity processing
 */

namespace MIDIEffects {

// ============================================================================
// 1. MIDI TRANSFORMERS
// ============================================================================

/**
 * Arpeggiator - Creates arpeggiated patterns from held chords
 */
class Arpeggiator {
public:
    enum ArpMode {
        Up,
        Down,
        UpDown,
        DownUp,
        Random,
        AsPlayed,
        Chord
    };

    Arpeggiator() : mode(Up), rate(1.0/16.0), gateLength(0.8), 
                    octaveRange(1), currentStep(0), isPlaying(false) {}

    void setMode(ArpMode newMode) { mode = newMode; }
    void setRate(double noteLength) { rate = noteLength; } // 1/16 = 16th note
    void setGateLength(double length) { gateLength = juce::jlimit(0.01, 1.0, length); }
    void setOctaveRange(int octaves) { octaveRange = juce::jlimit(1, 4, octaves); }

    void addNote(int noteNumber, float velocity, int timestamp) {
        NoteInfo note;
        note.noteNumber = noteNumber;
        note.velocity = velocity;
        note.timestamp = timestamp;
        heldNotes.push_back(note);
        sortNotes();
        if (!isPlaying) {
            currentStep = 0;
            isPlaying = true;
        }
    }

    void removeNote(int noteNumber) {
        heldNotes.erase(
            std::remove_if(heldNotes.begin(), heldNotes.end(),
                [noteNumber](const NoteInfo& n) { return n.noteNumber == noteNumber; }),
            heldNotes.end()
        );
        if (heldNotes.empty()) {
            isPlaying = false;
            allNotesOff();
        }
    }

    void process(juce::MidiBuffer& buffer, double bpm, int numSamples, double sampleRate) {
        if (!isPlaying || heldNotes.empty()) return;

        double beatsPerSample = bpm / (60.0 * sampleRate);
        double stepLengthInBeats = rate;
        double stepLengthInSamples = stepLengthInBeats / beatsPerSample;

        int samplePosition = 0;
        while (samplePosition < numSamples) {
            double samplesUntilNextStep = stepLengthInSamples - stepCounter;
            
            if (samplesUntilNextStep <= (numSamples - samplePosition)) {
                // Trigger next arp note
                samplePosition += (int)samplesUntilNextStep;
                triggerArpNote(buffer, samplePosition);
                stepCounter = 0;
            } else {
                stepCounter += (numSamples - samplePosition);
                break;
            }
        }
    }

    void allNotesOff() {
        activeNotes.clear();
    }

private:
    struct NoteInfo {
        int noteNumber;
        float velocity;
        int timestamp;
    };

    ArpMode mode;
    double rate;
    double gateLength;
    int octaveRange;
    int currentStep;
    bool isPlaying;
    double stepCounter = 0.0;
    std::vector<NoteInfo> heldNotes;
    std::vector<int> activeNotes;
    std::default_random_engine randomEngine;

    void sortNotes() {
        if (mode == AsPlayed) {
            std::sort(heldNotes.begin(), heldNotes.end(),
                [](const NoteInfo& a, const NoteInfo& b) { return a.timestamp < b.timestamp; });
        } else {
            std::sort(heldNotes.begin(), heldNotes.end(),
                [](const NoteInfo& a, const NoteInfo& b) { return a.noteNumber < b.noteNumber; });
        }
    }

    int getNextNote() {
        if (heldNotes.empty()) return -1;

        int totalSteps = (int)heldNotes.size() * octaveRange;
        int stepIndex = currentStep % totalSteps;
        
        int noteIndex = 0;
        int octaveOffset = 0;

        switch (mode) {
            case Up:
                noteIndex = stepIndex % heldNotes.size();
                octaveOffset = stepIndex / heldNotes.size();
                break;
            case Down:
                noteIndex = (heldNotes.size() - 1) - (stepIndex % heldNotes.size());
                octaveOffset = stepIndex / heldNotes.size();
                break;
            case UpDown:
            case DownUp: {
                int cycleLength = (heldNotes.size() * 2 - 2) * octaveRange;
                int pos = stepIndex % cycleLength;
                if (pos < heldNotes.size()) {
                    noteIndex = (mode == UpDown) ? pos : (heldNotes.size() - 1 - pos);
                } else {
                    pos = pos - heldNotes.size() + 1;
                    noteIndex = (mode == UpDown) ? (heldNotes.size() - 1 - pos) : pos;
                }
                octaveOffset = stepIndex / cycleLength;
                break;
            }
            case Random: {
                std::uniform_int_distribution<int> noteDist(0, heldNotes.size() - 1);
                std::uniform_int_distribution<int> octaveDist(0, octaveRange - 1);
                noteIndex = noteDist(randomEngine);
                octaveOffset = octaveDist(randomEngine);
                break;
            }
            case AsPlayed:
                noteIndex = stepIndex % heldNotes.size();
                octaveOffset = stepIndex / heldNotes.size();
                break;
            case Chord:
                // Play all notes simultaneously
                return -2; // Special value for chord mode
        }

        currentStep++;
        return heldNotes[noteIndex].noteNumber + (octaveOffset * 12);
    }

    void triggerArpNote(juce::MidiBuffer& buffer, int samplePosition) {
        // Note off previous notes
        for (int note : activeNotes) {
            buffer.addEvent(juce::MidiMessage::noteOff(1, note), samplePosition);
        }
        activeNotes.clear();

        if (mode == Chord) {
            // Play all held notes
            for (const auto& note : heldNotes) {
                buffer.addEvent(juce::MidiMessage::noteOn(1, note.noteNumber, note.velocity), 
                              samplePosition);
                activeNotes.push_back(note.noteNumber);
            }
        } else {
            int nextNote = getNextNote();
            if (nextNote >= 0 && nextNote < 128) {
                float velocity = heldNotes[currentStep % heldNotes.size()].velocity;
                buffer.addEvent(juce::MidiMessage::noteOn(1, nextNote, velocity), samplePosition);
                activeNotes.push_back(nextNote);
            }
        }
    }
};

/**
 * Chord Generator - Generates chords from single notes
 */
class ChordGenerator {
public:
    enum ChordType {
        Major, Minor, Diminished, Augmented,
        Major7, Minor7, Dominant7, Diminished7,
        Sus2, Sus4, Add9, MajorAdd9
    };

    ChordGenerator() : chordType(Major), inversion(0), voicing(Close) {}

    void setChordType(ChordType type) { chordType = type; }
    void setInversion(int inv) { inversion = juce::jlimit(0, 3, inv); }

    std::vector<int> generateChord(int rootNote) {
        std::vector<int> intervals = getIntervals();
        std::vector<int> chord;
        
        for (int interval : intervals) {
            int note = rootNote + interval;
            if (note >= 0 && note < 128) {
                chord.push_back(note);
            }
        }

        // Apply inversion
        for (int i = 0; i < inversion && !chord.empty(); ++i) {
            int lowest = chord[0];
            chord.erase(chord.begin());
            chord.push_back(lowest + 12);
        }

        return chord;
    }

    void processNoteOn(juce::MidiBuffer& buffer, const juce::MidiMessage& msg, int samplePosition) {
        int rootNote = msg.getNoteNumber();
        float velocity = msg.getFloatVelocity();
        
        auto chord = generateChord(rootNote);
        for (int note : chord) {
            buffer.addEvent(juce::MidiMessage::noteOn(msg.getChannel(), note, velocity), 
                          samplePosition);
        }
        
        activeChords[rootNote] = chord;
    }

    void processNoteOff(juce::MidiBuffer& buffer, const juce::MidiMessage& msg, int samplePosition) {
        int rootNote = msg.getNoteNumber();
        
        auto it = activeChords.find(rootNote);
        if (it != activeChords.end()) {
            for (int note : it->second) {
                buffer.addEvent(juce::MidiMessage::noteOff(msg.getChannel(), note), 
                              samplePosition);
            }
            activeChords.erase(it);
        }
    }

private:
    enum Voicing { Close, Drop2, Drop3, Spread };
    
    ChordType chordType;
    int inversion;
    Voicing voicing;
    std::map<int, std::vector<int>> activeChords;

    std::vector<int> getIntervals() {
        switch (chordType) {
            case Major:       return {0, 4, 7};
            case Minor:       return {0, 3, 7};
            case Diminished:  return {0, 3, 6};
            case Augmented:   return {0, 4, 8};
            case Major7:      return {0, 4, 7, 11};
            case Minor7:      return {0, 3, 7, 10};
            case Dominant7:   return {0, 4, 7, 10};
            case Diminished7: return {0, 3, 6, 9};
            case Sus2:        return {0, 2, 7};
            case Sus4:        return {0, 5, 7};
            case Add9:        return {0, 4, 7, 14};
            case MajorAdd9:   return {0, 4, 7, 14};
            default:          return {0, 4, 7};
        }
    }
};

/**
 * Scale Quantizer - Quantizes notes to specific scales
 */
class ScaleQuantizer {
public:
    enum ScaleType {
        Major, NaturalMinor, HarmonicMinor, MelodicMinor,
        Dorian, Phrygian, Lydian, Mixolydian, Aeolian, Locrian,
        MajorPentatonic, MinorPentatonic, Blues,
        WholeTone, Diminished, Chromatic
    };

    ScaleQuantizer() : scaleType(Major), rootNote(60) {} // C4

    void setScale(ScaleType type) { scaleType = type; }
    void setRootNote(int root) { rootNote = root % 12; }

    int quantizeNote(int inputNote) {
        std::vector<int> scale = getScaleIntervals();
        int octave = inputNote / 12;
        int noteInOctave = inputNote % 12;
        
        // Find closest note in scale
        int closestInterval = scale[0];
        int minDistance = 12;
        
        for (int interval : scale) {
            int distance = std::abs((rootNote + interval) % 12 - noteInOctave);
            if (distance < minDistance) {
                minDistance = distance;
                closestInterval = interval;
            }
        }
        
        return octave * 12 + ((rootNote + closestInterval) % 12);
    }

private:
    ScaleType scaleType;
    int rootNote;

    std::vector<int> getScaleIntervals() {
        switch (scaleType) {
            case Major:           return {0, 2, 4, 5, 7, 9, 11};
            case NaturalMinor:    return {0, 2, 3, 5, 7, 8, 10};
            case HarmonicMinor:   return {0, 2, 3, 5, 7, 8, 11};
            case MelodicMinor:    return {0, 2, 3, 5, 7, 9, 11};
            case Dorian:          return {0, 2, 3, 5, 7, 9, 10};
            case Phrygian:        return {0, 1, 3, 5, 7, 8, 10};
            case Lydian:          return {0, 2, 4, 6, 7, 9, 11};
            case Mixolydian:      return {0, 2, 4, 5, 7, 9, 10};
            case Aeolian:         return {0, 2, 3, 5, 7, 8, 10};
            case Locrian:         return {0, 1, 3, 5, 6, 8, 10};
            case MajorPentatonic: return {0, 2, 4, 7, 9};
            case MinorPentatonic: return {0, 3, 5, 7, 10};
            case Blues:           return {0, 3, 5, 6, 7, 10};
            case WholeTone:       return {0, 2, 4, 6, 8, 10};
            case Diminished:      return {0, 2, 3, 5, 6, 8, 9, 11};
            case Chromatic:       return {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11};
            default:              return {0, 2, 4, 5, 7, 9, 11};
        }
    }
};

/**
 * Note Repeater - Creates note repetitions and rolls
 */
class NoteRepeater {
public:
    NoteRepeater() : repeatRate(1.0/32.0), repeatCount(4), velocityDecay(0.9) {}

    void setRepeatRate(double rate) { repeatRate = rate; }
    void setRepeatCount(int count) { repeatCount = juce::jlimit(1, 32, count); }
    void setVelocityDecay(double decay) { velocityDecay = juce::jlimit(0.5, 1.0, decay); }

    void processNoteOn(juce::MidiBuffer& buffer, const juce::MidiMessage& msg, 
                      int samplePosition, double bpm, double sampleRate) {
        int noteNumber = msg.getNoteNumber();
        float baseVelocity = msg.getFloatVelocity();
        
        double beatsPerSample = bpm / (60.0 * sampleRate);
        double repeatLengthSamples = repeatRate / beatsPerSample;
        
        for (int i = 0; i < repeatCount; ++i) {
            int repeatPosition = samplePosition + (int)(i * repeatLengthSamples);
            float velocity = baseVelocity * std::pow(velocityDecay, i);
            
            buffer.addEvent(juce::MidiMessage::noteOn(msg.getChannel(), noteNumber, velocity), 
                          repeatPosition);
            buffer.addEvent(juce::MidiMessage::noteOff(msg.getChannel(), noteNumber), 
                          repeatPosition + (int)(repeatLengthSamples * 0.9));
        }
    }

private:
    double repeatRate;
    int repeatCount;
    double velocityDecay;
};

// ============================================================================
// 2. MIDI MODULATION
// ============================================================================

/**
 * LFO to CC - Routes LFO modulation to MIDI CC
 */
class LFOtoCC {
public:
    enum Waveform {
        Sine, Triangle, Saw, Square, Random, SampleAndHold
    };

    LFOtoCC() : waveform(Sine), frequency(1.0), depth(1.0), phase(0.0),
                ccNumber(1), bipolar(false), smooth(true) {}

    void setWaveform(Waveform wave) { waveform = wave; }
    void setFrequency(double freq) { frequency = juce::jlimit(0.01, 100.0, freq); }
    void setDepth(double d) { depth = juce::jlimit(0.0, 1.0, d); }
    void setCCNumber(int cc) { ccNumber = juce::jlimit(0, 127, cc); }
    void setBipolar(bool bi) { bipolar = bi; }

    void process(juce::MidiBuffer& buffer, int numSamples, double sampleRate) {
        double phaseIncrement = frequency / sampleRate;
        
        for (int i = 0; i < numSamples; i += 16) { // Generate CC at lower rate
            double value = generateWaveform();
            
            // Convert to CC range
            int ccValue;
            if (bipolar) {
                ccValue = (int)(64 + value * 63 * depth);
            } else {
                ccValue = (int)((value * 0.5 + 0.5) * 127 * depth);
            }
            ccValue = juce::jlimit(0, 127, ccValue);
            
            if (smooth) {
                smoothedValue = smoothedValue * 0.9 + ccValue * 0.1;
                ccValue = (int)smoothedValue;
            }
            
            buffer.addEvent(juce::MidiMessage::controllerEvent(1, ccNumber, ccValue), i);
            
            phase += phaseIncrement * 16;
            if (phase >= 1.0) phase -= 1.0;
        }
    }

private:
    Waveform waveform;
    double frequency;
    double depth;
    double phase;
    int ccNumber;
    bool bipolar;
    bool smooth;
    double smoothedValue = 64.0;
    double lastRandom = 0.0;
    std::default_random_engine randomEngine;

    double generateWaveform() {
        switch (waveform) {
            case Sine:
                return std::sin(phase * 2.0 * juce::MathConstants<double>::pi);
            case Triangle:
                return phase < 0.5 ? (4.0 * phase - 1.0) : (3.0 - 4.0 * phase);
            case Saw:
                return 2.0 * phase - 1.0;
            case Square:
                return phase < 0.5 ? -1.0 : 1.0;
            case Random: {
                std::uniform_real_distribution<double> dist(-1.0, 1.0);
                lastRandom = dist(randomEngine);
                return lastRandom;
            }
            case SampleAndHold:
                if (phase < 0.01) {
                    std::uniform_real_distribution<double> dist(-1.0, 1.0);
                    lastRandom = dist(randomEngine);
                }
                return lastRandom;
            default:
                return 0.0;
        }
    }
};

/**
 * Velocity Curve Processor - Applies curves to velocity values
 */
class VelocityCurve {
public:
    enum CurveType {
        Linear, Exponential, Logarithmic, SCurve, 
        Compress, Expand, Fixed, Random
    };

    VelocityCurve() : curveType(Linear), amount(0.5), fixedVelocity(100) {}

    void setCurveType(CurveType type) { curveType = type; }
    void setAmount(double amt) { amount = juce::jlimit(0.0, 1.0, amt); }
    void setFixedVelocity(int vel) { fixedVelocity = juce::jlimit(1, 127, vel); }

    float processVelocity(float inputVelocity) {
        switch (curveType) {
            case Linear:
                return inputVelocity;
            
            case Exponential: {
                double exponent = 0.5 + amount * 3.5; // 0.5 to 4.0
                return std::pow(inputVelocity, exponent);
            }
            
            case Logarithmic: {
                double exponent = 0.5 - amount * 0.4; // 0.5 to 0.1
                return std::pow(inputVelocity, exponent);
            }
            
            case SCurve: {
                double x = inputVelocity * 2.0 - 1.0; // -1 to 1
                double curve = x / (1.0 + std::abs(x) * (1.0 - amount));
                return (curve + 1.0) * 0.5;
            }
            
            case Compress: {
                double threshold = 0.5 + amount * 0.3;
                if (inputVelocity > threshold) {
                    double over = inputVelocity - threshold;
                    return threshold + over * (1.0 - amount * 0.7);
                }
                return inputVelocity;
            }
            
            case Expand: {
                double threshold = 0.5 - amount * 0.3;
                if (inputVelocity > threshold) {
                    double over = inputVelocity - threshold;
                    return threshold + over * (1.0 + amount * 2.0);
                }
                return inputVelocity * (1.0 - amount * 0.5);
            }
            
            case Fixed:
                return fixedVelocity / 127.0f;
            
            case Random: {
                std::uniform_real_distribution<float> dist(0.3f, 1.0f);
                return dist(randomEngine);
            }
            
            default:
                return inputVelocity;
        }
    }

private:
    CurveType curveType;
    double amount;
    int fixedVelocity;
    std::default_random_engine randomEngine;
};

/**
 * MIDI Humanizer - Adds natural timing and velocity variations
 */
class MIDIHumanizer {
public:
    MIDIHumanizer() : timingAmount(0.0), velocityAmount(0.0), 
                      lengthAmount(0.0), seed(12345) {
        randomEngine.seed(seed);
    }

    void setTimingAmount(double amount) { 
        timingAmount = juce::jlimit(0.0, 1.0, amount); 
    }
    
    void setVelocityAmount(double amount) { 
        velocityAmount = juce::jlimit(0.0, 1.0, amount); 
    }
    
    void setLengthAmount(double amount) { 
        lengthAmount = juce::jlimit(0.0, 1.0, amount); 
    }

    int getTimingOffset(double sampleRate) {
        if (timingAmount <= 0.0) return 0;
        
        std::normal_distribution<double> dist(0.0, timingAmount * 0.03 * sampleRate);
        return (int)dist(randomEngine);
    }

    float getVelocityMultiplier() {
        if (velocityAmount <= 0.0) return 1.0f;
        
        std::normal_distribution<float> dist(1.0f, velocityAmount * 0.15f);
        return juce::jlimit(0.5f, 1.3f, dist(randomEngine));
    }

    int getLengthOffset(double sampleRate) {
        if (lengthAmount <= 0.0) return 0;
        
        std::normal_distribution<double> dist(0.0, lengthAmount * 0.02 * sampleRate);
        return (int)dist(randomEngine);
    }

private:
    double timingAmount;
    double velocityAmount;
    double lengthAmount;
    unsigned int seed;
    std::default_random_engine randomEngine;
};

/**
 * CC Generator - Generates complex CC automation curves
 */
class CCGenerator {
public:
    enum Pattern {
        Ramp, Envelope, Step, Curve, Bounce
    };

    CCGenerator() : pattern(Ramp), ccNumber(1), startValue(0), 
                    endValue(127), duration(1.0) {}

    void setPattern(Pattern p) { pattern = p; }
    void setCCNumber(int cc) { ccNumber = juce::jlimit(0, 127, cc); }
    void setRange(int start, int end) {
        startValue = juce::jlimit(0, 127, start);
        endValue = juce::jlimit(0, 127, end);
    }
    void setDuration(double dur) { duration = juce::jlimit(0.01, 10.0, dur); }

    void trigger(juce::MidiBuffer& buffer, int startSample, double bpm, double sampleRate) {
        double beatsPerSample = bpm / (60.0 * sampleRate);
        int durationSamples = (int)(duration / beatsPerSample);
        
        for (int i = 0; i < durationSamples; i += 8) {
            double progress = (double)i / durationSamples;
            int value = calculateValue(progress);
            
            buffer.addEvent(juce::MidiMessage::controllerEvent(1, ccNumber, value), 
                          startSample + i);
        }
    }

private:
    Pattern pattern;
    int ccNumber;
    int startValue;
    int endValue;
    double duration;

    int calculateValue(double progress) {
        double normalized;
        
        switch (pattern) {
            case Ramp:
                normalized = progress;
                break;
            
            case Envelope: // ADSR-style
                if (progress < 0.2) {
                    normalized = progress / 0.2; // Attack
                } else if (progress < 0.4) {
                    normalized = 1.0 - (progress - 0.2) * 0.5 / 0.2; // Decay
                } else if (progress < 0.8) {
                    normalized = 0.5; // Sustain
                } else {
                    normalized = 0.5 * (1.0 - (progress - 0.8) / 0.2); // Release
                }
                break;
            
            case Step: {
                int steps = 8;
                normalized = std::floor(progress * steps) / steps;
                break;
            }
            
            case Curve:
                normalized = std::pow(progress, 2.0); // Exponential
                break;
            
            case Bounce:
                normalized = std::abs(std::sin(progress * juce::MathConstants<double>::pi * 2));
                break;
            
            default:
                normalized = progress;
        }
        
        return startValue + (int)(normalized * (endValue - startValue));
    }
};

// ============================================================================
// 3. MIDI TIMING
// ============================================================================

/**
 * Groove Quantizer - Applies groove templates to MIDI timing
 */
class GrooveQuantizer {
public:
    GrooveQuantizer() : strength(0.5), gridResolution(1.0/16.0) {
        // Default groove template (swing)
        for (int i = 0; i < 16; ++i) {
            grooveTemplate.push_back(i % 2 == 0 ? 0.0 : 0.15);
        }
    }

    void setStrength(double s) { strength = juce::jlimit(0.0, 1.0, s); }
    void setGridResolution(double res) { gridResolution = res; }
    
    void setGrooveTemplate(const std::vector<double>& groove) {
        grooveTemplate = groove;
    }

    int quantizePosition(int samplePosition, double bpm, double sampleRate) {
        double beatsPerSample = bpm / (60.0 * sampleRate);
        double gridSamples = gridResolution / beatsPerSample;
        
        // Find nearest grid position
        int gridIndex = (int)(samplePosition / gridSamples);
        int quantizedPosition = (int)(gridIndex * gridSamples);
        
        // Apply groove offset
        int grooveIndex = gridIndex % grooveTemplate.size();
        double grooveOffset = grooveTemplate[grooveIndex] * gridSamples;
        quantizedPosition += (int)grooveOffset;
        
        // Blend between original and quantized
        return (int)(samplePosition * (1.0 - strength) + quantizedPosition * strength);
    }

private:
    double strength;
    double gridResolution;
    std::vector<double> grooveTemplate;
};

/**
 * Swing Processor - Applies swing feel to MIDI timing
 */
class SwingProcessor {
public:
    SwingProcessor() : swingAmount(0.0), gridResolution(1.0/16.0) {}

    void setSwingAmount(double amount) { swingAmount = juce::jlimit(0.0, 1.0, amount); }
    void setGridResolution(double res) { gridResolution = res; }

    int processNotePosition(int samplePosition, double bpm, double sampleRate) {
        if (swingAmount <= 0.0) return samplePosition;
        
        double beatsPerSample = bpm / (60.0 * sampleRate);
        double gridSamples = gridResolution / beatsPerSample;
        
        // Determine if this is an on-beat or off-beat note
        int gridIndex = (int)(samplePosition / gridSamples);
        
        if (gridIndex % 2 == 1) { // Off-beat notes
            double swingOffset = gridSamples * swingAmount * 0.33; // Up to 33% delay
            return samplePosition + (int)swingOffset;
        }
        
        return samplePosition;
    }

private:
    double swingAmount;
    double gridResolution;
};

/**
 * MIDI Delay Compensation - Compensates for plugin latency
 */
class MIDIDelayCompensation {
public:
    MIDIDelayCompensation() : delaySamples(0) {}

    void setDelay(int samples) { delaySamples = juce::jlimit(0, 48000, samples); }
    
    void process(juce::MidiBuffer& inputBuffer, juce::MidiBuffer& outputBuffer) {
        // Store incoming MIDI in delay buffer
        for (const auto metadata : inputBuffer) {
            auto message = metadata.getMessage();
            int delayedPosition = metadata.samplePosition + delaySamples;
            delayBuffer.addEvent(message, delayedPosition);
        }
        
        // Output delayed MIDI
        for (const auto metadata : delayBuffer) {
            if (metadata.samplePosition <= delaySamples) {
                outputBuffer.addEvent(metadata.getMessage(), metadata.samplePosition);
            }
        }
        
        // Clear processed events from delay buffer
        juce::MidiBuffer newDelayBuffer;
        for (const auto metadata : delayBuffer) {
            if (metadata.samplePosition > delaySamples) {
                newDelayBuffer.addEvent(metadata.getMessage(), 
                                       metadata.samplePosition - delaySamples);
            }
        }
        delayBuffer = newDelayBuffer;
    }

private:
    int delaySamples;
    juce::MidiBuffer delayBuffer;
};

/**
 * MIDI Clock Sync - Synchronizes to MIDI clock messages
 */
class MIDIClockSync {
public:
    MIDIClockSync() : isPlaying(false), currentBPM(120.0), 
                      ppqCounter(0), lastClockTime(0) {}

    void processMIDIClock(const juce::MidiMessage& message, int samplePosition, 
                         double sampleRate) {
        if (message.isMidiClock()) {
            // Calculate BPM from clock timing
            if (lastClockTime > 0) {
                int sampleDelta = samplePosition - lastClockTime;
                double timeDelta = sampleDelta / sampleRate;
                double beatsPerClock = 1.0 / 24.0; // 24 PPQN
                currentBPM = (beatsPerClock / timeDelta) * 60.0;
                currentBPM = juce::jlimit(20.0, 300.0, currentBPM);
            }
            lastClockTime = samplePosition;
            ppqCounter++;
            if (ppqCounter >= 24) ppqCounter = 0;
        }
        else if (message.isMidiStart()) {
            isPlaying = true;
            ppqCounter = 0;
        }
        else if (message.isMidiStop()) {
            isPlaying = false;
        }
        else if (message.isMidiContinue()) {
            isPlaying = true;
        }
    }

    double getBPM() const { return currentBPM; }
    bool getIsPlaying() const { return isPlaying; }
    int getPPQPosition() const { return ppqCounter; }

private:
    bool isPlaying;
    double currentBPM;
    int ppqCounter;
    int lastClockTime;
};

// ============================================================================
// 4. MIDI UTILITIES
// ============================================================================

/**
 * Note Filter - Filters MIDI notes based on various criteria
 */
class NoteFilter {
public:
    enum FilterMode {
        Range, Velocity, Channel, OddEven, White, Black
    };

    NoteFilter() : filterMode(Range), minNote(0), maxNote(127),
                   minVelocity(1), maxVelocity(127), allowedChannel(1) {}

    void setFilterMode(FilterMode mode) { filterMode = mode; }
    void setNoteRange(int min, int max) {
        minNote = juce::jlimit(0, 127, min);
        maxNote = juce::jlimit(0, 127, max);
    }
    void setVelocityRange(int min, int max) {
        minVelocity = juce::jlimit(1, 127, min);
        maxVelocity = juce::jlimit(1, 127, max);
    }
    void setAllowedChannel(int channel) {
        allowedChannel = juce::jlimit(1, 16, channel);
    }

    bool shouldPassNote(const juce::MidiMessage& message) {
        if (!message.isNoteOnOrOff()) return true;
        
        int noteNumber = message.getNoteNumber();
        int velocity = message.getVelocity();
        int channel = message.getChannel();
        
        switch (filterMode) {
            case Range:
                return noteNumber >= minNote && noteNumber <= maxNote;
            
            case Velocity:
                return velocity >= minVelocity && velocity <= maxVelocity;
            
            case Channel:
                return channel == allowedChannel;
            
            case OddEven:
                return (noteNumber % 2) == (minNote % 2); // Use minNote as selector
            
            case White: { // White keys only
                int noteClass = noteNumber % 12;
                return noteClass == 0 || noteClass == 2 || noteClass == 4 || 
                       noteClass == 5 || noteClass == 7 || noteClass == 9 || noteClass == 11;
            }
            
            case Black: { // Black keys only
                int noteClass = noteNumber % 12;
                return noteClass == 1 || noteClass == 3 || noteClass == 6 || 
                       noteClass == 8 || noteClass == 10;
            }
            
            default:
                return true;
        }
    }

private:
    FilterMode filterMode;
    int minNote, maxNote;
    int minVelocity, maxVelocity;
    int allowedChannel;
};

/**
 * Channel Mapper - Maps MIDI channels and merges/splits
 */
class ChannelMapper {
public:
    enum MappingMode {
        OneToOne, AllToOne, Split, Rotate, NoteToChannel
    };

    ChannelMapper() : mappingMode(OneToOne), targetChannel(1), splitNote(60) {
        // Initialize 1:1 mapping
        for (int i = 0; i < 16; ++i) {
            channelMap[i] = i;
        }
    }

    void setMappingMode(MappingMode mode) { mappingMode = mode; }
    void setTargetChannel(int channel) { targetChannel = juce::jlimit(1, 16, channel); }
    void setSplitNote(int note) { splitNote = juce::jlimit(0, 127, note); }
    void setChannelMapping(int sourceChannel, int destChannel) {
        channelMap[sourceChannel - 1] = destChannel - 1;
    }

    int mapChannel(const juce::MidiMessage& message) {
        int sourceChannel = message.getChannel();
        
        switch (mappingMode) {
            case OneToOne:
                return channelMap[sourceChannel - 1] + 1;
            
            case AllToOne:
                return targetChannel;
            
            case Split:
                if (message.isNoteOnOrOff()) {
                    return message.getNoteNumber() < splitNote ? 1 : 2;
                }
                return sourceChannel;
            
            case Rotate:
                return ((sourceChannel - 1 + targetChannel - 1) % 16) + 1;
            
            case NoteToChannel:
                if (message.isNoteOnOrOff()) {
                    return (message.getNoteNumber() % 16) + 1;
                }
                return sourceChannel;
            
            default:
                return sourceChannel;
        }
    }

private:
    MappingMode mappingMode;
    int targetChannel;
    int splitNote;
    int channelMap[16];
};

/**
 * Transposer - Transposes MIDI notes by semitones/octaves
 */
class Transposer {
public:
    Transposer() : semitones(0), preserveOctave(false) {}

    void setTranspose(int semi) { semitones = juce::jlimit(-48, 48, semi); }
    void setPreserveOctave(bool preserve) { preserveOctave = preserve; }

    int transposeNote(int noteNumber) {
        if (preserveOctave) {
            int octave = noteNumber / 12;
            int noteClass = noteNumber % 12;
            int transposedClass = (noteClass + semitones) % 12;
            if (transposedClass < 0) transposedClass += 12;
            return octave * 12 + transposedClass;
        } else {
            int transposed = noteNumber + semitones;
            return juce::jlimit(0, 127, transposed);
        }
    }

private:
    int semitones;
    bool preserveOctave;
};

/**
 * Velocity Processor - Advanced velocity manipulation
 */
class VelocityProcessor {
public:
    VelocityProcessor() : offset(0), scale(1.0), minimum(1), maximum(127),
                          invert(false), compress(false) {}

    void setOffset(int off) { offset = juce::jlimit(-127, 127, off); }
    void setScale(double s) { scale = juce::jlimit(0.1, 3.0, s); }
    void setRange(int min, int max) {
        minimum = juce::jlimit(1, 127, min);
        maximum = juce::jlimit(1, 127, max);
    }
    void setInvert(bool inv) { invert = inv; }
    void setCompress(bool comp) { compress = comp; }

    int processVelocity(int inputVelocity) {
        if (inputVelocity <= 0) return 0;
        
        int velocity = inputVelocity;
        
        // Invert
        if (invert) {
            velocity = 127 - velocity;
        }
        
        // Scale
        velocity = (int)(velocity * scale);
        
        // Offset
        velocity += offset;
        
        // Compress (soft limiting)
        if (compress && velocity > 100) {
            double over = velocity - 100;
            velocity = 100 + (int)(over * 0.3);
        }
        
        // Clamp to range
        velocity = juce::jlimit(minimum, maximum, velocity);
        
        return velocity;
    }

private:
    int offset;
    double scale;
    int minimum, maximum;
    bool invert;
    bool compress;
};

/**
 * MIDI Monitor - Analyzes and reports MIDI activity
 */
class MIDIMonitor {
public:
    struct Statistics {
        int noteOnCount = 0;
        int noteOffCount = 0;
        int ccCount = 0;
        int pitchBendCount = 0;
        int highestNote = 0;
        int lowestNote = 127;
        float averageVelocity = 0.0f;
        int activeNotes = 0;
    };

    MIDIMonitor() { reset(); }

    void reset() {
        stats = Statistics();
        velocitySum = 0;
        velocityCount = 0;
    }

    void processMessage(const juce::MidiMessage& message) {
        if (message.isNoteOn()) {
            stats.noteOnCount++;
            stats.activeNotes++;
            int note = message.getNoteNumber();
            stats.highestNote = std::max(stats.highestNote, note);
            stats.lowestNote = std::min(stats.lowestNote, note);
            velocitySum += message.getVelocity();
            velocityCount++;
            stats.averageVelocity = (float)velocitySum / velocityCount;
        }
        else if (message.isNoteOff()) {
            stats.noteOffCount++;
            stats.activeNotes--;
        }
        else if (message.isController()) {
            stats.ccCount++;
        }
        else if (message.isPitchWheel()) {
            stats.pitchBendCount++;
        }
    }

    const Statistics& getStatistics() const { return stats; }

private:
    Statistics stats;
    int velocitySum;
    int velocityCount;
};

} // namespace MIDIEffects
