"""
MIDI Protocol and Processing Knowledge Base
Contains MIDI protocol implementation and advanced processing techniques
"""

class MIDIProtocolKnowledgeBase:
    """Knowledge base for MIDI protocol implementation and message processing"""
    
    def __init__(self):
        self.knowledge = {
            "midi_protocol": {
                "description": "MIDI 1.0 protocol implementation and message handling",
                "features": [
                    "Note On/Off message parsing",
                    "Control Change (CC) handling",
                    "Program Change processing",
                    "Pitch Bend with 14-bit resolution",
                    "Aftertouch (Channel and Polyphonic)",
                    "System Exclusive (SysEx) messages",
                    "MIDI Clock and timing",
                    "Running status optimization"
                ],
                "code": """
// MIDI Message Parser and Handler
class MIDIMessageHandler
{
public:
    enum MessageType
    {
        NoteOff = 0x80,
        NoteOn = 0x90,
        PolyAftertouch = 0xA0,
        ControlChange = 0xB0,
        ProgramChange = 0xC0,
        ChannelAftertouch = 0xD0,
        PitchBend = 0xE0,
        SystemExclusive = 0xF0
    };
    
    struct MIDIMessage
    {
        MessageType type;
        int channel;        // 0-15
        int data1;          // First data byte
        int data2;          // Second data byte (if applicable)
        double timestamp;   // Sample-accurate timing
    };
    
    void parseMessage(const juce::MidiMessage& message)
    {
        if (message.isNoteOn())
        {
            handleNoteOn(message.getChannel(),
                        message.getNoteNumber(),
                        message.getVelocity(),
                        message.getTimeStamp());
        }
        else if (message.isNoteOff())
        {
            handleNoteOff(message.getChannel(),
                         message.getNoteNumber(),
                         message.getVelocity(),
                         message.getTimeStamp());
        }
        else if (message.isController())
        {
            handleControlChange(message.getChannel(),
                               message.getControllerNumber(),
                               message.getControllerValue(),
                               message.getTimeStamp());
        }
        else if (message.isProgramChange())
        {
            handleProgramChange(message.getChannel(),
                               message.getProgramChangeNumber(),
                               message.getTimeStamp());
        }
        else if (message.isPitchWheel())
        {
            handlePitchBend(message.getChannel(),
                           message.getPitchWheelValue(),
                           message.getTimeStamp());
        }
        else if (message.isAftertouch())
        {
            handleChannelAftertouch(message.getChannel(),
                                   message.getAfterTouchValue(),
                                   message.getTimeStamp());
        }
        else if (message.isChannelPressure())
        {
            handlePolyAftertouch(message.getChannel(),
                                message.getNoteNumber(),
                                message.getAfterTouchValue(),
                                message.getTimeStamp());
        }
    }
    
    void handleNoteOn(int channel, int noteNumber, int velocity, double timestamp)
    {
        // MIDI Note On: Status byte 0x9n (n = channel 0-15)
        // Data byte 1: Note number (0-127, 60 = Middle C)
        // Data byte 2: Velocity (1-127, 0 = Note Off)
        
        if (velocity == 0)
        {
            // Velocity 0 is treated as Note Off
            handleNoteOff(channel, noteNumber, velocity, timestamp);
            return;
        }
        
        // Convert MIDI note to frequency (Hz)
        float frequency = 440.0f * std::pow(2.0f, (noteNumber - 69) / 12.0f);
        
        // Convert velocity to linear amplitude (0.0 to 1.0)
        float amplitude = velocity / 127.0f;
        
        // Trigger voice with sample-accurate timing
        triggerVoice(noteNumber, frequency, amplitude, timestamp);
    }
    
    void handleNoteOff(int channel, int noteNumber, int velocity, double timestamp)
    {
        // MIDI Note Off: Status byte 0x8n
        // Data byte 1: Note number
        // Data byte 2: Release velocity (often ignored)
        
        float releaseVelocity = velocity / 127.0f;
        
        // Release voice with sample-accurate timing
        releaseVoice(noteNumber, releaseVelocity, timestamp);
    }
    
    void handleControlChange(int channel, int ccNumber, int value, double timestamp)
    {
        // MIDI Control Change: Status byte 0xBn
        // Data byte 1: Controller number (0-127)
        // Data byte 2: Controller value (0-127)
        
        // Standard MIDI CC mappings
        switch (ccNumber)
        {
            case 1:  // Modulation Wheel
                modulationWheel = value / 127.0f;
                break;
            
            case 7:  // Volume (Channel Volume)
                channelVolume = value / 127.0f;
                break;
            
            case 10: // Pan
                pan = (value / 127.0f) * 2.0f - 1.0f; // -1.0 to +1.0
                break;
            
            case 11: // Expression
                expression = value / 127.0f;
                break;
            
            case 64: // Sustain Pedal (Damper)
                sustainPedal = (value >= 64);
                break;
            
            case 71: // Resonance (Filter Q)
                filterResonance = value / 127.0f;
                break;
            
            case 74: // Cutoff Frequency
                filterCutoff = value / 127.0f;
                break;
            
            case 120: // All Sound Off
                allSoundOff();
                break;
            
            case 123: // All Notes Off
                allNotesOff();
                break;
            
            default:
                // Handle custom CC mappings
                customCC[ccNumber] = value / 127.0f;
                break;
        }
    }
    
    void handlePitchBend(int channel, int value, double timestamp)
    {
        // MIDI Pitch Bend: Status byte 0xEn
        // 14-bit value: Data byte 1 (LSB) + Data byte 2 (MSB)
        // Range: 0-16383, center = 8192
        
        // Convert to semitones (typically ±2 semitones)
        float normalized = (value - 8192) / 8192.0f; // -1.0 to +1.0
        pitchBendSemitones = normalized * pitchBendRange;
        
        // Update all active voices
        updatePitchBend(pitchBendSemitones);
    }
    
    void handleChannelAftertouch(int channel, int pressure, double timestamp)
    {
        // Channel Aftertouch: Status byte 0xDn
        // Data byte 1: Pressure (0-127)
        // Applies to all notes on the channel
        
        channelPressure = pressure / 127.0f;
        
        // Typically modulates filter, amplitude, or vibrato
        applyChannelPressure(channelPressure);
    }
    
    void handlePolyAftertouch(int channel, int noteNumber, int pressure, double timestamp)
    {
        // Polyphonic Aftertouch: Status byte 0xAn
        // Data byte 1: Note number
        // Data byte 2: Pressure (0-127)
        // Applies to individual notes
        
        float pressureValue = pressure / 127.0f;
        applyPolyPressure(noteNumber, pressureValue);
    }
    
    void handleProgramChange(int channel, int program, double timestamp)
    {
        // Program Change: Status byte 0xCn
        // Data byte 1: Program number (0-127)
        
        loadPreset(program);
    }
    
    // High-resolution MIDI CC (14-bit)
    void handleHighResCC(int ccMSB, int valueMSB, int valueLSB)
    {
        // Combine MSB and LSB for 14-bit resolution
        // CC 0-31 are MSB, CC 32-63 are LSB
        int value14bit = (valueMSB << 7) | valueLSB;
        float normalized = value14bit / 16383.0f;
        
        // Example: CC 1 (Mod Wheel) with CC 33 (Mod Wheel LSB)
        if (ccMSB == 1)
        {
            modulationWheelHighRes = normalized;
        }
    }
    
private:
    // MIDI state
    float modulationWheel = 0.0f;
    float modulationWheelHighRes = 0.0f;
    float channelVolume = 1.0f;
    float expression = 1.0f;
    float pan = 0.0f;
    bool sustainPedal = false;
    float filterResonance = 0.5f;
    float filterCutoff = 1.0f;
    float pitchBendSemitones = 0.0f;
    float pitchBendRange = 2.0f; // ±2 semitones default
    float channelPressure = 0.0f;
    
    std::array<float, 128> customCC{};
    
    void triggerVoice(int note, float freq, float vel, double time) {}
    void releaseVoice(int note, float vel, double time) {}
    void updatePitchBend(float semitones) {}
    void applyChannelPressure(float pressure) {}
    void applyPolyPressure(int note, float pressure) {}
    void loadPreset(int program) {}
    void allSoundOff() {}
    void allNotesOff() {}
};
"""
            },
            
            "midi_timing": {
                "description": "Sample-accurate MIDI timing and synchronization",
                "features": [
                    "Sample-accurate note triggering",
                    "MIDI Clock synchronization",
                    "Tempo-based delay compensation",
                    "Swing and groove quantization",
                    "MIDI buffer interpolation",
                    "Sub-sample accuracy",
                    "Transport position tracking",
                    "Bar/beat/tick conversion"
                ],
                "code": """
// Sample-Accurate MIDI Processor
class SampleAccurateMIDIProcessor
{
public:
    void prepare(float sampleRate, int maximumBlockSize)
    {
        this->sampleRate = sampleRate;
        this->maximumBlockSize = maximumBlockSize;
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages)
    {
        // Process MIDI messages with sample-accurate timing
        
        for (const auto metadata : midiMessages)
        {
            auto message = metadata.getMessage();
            int samplePosition = metadata.samplePosition;
            
            // Ensure sample position is within buffer bounds
            if (samplePosition >= 0 && samplePosition < buffer.getNumSamples())
            {
                // Process audio up to this MIDI event
                if (samplePosition > lastProcessedSample)
                {
                    processAudioSegment(buffer, lastProcessedSample, samplePosition);
                }
                
                // Handle MIDI message at exact sample
                processMIDIMessage(message, samplePosition);
                
                lastProcessedSample = samplePosition;
            }
        }
        
        // Process remaining audio after last MIDI event
        if (lastProcessedSample < buffer.getNumSamples())
        {
            processAudioSegment(buffer, lastProcessedSample, buffer.getNumSamples());
        }
        
        lastProcessedSample = 0; // Reset for next buffer
    }
    
    void processAudioSegment(juce::AudioBuffer<float>& buffer, int start, int end)
    {
        // Process audio between MIDI events
        for (int i = start; i < end; ++i)
        {
            // Render audio for this sample
            float sample = renderAudioSample();
            
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                buffer.addSample(ch, i, sample);
            }
        }
    }
    
    void processMIDIMessage(const juce::MidiMessage& message, int samplePosition)
    {
        // Handle MIDI message at exact sample position
        if (message.isNoteOn())
        {
            // Trigger note at exact sample
            int note = message.getNoteNumber();
            float velocity = message.getVelocity() / 127.0f;
            
            // Calculate phase offset for sub-sample accuracy
            float phaseOffset = calculateSubSamplePhase(samplePosition);
            
            startNote(note, velocity, phaseOffset);
        }
        else if (message.isNoteOff())
        {
            int note = message.getNoteNumber();
            stopNote(note, samplePosition);
        }
    }
    
    float calculateSubSamplePhase(int samplePosition)
    {
        // For very accurate timing, calculate initial phase
        // to account for fractional sample positions
        return 0.0f; // Placeholder
    }
    
    // MIDI Clock Synchronization
    void handleMIDIClock(double bpm, int ppqPosition)
    {
        // MIDI Clock: 24 pulses per quarter note (PPQN = 24)
        // Update tempo and position
        
        currentBPM = bpm;
        currentPPQ = ppqPosition;
        
        // Calculate samples per clock tick
        double beatsPerSecond = bpm / 60.0;
        double samplesPerBeat = sampleRate / beatsPerSecond;
        samplesPerTick = samplesPerBeat / 24.0; // 24 PPQN
    }
    
    void syncToTransport(const juce::AudioPlayHead::CurrentPositionInfo& position)
    {
        // Synchronize to host transport
        if (position.isPlaying)
        {
            currentBPM = position.bpm;
            currentPPQ = position.ppqPosition;
            
            // Calculate bar/beat position
            int bar = static_cast<int>(currentPPQ / position.timeSigNumerator);
            int beat = static_cast<int>(currentPPQ) % position.timeSigNumerator;
            
            // Apply swing/groove
            if (swingAmount > 0.0f)
            {
                applySwing(beat, swingAmount);
            }
        }
    }
    
    void applySwing(int beat, float amount)
    {
        // Apply swing to even beats (8th note swing)
        if (beat % 2 == 1) // Odd beats (off-beats)
        {
            // Delay by swing amount (0-100%)
            float delay = amount * (samplesPerTick * 2.0); // Up to 1/16th note
            // Apply delay to upcoming events
        }
    }
    
    void quantizeToGrid(double& ppqPosition, double gridSize)
    {
        // Quantize MIDI events to nearest grid division
        // gridSize: 1.0 = quarter note, 0.5 = 8th note, 0.25 = 16th note
        
        double quantized = std::round(ppqPosition / gridSize) * gridSize;
        ppqPosition = quantized;
    }
    
private:
    float sampleRate = 44100.0f;
    int maximumBlockSize = 512;
    int lastProcessedSample = 0;
    
    double currentBPM = 120.0;
    double currentPPQ = 0.0;
    double samplesPerTick = 0.0;
    float swingAmount = 0.0f;
    
    float renderAudioSample() { return 0.0f; }
    void startNote(int note, float vel, float phase) {}
    void stopNote(int note, int sample) {}
};
"""
            },
            
            "midi_learn": {
                "description": "MIDI learn and mapping system",
                "features": [
                    "Dynamic CC assignment",
                    "MIDI learn mode",
                    "Parameter mapping with curves",
                    "Min/max range mapping",
                    "Smoothing and interpolation",
                    "Multiple CC sources per parameter",
                    "CC value scaling",
                    "Preset save/load for mappings"
                ],
                "code": """
// MIDI Learn System
class MIDILearnSystem
{
public:
    struct ParameterMapping
    {
        int ccNumber;
        float minValue;
        float maxValue;
        float smoothingFactor; // 0.0 = instant, 1.0 = very smooth
        
        enum CurveType
        {
            Linear,
            Exponential,
            Logarithmic,
            SCurve
        };
        CurveType curve;
        
        float currentValue;
        float targetValue;
    };
    
    void enableLearnMode(int parameterId)
    {
        learnModeActive = true;
        learnParameterId = parameterId;
    }
    
    void disableLearnMode()
    {
        learnModeActive = false;
        learnParameterId = -1;
    }
    
    void processMIDIMessage(const juce::MidiMessage& message)
    {
        if (message.isController())
        {
            int ccNumber = message.getControllerNumber();
            int value = message.getControllerValue();
            
            if (learnModeActive)
            {
                // Assign this CC to the parameter waiting for assignment
                assignCCToParameter(learnParameterId, ccNumber);
                disableLearnMode();
            }
            else
            {
                // Update any parameters mapped to this CC
                updateMappedParameters(ccNumber, value);
            }
        }
    }
    
    void assignCCToParameter(int parameterId, int ccNumber)
    {
        // Create or update mapping
        ParameterMapping mapping;
        mapping.ccNumber = ccNumber;
        mapping.minValue = 0.0f;
        mapping.maxValue = 1.0f;
        mapping.smoothingFactor = 0.1f; // 10% smoothing
        mapping.curve = ParameterMapping::Linear;
        mapping.currentValue = 0.0f;
        mapping.targetValue = 0.0f;
        
        mappings[parameterId] = mapping;
    }
    
    void updateMappedParameters(int ccNumber, int ccValue)
    {
        float normalizedValue = ccValue / 127.0f;
        
        for (auto& [parameterId, mapping] : mappings)
        {
            if (mapping.ccNumber == ccNumber)
            {
                // Apply curve
                float scaledValue = applyCurve(normalizedValue, mapping.curve);
                
                // Apply min/max range
                mapping.targetValue = mapping.minValue + 
                                     scaledValue * (mapping.maxValue - mapping.minValue);
                
                // Smooth parameter changes
                if (mapping.smoothingFactor > 0.0f)
                {
                    mapping.currentValue = mapping.currentValue * (1.0f - mapping.smoothingFactor) +
                                          mapping.targetValue * mapping.smoothingFactor;
                }
                else
                {
                    mapping.currentValue = mapping.targetValue;
                }
                
                // Update the actual parameter
                setParameter(parameterId, mapping.currentValue);
            }
        }
    }
    
    float applyCurve(float input, ParameterMapping::CurveType curve)
    {
        switch (curve)
        {
            case ParameterMapping::Linear:
                return input;
            
            case ParameterMapping::Exponential:
                // Exponential curve (faster at high values)
                return input * input;
            
            case ParameterMapping::Logarithmic:
                // Logarithmic curve (faster at low values)
                return std::sqrt(input);
            
            case ParameterMapping::SCurve:
                // S-curve (slow at ends, fast in middle)
                return 0.5f * (std::sin((input - 0.5f) * juce::MathConstants<float>::pi) + 1.0f);
            
            default:
                return input;
        }
    }
    
    void setMappingRange(int parameterId, float minValue, float maxValue)
    {
        if (mappings.find(parameterId) != mappings.end())
        {
            mappings[parameterId].minValue = minValue;
            mappings[parameterId].maxValue = maxValue;
        }
    }
    
    void setMappingCurve(int parameterId, ParameterMapping::CurveType curve)
    {
        if (mappings.find(parameterId) != mappings.end())
        {
            mappings[parameterId].curve = curve;
        }
    }
    
    void setSmoothing(int parameterId, float smoothing)
    {
        if (mappings.find(parameterId) != mappings.end())
        {
            mappings[parameterId].smoothingFactor = juce::jlimit(0.0f, 1.0f, smoothing);
        }
    }
    
    void clearMapping(int parameterId)
    {
        mappings.erase(parameterId);
    }
    
    void clearAllMappings()
    {
        mappings.clear();
    }
    
    juce::XmlElement* saveMapping()
    {
        // Save mapping to XML
        auto xml = std::make_unique<juce::XmlElement>("MIDIMappings");
        
        for (const auto& [parameterId, mapping] : mappings)
        {
            auto paramXml = xml->createNewChildElement("Parameter");
            paramXml->setAttribute("id", parameterId);
            paramXml->setAttribute("cc", mapping.ccNumber);
            paramXml->setAttribute("min", mapping.minValue);
            paramXml->setAttribute("max", mapping.maxValue);
            paramXml->setAttribute("curve", static_cast<int>(mapping.curve));
            paramXml->setAttribute("smoothing", mapping.smoothingFactor);
        }
        
        return xml.release();
    }
    
    void loadMapping(juce::XmlElement* xml)
    {
        // Load mapping from XML
        if (xml == nullptr || !xml->hasTagName("MIDIMappings"))
            return;
        
        clearAllMappings();
        
        for (auto* paramXml : xml->getChildIterator())
        {
            if (paramXml->hasTagName("Parameter"))
            {
                int parameterId = paramXml->getIntAttribute("id");
                
                ParameterMapping mapping;
                mapping.ccNumber = paramXml->getIntAttribute("cc");
                mapping.minValue = paramXml->getDoubleAttribute("min");
                mapping.maxValue = paramXml->getDoubleAttribute("max");
                mapping.curve = static_cast<ParameterMapping::CurveType>(
                    paramXml->getIntAttribute("curve"));
                mapping.smoothingFactor = paramXml->getDoubleAttribute("smoothing");
                
                mappings[parameterId] = mapping;
            }
        }
    }
    
private:
    std::map<int, ParameterMapping> mappings;
    bool learnModeActive = false;
    int learnParameterId = -1;
    
    void setParameter(int id, float value) {}
};
"""
            },
            
            "mpe_support": {
                "description": "MIDI Polyphonic Expression (MPE) implementation",
                "features": [
                    "Per-note pitch bend",
                    "Per-note pressure",
                    "Per-note timbre control",
                    "Lower/upper zone configuration",
                    "Master channel handling",
                    "MPE message parsing",
                    "Slide/glide between notes",
                    "Multi-dimensional control"
                ],
                "code": """
// MPE (MIDI Polyphonic Expression) Handler
class MPEHandler
{
public:
    struct MPENote
    {
        int noteNumber;
        int channel;           // Member channel (not master)
        float initialPitchBend; // Semitones
        float pressure;        // 0.0 to 1.0
        float timbre;          // 0.0 to 1.0 (CC 74)
        bool active;
    };
    
    void configureMPE(int numMemberChannels, int masterChannel = 1)
    {
        // MPE Configuration
        // Lower zone: Master channel 1, member channels 2-N
        // Upper zone: Master channel 16, member channels 15-N
        
        this->masterChannel = masterChannel;
        this->numMemberChannels = numMemberChannels;
        
        // Clear member channels
        for (int i = 0; i < 16; ++i)
        {
            memberChannelInUse[i] = false;
        }
    }
    
    void processMPEMessage(const juce::MidiMessage& message)
    {
        int channel = message.getChannel();
        
        if (channel == masterChannel)
        {
            // Master channel: global controls
            handleMasterChannel(message);
        }
        else if (isMemberChannel(channel))
        {
            // Member channel: per-note expression
            handleMemberChannel(message, channel);
        }
    }
    
    bool isMemberChannel(int channel)
    {
        // Check if channel is a member channel in the configured zone
        if (masterChannel == 1)
        {
            // Lower zone
            return channel > 1 && channel <= (1 + numMemberChannels);
        }
        else
        {
            // Upper zone
            return channel < 16 && channel >= (16 - numMemberChannels);
        }
    }
    
    void handleMasterChannel(const juce::MidiMessage& message)
    {
        // Master channel controls affect all notes
        if (message.isController())
        {
            int cc = message.getControllerNumber();
            float value = message.getControllerValue() / 127.0f;
            
            switch (cc)
            {
                case 1:  // Modulation (affects all notes)
                    globalModulation = value;
                    break;
                
                case 7:  // Volume
                    globalVolume = value;
                    break;
                
                case 64: // Sustain
                    globalSustain = (message.getControllerValue() >= 64);
                    break;
            }
        }
        else if (message.isPitchWheel())
        {
            // Master pitch bend (affects all notes)
            int value = message.getPitchWheelValue();
            globalPitchBend = ((value - 8192) / 8192.0f) * 48.0f; // ±48 semitones
        }
    }
    
    void handleMemberChannel(const juce::MidiMessage& message, int channel)
    {
        if (message.isNoteOn())
        {
            // Allocate this channel to the new note
            int noteNumber = message.getNoteNumber();
            float velocity = message.getVelocity() / 127.0f;
            
            MPENote note;
            note.noteNumber = noteNumber;
            note.channel = channel;
            note.initialPitchBend = 0.0f;
            note.pressure = velocity; // Initial pressure from velocity
            note.timbre = 0.5f;
            note.active = true;
            
            activeNotes[channel] = note;
            memberChannelInUse[channel] = true;
            
            // Trigger voice
            triggerMPENote(note);
        }
        else if (message.isNoteOff())
        {
            // Release note on this channel
            if (activeNotes.find(channel) != activeNotes.end())
            {
                releaseMPENote(activeNotes[channel]);
                activeNotes.erase(channel);
                memberChannelInUse[channel] = false;
            }
        }
        else if (message.isPitchWheel())
        {
            // Per-note pitch bend
            if (activeNotes.find(channel) != activeNotes.end())
            {
                int value = message.getPitchWheelValue();
                float bendSemitones = ((value - 8192) / 8192.0f) * 48.0f; // ±48 semitones
                
                activeNotes[channel].initialPitchBend = bendSemitones;
                updateNotePitchBend(activeNotes[channel]);
            }
        }
        else if (message.isChannelPressure())
        {
            // Per-note pressure (aftertouch)
            if (activeNotes.find(channel) != activeNotes.end())
            {
                float pressure = message.getChannelPressureValue() / 127.0f;
                activeNotes[channel].pressure = pressure;
                updateNotePressure(activeNotes[channel]);
            }
        }
        else if (message.isController())
        {
            // Per-note timbre (CC 74)
            if (activeNotes.find(channel) != activeNotes.end())
            {
                int cc = message.getControllerNumber();
                float value = message.getControllerValue() / 127.0f;
                
                if (cc == 74) // Brightness/Timbre
                {
                    activeNotes[channel].timbre = value;
                    updateNoteTimbre(activeNotes[channel]);
                }
            }
        }
    }
    
    int allocateMemberChannel()
    {
        // Find free member channel
        for (int i = 0; i < 16; ++i)
        {
            if (isMemberChannel(i) && !memberChannelInUse[i])
            {
                return i;
            }
        }
        
        // No free channels - steal oldest
        return masterChannel + 1; // Simplified
    }
    
    void handleSlide(int fromNote, int toNote)
    {
        // MPE supports smooth slides between notes
        // Maintain same member channel, change pitch bend
        
        for (auto& [channel, note] : activeNotes)
        {
            if (note.noteNumber == fromNote && note.active)
            {
                // Calculate pitch difference
                float pitchDiff = toNote - fromNote;
                note.initialPitchBend += pitchDiff;
                
                updateNotePitchBend(note);
            }
        }
    }
    
private:
    int masterChannel = 1;
    int numMemberChannels = 15;
    std::map<int, MPENote> activeNotes; // Channel -> Note
    std::array<bool, 16> memberChannelInUse{};
    
    float globalModulation = 0.0f;
    float globalVolume = 1.0f;
    bool globalSustain = false;
    float globalPitchBend = 0.0f;
    
    void triggerMPENote(const MPENote& note) {}
    void releaseMPENote(const MPENote& note) {}
    void updateNotePitchBend(const MPENote& note) {}
    void updateNotePressure(const MPENote& note) {}
    void updateNoteTimbre(const MPENote& note) {}
};
"""
            }
        }
    
    def get_knowledge(self, category: str) -> dict:
        """Retrieve knowledge for a specific category"""
        return self.knowledge.get(category, {})
    
    def get_all_categories(self) -> list:
        """Get list of all knowledge categories"""
        return list(self.knowledge.keys())
