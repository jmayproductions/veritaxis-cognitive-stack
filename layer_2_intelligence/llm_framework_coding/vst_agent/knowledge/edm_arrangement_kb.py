"""
EDM Arrangement and Structure Knowledge Base
Contains song structure, energy flow, layering, and transition techniques
"""

class EDMArrangementKnowledgeBase:
    """Knowledge base for electronic dance music arrangement and structure"""
    
    def __init__(self):
        self.knowledge = {
            "song_structure": {
                "description": "EDM song sections and 8-bar schema patterns",
                "features": [
                    "Intro (4-16 bars)",
                    "Verse/Part (8-32 bars)",
                    "Build up (8-16 bars)",
                    "Drop (main section)",
                    "Break (2-8 bars)",
                    "Breakdown",
                    "Outro (8-16 bars)",
                    "8-bar schema patterns"
                ],
                "code": """
// EDM Song Structure Manager
class EDMStructure
{
public:
    enum Section
    {
        Intro,
        Verse,
        BuildUp,
        Drop,
        Break,
        Breakdown,
        Outro
    };
    
    struct SectionInfo
    {
        Section type;
        int startBar;
        int lengthBars;
        float energyLevel;      // 0.0 to 1.0
        float bassEnergy;       // Separate bass energy
        float textureDepth;     // How many layers
    };
    
    class StructureAnalyzer
    {
    public:
        // Detect 8-bar patterns
        std::vector<int> detectPhrases(const float* audio, int numSamples, float bpm)
        {
            std::vector<int> phraseBoundaries;
            
            // Calculate samples per bar (4/4 time)
            float beatsPerBar = 4.0f;
            float samplesPerBeat = (60.0f / bpm) * sampleRate;
            int samplesPerBar = static_cast<int>(samplesPerBeat * beatsPerBar);
            int samplesPerPhrase = samplesPerBar * 8;  // 8-bar phrases
            
            // Mark phrase boundaries
            for (int i = 0; i < numSamples; i += samplesPerPhrase)
            {
                phraseBoundaries.push_back(i);
            }
            
            return phraseBoundaries;
        }
        
        Section classifySection(float energyLevel, float bassPresence, float textureDepth)
        {
            // Intro: Low energy, minimal texture
            if (energyLevel < 0.3f && textureDepth < 0.3f)
                return Intro;
            
            // Build Up: Reduced bass, increasing texture
            if (bassPresence < 0.2f && textureDepth > 0.5f)
                return BuildUp;
            
            // Drop: Maximum energy, full bass, full texture
            if (energyLevel > 0.8f && bassPresence > 0.8f && textureDepth > 0.8f)
                return Drop;
            
            // Breakdown: Reduced energy and texture
            if (energyLevel < 0.4f && textureDepth < 0.5f && bassPresence < 0.3f)
                return Breakdown;
            
            // Outro: Gradually reducing
            if (energyLevel < 0.5f && textureDepth < 0.6f)
                return Outro;
            
            // Default: Verse
            return Verse;
        }
        
    private:
        float sampleRate = 48000.0f;
    };
    
    class EnergyFlowManager
    {
    public:
        // Calculate energy curve for section
        float getEnergyAtBar(int barNumber, Section section, int sectionLengthBars)
        {
            float progress = static_cast<float>(barNumber) / sectionLengthBars;
            
            switch (section)
            {
                case Intro:
                    // Gradual increase from 0.1 to 0.4
                    return 0.1f + progress * 0.3f;
                
                case Verse:
                    // Steady increase from 0.4 to 0.7
                    return 0.4f + progress * 0.3f;
                
                case BuildUp:
                    // Start high, drop low, then rise dramatically
                    if (progress < 0.5f)
                        return 0.7f - progress * 0.8f;  // Drop to 0.3
                    else
                        return 0.3f + (progress - 0.5f) * 1.4f;  // Rise to 1.0
                
                case Drop:
                    // Maximum energy throughout
                    return 0.95f + (std::sin(progress * juce::MathConstants<float>::pi) * 0.05f);
                
                case Break:
                    // Quick drop in energy
                    return 0.8f - progress * 0.4f;
                
                case Breakdown:
                    // Low energy, slight variation
                    return 0.3f + std::sin(progress * 2.0f * juce::MathConstants<float>::pi) * 0.1f;
                
                case Outro:
                    // Gradual decrease to zero
                    return 0.5f - progress * 0.5f;
            }
            
            return 0.5f;
        }
    };
};
"""
            },
            
            "layering_texture": {
                "description": "Progressive layering and texture density management",
                "features": [
                    "Progressive instrument addition",
                    "Texture density control",
                    "Frequency layer allocation",
                    "Layer automation",
                    "Element filtering",
                    "Dynamic layer routing",
                    "Density metering",
                    "Arrangement complexity"
                ],
                "code": """
// EDM Layering and Texture Management
class LayeringManager
{
public:
    struct Layer
    {
        std::string name;
        float lowFreq;
        float highFreq;
        float currentGain;
        float targetGain;
        bool active;
        int priority;  // Lower = more important
    };
    
    class ProgressiveLayering
    {
    public:
        // Add layers progressively based on song position
        
        void updateLayers(float songPosition, EDMStructure::Section section)
        {
            switch (section)
            {
                case EDMStructure::Intro:
                    // Minimal layers
                    setLayerTarget("kick", 0.8f);
                    setLayerTarget("hihat", 0.6f);
                    setLayerTarget("pad", 0.4f);
                    setLayerTarget("bass", 0.0f);
                    setLayerTarget("lead", 0.0f);
                    setLayerTarget("snare", 0.0f);
                    break;
                
                case EDMStructure::Verse:
                    // Gradually add elements
                    setLayerTarget("kick", 0.9f);
                    setLayerTarget("hihat", 0.7f);
                    setLayerTarget("pad", 0.6f);
                    setLayerTarget("bass", 0.5f);
                    setLayerTarget("snare", 0.6f);
                    setLayerTarget("lead", songPosition);  // Fade in
                    break;
                
                case EDMStructure::BuildUp:
                    // Reduce melodic, increase percussive
                    setLayerTarget("kick", 0.3f);  // Reduce kick
                    setLayerTarget("hihat", 0.9f);
                    setLayerTarget("pad", 0.3f);
                    setLayerTarget("bass", 0.0f);  // Remove bass
                    setLayerTarget("snare", 0.0f);
                    setLayerTarget("lead", 0.2f);
                    setLayerTarget("riser", 1.0f);  // Add risers
                    setLayerTarget("clap_roll", 1.0f);
                    break;
                
                case EDMStructure::Drop:
                    // Maximum layers
                    setLayerTarget("kick", 1.0f);
                    setLayerTarget("hihat", 0.9f);
                    setLayerTarget("pad", 0.8f);
                    setLayerTarget("bass", 1.0f);
                    setLayerTarget("snare", 0.9f);
                    setLayerTarget("lead", 1.0f);
                    setLayerTarget("pluck", 0.7f);
                    setLayerTarget("riser", 0.0f);
                    setLayerTarget("clap_roll", 0.0f);
                    break;
                
                case EDMStructure::Breakdown:
                    // Stripped back
                    setLayerTarget("kick", 0.0f);
                    setLayerTarget("hihat", 0.3f);
                    setLayerTarget("pad", 0.7f);
                    setLayerTarget("bass", 0.0f);
                    setLayerTarget("snare", 0.0f);
                    setLayerTarget("lead", 0.5f);
                    break;
                
                default:
                    break;
            }
        }
        
        void processLayers(float deltaTime)
        {
            // Smooth layer transitions
            float smoothing = 0.95f;
            
            for (auto& layer : layers)
            {
                layer.currentGain = smoothing * layer.currentGain + 
                                  (1.0f - smoothing) * layer.targetGain;
            }
        }
        
        void setLayerTarget(const std::string& layerName, float target)
        {
            for (auto& layer : layers)
            {
                if (layer.name == layerName)
                {
                    layer.targetGain = target;
                    return;
                }
            }
        }
        
    private:
        std::vector<Layer> layers;
    };
    
    class TextureDensityMeter
    {
    public:
        // Calculate arrangement density
        
        float calculateDensity(const std::vector<Layer>& layers)
        {
            float totalDensity = 0.0f;
            
            // Weight by frequency range
            for (const auto& layer : layers)
            {
                if (layer.currentGain > 0.1f)
                {
                    float freqRange = layer.highFreq - layer.lowFreq;
                    float freqWeight = freqRange / 20000.0f;  // Normalize
                    totalDensity += layer.currentGain * freqWeight;
                }
            }
            
            return juce::jlimit(0.0f, 1.0f, totalDensity);
        }
        
        bool hasFrequencyConflict(const Layer& layer1, const Layer& layer2)
        {
            // Check if frequency ranges overlap significantly
            float overlapStart = juce::jmax(layer1.lowFreq, layer2.lowFreq);
            float overlapEnd = juce::jmin(layer1.highFreq, layer2.highFreq);
            
            if (overlapStart < overlapEnd)
            {
                float overlapSize = overlapEnd - overlapStart;
                float layer1Size = layer1.highFreq - layer1.lowFreq;
                float layer2Size = layer2.highFreq - layer2.lowFreq;
                
                float overlapRatio1 = overlapSize / layer1Size;
                float overlapRatio2 = overlapSize / layer2Size;
                
                return (overlapRatio1 > 0.5f || overlapRatio2 > 0.5f);
            }
            
            return false;
        }
    };
};
"""
            },
            
            "transition_effects": {
                "description": "Risers, sweeps, fills, and transition elements",
                "features": [
                    "Riser generation",
                    "Sweep automation",
                    "Snare/clap rolls",
                    "White noise sweeps",
                    "Impact sounds",
                    "Downlifters",
                    "Reverb swells",
                    "Silence cuts"
                ],
                "code": """
// EDM Transition Effects
class TransitionEffects
{
public:
    class RiserGenerator
    {
    public:
        // Generate pitch-rising sound for build ups
        
        void generate(float lengthSeconds, float sampleRate)
        {
            int numSamples = static_cast<int>(lengthSeconds * sampleRate);
            buffer.setSize(1, numSamples);
            
            float startFreq = 40.0f;   // Start low
            float endFreq = 2000.0f;   // Rise to midrange
            
            for (int i = 0; i < numSamples; ++i)
            {
                float progress = static_cast<float>(i) / numSamples;
                
                // Exponential frequency rise
                float freq = startFreq * std::pow(endFreq / startFreq, progress);
                
                // Generate oscillator
                phase += freq / sampleRate;
                if (phase >= 1.0f)
                    phase -= 1.0f;
                
                // Sawtooth wave
                float sample = (phase * 2.0f) - 1.0f;
                
                // Apply envelope (fade in and crescendo)
                float envelope = progress * progress;  // Quadratic rise
                
                // Add noise component
                float noise = (random.nextFloat() * 2.0f - 1.0f) * 0.3f;
                
                buffer.setSample(0, i, (sample * 0.7f + noise * 0.3f) * envelope);
            }
        }
        
    private:
        juce::AudioBuffer<float> buffer;
        float phase = 0.0f;
        juce::Random random;
    };
    
    class FilterSweep
    {
    public:
        // Automated filter sweep for transitions
        
        void processBuffer(float* buffer, int numSamples, float startCutoff,
                         float endCutoff, bool highPass)
        {
            for (int i = 0; i < numSamples; ++i)
            {
                float progress = static_cast<float>(i) / numSamples;
                
                // Exponential sweep
                float cutoff = startCutoff * std::pow(endCutoff / startCutoff, progress);
                
                // Update filter coefficients
                filter.setCoefficients(
                    highPass ? BiquadFilter::HighPass : BiquadFilter::LowPass,
                    sampleRate, cutoff, 0.707f
                );
                
                buffer[i] = filter.processSample(buffer[i]);
            }
        }
        
    private:
        BiquadFilter filter;
        float sampleRate = 48000.0f;
    };
    
    class ClapRollGenerator
    {
    public:
        // Progressive snare/clap roll (doubles in speed)
        
        void generate(int numBars, float bpm, float sampleRate)
        {
            float samplesPerBeat = (60.0f / bpm) * sampleRate;
            int totalSamples = static_cast<int>(numBars * 4.0f * samplesPerBeat);
            
            buffer.setSize(1, totalSamples);
            buffer.clear();
            
            // Start with quarter notes, double each bar
            std::vector<float> divisions = {1.0f, 0.5f, 0.25f, 0.125f};  // 1/4, 1/8, 1/16, 1/32
            
            int currentSample = 0;
            
            for (int bar = 0; bar < numBars; ++bar)
            {
                float division = (bar < 4) ? divisions[bar] : divisions[3];
                int samplesPerHit = static_cast<int>(samplesPerBeat * division);
                int hitsInBar = static_cast<int>(4.0f * 4.0f / division);
                
                for (int hit = 0; hit < hitsInBar; ++hit)
                {
                    int hitSample = currentSample + (hit * samplesPerHit);
                    
                    if (hitSample < totalSamples)
                    {
                        // Generate short clap sound
                        generateClap(buffer, hitSample, sampleRate);
                    }
                }
                
                currentSample += static_cast<int>(4.0f * samplesPerBeat);
            }
        }
        
    private:
        void generateClap(juce::AudioBuffer<float>& buf, int startSample, float sampleRate)
        {
            int clapLength = static_cast<int>(0.05f * sampleRate);  // 50ms
            
            for (int i = 0; i < clapLength && (startSample + i) < buf.getNumSamples(); ++i)
            {
                // Noise burst with envelope
                float noise = random.nextFloat() * 2.0f - 1.0f;
                float envelope = std::exp(-10.0f * i / clapLength);  // Fast decay
                
                buf.addSample(0, startSample + i, noise * envelope * 0.7f);
            }
        }
        
        juce::AudioBuffer<float> buffer;
        juce::Random random;
    };
    
    class WhiteNoiseSweep
    {
    public:
        // White noise with filter sweep and crescendo
        
        void generate(float lengthSeconds, float sampleRate)
        {
            int numSamples = static_cast<int>(lengthSeconds * sampleRate);
            buffer.setSize(1, numSamples);
            
            float startCutoff = 200.0f;
            float endCutoff = 12000.0f;
            
            for (int i = 0; i < numSamples; ++i)
            {
                float progress = static_cast<float>(i) / numSamples;
                
                // Generate white noise
                float noise = random.nextFloat() * 2.0f - 1.0f;
                
                // Apply high-pass filter with rising cutoff
                float cutoff = startCutoff * std::pow(endCutoff / startCutoff, progress);
                highPass.setCoefficients(BiquadFilter::HighPass, sampleRate, cutoff, 0.707f);
                noise = highPass.processSample(noise);
                
                // Apply crescendo envelope
                float envelope = progress * progress;  // Quadratic rise
                
                buffer.setSample(0, i, noise * envelope);
            }
        }
        
    private:
        juce::AudioBuffer<float> buffer;
        juce::Random random;
        BiquadFilter highPass;
    };
};
"""
            },
            
            "sidechain_pumping": {
                "description": "Sidechain compression for EDM pumping effect",
                "features": [
                    "MIDI-triggered ducking",
                    "Kick-synchronized envelope",
                    "Multi-band sidechain",
                    "Adjustable duck depth",
                    "Custom release curves",
                    "Frequency-selective ducking",
                    "Visual pump meter",
                    "Group sidechain routing"
                ],
                "code": """
// EDM Sidechain Pumping Effect
class SidechainPumping
{
public:
    class MIDITriggeredDucker
    {
    public:
        // MIDI note triggers volume envelope (more precise than audio)
        
        void trigger()
        {
            envelope = 0.0f;  // Duck immediately
            triggered = true;
        }
        
        float processSample(float input)
        {
            if (triggered)
            {
                // Attack phase (instant duck)
                if (envelope < 1.0f)
                {
                    envelope += attackRate;
                    if (envelope >= 1.0f)
                    {
                        envelope = 1.0f;
                        triggered = false;
                    }
                }
            }
            
            // Calculate gain from envelope
            float gain = duckAmount + (1.0f - duckAmount) * envelope;
            
            return input * gain;
        }
        
        void setParameters(float duckAmount, float releaseMs, float sampleRate)
        {
            this->duckAmount = juce::jlimit(0.0f, 1.0f, duckAmount);
            
            // Calculate attack rate for instant response
            attackRate = 1.0f / ((releaseMs * 0.001f) * sampleRate);
        }
        
    private:
        float envelope = 1.0f;
        float duckAmount = 0.7f;  // 0.0 = no duck, 1.0 = full duck
        float attackRate = 0.001f;
        bool triggered = false;
    };
    
    class KickSynchronizedPump
    {
    public:
        // Automatic pumping synchronized to kick pattern
        
        void prepare(float bpm, float sampleRate)
        {
            this->sampleRate = sampleRate;
            
            // Calculate samples per beat (4/4 time, kick on every beat)
            samplesPerBeat = static_cast<int>((60.0f / bpm) * sampleRate);
            sampleCounter = 0;
        }
        
        float processSample(float input)
        {
            // Trigger duck on beat boundaries
            if (sampleCounter % samplesPerBeat == 0)
            {
                envelope = 0.0f;
            }
            
            // Envelope rises back to 1.0
            if (envelope < 1.0f)
            {
                envelope += releaseRate;
                if (envelope > 1.0f)
                    envelope = 1.0f;
            }
            
            // Apply curve to envelope
            float shapedEnvelope = applyCurve(envelope);
            
            // Calculate gain
            float gain = duckDepth + (1.0f - duckDepth) * shapedEnvelope;
            
            sampleCounter++;
            
            return input * gain;
        }
        
        void setDuckDepth(float depth)  // 0.0 to 1.0
        {
            duckDepth = juce::jlimit(0.0f, 1.0f, depth);
        }
        
        void setReleaseTime(float ms)
        {
            releaseRate = 1.0f / ((ms * 0.001f) * sampleRate);
        }
        
        void setCurve(float curve)  // <1 = fast start, >1 = slow start
        {
            this->curve = curve;
        }
        
    private:
        float applyCurve(float linear)
        {
            // Apply exponential curve
            return std::pow(linear, curve);
        }
        
        float envelope = 1.0f;
        float duckDepth = 0.6f;
        float releaseRate = 0.001f;
        float curve = 2.0f;  // Exponential release
        int samplesPerBeat;
        int sampleCounter = 0;
        float sampleRate = 48000.0f;
    };
    
    class MultibandSidechain
    {
    public:
        // Sidechain different frequency bands independently
        
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
            
            // Split at 200Hz and 2kHz
            lowPass.setCoefficients(BiquadFilter::LowPass, sampleRate, 200.0f, 0.707f);
            bandPass.setCoefficients(BiquadFilter::BandPass, sampleRate, 1000.0f, 1.0f);
            highPass.setCoefficients(BiquadFilter::HighPass, sampleRate, 2000.0f, 0.707f);
        }
        
        float processSample(float input, bool kickTriggered)
        {
            // Split into bands
            float lowBand = lowPass.processSample(input);
            float midBand = bandPass.processSample(input);
            float highBand = highPass.processSample(input);
            
            if (kickTriggered)
            {
                lowDucker.trigger();
                midDucker.trigger();
                // High band not ducked (maintains brightness)
            }
            
            // Apply ducking per band
            lowBand = lowDucker.processSample(lowBand);
            midBand = midDucker.processSample(midBand);
            // highBand unchanged
            
            return lowBand + midBand + highBand;
        }
        
        void setBandDuckAmounts(float lowDuck, float midDuck)
        {
            lowDucker.setParameters(lowDuck, 150.0f, sampleRate);
            midDucker.setParameters(midDuck, 120.0f, sampleRate);
        }
        
    private:
        BiquadFilter lowPass, bandPass, highPass;
        MIDITriggeredDucker lowDucker, midDucker;
        float sampleRate = 48000.0f;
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
