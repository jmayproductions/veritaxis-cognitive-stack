"""
JUCE Framework Knowledge Base
Contains JUCE AudioProcessor architecture and VST development patterns
"""

class JUCEFrameworkKnowledgeBase:
    """Knowledge base for JUCE plugin development"""
    
    def __init__(self):
        self.knowledge = {
            "audioprocessor_architecture": {
                "description": "JUCE AudioProcessor structure and lifecycle",
                "features": [
                    "AudioProcessor lifecycle",
                    "ProcessBlock pattern",
                    "Parameter management",
                    "State save/restore",
                    "MIDI event handling",
                    "Thread safety",
                    "Real-time constraints",
                    "Host communication"
                ],
                "code": """
// JUCE AudioProcessor Architecture
class AudioProcessorArchitecture
{
public:
    // Core AudioProcessor pattern
    class SynthProcessor : public juce::AudioProcessor
    {
    public:
        SynthProcessor()
        {
            // Initialize parameters
            addParameter(new juce::AudioParameterFloat("gain", "Gain", 
                                                      0.0f, 1.0f, 0.7f));
        }
        
        void prepareToPlay(double sampleRate, int samplesPerBlock) override
        {
            // Called before playback starts
            // Initialize DSP components
            synthEngine.setSampleRate(sampleRate);
            synthEngine.setMaxBlockSize(samplesPerBlock);
        }
        
        void processBlock(juce::AudioBuffer<float>& buffer, 
                         juce::MidiBuffer& midiMessages) override
        {
            // Clear output buffer
            buffer.clear();
            
            // Process MIDI events with sample-accurate timing
            for (const auto metadata : midiMessages)
            {
                auto message = metadata.getMessage();
                int samplePosition = metadata.samplePosition;
                
                if (message.isNoteOn())
                {
                    synthEngine.noteOn(message.getNoteNumber(), 
                                      message.getVelocity(),
                                      samplePosition);
                }
                else if (message.isNoteOff())
                {
                    synthEngine.noteOff(message.getNoteNumber(), 
                                       samplePosition);
                }
                else if (message.isPitchWheel())
                {
                    synthEngine.setPitchBend(message.getPitchWheelValue());
                }
                else if (message.isController())
                {
                    handleControlChange(message.getControllerNumber(),
                                      message.getControllerValue());
                }
            }
            
            // Render audio
            synthEngine.render(buffer);
        }
        
        void releaseResources() override
        {
            // Called when playback stops
            // Release any resources
            synthEngine.reset();
        }
        
        // State management for DAW save/recall
        void getStateInformation(juce::MemoryBlock& destData) override
        {
            // Save parameter values
            auto xml = std::make_unique<juce::XmlElement>("PluginState");
            
            for (auto* param : getParameters())
            {
                if (auto* p = dynamic_cast<juce::AudioProcessorParameter*>(param))
                {
                    xml->setAttribute(p->getName(32), p->getValue());
                }
            }
            
            copyXmlToBinary(*xml, destData);
        }
        
        void setStateInformation(const void* data, int sizeInBytes) override
        {
            // Restore parameter values
            auto xml = getXmlFromBinary(data, sizeInBytes);
            
            if (xml != nullptr)
            {
                for (auto* param : getParameters())
                {
                    if (auto* p = dynamic_cast<juce::AudioProcessorParameter*>(param))
                    {
                        p->setValue((float)xml->getDoubleAttribute(p->getName(32), 
                                                                   p->getValue()));
                    }
                }
            }
        }
        
        juce::AudioProcessorEditor* createEditor() override
        {
            return new SynthEditor(*this);
        }
        
        bool hasEditor() const override { return true; }
        
    private:
        SynthEngine synthEngine;
        
        void handleControlChange(int ccNumber, int value)
        {
            if (ccNumber == 1)  // Mod wheel
            {
                synthEngine.setModulation(value / 127.0f);
            }
            else if (ccNumber == 64)  // Sustain pedal
            {
                synthEngine.setSustain(value >= 64);
            }
        }
    };
};
"""
            },
            
            "parameter_management": {
                "description": "JUCE parameter system and automation",
                "features": [
                    "AudioParameterFloat/Int/Bool/Choice",
                    "Parameter ranges and skew",
                    "Value smoothing",
                    "Automation recording",
                    "Parameter attachments",
                    "Thread-safe updates",
                    "Normalized values",
                    "String conversions"
                ],
                "code": """
// JUCE Parameter Management
class ParameterManagement
{
public:
    class ParameterSystem
    {
    public:
        // Create parameters with proper ranges
        void createParameters(juce::AudioProcessor& processor)
        {
            using namespace juce;
            
            // Float parameter with skew factor
            auto gainParam = std::make_unique<AudioParameterFloat>(
                "gain",                    // Parameter ID
                "Gain",                    // Display name
                NormalisableRange<float>(
                    0.0f,                  // Min
                    1.0f,                  // Max
                    0.01f,                 // Step
                    1.0f),                 // Skew (1.0 = linear)
                0.7f);                     // Default value
            
            // Float parameter with decibel range
            auto volumeParam = std::make_unique<AudioParameterFloat>(
                "volume",
                "Volume",
                NormalisableRange<float>(-60.0f, 12.0f, 0.1f),
                0.0f,
                "dB",                      // Unit label
                AudioProcessorParameter::genericParameter,
                [](float value, int) { 
                    return String(value, 1) + " dB"; 
                });
            
            // Choice parameter for waveform selection
            auto waveParam = std::make_unique<AudioParameterChoice>(
                "waveform",
                "Waveform",
                StringArray{"Sine", "Saw", "Square", "Triangle"},
                0);                        // Default index
            
            // Boolean parameter for switch
            auto filterEnableParam = std::make_unique<AudioParameterBool>(
                "filterEnable",
                "Filter Enable",
                true);                     // Default state
            
            // Integer parameter
            auto voicesParam = std::make_unique<AudioParameterInt>(
                "voices",
                "Voices",
                1, 16,                     // Min, Max
                8);                        // Default
            
            processor.addParameter(gainParam.release());
            processor.addParameter(volumeParam.release());
            processor.addParameter(waveParam.release());
            processor.addParameter(filterEnableParam.release());
            processor.addParameter(voicesParam.release());
        }
    };
    
    class ParameterSmoother
    {
    public:
        // Smooth parameter changes to avoid clicks
        
        void prepare(double sampleRate, int samplesPerBlock)
        {
            this->sampleRate = sampleRate;
            
            // 20ms smoothing time
            smoothingTime = 0.02;
            reset();
        }
        
        void reset()
        {
            currentValue = targetValue;
        }
        
        void setTargetValue(float newTarget)
        {
            targetValue = newTarget;
            
            // Calculate coefficient for exponential smoothing
            float numSamples = smoothingTime * sampleRate;
            coefficient = 1.0f - std::exp(-1.0f / numSamples);
        }
        
        float getNextValue()
        {
            // Exponential smoothing
            currentValue += (targetValue - currentValue) * coefficient;
            return currentValue;
        }
        
        float getCurrentValue() const { return currentValue; }
        
    private:
        float currentValue = 0.0f;
        float targetValue = 0.0f;
        float coefficient = 0.0f;
        double sampleRate = 44100.0;
        double smoothingTime = 0.02;
    };
    
    class ParameterConverter
    {
    public:
        // Common parameter conversions
        
        // Linear to decibels
        static float linearToDecibels(float linear)
        {
            return 20.0f * std::log10(std::max(linear, 0.0001f));
        }
        
        // Decibels to linear
        static float decibelsToLinear(float db)
        {
            return std::pow(10.0f, db / 20.0f);
        }
        
        // MIDI note to frequency
        static float midiNoteToFrequency(int midiNote)
        {
            return 440.0f * std::pow(2.0f, (midiNote - 69) / 12.0f);
        }
        
        // Frequency to MIDI note
        static float frequencyToMidiNote(float frequency)
        {
            return 69.0f + 12.0f * std::log2(frequency / 440.0f);
        }
        
        // 0-1 to -1 to +1 (for pan)
        static float normalizedToBipolar(float normalized)
        {
            return normalized * 2.0f - 1.0f;
        }
    };
};
"""
            },
            
            "audio_buffer_processing": {
                "description": "Audio buffer manipulation and DSP patterns",
                "features": [
                    "Buffer access methods",
                    "Channel processing",
                    "Sample-accurate MIDI",
                    "Stereo processing",
                    "Buffer clearing",
                    "Channel copying",
                    "RMS calculation",
                    "Clipping protection"
                ],
                "code": """
// Audio Buffer Processing Patterns
class AudioBufferProcessing
{
public:
    class BufferOperations
    {
    public:
        // Process audio buffer
        void processBuffer(juce::AudioBuffer<float>& buffer)
        {
            int numChannels = buffer.getNumChannels();
            int numSamples = buffer.getNumSamples();
            
            // Method 1: Pointer-based access (fast)
            for (int channel = 0; channel < numChannels; ++channel)
            {
                float* channelData = buffer.getWritePointer(channel);
                
                for (int sample = 0; sample < numSamples; ++sample)
                {
                    channelData[sample] *= 0.5f;  // Reduce volume
                }
            }
            
            // Method 2: Sample-by-sample access
            for (int sample = 0; sample < numSamples; ++sample)
            {
                for (int channel = 0; channel < numChannels; ++channel)
                {
                    float sampleValue = buffer.getSample(channel, sample);
                    sampleValue = processSample(sampleValue);
                    buffer.setSample(channel, sample, sampleValue);
                }
            }
        }
        
        // Sample-accurate MIDI event processing
        void processSampleAccurate(juce::AudioBuffer<float>& buffer,
                                   juce::MidiBuffer& midiMessages)
        {
            int numSamples = buffer.getNumSamples();
            int samplePos = 0;
            
            for (const auto metadata : midiMessages)
            {
                int eventPos = metadata.samplePosition;
                
                // Process audio up to this event
                if (eventPos > samplePos)
                {
                    renderAudio(buffer, samplePos, eventPos);
                    samplePos = eventPos;
                }
                
                // Handle MIDI event
                handleMidiEvent(metadata.getMessage());
            }
            
            // Process remaining samples
            if (samplePos < numSamples)
            {
                renderAudio(buffer, samplePos, numSamples);
            }
        }
        
        // Stereo processing with constant-power panning
        void processStereo(juce::AudioBuffer<float>& buffer, float pan)
        {
            // pan: -1.0 (left) to +1.0 (right)
            
            if (buffer.getNumChannels() < 2)
                return;
            
            float* leftChannel = buffer.getWritePointer(0);
            float* rightChannel = buffer.getWritePointer(1);
            
            // Constant-power pan law
            float angle = (pan + 1.0f) * 0.25f * juce::MathConstants<float>::pi;
            float leftGain = std::cos(angle);
            float rightGain = std::sin(angle);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float monoSample = (leftChannel[i] + rightChannel[i]) * 0.5f;
                leftChannel[i] = monoSample * leftGain;
                rightChannel[i] = monoSample * rightGain;
            }
        }
        
    private:
        float processSample(float input)
        {
            // DSP processing here
            return input;
        }
        
        void renderAudio(juce::AudioBuffer<float>& buffer, 
                        int startSample, int endSample)
        {
            // Render audio samples
        }
        
        void handleMidiEvent(const juce::MidiMessage& message) {}
    };
    
    class AudioSafety
    {
    public:
        // Protect against NaN and infinity
        static void sanitizeBuffer(juce::AudioBuffer<float>& buffer)
        {
            for (int channel = 0; channel < buffer.getNumChannels(); ++channel)
            {
                float* channelData = buffer.getWritePointer(channel);
                
                for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
                {
                    float value = channelData[sample];
                    
                    // Check for NaN or infinity
                    if (!std::isfinite(value))
                    {
                        channelData[sample] = 0.0f;
                    }
                    
                    // Soft clipping
                    channelData[sample] = std::tanh(value);
                }
            }
        }
        
        // Calculate RMS level
        static float calculateRMS(const juce::AudioBuffer<float>& buffer)
        {
            float sum = 0.0f;
            int totalSamples = 0;
            
            for (int channel = 0; channel < buffer.getNumChannels(); ++channel)
            {
                const float* channelData = buffer.getReadPointer(channel);
                
                for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
                {
                    float value = channelData[sample];
                    sum += value * value;
                    totalSamples++;
                }
            }
            
            return std::sqrt(sum / totalSamples);
        }
    };
};
"""
            },
            
            "voice_management": {
                "description": "Polyphonic voice allocation and management",
                "features": [
                    "Voice stealing algorithms",
                    "Note priority modes",
                    "Polyphony limiting",
                    "Voice state tracking",
                    "Legato/mono modes",
                    "Glide/portamento",
                    "Unison/detune",
                    "Voice recycling"
                ],
                "code": """
// Voice Management System
class VoiceManagement
{
public:
    struct Voice
    {
        bool active = false;
        int midiNote = -1;
        float frequency = 0.0f;
        float velocity = 0.0f;
        int age = 0;  // For voice stealing
        
        // DSP components
        Oscillator oscillator;
        ADSREnvelope envelope;
        Filter filter;
    };
    
    class VoiceAllocator
    {
    public:
        VoiceAllocator(int maxVoices = 8)
        {
            voices.resize(maxVoices);
        }
        
        Voice* noteOn(int midiNote, float velocity)
        {
            // First, try to find an inactive voice
            for (auto& voice : voices)
            {
                if (!voice.active)
                {
                    activateVoice(voice, midiNote, velocity);
                    return &voice;
                }
            }
            
            // All voices active, steal oldest voice
            Voice* oldestVoice = findOldestVoice();
            if (oldestVoice != nullptr)
            {
                activateVoice(*oldestVoice, midiNote, velocity);
                return oldestVoice;
            }
            
            return nullptr;
        }
        
        void noteOff(int midiNote)
        {
            for (auto& voice : voices)
            {
                if (voice.active && voice.midiNote == midiNote)
                {
                    voice.envelope.release();
                    // Voice will become inactive when envelope finishes
                }
            }
        }
        
        void allNotesOff()
        {
            for (auto& voice : voices)
            {
                if (voice.active)
                {
                    voice.envelope.release();
                }
            }
        }
        
        void render(juce::AudioBuffer<float>& buffer)
        {
            for (auto& voice : voices)
            {
                if (voice.active)
                {
                    renderVoice(voice, buffer);
                    
                    // Increment age for voice stealing
                    voice.age++;
                    
                    // Deactivate if envelope finished
                    if (!voice.envelope.isActive())
                    {
                        voice.active = false;
                    }
                }
            }
        }
        
    private:
        std::vector<Voice> voices;
        
        void activateVoice(Voice& voice, int midiNote, float velocity)
        {
            voice.active = true;
            voice.midiNote = midiNote;
            voice.velocity = velocity;
            voice.age = 0;
            
            // Calculate frequency from MIDI note
            voice.frequency = 440.0f * std::pow(2.0f, (midiNote - 69) / 12.0f);
            
            // Reset and trigger envelope
            voice.envelope.reset();
            voice.envelope.gate(true);
            
            // Set oscillator frequency
            voice.oscillator.setFrequency(voice.frequency);
        }
        
        Voice* findOldestVoice()
        {
            Voice* oldest = nullptr;
            int maxAge = -1;
            
            for (auto& voice : voices)
            {
                if (voice.active && voice.age > maxAge)
                {
                    maxAge = voice.age;
                    oldest = &voice;
                }
            }
            
            return oldest;
        }
        
        void renderVoice(Voice& voice, juce::AudioBuffer<float>& buffer)
        {
            int numSamples = buffer.getNumSamples();
            
            for (int i = 0; i < numSamples; ++i)
            {
                // Generate oscillator sample
                float sample = voice.oscillator.getNextSample();
                
                // Apply envelope
                float envValue = voice.envelope.getNextSample();
                sample *= envValue * voice.velocity;
                
                // Apply filter
                sample = voice.filter.processSample(sample);
                
                // Add to output buffer
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                {
                    buffer.addSample(ch, i, sample);
                }
            }
        }
    };
    
    class MonoMode
    {
    public:
        // Monophonic mode with note priority
        
        void noteOn(int midiNote, float velocity)
        {
            noteStack.push_back({midiNote, velocity});
            
            if (noteStack.size() == 1)
            {
                // First note, trigger new note
                triggerNote(midiNote, velocity, true);
            }
            else
            {
                // Legato: don't retrigger envelope
                triggerNote(midiNote, velocity, false);
            }
        }
        
        void noteOff(int midiNote)
        {
            // Remove from stack
            noteStack.erase(
                std::remove_if(noteStack.begin(), noteStack.end(),
                    [midiNote](const Note& n) { return n.number == midiNote; }),
                noteStack.end());
            
            if (!noteStack.empty())
            {
                // Play most recent note
                auto& lastNote = noteStack.back();
                triggerNote(lastNote.number, lastNote.velocity, false);
            }
            else
            {
                // No notes left, release
                releaseNote();
            }
        }
        
    private:
        struct Note
        {
            int number;
            float velocity;
        };
        
        std::vector<Note> noteStack;
        
        void triggerNote(int midiNote, float velocity, bool retrigger) {}
        void releaseNote() {}
    };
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
