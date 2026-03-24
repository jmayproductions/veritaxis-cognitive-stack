"""JUCE Development Patterns Knowledge Base.

Comprehensive patterns for professional plugin development based on:
- Code Your Own Synth Plug-Ins With C++ and JUCE (Matthijs Hollemans)
- JUCE framework best practices
- Production-ready voice management and synthesis patterns
"""

from typing import Dict, List, Optional

# Voice Management Patterns
VOICE_MANAGEMENT = {
    "complete_synth_voice": {
        "description": "Full SynthesiserVoice implementation with envelope, pitch bend, modulation",
        "use_case": "Polyphonic synthesizer voices",
        "code": """
class MySynthVoice : public juce::SynthesiserVoice
{
public:
    MySynthVoice() {}
    
    bool canPlaySound(juce::SynthesiserSound* sound) override
    {
        return dynamic_cast<MySynthSound*>(sound) != nullptr;
    }
    
    void startNote(int midiNoteNumber, 
                   float velocity,
                   juce::SynthesiserSound* sound,
                   int currentPitchWheelPosition) override
    {
        currentAngle = 0.0;
        level = velocity * 0.15;
        tailOff = 0.0;
        
        // Calculate frequency from MIDI note
        auto cyclesPerSecond = juce::MidiMessage::getMidiNoteInHertz(midiNoteNumber);
        auto cyclesPerSample = cyclesPerSecond / getSampleRate();
        angleDelta = cyclesPerSample * juce::MathConstants<double>::twoPi;
        
        // Apply pitch bend
        auto pitchBend = (currentPitchWheelPosition - 8192) / 8192.0;
        angleDelta *= std::pow(2.0, pitchBend * pitchBendSemitones / 12.0);
        
        // Start envelope
        adsr.noteOn();
    }
    
    void stopNote(float velocity, bool allowTailOff) override
    {
        if (allowTailOff)
        {
            adsr.noteOff();
        }
        else
        {
            clearCurrentNote();
            angleDelta = 0.0;
        }
    }
    
    void pitchWheelMoved(int newPitchWheelValue) override
    {
        auto pitchBend = (newPitchWheelValue - 8192) / 8192.0;
        
        if (auto* sound = getCurrentlyPlayingSound().get())
        {
            auto baseFreq = juce::MidiMessage::getMidiNoteInHertz(getCurrentlyPlayingNote());
            auto cyclesPerSecond = baseFreq * std::pow(2.0, pitchBend * pitchBendSemitones / 12.0);
            auto cyclesPerSample = cyclesPerSecond / getSampleRate();
            angleDelta = cyclesPerSample * juce::MathConstants<double>::twoPi;
        }
    }
    
    void controllerMoved(int controllerNumber, int newControllerValue) override
    {
        if (controllerNumber == 1) // Modulation wheel
        {
            modulation = newControllerValue / 127.0f;
        }
    }
    
    void renderNextBlock(juce::AudioBuffer<float>& outputBuffer,
                        int startSample,
                        int numSamples) override
    {
        if (angleDelta == 0.0)
            return;
            
        while (--numSamples >= 0)
        {
            auto currentSample = (float)(std::sin(currentAngle) * level);
            currentSample *= adsr.getNextSample();
            
            for (auto i = outputBuffer.getNumChannels(); --i >= 0;)
                outputBuffer.addSample(i, startSample, currentSample);
                
            currentAngle += angleDelta;
            ++startSample;
            
            if (!adsr.isActive())
            {
                clearCurrentNote();
                angleDelta = 0.0;
                break;
            }
        }
    }
    
private:
    double currentAngle = 0.0;
    double angleDelta = 0.0;
    double level = 0.0;
    double tailOff = 0.0;
    float modulation = 0.0f;
    const double pitchBendSemitones = 2.0;
    
    juce::ADSR adsr;
};
""",
        "key_features": [
            "Pitch bend support (+/- 2 semitones)",
            "ADSR envelope integration",
            "Modulation wheel handling",
            "Proper voice cleanup"
        ]
    },
    "legato_voice": {
        "description": "Monophonic voice with legato/portamento support",
        "use_case": "Lead synths, monophonic synthesizers",
        "code": """
class LegatoSynthVoice : public juce::SynthesiserVoice
{
public:
    void startNote(int midiNoteNumber, 
                   float velocity,
                   juce::SynthesiserSound* sound,
                   int currentPitchWheelPosition) override
    {
        if (isVoiceActive() && legatoMode)
        {
            // Legato: Don't retrigger envelope
            auto cyclesPerSecond = juce::MidiMessage::getMidiNoteInHertz(midiNoteNumber);
            auto cyclesPerSample = cyclesPerSecond / getSampleRate();
            targetAngleDelta = cyclesPerSample * juce::MathConstants<double>::twoPi;
            isGliding = true;
        }
        else
        {
            // Normal note start
            currentAngle = 0.0;
            level = velocity * 0.15;
            angleDelta = calculateAngleDelta(midiNoteNumber);
            targetAngleDelta = angleDelta;
            isGliding = false;
            adsr.noteOn();
        }
        
        currentNote = midiNoteNumber;
        currentVelocity = velocity;
    }
    
    void renderNextBlock(juce::AudioBuffer<float>& outputBuffer,
                        int startSample,
                        int numSamples) override
    {
        if (angleDelta == 0.0)
            return;
            
        while (--numSamples >= 0)
        {
            // Handle glide/portamento
            if (isGliding)
            {
                angleDelta += (targetAngleDelta - angleDelta) * glideRate;
                if (std::abs(targetAngleDelta - angleDelta) < 0.0001)
                {
                    angleDelta = targetAngleDelta;
                    isGliding = false;
                }
            }
            
            auto currentSample = (float)(std::sin(currentAngle) * level);
            currentSample *= adsr.getNextSample();
            
            for (auto i = outputBuffer.getNumChannels(); --i >= 0;)
                outputBuffer.addSample(i, startSample, currentSample);
                
            currentAngle += angleDelta;
            ++startSample;
            
            if (!adsr.isActive())
            {
                clearCurrentNote();
                angleDelta = 0.0;
                break;
            }
        }
    }
    
    void setLegatoMode(bool shouldUseLegato) { legatoMode = shouldUseLegato; }
    void setGlideRate(float rate) { glideRate = juce::jlimit(0.0f, 1.0f, rate); }
    
    bool canPlaySound(juce::SynthesiserSound* sound) override { return true; }
    void stopNote(float, bool allowTailOff) override
    {
        if (allowTailOff)
            adsr.noteOff();
        else
            clearCurrentNote();
    }
    void pitchWheelMoved(int) override {}
    void controllerMoved(int, int) override {}
    
private:
    bool legatoMode = false;
    bool isGliding = false;
    double targetAngleDelta = 0.0;
    float glideRate = 0.1f;
    int currentNote = -1;
    float currentVelocity = 0.0f;
    double currentAngle = 0.0;
    double angleDelta = 0.0;
    double level = 0.0;
    juce::ADSR adsr;
    
    double calculateAngleDelta(int midiNote)
    {
        auto freq = juce::MidiMessage::getMidiNoteInHertz(midiNote);
        return (freq / getSampleRate()) * juce::MathConstants<double>::twoPi;
    }
};
""",
        "key_features": [
            "Legato mode (no envelope retrigger)",
            "Portamento/glide between notes",
            "Monophonic behavior",
            "Smooth pitch transitions"
        ]
    },
    "voice_stealing": {
        "description": "Intelligent voice stealing algorithm",
        "use_case": "Polyphonic synthesizers with limited voices",
        "code": """
juce::SynthesiserVoice* findVoiceToSteal(juce::SynthesiserSound* soundToPlay,
                                         int midiChannel,
                                         int midiNoteNumber) const
{
    // Strategy 1: Find oldest released voice
    juce::SynthesiserVoice* oldestReleasedVoice = nullptr;
    uint32_t oldestReleaseTime = 0xffffffff;
    
    for (auto* voice : voices)
    {
        if (!voice->isVoiceActive() && voice->wasStartedBefore(oldestReleaseTime))
        {
            oldestReleasedVoice = voice;
            oldestReleaseTime = voice->getStartTime();
        }
    }
    
    if (oldestReleasedVoice != nullptr)
        return oldestReleasedVoice;
        
    // Strategy 2: Find lowest velocity playing voice
    juce::SynthesiserVoice* lowestVelocityVoice = nullptr;
    float lowestVelocity = 1.0f;
    
    for (auto* voice : voices)
    {
        if (voice->isPlayingChannel(midiChannel) &&
            voice->canPlaySound(soundToPlay))
        {
            auto velocity = voice->getCurrentVelocity();
            if (velocity < lowestVelocity)
            {
                lowestVelocity = velocity;
                lowestVelocityVoice = voice;
            }
        }
    }
    
    if (lowestVelocityVoice != nullptr)
        return lowestVelocityVoice;
        
    // Strategy 3: Steal oldest voice
    return voices.getFirst();
}
""",
        "strategies": [
            "1. Steal oldest released voice (best)",
            "2. Steal lowest velocity voice",
            "3. Steal oldest voice (fallback)"
        ]
    }
}

# Synthesizer Setup Patterns
SYNTHESISER_SETUP = {
    "basic_synth_setup": {
        "description": "Complete synthesizer setup in AudioProcessor",
        "code": """
class MySynthSound : public juce::SynthesiserSound
{
public:
    MySynthSound() {}
    bool appliesToNote(int) override { return true; }
    bool appliesToChannel(int) override { return true; }
};

class MyAudioProcessor : public juce::AudioProcessor
{
public:
    MyAudioProcessor()
    {
        // Add synth sound
        synth.addSound(new MySynthSound());
        
        // Add voices for polyphony
        for (int i = 0; i < numVoices; ++i)
            synth.addVoice(new MySynthVoice());
    }
    
    void prepareToPlay(double sampleRate, int samplesPerBlock) override
    {
        synth.setCurrentPlaybackSampleRate(sampleRate);
        
        // Configure each voice
        for (int i = 0; i < synth.getNumVoices(); ++i)
        {
            if (auto* voice = dynamic_cast<MySynthVoice*>(synth.getVoice(i)))
            {
                voice->prepare(sampleRate);
            }
        }
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer,
                     juce::MidiBuffer& midiMessages) override
    {
        juce::ScopedNoDenormals noDenormals;
        buffer.clear();
        
        // Render synth
        synth.renderNextBlock(buffer, midiMessages, 0, buffer.getNumSamples());
    }
    
    void releaseResources() override
    {
        synth.allNotesOff(0, false);
    }
    
private:
    juce::Synthesiser synth;
    static constexpr int numVoices = 8;
};
""",
        "polyphony_recommendations": {
            "simple_synth": 8,
            "complex_synth": 16,
            "pad_synth": 32,
            "mono_synth": 1
        }
    },
    "midi_handling": {
        "description": "Complete MIDI message processing",
        "code": """
void processMidiMessage(const juce::MidiMessage& message)
{
    if (message.isNoteOn())
    {
        synth.noteOn(message.getChannel(),
                    message.getNoteNumber(),
                    message.getFloatVelocity());
    }
    else if (message.isNoteOff())
    {
        synth.noteOff(message.getChannel(),
                     message.getNoteNumber(),
                     message.getFloatVelocity(),
                     true); // allowTailOff
    }
    else if (message.isPitchWheel())
    {
        synth.handlePitchWheel(message.getChannel(),
                              message.getPitchWheelValue());
    }
    else if (message.isAftertouch())
    {
        synth.handleAftertouch(message.getChannel(),
                              message.getNoteNumber(),
                              message.getAfterTouchValue());
    }
    else if (message.isChannelPressure())
    {
        synth.handleChannelPressure(message.getChannel(),
                                   message.getChannelPressureValue());
    }
    else if (message.isController())
    {
        synth.handleController(message.getChannel(),
                              message.getControllerNumber(),
                              message.getControllerValue());
    }
    else if (message.isAllNotesOff() || message.isAllSoundOff())
    {
        synth.allNotesOff(message.getChannel(), true);
    }
}
""",
        "supported_messages": [
            "Note On/Off",
            "Pitch Bend",
            "Polyphonic Aftertouch",
            "Channel Pressure",
            "Control Change",
            "All Notes Off"
        ]
    }
}

# Parameter Management Patterns
PARAMETER_MANAGEMENT = {
    "apvts_setup": {
        "description": "AudioProcessorValueTreeState complete setup",
        "code": """
juce::AudioProcessorValueTreeState::ParameterLayout createParameterLayout()
{
    juce::AudioProcessorValueTreeState::ParameterLayout layout;
    
    // Float parameter with range
    layout.add(std::make_unique<juce::AudioParameterFloat>(
        "cutoff",
        "Cutoff",
        juce::NormalisableRange<float>(20.0f, 20000.0f, 1.0f, 0.3f),
        1000.0f,
        juce::AudioParameterFloatAttributes()
            .withLabel("Hz")
            .withCategory(juce::AudioProcessorParameter::genericParameter)
    ));
    
    // Choice parameter
    layout.add(std::make_unique<juce::AudioParameterChoice>(
        "filterType",
        "Filter Type",
        juce::StringArray{"Lowpass", "Highpass", "Bandpass", "Notch"},
        0
    ));
    
    // Boolean parameter
    layout.add(std::make_unique<juce::AudioParameterBool>(
        "bypass",
        "Bypass",
        false
    ));
    
    // Int parameter
    layout.add(std::make_unique<juce::AudioParameterInt>(
        "voices",
        "Voices",
        1,
        16,
        8
    ));
    
    return layout;
}

class MyAudioProcessor : public juce::AudioProcessor
{
public:
    MyAudioProcessor()
        : apvts(*this, nullptr, "Parameters", createParameterLayout())
    {
        // Attach parameters to atomic values for audio thread
        cutoffParam = apvts.getRawParameterValue("cutoff");
        filterTypeParam = apvts.getRawParameterValue("filterType");
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer&) override
    {
        // Read parameters (thread-safe)
        float cutoff = cutoffParam->load();
        int filterType = static_cast<int>(filterTypeParam->load());
        
        // Use in processing...
    }
    
private:
    juce::AudioProcessorValueTreeState apvts;
    std::atomic<float>* cutoffParam = nullptr;
    std::atomic<float>* filterTypeParam = nullptr;
};
""",
        "parameter_types": {
            "AudioParameterFloat": "Continuous values (frequency, gain, etc.)",
            "AudioParameterChoice": "Discrete options (filter types, modes)",
            "AudioParameterBool": "On/off switches",
            "AudioParameterInt": "Integer values (voice count, steps)"
        }
    },
    "parameter_smoothing": {
        "description": "Smooth parameter changes to avoid clicks",
        "code": """
class SmoothedParameter
{
public:
    void prepare(double sampleRate, float rampLengthMs = 50.0f)
    {
        smoother.reset(sampleRate, rampLengthMs / 1000.0);
    }
    
    void setTargetValue(float newValue)
    {
        smoother.setTargetValue(newValue);
    }
    
    float getNextValue()
    {
        return smoother.getNextValue();
    }
    
    float getCurrentValue() const
    {
        return smoother.getCurrentValue();
    }
    
private:
    juce::SmoothedValue<float> smoother;
};

// Usage in processBlock
void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer&) override
{
    // Update target when parameter changes
    if (cutoffParam->load() != smoothedCutoff.getCurrentValue())
        smoothedCutoff.setTargetValue(cutoffParam->load());
    
    for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
    {
        float currentCutoff = smoothedCutoff.getNextValue();
        filter.setCutoff(currentCutoff);
        
        // Process sample...
    }
}
""",
        "smoothing_times": {
            "fast": "10-20ms (modulation, LFO)",
            "normal": "50ms (cutoff, resonance)",
            "slow": "100-200ms (gain, level)"
        }
    }
}

# Best Practices
BEST_PRACTICES = {
    "real_time_safety": [
        "NEVER allocate memory in processBlock()",
        "NEVER use locks/mutexes in audio thread",
        "Pre-allocate all buffers in prepareToPlay()",
        "Use atomic operations for parameter communication",
        "Avoid conditionals in inner loops",
        "Use juce::ScopedNoDenormals",
        "Minimize function calls in hot paths"
    ],
    "voice_management": [
        "Typical polyphony: 8-16 voices for complex synths",
        "Use voice stealing for limited polyphony",
        "Always check if envelope is active before continuing",
        "Clear voice state in stopNote()",
        "Support sustain pedal (CC 64)",
        "Implement proper pitch bend range"
    ],
    "midi_handling": [
        "Process all MIDI in order",
        "Support standard CCs (1=mod, 64=sustain, 74=cutoff)",
        "Handle All Notes Off correctly",
        "Implement sample-accurate MIDI timing",
        "Support pitch bend (typically +/- 2 semitones)"
    ],
    "common_pitfalls": [
        "Forgetting to call clearCurrentNote() in stopNote()",
        "Not checking for denormals (causes CPU spikes)",
        "Allocating in audio thread (causes dropouts)",
        "Not smoothing parameter changes (causes clicks)",
        "Missing prepareToPlay() initialization",
        "Incorrect voice stealing (steals wrong voice)",
        "Not supporting All Notes Off"
    ]
}


class JUCEDevelopmentKnowledgeBase:
    """Knowledge base for JUCE plugin development patterns."""
    
    def __init__(self):
        self.voice_patterns = VOICE_MANAGEMENT
        self.synth_setup = SYNTHESISER_SETUP
        self.parameters = PARAMETER_MANAGEMENT
        self.best_practices = BEST_PRACTICES
    
    def get_voice_pattern(self, pattern_type: str) -> Optional[Dict]:
        """Get voice management pattern by type."""
        return self.voice_patterns.get(pattern_type)
    
    def get_synth_setup_pattern(self, pattern_type: str) -> Optional[Dict]:
        """Get synthesizer setup pattern."""
        return self.synth_setup.get(pattern_type)
    
    def get_parameter_pattern(self, pattern_type: str) -> Optional[Dict]:
        """Get parameter management pattern."""
        return self.parameters.get(pattern_type)
    
    def get_best_practices(self, category: str) -> List[str]:
        """Get best practices for a category."""
        return self.best_practices.get(category, [])
    
    def get_all_voice_patterns(self) -> List[str]:
        """List all available voice patterns."""
        return list(self.voice_patterns.keys())
    
    def get_polyphony_recommendation(self, synth_type: str) -> int:
        """Get recommended voice count for synth type."""
        recommendations = self.synth_setup["basic_synth_setup"]["polyphony_recommendations"]
        return recommendations.get(synth_type, 8)
