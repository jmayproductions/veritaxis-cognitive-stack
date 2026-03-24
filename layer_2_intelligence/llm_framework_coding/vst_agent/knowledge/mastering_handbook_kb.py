"""
Mastering Engineer's Handbook Knowledge Base
Contains professional mastering engineering workflows and techniques
"""

class MasteringEngineersHandbookKnowledgeBase:
    """Knowledge base for professional mastering engineering practices"""
    
    def __init__(self):
        self.knowledge = {
            "mastering_workflow": {
                "description": "Professional mastering session workflow and organization",
                "features": [
                    "Session preparation and file organization",
                    "Multiple revision handling",
                    "Client feedback integration",
                    "Batch processing for albums",
                    "Sequencing and track spacing",
                    "PQ codes and CD text",
                    "DDP master creation",
                    "Quality assurance checklist"
                ],
                "code": """
// Mastering Session Manager
class MasteringSessionManager
{
public:
    struct Track
    {
        std::string title;
        std::string artist;
        juce::File audioFile;
        float targetLUFS;
        float fadeInTime;
        float fadeOutTime;
        int trackNumber;
        std::string isrc;
    };
    
    struct Album
    {
        std::string albumTitle;
        std::string artist;
        std::vector<Track> tracks;
        float gapBetweenTracks; // seconds
        std::string upc;
    };
    
    void createNewSession(const std::string& albumTitle, const std::string& artist)
    {
        album.albumTitle = albumTitle;
        album.artist = artist;
        album.gapBetweenTracks = 2.0f; // Default 2 second gap
        album.tracks.clear();
    }
    
    void addTrack(const Track& track)
    {
        album.tracks.push_back(track);
    }
    
    void setTrackSpacing(float seconds)
    {
        album.gapBetweenTracks = juce::jlimit(0.0f, 10.0f, seconds);
    }
    
    void sequenceTracks(juce::AudioBuffer<float>& masterBuffer)
    {
        // Calculate total length
        int totalSamples = 0;
        int gapSamples = static_cast<int>(sampleRate * album.gapBetweenTracks);
        
        for (const auto& track : album.tracks)
        {
            // Would load track audio file and add its length
            totalSamples += 48000 * 240; // Placeholder: 240 seconds per track
            totalSamples += gapSamples;
        }
        
        masterBuffer.setSize(2, totalSamples);
        masterBuffer.clear();
        
        int position = 0;
        for (const auto& track : album.tracks)
        {
            // Load track audio
            juce::AudioBuffer<float> trackBuffer;
            loadTrackAudio(track, trackBuffer);
            
            // Apply fades
            applyFadeIn(trackBuffer, track.fadeInTime);
            applyFadeOut(trackBuffer, track.fadeOutTime);
            
            // Copy to master
            for (int ch = 0; ch < 2; ++ch)
            {
                masterBuffer.copyFrom(ch, position, trackBuffer, ch, 0, trackBuffer.getNumSamples());
            }
            
            position += trackBuffer.getNumSamples() + gapSamples;
        }
    }
    
    void applyFadeIn(juce::AudioBuffer<float>& buffer, float fadeTime)
    {
        int fadeSamples = static_cast<int>(sampleRate * fadeTime);
        fadeSamples = std::min(fadeSamples, buffer.getNumSamples());
        
        for (int i = 0; i < fadeSamples; ++i)
        {
            float gain = static_cast<float>(i) / fadeSamples;
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                buffer.setSample(ch, i, buffer.getSample(ch, i) * gain);
            }
        }
    }
    
    void applyFadeOut(juce::AudioBuffer<float>& buffer, float fadeTime)
    {
        int fadeSamples = static_cast<int>(sampleRate * fadeTime);
        fadeSamples = std::min(fadeSamples, buffer.getNumSamples());
        int startPos = buffer.getNumSamples() - fadeSamples;
        
        for (int i = 0; i < fadeSamples; ++i)
        {
            float gain = 1.0f - (static_cast<float>(i) / fadeSamples);
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                buffer.setSample(ch, startPos + i, buffer.getSample(ch, startPos + i) * gain);
            }
        }
    }
    
    void exportDDP(const juce::File& outputFolder)
    {
        // Create DDP master with PQ codes, CD text, ISRC
        createDDPImage(outputFolder);
    }
    
private:
    Album album;
    float sampleRate = 44100.0f;
    
    void loadTrackAudio(const Track& track, juce::AudioBuffer<float>& buffer)
    {
        // Load audio file using JUCE AudioFormatManager
    }
    
    void createDDPImage(const juce::File& outputFolder)
    {
        // Create DDP 2.00 compliant image
    }
};
"""
            },
            
            "analog_coloration": {
                "description": "Analog hardware emulation and saturation",
                "features": [
                    "Tape saturation modeling",
                    "Console summing emulation",
                    "Tube harmonics",
                    "Transformer coloration",
                    "Soft clipping algorithms",
                    "Analog non-linearities",
                    "Warmth and glue characteristics",
                    "Drive and bias controls"
                ],
                "code": """
// Tape Saturation Emulation
class TapeSaturation
{
public:
    enum TapeType
    {
        Type1,  // Modern high-output (less saturation)
        Type2,  // Chrome/cobalt (moderate saturation)
        Cassette // Consumer cassette (heavy saturation)
    };
    
    void prepare(float sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Tape characteristics
        initializeTapeModel();
    }
    
    void initializeTapeModel()
    {
        // Frequency response modeling
        // Tape machines typically have:
        // - Low frequency boost (head bump around 60-100Hz)
        // - High frequency roll-off (tape loss above 15kHz)
        // - Hysteresis (non-linear magnetization)
    }
    
    float process(float input, TapeType type, float drive, float bias)
    {
        // Input stage - drive/gain
        float driven = input * std::pow(10.0f, drive / 20.0f);
        
        // Tape saturation (different characteristics per type)
        float saturated = 0.0f;
        
        switch (type)
        {
            case Type1:
                // Modern tape - gentle saturation
                saturated = std::tanh(driven * 1.2f);
                break;
            
            case Type2:
                // Chrome - moderate compression
                saturated = std::tanh(driven * 1.8f) * 0.9f;
                break;
            
            case Cassette:
                // Heavy compression and distortion
                saturated = std::tanh(driven * 2.5f) * 0.8f;
                break;
        }
        
        // Bias adds even harmonics (warmth)
        if (bias > 0.0f)
        {
            float biased = saturated + (saturated * saturated) * bias * 0.3f;
            saturated = std::tanh(biased);
        }
        
        // Tape "wow and flutter" (subtle pitch modulation)
        float modulation = applyWowAndFlutter(saturated);
        
        // High frequency roll-off (tape loss)
        float filtered = applyTapeLoss(modulation);
        
        return filtered;
    }
    
    float applyWowAndFlutter(float input)
    {
        // Very subtle pitch modulation (0.1-0.3 Hz for wow, 3-10 Hz for flutter)
        // Simplified - would use delay line with modulated read position
        return input;
    }
    
    float applyTapeLoss(float input)
    {
        // Simple 1-pole low-pass for tape HF loss
        float cutoff = 15000.0f;
        float RC = 1.0f / (juce::MathConstants<float>::twoPi * cutoff);
        float dt = 1.0f / sampleRate;
        float alpha = dt / (RC + dt);
        
        tapeFilterState = alpha * input + (1.0f - alpha) * tapeFilterState;
        return tapeFilterState;
    }
    
private:
    float sampleRate = 44100.0f;
    float tapeFilterState = 0.0f;
};

// Console Summing Emulation
class ConsoleSummingEmulation
{
public:
    enum ConsoleType
    {
        SSL,      // Clean, punchy
        Neve,     // Warm, thick
        API,      // Fast, aggressive
        Vintage   // Colored, saturated
    };
    
    float processChannel(float input, ConsoleType type)
    {
        // Channel amp stage
        float ampOutput = channelAmpStage(input, type);
        
        // Bus summing (soft clipping when channels add up)
        channelSum += ampOutput;
        
        return ampOutput;
    }
    
    float getMixBus()
    {
        // Bus compression and saturation
        float compressed = busSaturation(channelSum, currentConsoleType);
        
        // Reset sum for next buffer
        channelSum = 0.0f;
        
        return compressed;
    }
    
    float channelAmpStage(float input, ConsoleType type)
    {
        float output = input;
        
        switch (type)
        {
            case SSL:
                // Clean with slight high-end presence
                output = std::tanh(input * 1.1f) * 1.05f;
                break;
            
            case Neve:
                // Transformer coloration, thick midrange
                output = std::tanh(input * 1.3f);
                output += input * input * 0.1f; // Even harmonics
                break;
            
            case API:
                // Punchy, forward
                output = std::tanh(input * 1.5f) * 0.95f;
                break;
            
            case Vintage:
                // Heavy coloration
                output = std::tanh(input * 2.0f) * 0.85f;
                output += std::sin(input * 3.0f) * 0.05f; // Odd harmonics
                break;
        }
        
        return output;
    }
    
    float busSaturation(float input, ConsoleType type)
    {
        // Master bus typically has subtle glue compression
        float ratio = 1.05f; // Very gentle
        float threshold = 0.7f;
        
        float compressed = input;
        if (std::abs(input) > threshold)
        {
            float over = std::abs(input) - threshold;
            float sign = input > 0.0f ? 1.0f : -1.0f;
            compressed = (threshold + over / ratio) * sign;
        }
        
        // Add transformer saturation
        return std::tanh(compressed * 1.1f);
    }
    
    void setConsoleType(ConsoleType type)
    {
        currentConsoleType = type;
    }
    
private:
    ConsoleType currentConsoleType = SSL;
    float channelSum = 0.0f;
};
"""
            },
            
            "mastering_eq_techniques": {
                "description": "Advanced EQ strategies for mastering",
                "features": [
                    "Linear phase EQ for transient preservation",
                    "Minimum phase EQ for natural sound",
                    "Dynamic EQ for problem frequencies",
                    "Tilt EQ for overall tonal balance",
                    "Mid-side EQ for width control",
                    "Match EQ for reference matching",
                    "Surgical notches for resonances",
                    "Broad boosts for musicality"
                ],
                "code": """
// Linear Phase vs Minimum Phase EQ
class MasteringEQDual
{
public:
    enum PhaseMode
    {
        LinearPhase,    // Zero phase distortion, pre-ringing
        MinimumPhase    // Natural, no pre-ringing
    };
    
    void prepare(float sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Linear phase requires FFT processing
        fftSize = 2048;
        fft = std::make_unique<juce::dsp::FFT>(std::log2(fftSize));
        
        // Minimum phase uses biquad filters
        initializeBiquads();
    }
    
    void initializeBiquads()
    {
        // Initialize biquad state for minimum phase mode
        for (int ch = 0; ch < 2; ++ch)
        {
            for (int band = 0; band < 5; ++band)
            {
                z1[ch][band] = 0.0f;
                z2[ch][band] = 0.0f;
            }
        }
    }
    
    float process(float input, int channel, PhaseMode mode)
    {
        if (mode == LinearPhase)
        {
            return processLinearPhase(input, channel);
        }
        else
        {
            return processMinimumPhase(input, channel);
        }
    }
    
    float processLinearPhase(float input, int channel)
    {
        // Store in FFT buffer
        fftBuffer[writePos] = input;
        writePos = (writePos + 1) % fftSize;
        
        if (writePos == 0)
        {
            // Process full FFT block
            std::vector<float> fftData(fftSize * 2, 0.0f);
            
            for (int i = 0; i < fftSize; ++i)
            {
                fftData[i * 2] = fftBuffer[i]; // Real
            }
            
            fft->performRealOnlyForwardTransform(fftData.data());
            
            // Apply EQ in frequency domain
            applyFrequencyDomainEQ(fftData);
            
            fft->performRealOnlyInverseTransform(fftData.data());
            
            // Copy back
            for (int i = 0; i < fftSize; ++i)
            {
                fftBuffer[i] = fftData[i * 2] / fftSize;
            }
        }
        
        return fftBuffer[(writePos + fftSize / 2) % fftSize];
    }
    
    void applyFrequencyDomainEQ(std::vector<float>& fftData)
    {
        // Apply magnitude response without changing phase
        for (int bin = 0; bin <= fftSize / 2; ++bin)
        {
            float real = fftData[bin * 2];
            float imag = fftData[bin * 2 + 1];
            float magnitude = std::sqrt(real * real + imag * imag);
            float phase = std::atan2(imag, real);
            
            // Apply EQ curve
            float gain = getEQGainAtBin(bin);
            magnitude *= gain;
            
            // Reconstruct with same phase
            fftData[bin * 2] = magnitude * std::cos(phase);
            fftData[bin * 2 + 1] = magnitude * std::sin(phase);
        }
    }
    
    float getEQGainAtBin(int bin)
    {
        // Calculate frequency for this bin
        float freq = (bin * sampleRate) / fftSize;
        
        // Apply EQ curve (simplified)
        float gain = 1.0f;
        
        // Example: boost highs
        if (freq > 8000.0f)
        {
            gain = 1.2f;
        }
        
        return gain;
    }
    
    float processMinimumPhase(float input, int channel)
    {
        // Standard biquad cascade (natural phase response)
        float output = input;
        
        for (int band = 0; band < numBands; ++band)
        {
            output = processBiquad(output, channel, band);
        }
        
        return output;
    }
    
    float processBiquad(float input, int channel, int band)
    {
        // Standard biquad filter
        float output = b0[band] * input + b1[band] * z1[channel][band] + 
                      b2[band] * z2[channel][band] - a1[band] * z1Output[channel][band] - 
                      a2[band] * z2Output[channel][band];
        
        z2[channel][band] = z1[channel][band];
        z1[channel][band] = input;
        z2Output[channel][band] = z1Output[channel][band];
        z1Output[channel][band] = output;
        
        return output;
    }
    
private:
    float sampleRate = 44100.0f;
    int fftSize = 2048;
    std::unique_ptr<juce::dsp::FFT> fft;
    std::array<float, 2048> fftBuffer{};
    int writePos = 0;
    
    static constexpr int numBands = 5;
    std::array<float, numBands> b0{}, b1{}, b2{}, a1{}, a2{};
    std::array<std::array<float, numBands>, 2> z1{}, z2{}, z1Output{}, z2Output{};
};

// Dynamic EQ for Problem Frequencies
class DynamicMasteringEQ
{
public:
    struct DynamicBand
    {
        float frequency;
        float threshold; // dB
        float ratio;
        float q;
        bool active;
    };
    
    void addDynamicBand(float freq, float thresholdDb, float ratio, float q)
    {
        DynamicBand band;
        band.frequency = freq;
        band.threshold = std::pow(10.0f, thresholdDb / 20.0f);
        band.ratio = ratio;
        band.q = q;
        band.active = true;
        
        bands.push_back(band);
    }
    
    float process(float input)
    {
        float output = input;
        
        for (auto& band : bands)
        {
            if (!band.active)
                continue;
            
            // Extract frequency band
            float bandSignal = extractBand(input, band.frequency, band.q);
            
            // Measure level
            float level = std::abs(bandSignal);
            
            // Apply compression if over threshold
            if (level > band.threshold)
            {
                float gainReduction = band.threshold / level;
                gainReduction = 1.0f - (1.0f - gainReduction) / band.ratio;
                
                // Apply reduction to that band
                output *= gainReduction;
            }
        }
        
        return output;
    }
    
    float extractBand(float input, float frequency, float q)
    {
        // Bandpass filter at target frequency
        // Simplified - would use proper biquad
        return input;
    }
    
private:
    std::vector<DynamicBand> bands;
};
"""
            },
            
            "mastering_compression": {
                "description": "Advanced compression techniques for mastering",
                "features": [
                    "Multiband compression strategies",
                    "Parallel compression for punch",
                    "Serial compression chains",
                    "Sidechain filtering",
                    "Variable ratio compression",
                    "Transient preservation",
                    "RMS vs peak detection",
                    "Auto-release algorithms"
                ],
                "code": """
// Multiband Mastering Compressor
class MultibandMasteringCompressor
{
public:
    struct Band
    {
        float lowFreq;
        float highFreq;
        float threshold;
        float ratio;
        float attack;
        float release;
        float makeupGain;
        bool solo;
        bool bypass;
    };
    
    void prepare(float sampleRate)
    {
        this->sampleRate = sampleRate;
        
        // Initialize 4 bands: Low, Low-Mid, High-Mid, High
        bands[0] = {20.0f, 200.0f, 0.8f, 2.0f, 0.01f, 0.1f, 1.0f, false, false};
        bands[1] = {200.0f, 2000.0f, 0.75f, 2.5f, 0.005f, 0.08f, 1.0f, false, false};
        bands[2] = {2000.0f, 8000.0f, 0.7f, 3.0f, 0.003f, 0.06f, 1.0f, false, false};
        bands[3] = {8000.0f, 20000.0f, 0.65f, 3.5f, 0.002f, 0.05f, 1.0f, false, false};
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer)
    {
        // Split into bands
        std::array<juce::AudioBuffer<float>, 4> bandBuffers;
        splitIntoBands(buffer, bandBuffers);
        
        // Compress each band
        for (int b = 0; b < 4; ++b)
        {
            if (!bands[b].bypass)
            {
                compressBand(bandBuffers[b], bands[b]);
            }
        }
        
        // Sum bands back (or solo if requested)
        buffer.clear();
        for (int b = 0; b < 4; ++b)
        {
            bool shouldInclude = !bands[b].solo;
            for (int checkBand = 0; checkBand < 4; ++checkBand)
            {
                if (bands[checkBand].solo)
                {
                    shouldInclude = (b == checkBand);
                    break;
                }
            }
            
            if (shouldInclude)
            {
                for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
                {
                    buffer.addFrom(ch, 0, bandBuffers[b], ch, 0, buffer.getNumSamples());
                }
            }
        }
    }
    
    void splitIntoBands(const juce::AudioBuffer<float>& input,
                       std::array<juce::AudioBuffer<float>, 4>& outputs)
    {
        // Linkwitz-Riley crossovers for clean band splitting
        // Simplified implementation
        for (auto& output : outputs)
        {
            output.setSize(input.getNumChannels(), input.getNumSamples());
            output.makeCopyOf(input);
        }
    }
    
    void compressBand(juce::AudioBuffer<float>& band, const Band& settings)
    {
        for (int i = 0; i < band.getNumSamples(); ++i)
        {
            // Stereo linking
            float left = band.getSample(0, i);
            float right = band.getNumChannels() > 1 ? band.getSample(1, i) : left;
            float level = std::max(std::abs(left), std::abs(right));
            
            // Compute gain reduction
            float gainReduction = 1.0f;
            if (level > settings.threshold)
            {
                float over = level / settings.threshold;
                gainReduction = settings.threshold / level;
                gainReduction *= std::pow(over, (1.0f - 1.0f / settings.ratio));
            }
            
            // Smooth gain changes
            float coeff = (gainReduction < currentGain[0]) ?
                std::exp(-1.0f / (settings.attack * sampleRate)) :
                std::exp(-1.0f / (settings.release * sampleRate));
            
            currentGain[0] = coeff * currentGain[0] + (1.0f - coeff) * gainReduction;
            
            // Apply gain with makeup
            for (int ch = 0; ch < band.getNumChannels(); ++ch)
            {
                band.setSample(ch, i, band.getSample(ch, i) * currentGain[0] * settings.makeupGain);
            }
        }
    }
    
    void setBandParameter(int bandIndex, const Band& newSettings)
    {
        if (bandIndex >= 0 && bandIndex < 4)
        {
            bands[bandIndex] = newSettings;
        }
    }
    
private:
    float sampleRate = 44100.0f;
    std::array<Band, 4> bands;
    std::array<float, 2> currentGain{1.0f, 1.0f};
};

// Parallel Compression (New York Style)
class ParallelMasteringCompression
{
public:
    void process(juce::AudioBuffer<float>& buffer, float dryWetMix)
    {
        // Store dry signal
        dryBuffer.makeCopyOf(buffer);
        
        // Heavy compression on wet signal
        applyHeavyCompression(buffer);
        
        // Blend dry and compressed
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float dry = dryBuffer.getSample(ch, i);
                float wet = buffer.getSample(ch, i);
                buffer.setSample(ch, i, dry * (1.0f - dryWetMix) + wet * dryWetMix);
            }
        }
    }
    
    void applyHeavyCompression(juce::AudioBuffer<float>& buffer)
    {
        // Aggressive settings for parallel compression
        float threshold = 0.3f;
        float ratio = 10.0f;
        float attack = 0.001f;
        float release = 0.05f;
        
        // Process (simplified)
        for (int i = 0; i < buffer.getNumSamples(); ++i)
        {
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                float sample = buffer.getSample(ch, i);
                float level = std::abs(sample);
                
                if (level > threshold)
                {
                    float gainReduction = threshold / level;
                    gainReduction *= std::pow(level / threshold, (1.0f - 1.0f / ratio));
                    sample *= gainReduction;
                }
                
                buffer.setSample(ch, i, sample);
            }
        }
    }
    
private:
    juce::AudioBuffer<float> dryBuffer;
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
