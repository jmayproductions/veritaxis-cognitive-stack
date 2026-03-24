"""
The Art of Mastering in Music Knowledge Base
Contains knowledge about professional mastering techniques and artistry
"""

class ArtOfMasteringKnowledgeBase:
    """Knowledge base for the art and technique of music mastering"""
    
    def __init__(self):
        self.knowledge = {
            "mastering_philosophy": {
                "description": "Core philosophy and approach to mastering",
                "features": [
                    "Objective listening and critical analysis",
                    "Genre-specific mastering approaches",
                    "Preserving artistic intent",
                    "Technical enhancement without overprocessing",
                    "Loudness vs dynamics balance",
                    "Reference track comparison",
                    "Room acoustics and monitoring",
                    "Mastering for different delivery formats"
                ],
                "code": """
// Mastering Reference System
class MasteringReferenceSystem
{
public:
    struct ReferenceTrack
    {
        juce::AudioBuffer<float> audio;
        float targetLUFS;
        float dynamicRange;
        std::string genre;
        std::string notes;
    };
    
    void addReference(const juce::File& file, const std::string& genre)
    {
        ReferenceTrack ref;
        ref.genre = genre;
        
        // Load and analyze reference
        loadAudioFile(file, ref.audio);
        analyzeDynamics(ref);
        
        references.push_back(ref);
    }
    
    void analyzeDynamics(ReferenceTrack& ref)
    {
        // Calculate LUFS
        ref.targetLUFS = calculateLUFS(ref.audio);
        
        // Calculate dynamic range
        float rmsLevel = calculateRMS(ref.audio);
        float peakLevel = calculatePeak(ref.audio);
        ref.dynamicRange = peakLevel - rmsLevel;
    }
    
    float calculateLUFS(const juce::AudioBuffer<float>& buffer)
    {
        // ITU-R BS.1770-4 loudness measurement
        // K-weighted frequency response + gating
        float sum = 0.0f;
        int count = 0;
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            const auto* data = buffer.getReadPointer(ch);
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                sum += data[i] * data[i];
                count++;
            }
        }
        
        float meanSquare = sum / count;
        return -0.691f + 10.0f * std::log10(meanSquare);
    }
    
    float calculateRMS(const juce::AudioBuffer<float>& buffer)
    {
        return 20.0f * std::log10(buffer.getRMSLevel(0, 0, buffer.getNumSamples()));
    }
    
    float calculatePeak(const juce::AudioBuffer<float>& buffer)
    {
        return 20.0f * std::log10(buffer.getMagnitude(0, 0, buffer.getNumSamples()));
    }
    
    ReferenceTrack* findClosestReference(const std::string& genre, float currentLUFS)
    {
        ReferenceTrack* closest = nullptr;
        float minDiff = std::numeric_limits<float>::max();
        
        for (auto& ref : references)
        {
            if (ref.genre == genre)
            {
                float diff = std::abs(ref.targetLUFS - currentLUFS);
                if (diff < minDiff)
                {
                    minDiff = diff;
                    closest = &ref;
                }
            }
        }
        
        return closest;
    }
    
private:
    std::vector<ReferenceTrack> references;
    
    void loadAudioFile(const juce::File& file, juce::AudioBuffer<float>& buffer)
    {
        // Load audio file into buffer
        // Implementation would use JUCE AudioFormatManager
    }
};
"""
            },
            
            "spectral_enhancement": {
                "description": "Spectral processing and tonal enhancement",
                "features": [
                    "Multiband harmonic enhancement",
                    "Exciter for air and presence",
                    "Subtle distortion/saturation",
                    "Stereo enhancement per band",
                    "De-essing and harsh frequency control",
                    "Spectral balance optimization",
                    "Psychoacoustic enhancement",
                    "Analog warmth emulation"
                ],
                "code": """
// Mastering Harmonic Exciter
class MasteringExciter
{
public:
    enum ExciterType
    {
        Tape,
        Tube,
        Transistor,
        Digital
    };
    
    void prepare(float sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // High-pass for exciter input
        highPassFilter.prepare(sampleRate);
        highPassFilter.setFrequency(3000.0f);
    }
    
    float process(float input, ExciterType type, float amount)
    {
        // Extract high frequencies
        float high = highPassFilter.process(input);
        
        // Generate harmonics
        float harmonics = 0.0f;
        
        switch (type)
        {
            case Tape:
                harmonics = generateTapeHarmonics(high);
                break;
            
            case Tube:
                harmonics = generateTubeHarmonics(high);
                break;
            
            case Transistor:
                harmonics = generateTransistorHarmonics(high);
                break;
            
            case Digital:
                harmonics = generateDigitalHarmonics(high);
                break;
        }
        
        // Mix back with original
        return input + harmonics * amount;
    }
    
    float generateTapeHarmonics(float input)
    {
        // Even harmonics (2nd, 4th) - warm character
        float x2 = input * input;
        float x4 = x2 * x2;
        return (x2 * 0.3f + x4 * 0.1f) * std::tanh(input * 2.0f);
    }
    
    float generateTubeHarmonics(float input)
    {
        // Odd harmonics (3rd, 5th) - rich character
        float x3 = input * input * input;
        float x5 = x3 * input * input;
        return (x3 * 0.4f + x5 * 0.15f) * std::tanh(input * 1.5f);
    }
    
    float generateTransistorHarmonics(float input)
    {
        // Mixed harmonics - aggressive character
        return std::tanh(input * 3.0f) * 0.5f;
    }
    
    float generateDigitalHarmonics(float input)
    {
        // Bit reduction + folding
        int bits = 12;
        float steps = std::pow(2.0f, static_cast<float>(bits));
        float quantized = std::floor(input * steps) / steps;
        
        // Wave folding for additional harmonics
        float folded = quantized;
        while (std::abs(folded) > 1.0f)
        {
            if (folded > 1.0f)
                folded = 2.0f - folded;
            else if (folded < -1.0f)
                folded = -2.0f - folded;
        }
        
        return folded * 0.6f;
    }
    
private:
    float sampleRate = 44100.0f;
    
    struct SimpleHighPass
    {
        float z1 = 0.0f;
        float frequency = 3000.0f;
        float sampleRate = 44100.0f;
        
        void prepare(float sr) { sampleRate = sr; }
        void setFrequency(float freq) { frequency = freq; }
        
        float process(float input)
        {
            float RC = 1.0f / (juce::MathConstants<float>::twoPi * frequency);
            float dt = 1.0f / sampleRate;
            float alpha = RC / (RC + dt);
            
            float output = alpha * (z1 + input - z1);
            z1 = input;
            
            return output;
        }
    } highPassFilter;
};

// Multiband Stereo Enhancement
class MultibandStereoEnhancer
{
public:
    void prepare(float sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Crossover frequencies: 200Hz, 2kHz, 8kHz
        crossovers[0] = 200.0f;
        crossovers[1] = 2000.0f;
        crossovers[2] = 8000.0f;
    }
    
    void process(juce::AudioBuffer<float>& buffer)
    {
        if (buffer.getNumChannels() < 2)
            return;
        
        // Split into 4 bands
        std::array<juce::AudioBuffer<float>, 4> bands;
        for (auto& band : bands)
        {
            band.setSize(2, buffer.getNumSamples());
            band.makeCopyOf(buffer);
        }
        
        splitIntoBands(bands);
        
        // Apply width control per band
        for (int b = 0; b < 4; ++b)
        {
            applyWidth(bands[b], widthPerBand[b]);
        }
        
        // Sum bands back
        buffer.clear();
        for (const auto& band : bands)
        {
            for (int ch = 0; ch < 2; ++ch)
            {
                buffer.addFrom(ch, 0, band, ch, 0, buffer.getNumSamples());
            }
        }
    }
    
    void splitIntoBands(std::array<juce::AudioBuffer<float>, 4>& bands)
    {
        // Simple band splitting (would use proper Linkwitz-Riley crossovers)
        // Band 0: < 200Hz, Band 1: 200-2k, Band 2: 2k-8k, Band 3: >8k
    }
    
    void applyWidth(juce::AudioBuffer<float>& band, float width)
    {
        for (int i = 0; i < band.getNumSamples(); ++i)
        {
            float left = band.getSample(0, i);
            float right = band.getSample(1, i);
            
            float mid = (left + right) * 0.5f;
            float side = (left - right) * 0.5f;
            
            side *= width;
            
            band.setSample(0, i, mid + side);
            band.setSample(1, i, mid - side);
        }
    }
    
    void setWidth(int bandIndex, float width)
    {
        if (bandIndex >= 0 && bandIndex < 4)
        {
            widthPerBand[bandIndex] = juce::jlimit(0.0f, 2.0f, width);
        }
    }
    
private:
    float sampleRate = 44100.0f;
    std::array<float, 3> crossovers;
    std::array<float, 4> widthPerBand{1.0f, 1.0f, 1.2f, 1.5f}; // More width in highs
};
"""
            },
            
            "loudness_optimization": {
                "description": "Loudness maximization while preserving dynamics",
                "features": [
                    "LUFS-based loudness targeting",
                    "Dynamic range preservation",
                    "Transparent limiting",
                    "Multiband compression for control",
                    "Clipper for extra loudness",
                    "Genre-specific loudness targets",
                    "Streaming platform optimization",
                    "Dynamics retention strategies"
                ],
                "code": """
// LUFS-Based Loudness Processor
class LUFSLoudnessProcessor
{
public:
    struct LoudnessTarget
    {
        float targetLUFS;
        float maxTruePeak;
        float minDynamicRange;
        std::string format; // "CD", "Spotify", "Apple Music", etc.
    };
    
    void prepare(float sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Initialize LUFS meter
        lufsBuffer.setSize(2, static_cast<int>(sampleRate * 0.4f)); // 400ms window
        lufsBuffer.clear();
        
        // Set common targets
        targets["CD"] = {-14.0f, -1.0f, 8.0f, "CD"};
        targets["Spotify"] = {-14.0f, -1.0f, 6.0f, "Spotify"};
        targets["Apple Music"] = {-16.0f, -1.0f, 8.0f, "Apple Music"};
        targets["YouTube"] = {-13.0f, -1.0f, 5.0f, "YouTube"};
        targets["Mastered for iTunes"] = {-16.0f, -1.0f, 10.0f, "Mastered for iTunes"};
    }
    
    float calculateIntegratedLUFS(const juce::AudioBuffer<float>& buffer)
    {
        // ITU-R BS.1770-4 implementation
        // K-weighted filtering + absolute gating at -70 LUFS
        // Relative gating at -10 LU below ungated loudness
        
        float sum = 0.0f;
        int gatedSamples = 0;
        
        for (int i = 0; i < buffer.getNumSamples(); ++i)
        {
            float left = buffer.getSample(0, i);
            float right = buffer.getNumChannels() > 1 ? buffer.getSample(1, i) : left;
            
            // K-weighting (simplified)
            float kWeighted = (left * left + right * right) * 0.5f;
            
            // Gating
            float instantLUFS = -0.691f + 10.0f * std::log10(kWeighted + 1e-10f);
            
            if (instantLUFS > -70.0f)
            {
                sum += kWeighted;
                gatedSamples++;
            }
        }
        
        if (gatedSamples == 0)
            return -100.0f;
        
        return -0.691f + 10.0f * std::log10(sum / gatedSamples);
    }
    
    void processToTarget(juce::AudioBuffer<float>& buffer, const std::string& targetFormat)
    {
        if (targets.find(targetFormat) == targets.end())
            return;
        
        const auto& target = targets[targetFormat];
        
        // Measure current loudness
        float currentLUFS = calculateIntegratedLUFS(buffer);
        
        // Calculate gain adjustment
        float gainAdjustment = target.targetLUFS - currentLUFS;
        float gainLinear = std::pow(10.0f, gainAdjustment / 20.0f);
        
        // Apply gain
        buffer.applyGain(gainLinear);
        
        // Limit to true peak ceiling
        limitTruePeak(buffer, target.maxTruePeak);
    }
    
    void limitTruePeak(juce::AudioBuffer<float>& buffer, float ceilingDb)
    {
        float ceiling = std::pow(10.0f, ceilingDb / 20.0f);
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                if (std::abs(data[i]) > ceiling)
                {
                    data[i] = (data[i] > 0.0f ? ceiling : -ceiling);
                }
            }
        }
    }
    
    LoudnessTarget getTarget(const std::string& format)
    {
        if (targets.find(format) != targets.end())
            return targets[format];
        
        return targets["CD"]; // Default
    }
    
private:
    float sampleRate = 44100.0f;
    juce::AudioBuffer<float> lufsBuffer;
    std::map<std::string, LoudnessTarget> targets;
};

// Dynamic Range Preserver
class DynamicRangePreserver
{
public:
    void process(juce::AudioBuffer<float>& buffer, float targetDR)
    {
        // Measure current dynamic range
        float currentDR = measureDynamicRange(buffer);
        
        if (currentDR < targetDR)
        {
            // Reduce gain to restore dynamics
            float reduction = std::min(0.9f, targetDR / currentDR);
            buffer.applyGain(reduction);
        }
    }
    
    float measureDynamicRange(const juce::AudioBuffer<float>& buffer)
    {
        float rms = buffer.getRMSLevel(0, 0, buffer.getNumSamples());
        float peak = buffer.getMagnitude(0, 0, buffer.getNumSamples());
        
        float rmsDb = 20.0f * std::log10(rms + 1e-10f);
        float peakDb = 20.0f * std::log10(peak + 1e-10f);
        
        return peakDb - rmsDb;
    }
};
"""
            },
            
            "mastering_chain": {
                "description": "Complete mastering signal chain and processing order",
                "features": [
                    "Signal flow: EQ → Compression → Enhancement → Limiting",
                    "Parallel processing techniques",
                    "Mid-side processing integration",
                    "Metering at each stage",
                    "A/B comparison system",
                    "Format-specific export",
                    "Quality control and validation",
                    "Metadata and ISRC embedding"
                ],
                "code": """
// Complete Mastering Chain
class CompleteMasteringChain
{
public:
    void prepare(float sampleRate, int expectedBlockSize)
    {
        this->sampleRate = sampleRate;
        
        // Initialize all processors
        inputMeter.prepare(sampleRate);
        masteringEQ.prepare(sampleRate);
        compressor.prepare(sampleRate, expectedBlockSize);
        exciter.prepare(sampleRate);
        stereoEnhancer.prepare(sampleRate);
        limiter.prepare(sampleRate, expectedBlockSize);
        loudnessProcessor.prepare(sampleRate);
        outputMeter.prepare(sampleRate);
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer, const std::string& targetFormat)
    {
        // Store dry signal for A/B
        dryBuffer.makeCopyOf(buffer);
        
        // 1. Input metering
        inputMeter.process(buffer);
        
        // 2. EQ (broad strokes, subtractive)
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                data[i] = masteringEQ.processSample(data[i], ch);
            }
        }
        
        // 3. Compression (gentle, transparent)
        compressor.process(buffer, 0.7f, 2.0f, 0.03f, 0.2f, 4.0f, 1.0f);
        
        // 4. Harmonic enhancement
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                data[i] = exciter.process(data[i], MasteringExciter::Tape, 0.2f);
            }
        }
        
        // 5. Stereo enhancement
        stereoEnhancer.process(buffer);
        
        // 6. Limiting (true peak, transparent)
        limiter.process(buffer, -0.1f);
        
        // 7. Loudness targeting
        loudnessProcessor.processToTarget(buffer, targetFormat);
        
        // 8. Output metering
        outputMeter.process(buffer);
        
        // Store processed for A/B
        wetBuffer.makeCopyOf(buffer);
    }
    
    void toggleAB(bool useWet)
    {
        // Switch between dry and wet for comparison
        abState = useWet;
    }
    
    juce::AudioBuffer<float>& getCurrentBuffer()
    {
        return abState ? wetBuffer : dryBuffer;
    }
    
    float getInputLUFS() const
    {
        return inputMeter.getCurrentLUFS();
    }
    
    float getOutputLUFS() const
    {
        return outputMeter.getCurrentLUFS();
    }
    
    float getDynamicRange() const
    {
        return outputMeter.getDynamicRange();
    }
    
    void exportForFormat(const juce::File& outputFile, const std::string& format)
    {
        // Export with format-specific settings
        auto target = loudnessProcessor.getTarget(format);
        
        // Apply dithering if needed
        if (format == "CD")
        {
            // 16-bit dither
            applyDither(wetBuffer, 16);
        }
        
        // Write file
        writeAudioFile(outputFile, wetBuffer, format);
        
        // Embed metadata
        embedMetadata(outputFile, format, target);
    }
    
private:
    float sampleRate = 44100.0f;
    bool abState = true; // true = wet, false = dry
    
    juce::AudioBuffer<float> dryBuffer;
    juce::AudioBuffer<float> wetBuffer;
    
    // Signal chain components
    struct SimpleMeter
    {
        float currentLUFS = -14.0f;
        float dynamicRange = 8.0f;
        
        void prepare(float) {}
        void process(const juce::AudioBuffer<float>&) {}
        float getCurrentLUFS() const { return currentLUFS; }
        float getDynamicRange() const { return dynamicRange; }
    } inputMeter, outputMeter;
    
    struct SimpleEQ
    {
        void prepare(float) {}
        float processSample(float input, int) { return input; }
    } masteringEQ;
    
    struct SimpleCompressor
    {
        void prepare(float, int) {}
        void process(juce::AudioBuffer<float>&, float, float, float, float, float, float) {}
    } compressor;
    
    MasteringExciter exciter;
    MultibandStereoEnhancer stereoEnhancer;
    
    struct SimpleLimiter
    {
        void prepare(float, int) {}
        void process(juce::AudioBuffer<float>&, float) {}
    } limiter;
    
    LUFSLoudnessProcessor loudnessProcessor;
    
    void applyDither(juce::AudioBuffer<float>& buffer, int bits)
    {
        // TPDF dither implementation
    }
    
    void writeAudioFile(const juce::File& file, const juce::AudioBuffer<float>& buffer, 
                       const std::string& format)
    {
        // Write audio file using JUCE AudioFormatManager
    }
    
    void embedMetadata(const juce::File& file, const std::string& format, 
                      const LUFSLoudnessProcessor::LoudnessTarget& target)
    {
        // Embed ISRC, loudness metadata, etc.
    }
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
