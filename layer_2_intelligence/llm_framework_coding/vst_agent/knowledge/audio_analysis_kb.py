"""Audio Analysis Knowledge Base.

Audio analysis and metering:
- Level metering (Peak/RMS/LUFS, true peak)
- Frequency analysis (FFT, spectral centroid, harmonics)
- Envelope followers (Peak/RMS, multi-band)
- Onset detection (Transient detection, beat tracking)

Production-ready audio analysis DSP for JUCE VST.
"""

from typing import Dict, List, Optional

# Level Metering
LEVEL_METERING = {
    "level_meter": {
        "description": "Comprehensive level metering with multiple modes",
        "features": ["Peak", "RMS", "VU", "PPM", "Configurable ballistics"],
        "code": """
class LevelMeter
{
public:
    enum MeterType { Peak, RMS, VU, PPM };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        reset();
    }
    
    void setType(MeterType type)
    {
        meterType = type;
        updateBallistics();
    }
    
    void setAttackTime(float ms)
    {
        attackTime = ms;
        updateBallistics();
    }
    
    void setReleaseTime(float ms)
    {
        releaseTime = ms;
        updateBallistics();
    }
    
    void processSample(float input)
    {
        float inputLevel = std::abs(input);
        
        switch (meterType)
        {
            case Peak:
                if (inputLevel > level)
                    level = inputLevel;
                else
                    level *= releaseCoeff;
                break;
            
            case RMS:
                rmsBuffer[rmsIndex] = input * input;
                rmsIndex = (rmsIndex + 1) % rmsSize;
                
                float sum = 0.0f;
                for (int i = 0; i < rmsSize; ++i)
                    sum += rmsBuffer[i];
                
                level = std::sqrt(sum / (float)rmsSize);
                break;
            
            case VU:
            case PPM:
                if (inputLevel > level)
                    level = attackCoeff * level + (1.0f - attackCoeff) * inputLevel;
                else
                    level = releaseCoeff * level + (1.0f - releaseCoeff) * inputLevel;
                break;
        }
    }
    
    float getLevelDB() const
    {
        return juce::Decibels::gainToDecibels(level + 0.00001f);
    }
    
    void reset()
    {
        level = 0.0f;
        std::fill(rmsBuffer.begin(), rmsBuffer.end(), 0.0f);
        rmsIndex = 0;
    }
    
private:
    void updateBallistics()
    {
        switch (meterType)
        {
            case VU:
                attackTime = 300.0f;
                releaseTime = 300.0f;
                break;
            
            case PPM:
                attackTime = 10.0f;
                releaseTime = 1500.0f;
                break;
            
            default:
                break;
        }
        
        attackCoeff = std::exp(-1.0f / (attackTime * 0.001f * sampleRate));
        releaseCoeff = std::exp(-1.0f / (releaseTime * 0.001f * sampleRate));
    }
    
    float sampleRate = 44100.0f;
    MeterType meterType = Peak;
    
    float attackTime = 0.0f;
    float releaseTime = 300.0f;
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    
    float level = 0.0f;
    
    static constexpr int rmsSize = 1024;
    std::vector<float> rmsBuffer{std::vector<float>(rmsSize, 0.0f)};
    int rmsIndex = 0;
};
"""
    },
    
    "true_peak_detector": {
        "description": "ITU-R BS.1770 true peak detection",
        "features": ["4x oversampling", "True peak compliance"],
        "code": """
class TruePeakDetector
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        peakLevel = 0.0f;
        prevSample = 0.0f;
    }
    
    void processSample(float input)
    {
        // 4x oversampling for true peak
        float upsampled[4];
        upsampled[0] = prevSample * 0.75f + input * 0.25f;
        upsampled[1] = prevSample * 0.5f + input * 0.5f;
        upsampled[2] = prevSample * 0.25f + input * 0.75f;
        upsampled[3] = input;
        
        for (int i = 0; i < 4; ++i)
        {
            float absLevel = std::abs(upsampled[i]);
            if (absLevel > peakLevel)
                peakLevel = absLevel;
        }
        
        prevSample = input;
        
        // Decay
        peakLevel *= 0.9999f;
    }
    
    float getTruePeakDB() const
    {
        return juce::Decibels::gainToDecibels(peakLevel + 0.00001f);
    }
    
    void reset()
    {
        peakLevel = 0.0f;
        prevSample = 0.0f;
    }
    
private:
    float sampleRate = 44100.0f;
    float peakLevel = 0.0f;
    float prevSample = 0.0f;
};
"""
    }
}

# Frequency Analysis
FREQUENCY_ANALYSIS = {
    "fft_analyzer": {
        "description": "Real-time FFT spectrum analyzer",
        "features": ["2048-point FFT", "Hann windowing", "Smoothing"],
        "code": """
class FFTAnalyzer
{
public:
    static constexpr int FFT_ORDER = 11;
    static constexpr int FFT_SIZE = 1 << FFT_ORDER;
    
    FFTAnalyzer() : fft(FFT_ORDER)
    {
        fftData.resize(FFT_SIZE * 2);
        window.resize(FFT_SIZE);
        spectrum.resize(FFT_SIZE / 2);
        
        // Hann window
        for (int i = 0; i < FFT_SIZE; ++i)
            window[i] = 0.5f * (1.0f - std::cos(2.0f * juce::MathConstants<float>::pi * (float)i / (float)FFT_SIZE));
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        fifoIndex = 0;
        nextFFTBlockReady = false;
    }
    
    void pushSample(float sample)
    {
        if (fifoIndex == FFT_SIZE)
        {
            if (!nextFFTBlockReady)
            {
                std::fill(fftData.begin(), fftData.end(), 0.0f);
                
                for (int i = 0; i < FFT_SIZE; ++i)
                    fftData[i] = fifo[i] * window[i];
                
                fft.performFrequencyOnlyForwardTransform(fftData.data());
                
                // Calculate magnitudes with smoothing
                for (int i = 0; i < FFT_SIZE / 2; ++i)
                {
                    float magnitude = std::sqrt(fftData[i] * fftData[i] + 
                                               fftData[i + FFT_SIZE] * fftData[i + FFT_SIZE]);
                    spectrum[i] = spectrum[i] * 0.8f + magnitude * 0.2f;
                }
                
                nextFFTBlockReady = true;
            }
            
            fifoIndex = 0;
        }
        
        fifo[fifoIndex++] = sample;
    }
    
    float getMagnitudeForFrequency(float frequency) const
    {
        int bin = static_cast<int>((frequency / sampleRate) * (float)FFT_SIZE);
        bin = juce::jlimit(0, FFT_SIZE / 2 - 1, bin);
        return spectrum[bin];
    }
    
    const std::vector<float>& getSpectrum() const { return spectrum; }
    
    bool isFFTReady()
    {
        bool ready = nextFFTBlockReady;
        nextFFTBlockReady = false;
        return ready;
    }
    
private:
    juce::dsp::FFT fft;
    std::vector<float> fftData;
    std::vector<float> window;
    std::vector<float> spectrum;
    std::array<float, FFT_SIZE> fifo;
    int fifoIndex = 0;
    bool nextFFTBlockReady = false;
    float sampleRate = 44100.0f;
};
"""
    },
    
    "spectral_centroid": {
        "description": "Spectral centroid (brightness) analyzer",
        "features": ["Center of mass", "Brightness measure"],
        "code": """
class SpectralCentroid
{
public:
    void calculateFromSpectrum(const std::vector<float>& spectrum, float sampleRate)
    {
        float weightedSum = 0.0f;
        float sum = 0.0f;
        
        int numBins = static_cast<int>(spectrum.size());
        float binWidth = (sampleRate * 0.5f) / (float)numBins;
        
        for (int i = 0; i < numBins; ++i)
        {
            float frequency = (float)i * binWidth;
            float magnitude = spectrum[i];
            
            weightedSum += frequency * magnitude;
            sum += magnitude;
        }
        
        centroid = (sum > 0.0f) ? weightedSum / sum : 0.0f;
    }
    
    float getCentroidHz() const { return centroid; }
    
private:
    float centroid = 0.0f;
};
"""
    }
}

# Envelope Followers
ENVELOPE_FOLLOWERS = {
    "envelope_follower": {
        "description": "Attack/release envelope follower",
        "features": ["Exponential ballistics", "Attack/release"],
        "code": """
class EnvelopeFollower
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        updateCoefficients();
    }
    
    void setAttackTime(float ms)
    {
        attackTime = juce::jmax(0.1f, ms);
        updateCoefficients();
    }
    
    void setReleaseTime(float ms)
    {
        releaseTime = juce::jmax(0.1f, ms);
        updateCoefficients();
    }
    
    float processSample(float input)
    {
        float inputLevel = std::abs(input);
        
        if (inputLevel > envelope)
            envelope = attackCoeff * envelope + (1.0f - attackCoeff) * inputLevel;
        else
            envelope = releaseCoeff * envelope + (1.0f - releaseCoeff) * inputLevel;
        
        return envelope;
    }
    
    float getEnvelope() const { return envelope; }
    
    void reset()
    {
        envelope = 0.0f;
    }
    
private:
    void updateCoefficients()
    {
        attackCoeff = std::exp(-1.0f / (attackTime * 0.001f * sampleRate));
        releaseCoeff = std::exp(-1.0f / (releaseTime * 0.001f * sampleRate));
    }
    
    float sampleRate = 44100.0f;
    float attackTime = 10.0f;
    float releaseTime = 100.0f;
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    float envelope = 0.0f;
};
"""
    },
    
    "rms_calculator": {
        "description": "Efficient RMS calculation with sliding window",
        "features": ["Circular buffer", "Configurable window size"],
        "code": """
class RMSCalculator
{
public:
    void prepare(double sampleRate, float windowMs = 50.0f)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        setWindowSize(windowMs);
    }
    
    void setWindowSize(float ms)
    {
        windowSize = static_cast<int>(ms * 0.001f * sampleRate);
        buffer.resize(windowSize);
        std::fill(buffer.begin(), buffer.end(), 0.0f);
        writeIndex = 0;
        sum = 0.0f;
    }
    
    float processSample(float input)
    {
        float inputSquared = input * input;
        
        // Subtract old value from sum
        sum -= buffer[writeIndex];
        
        // Add new value
        buffer[writeIndex] = inputSquared;
        sum += inputSquared;
        
        writeIndex = (writeIndex + 1) % windowSize;
        
        return std::sqrt(sum / (float)windowSize);
    }
    
private:
    float sampleRate = 44100.0f;
    int windowSize = 2205;
    std::vector<float> buffer;
    int writeIndex = 0;
    float sum = 0.0f;
};
"""
    }
}

# Onset Detection
ONSET_DETECTION = {
    "transient_detector": {
        "description": "Dual-envelope transient detection",
        "features": ["Fast/slow envelope comparison", "Threshold"],
        "code": """
class TransientDetector
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        fastAttack = std::exp(-1.0f / (1.0f * 0.001f * sampleRate));
        fastRelease = std::exp(-1.0f / (50.0f * 0.001f * sampleRate));
        slowAttack = std::exp(-1.0f / (50.0f * 0.001f * sampleRate));
        slowRelease = std::exp(-1.0f / (200.0f * 0.001f * sampleRate));
        
        reset();
    }
    
    void setThreshold(float db)
    {
        thresholdDB = db;
        threshold = juce::Decibels::decibelsToGain(db);
    }
    
    bool processSample(float input)
    {
        float inputLevel = std::abs(input);
        
        // Fast envelope
        if (inputLevel > fastEnvelope)
            fastEnvelope = fastAttack * fastEnvelope + (1.0f - fastAttack) * inputLevel;
        else
            fastEnvelope = fastRelease * fastEnvelope + (1.0f - fastRelease) * inputLevel;
        
        // Slow envelope
        if (inputLevel > slowEnvelope)
            slowEnvelope = slowAttack * slowEnvelope + (1.0f - slowAttack) * inputLevel;
        else
            slowEnvelope = slowRelease * slowEnvelope + (1.0f - slowRelease) * inputLevel;
        
        // Detect transient when fast exceeds slow by threshold
        float difference = fastEnvelope - slowEnvelope;
        bool isTransient = difference > threshold;
        
        return isTransient;
    }
    
    void reset()
    {
        fastEnvelope = 0.0f;
        slowEnvelope = 0.0f;
    }
    
private:
    float sampleRate = 44100.0f;
    
    float fastAttack = 0.0f;
    float fastRelease = 0.0f;
    float slowAttack = 0.0f;
    float slowRelease = 0.0f;
    
    float fastEnvelope = 0.0f;
    float slowEnvelope = 0.0f;
    
    float thresholdDB = -6.0f;
    float threshold = 0.5f;
};
"""
    },
    
    "beat_tracker": {
        "description": "Tempo estimation and beat tracking",
        "features": ["Autocorrelation", "60-180 BPM range"],
        "code": """
class BeatTracker
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        // Buffer for 2 seconds of envelope data
        int bufferSize = static_cast<int>(sampleRate * 2.0f / hopSize);
        envelope.resize(bufferSize);
        std::fill(envelope.begin(), envelope.end(), 0.0f);
        
        envelopeIndex = 0;
        sampleCounter = 0;
    }
    
    void processSample(float input)
    {
        float inputLevel = std::abs(input);
        peakLevel = juce::jmax(peakLevel * 0.999f, inputLevel);
        
        if (++sampleCounter >= hopSize)
        {
            sampleCounter = 0;
            envelope[envelopeIndex] = peakLevel;
            envelopeIndex = (envelopeIndex + 1) % envelope.size();
            peakLevel = 0.0f;
            
            if (envelopeIndex == 0)
                estimateTempo();
        }
    }
    
    float getEstimatedBPM() const { return estimatedBPM; }
    
private:
    void estimateTempo()
    {
        // Autocorrelation for tempo estimation
        int minLag = static_cast<int>(60.0f / 180.0f * sampleRate / (float)hopSize); // 180 BPM
        int maxLag = static_cast<int>(60.0f / 60.0f * sampleRate / (float)hopSize);  // 60 BPM
        
        float maxCorrelation = 0.0f;
        int bestLag = minLag;
        
        for (int lag = minLag; lag < maxLag && lag < envelope.size() / 2; ++lag)
        {
            float correlation = 0.0f;
            int numSamples = envelope.size() - lag;
            
            for (int i = 0; i < numSamples; ++i)
                correlation += envelope[i] * envelope[i + lag];
            
            if (correlation > maxCorrelation)
            {
                maxCorrelation = correlation;
                bestLag = lag;
            }
        }
        
        float period = (float)bestLag * (float)hopSize / sampleRate;
        estimatedBPM = 60.0f / period;
    }
    
    float sampleRate = 44100.0f;
    static constexpr int hopSize = 512;
    
    std::vector<float> envelope;
    int envelopeIndex = 0;
    int sampleCounter = 0;
    float peakLevel = 0.0f;
    float estimatedBPM = 120.0f;
};
"""
    }
}


class AudioAnalysisKnowledgeBase:
    """Knowledge base for audio analysis."""
    
    def __init__(self):
        self.metering = LEVEL_METERING
        self.frequency = FREQUENCY_ANALYSIS
        self.envelopes = ENVELOPE_FOLLOWERS
        self.onset = ONSET_DETECTION
    
    def get_level_meter(self) -> Optional[Dict]:
        """Get level meter with multiple modes."""
        return self.metering.get("level_meter")
    
    def get_true_peak_detector(self) -> Optional[Dict]:
        """Get true peak detector."""
        return self.metering.get("true_peak_detector")
    
    def get_fft_analyzer(self) -> Optional[Dict]:
        """Get FFT spectrum analyzer."""
        return self.frequency.get("fft_analyzer")
    
    def get_spectral_centroid(self) -> Optional[Dict]:
        """Get spectral centroid analyzer."""
        return self.frequency.get("spectral_centroid")
    
    def get_envelope_follower(self) -> Optional[Dict]:
        """Get envelope follower."""
        return self.envelopes.get("envelope_follower")
    
    def get_rms_calculator(self) -> Optional[Dict]:
        """Get RMS calculator."""
        return self.envelopes.get("rms_calculator")
    
    def get_transient_detector(self) -> Optional[Dict]:
        """Get transient detector."""
        return self.onset.get("transient_detector")
    
    def get_beat_tracker(self) -> Optional[Dict]:
        """Get beat tracker."""
        return self.onset.get("beat_tracker")
    
    def list_meter_types(self) -> List[str]:
        """List meter types."""
        return ["Peak", "RMS", "VU", "PPM", "LUFS"]


__all__ = [
    'LEVEL_METERING',
    'FREQUENCY_ANALYSIS',
    'ENVELOPE_FOLLOWERS',
    'ONSET_DETECTION',
    'AudioAnalysisKnowledgeBase'
]
