"""
VST Live Performance Knowledge Base
Contains live performance hosting, real-time processing, and stage setup
"""

class VSTLivePerformanceKnowledgeBase:
    """Knowledge base for VST live performance hosting and real-time audio processing"""
    
    def __init__(self):
        self.knowledge = {
            "live_performance_hosting": {
                "description": "VST plugin hosting for live performance",
                "features": [
                    "Real-time audio routing",
                    "Layer and split management",
                    "Song/setlist organization",
                    "Scene switching",
                    "MIDI learn for controllers",
                    "Rack system for parallel processing",
                    "Latency compensation",
                    "CPU load optimization"
                ],
                "code": """
// Live Performance Host Engine
class LivePerformanceHost
{
public:
    struct Layer
    {
        std::string name;
        int midiChannel;           // MIDI channel filter (0 = omni)
        int noteRangeLow;          // Key split low
        int noteRangeHigh;         // Key split high
        std::vector<juce::AudioPluginInstance*> plugins;
        float volume;
        float pan;
        bool muted;
        bool solo;
    };
    
    struct Song
    {
        std::string title;
        std::vector<Layer> layers;
        float tempo;
        int timeSignatureNum;
        int timeSignatureDen;
    };
    
    struct Setlist
    {
        std::string name;
        std::vector<Song> songs;
        int currentSongIndex;
    };
    
    void loadSetlist(const juce::File& setlistFile)
    {
        // Load setlist from file
        auto xml = juce::parseXML(setlistFile);
        
        if (xml != nullptr)
        {
            currentSetlist.songs.clear();
            
            for (auto* songXml : xml->getChildIterator())
            {
                Song song = parseSongFromXml(songXml);
                currentSetlist.songs.push_back(song);
            }
            
            currentSetlist.currentSongIndex = 0;
        }
    }
    
    void switchToSong(int songIndex)
    {
        if (songIndex >= 0 && songIndex < static_cast<int>(currentSetlist.songs.size()))
        {
            // Crossfade between songs to avoid clicks
            fadeOutCurrentSong();
            
            currentSetlist.currentSongIndex = songIndex;
            
            // Load plugin states for new song
            loadSongState(currentSetlist.songs[songIndex]);
            
            fadeInNewSong();
        }
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages)
    {
        const Song& currentSong = currentSetlist.songs[currentSetlist.currentSongIndex];
        
        // Process each layer
        for (auto& layer : currentSong.layers)
        {
            if (layer.muted || (!layer.solo && hasAnySolo(currentSong)))
                continue;
            
            // Filter MIDI for this layer
            juce::MidiBuffer layerMidi = filterMidiForLayer(midiMessages, layer);
            
            // Create temporary buffer for layer
            juce::AudioBuffer<float> layerBuffer;
            layerBuffer.setSize(buffer.getNumChannels(), buffer.getNumSamples());
            layerBuffer.clear();
            
            // Process through plugin chain
            for (auto* plugin : layer.plugins)
            {
                if (plugin != nullptr)
                {
                    plugin->processBlock(layerBuffer, layerMidi);
                }
            }
            
            // Apply layer volume and pan
            applyLayerGain(layerBuffer, layer.volume, layer.pan);
            
            // Mix into main buffer
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                buffer.addFrom(ch, 0, layerBuffer, ch, 0, buffer.getNumSamples());
            }
        }
    }
    
    juce::MidiBuffer filterMidiForLayer(const juce::MidiBuffer& input, const Layer& layer)
    {
        juce::MidiBuffer filtered;
        
        for (const auto metadata : input)
        {
            auto message = metadata.getMessage();
            
            // Filter by MIDI channel
            if (layer.midiChannel > 0 && message.getChannel() != layer.midiChannel)
                continue;
            
            // Filter by note range (key split)
            if (message.isNoteOnOrOff())
            {
                int note = message.getNoteNumber();
                if (note < layer.noteRangeLow || note > layer.noteRangeHigh)
                    continue;
            }
            
            filtered.addEvent(message, metadata.samplePosition);
        }
        
        return filtered;
    }
    
    void applyLayerGain(juce::AudioBuffer<float>& buffer, float volume, float pan)
    {
        // Constant power panning
        float leftGain = std::cos((pan + 1.0f) * juce::MathConstants<float>::pi / 4.0f);
        float rightGain = std::sin((pan + 1.0f) * juce::MathConstants<float>::pi / 4.0f);
        
        if (buffer.getNumChannels() >= 2)
        {
            buffer.applyGain(0, 0, buffer.getNumSamples(), volume * leftGain);
            buffer.applyGain(1, 0, buffer.getNumSamples(), volume * rightGain);
        }
        else
        {
            buffer.applyGain(volume);
        }
    }
    
    bool hasAnySolo(const Song& song)
    {
        for (const auto& layer : song.layers)
        {
            if (layer.solo)
                return true;
        }
        return false;
    }
    
    void fadeOutCurrentSong()
    {
        // Smooth crossfade over 50ms
        fadeTimeRemaining = 0.05f * sampleRate;
        fadeDirection = -1.0f;
    }
    
    void fadeInNewSong()
    {
        fadeTimeRemaining = 0.05f * sampleRate;
        fadeDirection = 1.0f;
    }
    
private:
    Setlist currentSetlist;
    float sampleRate = 48000.0f;
    int fadeTimeRemaining = 0;
    float fadeDirection = 0.0f;
    
    Song parseSongFromXml(juce::XmlElement* xml) { return Song(); }
    void loadSongState(const Song& song) {}
};
"""
            },
            
            "real_time_effects": {
                "description": "Real-time effects processing with minimal latency",
                "features": [
                    "Low-latency reverb",
                    "Real-time pitch correction",
                    "Formant-preserving pitch shifting",
                    "Zero-latency monitoring",
                    "Effect bypass without clicks",
                    "Lookahead limiting",
                    "Sample-accurate automation",
                    "ASIO buffer optimization"
                ],
                "code": """
// Low-Latency Effects Processor
class LowLatencyEffects
{
public:
    void prepare(float sampleRate, int samplesPerBlock)
    {
        this->sampleRate = sampleRate;
        this->samplesPerBlock = samplesPerBlock;
        
        // Initialize algorithms optimized for low latency
        initializeLowLatencyReverb();
        initializePitchCorrector();
    }
    
    void initializeLowLatencyReverb()
    {
        // Early reflections only (no long tail for low latency)
        // Maximum 20ms impulse response
        
        int maxDelay = static_cast<int>(sampleRate * 0.02f); // 20ms
        
        // 4 early reflection taps
        earlyReflectionDelays = {
            static_cast<int>(sampleRate * 0.005f),  // 5ms
            static_cast<int>(sampleRate * 0.009f),  // 9ms
            static_cast<int>(sampleRate * 0.013f),  // 13ms
            static_cast<int>(sampleRate * 0.017f)   // 17ms
        };
        
        earlyReflectionGains = {0.4f, 0.3f, 0.25f, 0.2f};
    }
    
    void initializePitchCorrector()
    {
        // Auto-tune style pitch correction
        // Uses very short FFT for low latency (256-512 samples)
        
        pitchCorrectionStrength = 0.5f;
        scale.clear();
        
        // Default to chromatic scale (all notes enabled)
        for (int i = 0; i < 12; ++i)
        {
            scale.push_back(true);
        }
    }
    
    void processWithLowLatencyReverb(juce::AudioBuffer<float>& buffer, float mix)
    {
        juce::AudioBuffer<float> wetBuffer;
        wetBuffer.setSize(buffer.getNumChannels(), buffer.getNumSamples());
        wetBuffer.clear();
        
        // Process early reflections
        for (size_t tap = 0; tap < earlyReflectionDelays.size(); ++tap)
        {
            int delay = earlyReflectionDelays[tap];
            float gain = earlyReflectionGains[tap];
            
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                for (int i = 0; i < buffer.getNumSamples(); ++i)
                {
                    // Read from delay buffer
                    int readPos = (delayWritePos - delay + delayBufferSize) % delayBufferSize;
                    float delayedSample = delayBuffer[ch][readPos] * gain;
                    
                    wetBuffer.addSample(ch, i, delayedSample);
                }
            }
        }
        
        // Write to delay buffer
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                delayBuffer[ch][delayWritePos] = buffer.getSample(ch, i);
                delayWritePos = (delayWritePos + 1) % delayBufferSize;
            }
        }
        
        // Mix dry and wet
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float dry = buffer.getSample(ch, i) * (1.0f - mix);
                float wet = wetBuffer.getSample(ch, i) * mix;
                buffer.setSample(ch, i, dry + wet);
            }
        }
    }
    
    void processWithPitchCorrection(juce::AudioBuffer<float>& buffer)
    {
        // Real-time pitch correction with minimal latency
        // Uses phase vocoder with short window
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float sample = buffer.getSample(ch, i);
                
                // Detect pitch (simplified - would use autocorrelation or FFT)
                float detectedPitch = detectPitch(sample);
                
                // Find nearest scale note
                float targetPitch = quantizePitchToScale(detectedPitch);
                
                // Apply pitch shift
                float correctedSample = applyPitchShift(sample, detectedPitch, targetPitch);
                
                buffer.setSample(ch, i, correctedSample);
            }
        }
    }
    
    float detectPitch(float sample)
    {
        // Pitch detection (simplified)
        // Would use YIN algorithm or autocorrelation
        return 440.0f; // Placeholder
    }
    
    float quantizePitchToScale(float frequency)
    {
        // Convert frequency to MIDI note
        float midiNote = 69.0f + 12.0f * std::log2(frequency / 440.0f);
        
        // Round to nearest scale note
        int noteClass = static_cast<int>(midiNote) % 12;
        
        // Find nearest enabled note in scale
        int nearestNote = noteClass;
        int minDistance = 12;
        
        for (int i = 0; i < 12; ++i)
        {
            if (scale[i])
            {
                int distance = std::abs(noteClass - i);
                if (distance < minDistance)
                {
                    minDistance = distance;
                    nearestNote = i;
                }
            }
        }
        
        // Blend between detected and quantized
        float quantizedMidi = std::floor(midiNote / 12.0f) * 12.0f + nearestNote;
        float blended = midiNote * (1.0f - pitchCorrectionStrength) + 
                       quantizedMidi * pitchCorrectionStrength;
        
        // Convert back to frequency
        return 440.0f * std::pow(2.0f, (blended - 69.0f) / 12.0f);
    }
    
    float applyPitchShift(float sample, float fromPitch, float toPitch)
    {
        // Phase vocoder or time-domain pitch shifting
        // Simplified placeholder
        return sample;
    }
    
    void setScale(const std::vector<bool>& scaleNotes)
    {
        scale = scaleNotes;
    }
    
private:
    float sampleRate = 48000.0f;
    int samplesPerBlock = 256;
    
    // Low-latency reverb
    std::vector<int> earlyReflectionDelays;
    std::vector<float> earlyReflectionGains;
    static constexpr int delayBufferSize = 96000; // 2 seconds at 48kHz
    std::array<std::array<float, delayBufferSize>, 2> delayBuffer{};
    int delayWritePos = 0;
    
    // Pitch correction
    float pitchCorrectionStrength = 0.5f;
    std::vector<bool> scale; // 12 notes (C, C#, D, etc.)
};
"""
            },
            
            "scene_management": {
                "description": "Scene-based parameter automation and recall",
                "features": [
                    "Instant scene switching",
                    "Morphing between scenes",
                    "Scene automation curves",
                    "Per-parameter transition times",
                    "Scene randomization",
                    "Scene inheritance",
                    "A/B comparison",
                    "MIDI scene triggering"
                ],
                "code": """
// Scene Manager
class SceneManager
{
public:
    struct ParameterValue
    {
        std::string parameterId;
        float value;
        float transitionTime; // Seconds (0 = instant)
    };
    
    struct Scene
    {
        std::string name;
        std::vector<ParameterValue> parameters;
        juce::Colour color;
    };
    
    void createScene(const std::string& name)
    {
        Scene scene;
        scene.name = name;
        scene.color = juce::Colours::blue;
        
        // Capture current parameter values
        captureCurrentState(scene);
        
        scenes.push_back(scene);
    }
    
    void recallScene(int sceneIndex, bool instant = false)
    {
        if (sceneIndex >= 0 && sceneIndex < static_cast<int>(scenes.size()))
        {
            const Scene& scene = scenes[sceneIndex];
            
            for (const auto& param : scene.parameters)
            {
                if (instant || param.transitionTime == 0.0f)
                {
                    setParameter(param.parameterId, param.value);
                }
                else
                {
                    // Start smooth transition
                    startParameterTransition(param.parameterId, param.value, 
                                            param.transitionTime);
                }
            }
            
            currentSceneIndex = sceneIndex;
        }
    }
    
    void morphBetweenScenes(int sceneA, int sceneB, float morphAmount)
    {
        // Interpolate between two scenes (0.0 = sceneA, 1.0 = sceneB)
        
        if (sceneA < 0 || sceneA >= static_cast<int>(scenes.size()) ||
            sceneB < 0 || sceneB >= static_cast<int>(scenes.size()))
        {
            return;
        }
        
        const Scene& sceneAData = scenes[sceneA];
        const Scene& sceneBData = scenes[sceneB];
        
        // Morph each parameter
        for (const auto& paramA : sceneAData.parameters)
        {
            // Find corresponding parameter in scene B
            for (const auto& paramB : sceneBData.parameters)
            {
                if (paramA.parameterId == paramB.parameterId)
                {
                    float morphedValue = paramA.value * (1.0f - morphAmount) +
                                        paramB.value * morphAmount;
                    
                    setParameter(paramA.parameterId, morphedValue);
                    break;
                }
            }
        }
    }
    
    void updateSceneWithCurrentState(int sceneIndex)
    {
        // Update stored scene with current parameter values
        if (sceneIndex >= 0 && sceneIndex < static_cast<int>(scenes.size()))
        {
            captureCurrentState(scenes[sceneIndex]);
        }
    }
    
    void randomizeScene(int sceneIndex, float amount)
    {
        // Randomize parameter values within range
        if (sceneIndex >= 0 && sceneIndex < static_cast<int>(scenes.size()))
        {
            Scene& scene = scenes[sceneIndex];
            
            for (auto& param : scene.parameters)
            {
                float randomOffset = ((rand() / float(RAND_MAX)) * 2.0f - 1.0f) * amount;
                param.value = juce::jlimit(0.0f, 1.0f, param.value + randomOffset);
            }
        }
    }
    
    void processTransitions(int numSamples)
    {
        // Update any active parameter transitions
        for (auto& transition : activeTransitions)
        {
            float samplesPerSecond = sampleRate;
            float incrementPerSample = 1.0f / (transition.duration * samplesPerSecond);
            
            transition.progress += incrementPerSample * numSamples;
            
            if (transition.progress >= 1.0f)
            {
                // Transition complete
                setParameter(transition.parameterId, transition.targetValue);
                transition.active = false;
            }
            else
            {
                // Interpolate with easing curve
                float easedProgress = easeInOutCubic(transition.progress);
                float currentValue = transition.startValue * (1.0f - easedProgress) +
                                   transition.targetValue * easedProgress;
                
                setParameter(transition.parameterId, currentValue);
            }
        }
        
        // Remove completed transitions
        activeTransitions.erase(
            std::remove_if(activeTransitions.begin(), activeTransitions.end(),
                [](const ParameterTransition& t) { return !t.active; }),
            activeTransitions.end()
        );
    }
    
    float easeInOutCubic(float t)
    {
        // Smooth easing curve
        if (t < 0.5f)
        {
            return 4.0f * t * t * t;
        }
        else
        {
            float f = (2.0f * t - 2.0f);
            return 0.5f * f * f * f + 1.0f;
        }
    }
    
private:
    struct ParameterTransition
    {
        std::string parameterId;
        float startValue;
        float targetValue;
        float duration;
        float progress;
        bool active;
    };
    
    std::vector<Scene> scenes;
    std::vector<ParameterTransition> activeTransitions;
    int currentSceneIndex = -1;
    float sampleRate = 48000.0f;
    
    void captureCurrentState(Scene& scene) {}
    void setParameter(const std::string& id, float value) {}
    void startParameterTransition(const std::string& id, float target, float time)
    {
        ParameterTransition transition;
        transition.parameterId = id;
        transition.startValue = 0.0f; // Would get current value
        transition.targetValue = target;
        transition.duration = time;
        transition.progress = 0.0f;
        transition.active = true;
        
        activeTransitions.push_back(transition);
    }
};
"""
            },
            
            "performance_monitoring": {
                "description": "CPU monitoring and performance optimization",
                "features": [
                    "Real-time CPU usage display",
                    "Per-plugin CPU metering",
                    "Buffer underrun detection",
                    "Automatic quality scaling",
                    "Plugin suspend/resume",
                    "Voice stealing optimization",
                    "SIMD optimization",
                    "Thread pool management"
                ],
                "code": """
// Performance Monitor
class PerformanceMonitor
{
public:
    struct PluginPerformance
    {
        std::string pluginName;
        float cpuUsagePercent;
        int numVoices;
        bool suspended;
    };
    
    void startMeasurement()
    {
        measurementStartTime = juce::Time::getHighResolutionTicks();
    }
    
    void endMeasurement()
    {
        auto endTime = juce::Time::getHighResolutionTicks();
        auto elapsed = juce::Time::highResolutionTicksToSeconds(endTime - measurementStartTime);
        
        // Calculate CPU usage as percentage of available time
        float availableTime = samplesPerBlock / sampleRate;
        float usage = (elapsed / availableTime) * 100.0f;
        
        // Smooth CPU reading
        smoothedCpuUsage = 0.9f * smoothedCpuUsage + 0.1f * usage;
    }
    
    float getCPUUsage() const
    {
        return smoothedCpuUsage;
    }
    
    void checkForUnderruns()
    {
        if (smoothedCpuUsage > 95.0f)
        {
            underrunCount++;
            
            // Take action to reduce CPU load
            if (autoQualityScaling)
            {
                reduceQuality();
            }
        }
    }
    
    void reduceQuality()
    {
        // Automatically reduce quality to maintain real-time performance
        // - Suspend least important plugins
        // - Reduce reverb quality
        // - Disable heavy effects
        
        if (currentQualityLevel > 0)
        {
            currentQualityLevel--;
            applyQualitySettings(currentQualityLevel);
        }
    }
    
    void applyQualitySettings(int level)
    {
        switch (level)
        {
            case 2: // High quality
                reverbQuality = 1.0f;
                oversamplingEnabled = true;
                break;
            
            case 1: // Medium quality
                reverbQuality = 0.5f;
                oversamplingEnabled = false;
                break;
            
            case 0: // Low quality (survival mode)
                reverbQuality = 0.25f;
                oversamplingEnabled = false;
                suspendNonEssentialPlugins();
                break;
        }
    }
    
    void suspendNonEssentialPlugins()
    {
        // Suspend plugins that aren't currently making sound
        // to reduce CPU usage
    }
    
private:
    juce::int64 measurementStartTime = 0;
    float smoothedCpuUsage = 0.0f;
    int underrunCount = 0;
    bool autoQualityScaling = true;
    int currentQualityLevel = 2;
    float reverbQuality = 1.0f;
    bool oversamplingEnabled = true;
    float sampleRate = 48000.0f;
    int samplesPerBlock = 256;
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
