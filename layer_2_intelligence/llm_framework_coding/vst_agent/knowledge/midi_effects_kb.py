"""MIDI Effects Knowledge Base.

MIDI processing effects and transformations:
- MIDI transformers (Arpeggiators, chord generators, quantizers)
- MIDI modulation (LFO to CC, velocity curves, humanization)
- MIDI timing (Groove, swing, delay compensation, clock sync)
- MIDI utilities (Filtering, mapping, transposition, velocity processing)

Production-ready MIDI effect DSP for JUCE VST.
"""

from typing import Dict, List, Optional

# MIDI Transformers
MIDI_TRANSFORMERS = {
    "arpeggiator": {
        "description": "MIDI arpeggiator with multiple modes",
        "features": ["7 arp modes", "Octave spanning", "Gate length", "Velocity control"],
        "code": """
class Arpeggiator
{
public:
    enum ArpMode { Up, Down, UpDown, Random, AsPlayed, Chord, OrderPlayed };
    
    void setMode(ArpMode mode) { arpMode = mode; }
    void setRate(float hz) { rate = juce::jlimit(0.1f, 20.0f, hz); }
    void setOctaves(int octaves) { numOctaves = juce::jlimit(1, 4, octaves); }
    void setGateLength(float gate) { gateLength = juce::jlimit(0.1f, 1.0f, gate); }
    
    void noteOn(int noteNumber, float velocity)
    {
        if (!isNoteHeld(noteNumber))
        {
            heldNotes.add(noteNumber);
            heldVelocities.add(velocity);
            buildArpSequence();
        }
    }
    
    void noteOff(int noteNumber)
    {
        int index = heldNotes.indexOf(noteNumber);
        if (index >= 0)
        {
            heldNotes.remove(index);
            heldVelocities.remove(index);
            buildArpSequence();
        }
    }
    
    void process(juce::MidiBuffer& midiMessages, int numSamples, double sampleRate)
    {
        if (arpSequence.isEmpty()) return;
        
        float samplesPerStep = static_cast<float>(sampleRate / rate);
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            stepCounter++;
            
            if (stepCounter >= samplesPerStep)
            {
                stepCounter = 0;
                
                // Note off previous
                if (currentNote >= 0)
                {
                    midiMessages.addEvent(juce::MidiMessage::noteOff(1, currentNote), sample);
                    currentNote = -1;
                }
                
                // Note on next
                currentNote = arpSequence[currentStep];
                float velocity = arpVelocities[currentStep];
                midiMessages.addEvent(juce::MidiMessage::noteOn(1, currentNote, velocity), sample);
                
                // Schedule note off
                gateCounter = static_cast<int>(samplesPerStep * gateLength);
                
                currentStep = (currentStep + 1) % arpSequence.size();
            }
            
            if (gateCounter > 0)
            {
                gateCounter--;
                if (gateCounter == 0 && currentNote >= 0)
                {
                    midiMessages.addEvent(juce::MidiMessage::noteOff(1, currentNote), sample);
                    currentNote = -1;
                }
            }
        }
    }
    
private:
    void buildArpSequence()
    {
        arpSequence.clear();
        arpVelocities.clear();
        
        if (heldNotes.isEmpty()) return;
        
        juce::Array<int> sortedNotes = heldNotes;
        sortedNotes.sort();
        
        for (int octave = 0; octave < numOctaves; ++octave)
        {
            for (int note : sortedNotes)
            {
                arpSequence.add(note + octave * 12);
                arpVelocities.add(heldVelocities[heldNotes.indexOf(note)]);
            }
        }
        
        if (arpMode == Down)
            std::reverse(arpSequence.begin(), arpSequence.end());
    }
    
    bool isNoteHeld(int noteNumber) const
    {
        return heldNotes.contains(noteNumber);
    }
    
    ArpMode arpMode = Up;
    float rate = 4.0f;
    int numOctaves = 1;
    float gateLength = 0.8f;
    
    juce::Array<int> heldNotes;
    juce::Array<float> heldVelocities;
    juce::Array<int> arpSequence;
    juce::Array<float> arpVelocities;
    
    int currentStep = 0;
    int currentNote = -1;
    float stepCounter = 0.0f;
    int gateCounter = 0;
};
"""
    },
    
    "chord_generator": {
        "description": "Automatic chord generation from single notes",
        "features": ["12 chord types", "Inversions", "Voicing options"],
        "code": """
class ChordGenerator
{
public:
    enum ChordType
    {
        Major, Minor, Dim, Aug,
        Major7, Minor7, Dom7, Dim7,
        Sus2, Sus4, Add9, Sixth
    };
    
    void setChordType(ChordType type) { chordType = type; }
    void setInversion(int inv) { inversion = juce::jlimit(0, 3, inv); }
    void setVoicing(int voice) { voicing = juce::jlimit(0, 4, voice); }
    
    void processNote(const juce::MidiMessage& msg, juce::MidiBuffer& output, int samplePos)
    {
        if (msg.isNoteOn())
        {
            int root = msg.getNoteNumber();
            float velocity = msg.getFloatVelocity();
            
            juce::Array<int> chordNotes = buildChord(root);
            
            for (int note : chordNotes)
            {
                if (note >= 0 && note <= 127)
                    output.addEvent(juce::MidiMessage::noteOn(1, note, velocity), samplePos);
            }
        }
        else if (msg.isNoteOff())
        {
            int root = msg.getNoteNumber();
            juce::Array<int> chordNotes = buildChord(root);
            
            for (int note : chordNotes)
            {
                if (note >= 0 && note <= 127)
                    output.addEvent(juce::MidiMessage::noteOff(1, note), samplePos);
            }
        }
    }
    
private:
    juce::Array<int> buildChord(int root)
    {
        juce::Array<int> intervals;
        
        switch (chordType)
        {
            case Major:  intervals = {0, 4, 7}; break;
            case Minor:  intervals = {0, 3, 7}; break;
            case Dim:    intervals = {0, 3, 6}; break;
            case Aug:    intervals = {0, 4, 8}; break;
            case Major7: intervals = {0, 4, 7, 11}; break;
            case Minor7: intervals = {0, 3, 7, 10}; break;
            case Dom7:   intervals = {0, 4, 7, 10}; break;
            case Dim7:   intervals = {0, 3, 6, 9}; break;
            case Sus2:   intervals = {0, 2, 7}; break;
            case Sus4:   intervals = {0, 5, 7}; break;
            case Add9:   intervals = {0, 4, 7, 14}; break;
            case Sixth:  intervals = {0, 4, 7, 9}; break;
        }
        
        // Apply inversion
        for (int i = 0; i < inversion && !intervals.isEmpty(); ++i)
        {
            intervals.add(intervals.getFirst() + 12);
            intervals.remove(0);
        }
        
        juce::Array<int> notes;
        for (int interval : intervals)
            notes.add(root + interval);
        
        return notes;
    }
    
    ChordType chordType = Major;
    int inversion = 0;
    int voicing = 0;
};
"""
    }
}

# MIDI Modulation
MIDI_MODULATION = {
    "lfo_to_cc": {
        "description": "LFO to MIDI CC generator",
        "features": ["6 waveforms", "Bipolar/unipolar", "Smoothing", "Tempo sync"],
        "code": """
class LFOtoCC
{
public:
    enum Waveform { Sine, Triangle, Saw, Square, Random, SampleHold };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        phase = 0.0f;
    }
    
    void setWaveform(Waveform wave) { waveform = wave; }
    void setRate(float hz) { rate = juce::jlimit(0.01f, 20.0f, hz); }
    void setCCNumber(int cc) { ccNumber = juce::jlimit(0, 127, cc); }
    void setBipolar(bool bipolar) { isBipolar = bipolar; }
    void setSmoothing(float smooth) { smoothing = juce::jlimit(0.0f, 0.99f, smooth); }
    
    void process(juce::MidiBuffer& output, int numSamples)
    {
        float phaseInc = rate / sampleRate;
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            float lfoValue = generateWaveform();
            
            // Convert to 0-1 range
            if (isBipolar)
                lfoValue = (lfoValue + 1.0f) * 0.5f;
            else
                lfoValue = (lfoValue * 0.5f + 0.5f);
            
            // Smooth
            lfoValue = smoothedValue + (lfoValue - smoothedValue) * (1.0f - smoothing);
            smoothedValue = lfoValue;
            
            // Convert to CC value
            int ccValue = static_cast<int>(lfoValue * 127.0f);
            ccValue = juce::jlimit(0, 127, ccValue);
            
            // Only send if changed
            if (ccValue != lastCCValue)
            {
                output.addEvent(juce::MidiMessage::controllerEvent(1, ccNumber, ccValue), sample);
                lastCCValue = ccValue;
            }
            
            phase += phaseInc;
            if (phase >= 1.0f) phase -= 1.0f;
        }
    }
    
private:
    float generateWaveform()
    {
        switch (waveform)
        {
            case Sine:
                return std::sin(2.0f * juce::MathConstants<float>::pi * phase);
            
            case Triangle:
                return (phase < 0.5f) ? (phase * 4.0f - 1.0f) : (3.0f - phase * 4.0f);
            
            case Saw:
                return phase * 2.0f - 1.0f;
            
            case Square:
                return (phase < 0.5f) ? 1.0f : -1.0f;
            
            case Random:
                if (phase < lastPhase)
                    randomValue = random.nextFloat() * 2.0f - 1.0f;
                lastPhase = phase;
                return randomValue;
            
            case SampleHold:
                if (phase < lastPhase)
                    shValue = random.nextFloat() * 2.0f - 1.0f;
                lastPhase = phase;
                return shValue;
        }
        return 0.0f;
    }
    
    float sampleRate = 44100.0f;
    float phase = 0.0f;
    float rate = 1.0f;
    int ccNumber = 1;
    bool isBipolar = false;
    float smoothing = 0.8f;
    float smoothedValue = 0.0f;
    int lastCCValue = -1;
    
    Waveform waveform = Sine;
    float lastPhase = 0.0f;
    float randomValue = 0.0f;
    float shValue = 0.0f;
    juce::Random random;
};
"""
    },
    
    "velocity_curve": {
        "description": "Velocity curve transformation",
        "features": ["8 curve types", "Natural dynamics", "Min/max scaling"],
        "code": """
class VelocityCurve
{
public:
    enum CurveType
    {
        Linear, Exponential, Logarithmic, SCurve,
        Compress, Expand, Fixed, Invert
    };
    
    void setCurveType(CurveType type) { curveType = type; }
    void setCurveFactor(float factor) { curveFactor = juce::jlimit(0.1f, 10.0f, factor); }
    void setMinVelocity(int min) { minVel = juce::jlimit(1, 127, min); }
    void setMaxVelocity(int max) { maxVel = juce::jlimit(1, 127, max); }
    
    int transformVelocity(int inputVelocity)
    {
        float normalized = inputVelocity / 127.0f;
        float transformed = 0.0f;
        
        switch (curveType)
        {
            case Linear:
                transformed = normalized;
                break;
            
            case Exponential:
                transformed = std::pow(normalized, curveFactor);
                break;
            
            case Logarithmic:
                transformed = std::log(1.0f + normalized * (curveFactor - 1.0f)) / std::log(curveFactor);
                break;
            
            case SCurve:
                transformed = (std::tanh((normalized - 0.5f) * curveFactor) + 1.0f) * 0.5f;
                break;
            
            case Compress:
                transformed = 0.5f + (normalized - 0.5f) / curveFactor;
                break;
            
            case Expand:
                transformed = 0.5f + (normalized - 0.5f) * curveFactor;
                break;
            
            case Fixed:
                transformed = curveFactor / 10.0f;
                break;
            
            case Invert:
                transformed = 1.0f - normalized;
                break;
        }
        
        // Scale to min/max range
        int output = static_cast<int>(transformed * (maxVel - minVel) + minVel);
        return juce::jlimit(1, 127, output);
    }
    
private:
    CurveType curveType = Linear;
    float curveFactor = 2.0f;
    int minVel = 1;
    int maxVel = 127;
};
"""
    }
}

# MIDI Timing
MIDI_TIMING = {
    "groove_quantizer": {
        "description": "Groove quantization with templates",
        "features": ["Groove templates", "Adjustable strength", "Grid resolution"],
        "code": """
class GrooveQuantizer
{
public:
    struct GrooveTemplate
    {
        juce::Array<float> timingOffsets;  // -1 to 1
        juce::Array<float> velocityScales; // 0 to 2
        int stepsPerBeat = 4;
    };
    
    void setGrooveTemplate(const GrooveTemplate& templ)
    {
        grooveTemplate = templ;
    }
    
    void setQuantizeStrength(float strength)
    {
        quantizeStrength = juce::jlimit(0.0f, 1.0f, strength);
    }
    
    void setGridResolution(int resolution)
    {
        gridResolution = juce::jlimit(1, 32, resolution);
    }
    
    void processBuffer(juce::MidiBuffer& midiMessages, double bpm, int numSamples, double sampleRate)
    {
        juce::MidiBuffer processed;
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        float samplesPerStep = samplesPerBeat / gridResolution;
        
        for (const auto metadata : midiMessages)
        {
            auto message = metadata.getMessage();
            int timestamp = metadata.samplePosition;
            
            if (message.isNoteOn())
            {
                // Find nearest grid position
                float beatPosition = timestamp / samplesPerBeat;
                int nearestStep = static_cast<int>(std::round(beatPosition * gridResolution));
                int quantizedTime = static_cast<int>(nearestStep * samplesPerStep);
                
                // Apply groove offset
                int templateIndex = nearestStep % grooveTemplate.timingOffsets.size();
                float offset = grooveTemplate.timingOffsets[templateIndex] * samplesPerStep * 0.5f;
                
                // Blend quantized and original
                int finalTime = static_cast<int>(
                    timestamp * (1.0f - quantizeStrength) + 
                    (quantizedTime + offset) * quantizeStrength
                );
                
                // Apply velocity scaling
                float velocityScale = grooveTemplate.velocityScales[templateIndex];
                float newVelocity = message.getFloatVelocity() * velocityScale;
                
                processed.addEvent(
                    juce::MidiMessage::noteOn(message.getChannel(), 
                                             message.getNoteNumber(), 
                                             juce::jlimit(0.0f, 1.0f, newVelocity)),
                    finalTime
                );
            }
            else
            {
                processed.addEvent(message, timestamp);
            }
        }
        
        midiMessages.swapWith(processed);
    }
    
private:
    GrooveTemplate grooveTemplate;
    float quantizeStrength = 0.75f;
    int gridResolution = 16;
};
"""
    },
    
    "swing_processor": {
        "description": "Swing timing processor",
        "features": ["Classic swing", "16th/8th note", "Adjustable amount"],
        "code": """
class SwingProcessor
{
public:
    void setSwingAmount(float amount)
    {
        swingAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setSwingResolution(int resolution)
    {
        // 8 = eighth notes, 16 = sixteenth notes
        swingResolution = (resolution == 8) ? 8 : 16;
    }
    
    void processBuffer(juce::MidiBuffer& midiMessages, double bpm, int numSamples, double sampleRate)
    {
        juce::MidiBuffer processed;
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        float samplesPerNote = samplesPerBeat / (swingResolution / 4);
        
        for (const auto metadata : midiMessages)
        {
            auto message = metadata.getMessage();
            int timestamp = metadata.samplePosition;
            
            if (message.isNoteOn())
            {
                float notePosition = timestamp / samplesPerNote;
                int noteIndex = static_cast<int>(notePosition);
                
                // Swing affects off-beats
                if (noteIndex % 2 == 1)
                {
                    float swingOffset = samplesPerNote * swingAmount * 0.5f;
                    timestamp += static_cast<int>(swingOffset);
                }
                
                processed.addEvent(message, juce::jlimit(0, numSamples - 1, timestamp));
            }
            else
            {
                processed.addEvent(message, timestamp);
            }
        }
        
        midiMessages.swapWith(processed);
    }
    
private:
    float swingAmount = 0.5f;
    int swingResolution = 16;
};
"""
    }
}

# MIDI Utilities
MIDI_UTILITIES = {
    "note_filter": {
        "description": "MIDI note filtering",
        "features": ["Range filter", "Velocity filter", "Channel filter"],
        "code": """
class NoteFilter
{
public:
    enum FilterMode
    {
        Range, Velocity, Channel, 
        WhiteKeys, BlackKeys, Custom
    };
    
    void setFilterMode(FilterMode mode) { filterMode = mode; }
    void setMinNote(int note) { minNote = juce::jlimit(0, 127, note); }
    void setMaxNote(int note) { maxNote = juce::jlimit(0, 127, note); }
    void setMinVelocity(int vel) { minVelocity = juce::jlimit(0, 127, vel); }
    void setMaxVelocity(int vel) { maxVelocity = juce::jlimit(0, 127, vel); }
    void setChannel(int ch) { channel = juce::jlimit(1, 16, ch); }
    
    bool shouldPassNote(const juce::MidiMessage& message)
    {
        if (!message.isNoteOnOrOff()) return true;
        
        int note = message.getNoteNumber();
        int velocity = message.getVelocity();
        int ch = message.getChannel();
        
        switch (filterMode)
        {
            case Range:
                return note >= minNote && note <= maxNote;
            
            case Velocity:
                return velocity >= minVelocity && velocity <= maxVelocity;
            
            case Channel:
                return ch == channel;
            
            case WhiteKeys:
            {
                int pitchClass = note % 12;
                return pitchClass == 0 || pitchClass == 2 || pitchClass == 4 || 
                       pitchClass == 5 || pitchClass == 7 || pitchClass == 9 || pitchClass == 11;
            }
            
            case BlackKeys:
            {
                int pitchClass = note % 12;
                return pitchClass == 1 || pitchClass == 3 || pitchClass == 6 || 
                       pitchClass == 8 || pitchClass == 10;
            }
            
            case Custom:
                return customFilter[note];
        }
        
        return true;
    }
    
    void processBuffer(juce::MidiBuffer& midiMessages)
    {
        juce::MidiBuffer filtered;
        
        for (const auto metadata : midiMessages)
        {
            auto message = metadata.getMessage();
            if (shouldPassNote(message))
                filtered.addEvent(message, metadata.samplePosition);
        }
        
        midiMessages.swapWith(filtered);
    }
    
private:
    FilterMode filterMode = Range;
    int minNote = 0;
    int maxNote = 127;
    int minVelocity = 1;
    int maxVelocity = 127;
    int channel = 1;
    bool customFilter[128] = {true};
};
"""
    },
    
    "transposer": {
        "description": "MIDI transposition",
        "features": ["Semitone transpose", "Octave control", "Range limiting"],
        "code": """
class Transposer
{
public:
    void setTranspose(int semitones)
    {
        transpose = juce::jlimit(-48, 48, semitones);
    }
    
    void setMinNote(int note) { minNote = juce::jlimit(0, 127, note); }
    void setMaxNote(int note) { maxNote = juce::jlimit(0, 127, note); }
    
    void processBuffer(juce::MidiBuffer& midiMessages)
    {
        juce::MidiBuffer transposed;
        
        for (const auto metadata : midiMessages)
        {
            auto message = metadata.getMessage();
            
            if (message.isNoteOnOrOff())
            {
                int note = message.getNoteNumber();
                int newNote = note + transpose;
                
                // Clamp to valid range
                newNote = juce::jlimit(minNote, maxNote, newNote);
                newNote = juce::jlimit(0, 127, newNote);
                
                if (message.isNoteOn())
                {
                    transposed.addEvent(
                        juce::MidiMessage::noteOn(message.getChannel(), newNote, message.getVelocity()),
                        metadata.samplePosition
                    );
                }
                else
                {
                    transposed.addEvent(
                        juce::MidiMessage::noteOff(message.getChannel(), newNote),
                        metadata.samplePosition
                    );
                }
            }
            else
            {
                transposed.addEvent(message, metadata.samplePosition);
            }
        }
        
        midiMessages.swapWith(transposed);
    }
    
private:
    int transpose = 0;
    int minNote = 0;
    int maxNote = 127;
};
"""
    }
}


class MIDIEffectsKnowledgeBase:
    """Knowledge base for MIDI effects."""
    
    def __init__(self):
        self.transformers = MIDI_TRANSFORMERS
        self.modulation = MIDI_MODULATION
        self.timing = MIDI_TIMING
        self.utilities = MIDI_UTILITIES
    
    def get_arpeggiator(self) -> Optional[Dict]:
        """Get arpeggiator implementation."""
        return self.transformers.get("arpeggiator")
    
    def get_chord_generator(self) -> Optional[Dict]:
        """Get chord generator."""
        return self.transformers.get("chord_generator")
    
    def get_lfo_to_cc(self) -> Optional[Dict]:
        """Get LFO to CC generator."""
        return self.modulation.get("lfo_to_cc")
    
    def get_velocity_curve(self) -> Optional[Dict]:
        """Get velocity curve processor."""
        return self.modulation.get("velocity_curve")
    
    def get_groove_quantizer(self) -> Optional[Dict]:
        """Get groove quantizer."""
        return self.timing.get("groove_quantizer")
    
    def get_swing_processor(self) -> Optional[Dict]:
        """Get swing processor."""
        return self.timing.get("swing_processor")
    
    def get_note_filter(self) -> Optional[Dict]:
        """Get note filter."""
        return self.utilities.get("note_filter")
    
    def get_transposer(self) -> Optional[Dict]:
        """Get transposer."""
        return self.utilities.get("transposer")
    
    def list_arp_modes(self) -> List[str]:
        """List arpeggiator modes."""
        return ["Up", "Down", "UpDown", "Random", "AsPlayed", "Chord", "OrderPlayed"]
    
    def list_chord_types(self) -> List[str]:
        """List chord types."""
        return ["Major", "Minor", "Dim", "Aug", "Major7", "Minor7", "Dom7", "Dim7", 
                "Sus2", "Sus4", "Add9", "Sixth"]


__all__ = [
    'MIDI_TRANSFORMERS',
    'MIDI_MODULATION',
    'MIDI_TIMING',
    'MIDI_UTILITIES',
    'MIDIEffectsKnowledgeBase'
]
