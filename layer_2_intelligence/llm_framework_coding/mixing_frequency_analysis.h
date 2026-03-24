#pragma once

#include <JuceHeader.h>
#include <vector>
#include <cmath>
#include <algorithm>

/**
 * FREQUENCY_ANALYSIS - Professional Metering and Analysis
 * Based on industry-standard mixing and mastering tools
 * 
 * Components:
 * 1. FFT Spectrum Analyzer - Frequency content visualization
 * 2. Peak/RMS Metering - Level monitoring
 * 3. Phase Correlation Meter - Stereo compatibility
 * 4. Loudness Metering - LUFS/K-weighting
 */

namespace MixingFundamentals {

/**
 * FFT-based Spectrum Analyzer
 * Real-time frequency analysis for mixing decisions
 */
class SpectrumAnalyzer {
public:
    static constexpr int FFT_ORDER = 11; // 2048 samples
    static constexpr int FFT_SIZE = 1 << FFT_ORDER;
    static constexpr int NUM_BINS = FFT_SIZE / 2;
    
    SpectrumAnalyzer() : fft(FFT_ORDER) {
        magnitudes.resize(NUM_BINS, 0.0f);
        fftData.resize(FFT_SIZE * 2, 0.0f);
        window.resize(FFT_SIZE);
        
        // Create Hann window for better frequency resolution
        createHannWindow();
    }
    
    void prepare(double sampleRate) {
        fs = sampleRate;
        fifoIndex = 0;
        std::fill(fftData.begin(), fftData.end(), 0.0f);
    }
    
    void pushSample(float sample, int channel = 0) {
        // Only analyze one channel or mono sum
        if (channel == 0 || !stereoAnalysis) {
            if (fifoIndex < FFT_SIZE) {
                fftData[fifoIndex] = sample;
                fifoIndex++;
                
                if (fifoIndex >= FFT_SIZE) {
                    // Buffer full, perform FFT
                    performFFT();
                    fifoIndex = 0;
                }
            }
        }
    }
    
    void pushBlock(const juce::AudioBuffer<float>& buffer) {
        int numSamples = buffer.getNumSamples();
        int numChannels = buffer.getNumChannels();
        
        for (int i = 0; i < numSamples; ++i) {
            // Average channels for mono analysis
            float sample = 0.0f;
            for (int ch = 0; ch < numChannels && ch < 2; ++ch) {
                sample += buffer.getSample(ch, i);
            }
            sample /= juce::jmin(numChannels, 2);
            
            pushSample(sample, 0);
        }
    }
    
    // Get magnitude at specific frequency (dB)
    float getMagnitudeAtFrequency(float frequency) const {
        if (fs <= 0.0) return -100.0f;
        
        int bin = static_cast<int>((frequency / (fs / 2.0)) * NUM_BINS);
        bin = juce::jlimit(0, NUM_BINS - 1, bin);
        
        return magnitudes[bin];
    }
    
    // Get all magnitudes for visualization
    const std::vector<float>& getMagnitudes() const {
        return magnitudes;
    }
    
    // Get frequency for bin index
    float getFrequencyForBin(int bin) const {
        return (static_cast<float>(bin) / NUM_BINS) * static_cast<float>(fs / 2.0);
    }
    
    void setSmoothingFactor(float factor) {
        smoothing = juce::jlimit(0.0f, 0.99f, factor);
    }

private:
    void createHannWindow() {
        for (int i = 0; i < FFT_SIZE; ++i) {
            window[i] = 0.5f * (1.0f - std::cos(2.0f * juce::MathConstants<float>::pi * 
                               i / (FFT_SIZE - 1)));
        }
    }
    
    void performFFT() {
        // Apply window function
        for (int i = 0; i < FFT_SIZE; ++i) {
            fftData[i] *= window[i];
        }
        
        // Perform FFT
        fft.performFrequencyOnlyForwardTransform(fftData.data());
        
        // Convert to dB magnitudes with smoothing
        for (int i = 0; i < NUM_BINS; ++i) {
            float magnitude = fftData[i];
            
            // Convert to dB
            float magnitude_dB = magnitude > 0.0001f ? 
                20.0f * std::log10f(magnitude / NUM_BINS) : -100.0f;
            
            // Smooth
            magnitudes[i] = magnitudes[i] * smoothing + magnitude_dB * (1.0f - smoothing);
        }
    }
    
    juce::dsp::FFT fft;
    std::vector<float> fftData;
    std::vector<float> magnitudes;
    std::vector<float> window;
    int fifoIndex = 0;
    double fs = 44100.0;
    float smoothing = 0.8f;
    bool stereoAnalysis = false;
};

/**
 * Professional Peak and RMS Meter
 * Accurate level monitoring for mixing
 */
class LevelMeter {
public:
    void prepare(double sampleRate) {
        fs = sampleRate;
        
        // RMS window: 300ms (industry standard)
        rmsWindowSize = static_cast<int>(0.3 * fs);
        rmsBuffer.resize(rmsWindowSize, 0.0f);
        rmsIndex = 0;
        rmsSum = 0.0;
        
        // Peak hold: 2 seconds
        peakHoldSamples = static_cast<int>(2.0 * fs);
        
        reset();
    }
    
    void processSample(float sample, int channel = 0) {
        if (channel < 0 || channel >= 2) return;
        
        float absSample = std::abs(sample);
        
        // Update peak
        if (absSample > peakLevel[channel]) {
            peakLevel[channel] = absSample;
            peakHoldCounter[channel] = peakHoldSamples;
        } else {
            // Peak decay
            peakHoldCounter[channel]--;
            if (peakHoldCounter[channel] <= 0) {
                peakLevel[channel] *= 0.9999f; // Slow decay
            }
        }
        
        // Update RMS (sliding window)
        float oldSample = rmsBuffer[rmsIndex];
        rmsBuffer[rmsIndex] = sample * sample;
        rmsSum += (sample * sample) - oldSample;
        rmsIndex = (rmsIndex + 1) % rmsWindowSize;
        
        float rms = std::sqrt(juce::jmax(0.0, rmsSum / rmsWindowSize));
        rmsLevel[channel] = rms;
    }
    
    void processBlock(const juce::AudioBuffer<float>& buffer) {
        int numChannels = buffer.getNumChannels();
        int numSamples = buffer.getNumSamples();
        
        for (int ch = 0; ch < numChannels && ch < 2; ++ch) {
            const float* channelData = buffer.getReadPointer(ch);
            
            for (int i = 0; i < numSamples; ++i) {
                processSample(channelData[i], ch);
            }
        }
    }
    
    // Get levels in dB
    float getPeakLevel_dB(int channel = 0) const {
        if (channel < 0 || channel >= 2) return -100.0f;
        return peakLevel[channel] > 0.0001f ? 
            20.0f * std::log10f(peakLevel[channel]) : -100.0f;
    }
    
    float getRMSLevel_dB(int channel = 0) const {
        if (channel < 0 || channel >= 2) return -100.0f;
        return rmsLevel[channel] > 0.0001f ? 
            20.0f * std::log10f(rmsLevel[channel]) : -100.0f;
    }
    
    // Get crest factor (peak to RMS ratio) - mixing indicator
    float getCrestFactor_dB(int channel = 0) const {
        return getPeakLevel_dB(channel) - getRMSLevel_dB(channel);
    }
    
    // Check for clipping
    bool isClipping(int channel = 0) const {
        if (channel < 0 || channel >= 2) return false;
        return peakLevel[channel] >= 0.999f;
    }
    
    void reset() {
        for (int ch = 0; ch < 2; ++ch) {
            peakLevel[ch] = 0.0f;
            rmsLevel[ch] = 0.0f;
            peakHoldCounter[ch] = 0;
        }
        std::fill(rmsBuffer.begin(), rmsBuffer.end(), 0.0f);
        rmsSum = 0.0;
        rmsIndex = 0;
    }

private:
    double fs = 44100.0;
    
    float peakLevel[2] = {0.0f, 0.0f};
    float rmsLevel[2] = {0.0f, 0.0f};
    int peakHoldCounter[2] = {0, 0};
    int peakHoldSamples = 0;
    
    std::vector<float> rmsBuffer;
    int rmsWindowSize = 0;
    int rmsIndex = 0;
    double rmsSum = 0.0;
};

/**
 * Phase Correlation Meter
 * Stereo compatibility analysis (-1 to +1)
 * +1 = Perfectly in phase (mono compatible)
 *  0 = Uncorrelated (wide stereo)
 * -1 = Perfectly out of phase (phase issues!)
 */
class PhaseCorrelationMeter {
public:
    void prepare(double sampleRate) {
        fs = sampleRate;
        
        // Integration time: 300ms
        integrationSamples = static_cast<int>(0.3 * fs);
        
        reset();
    }
    
    void processSample(float left, float right) {
        // Accumulate correlation values
        sumLeftRight += left * right;
        sumLeftSquared += left * left;
        sumRightSquared += right * right;
        
        sampleCount++;
        
        // Calculate correlation periodically
        if (sampleCount >= integrationSamples) {
            calculateCorrelation();
            
            // Reset accumulators
            sumLeftRight = 0.0;
            sumLeftSquared = 0.0;
            sumRightSquared = 0.0;
            sampleCount = 0;
        }
    }
    
    void processBlock(const juce::AudioBuffer<float>& buffer) {
        if (buffer.getNumChannels() < 2) return;
        
        int numSamples = buffer.getNumSamples();
        const float* left = buffer.getReadPointer(0);
        const float* right = buffer.getReadPointer(1);
        
        for (int i = 0; i < numSamples; ++i) {
            processSample(left[i], right[i]);
        }
    }
    
    // Get correlation value (-1 to +1)
    float getCorrelation() const {
        return currentCorrelation;
    }
    
    // Get interpretation
    enum class PhaseStatus {
        GOOD,           // > 0.5 (good mono compatibility)
        WARNING,        // 0 to 0.5 (wide but acceptable)
        PROBLEM,        // < 0 (phase issues)
    };
    
    PhaseStatus getStatus() const {
        if (currentCorrelation > 0.5f) return PhaseStatus::GOOD;
        if (currentCorrelation > 0.0f) return PhaseStatus::WARNING;
        return PhaseStatus::PROBLEM;
    }
    
    void reset() {
        sumLeftRight = 0.0;
        sumLeftSquared = 0.0;
        sumRightSquared = 0.0;
        sampleCount = 0;
        currentCorrelation = 1.0f;
    }

private:
    void calculateCorrelation() {
        // Pearson correlation coefficient
        double denominator = std::sqrt(sumLeftSquared * sumRightSquared);
        
        if (denominator > 0.0001) {
            float correlation = static_cast<float>(sumLeftRight / denominator);
            
            // Smooth the result
            currentCorrelation = currentCorrelation * 0.8f + correlation * 0.2f;
            currentCorrelation = juce::jlimit(-1.0f, 1.0f, currentCorrelation);
        }
    }
    
    double fs = 44100.0;
    double sumLeftRight = 0.0;
    double sumLeftSquared = 0.0;
    double sumRightSquared = 0.0;
    int sampleCount = 0;
    int integrationSamples = 0;
    float currentCorrelation = 1.0f;
};

/**
 * K-System Metering
 * Bob Katz K-12, K-14, K-20 metering standards
 */
class KSystemMeter {
public:
    enum class KScale {
        K12,    // -12 dBFS = 0 VU (broadcast)
        K14,    // -14 dBFS = 0 VU (pop/rock mixing)
        K20,    // -20 dBFS = 0 VU (classical, wide dynamic range)
    };
    
    KSystemMeter(KScale scale = KScale::K14) : kScale(scale) {
        updateReference();
    }
    
    void prepare(double sampleRate) {
        levelMeter.prepare(sampleRate);
    }
    
    void processBlock(const juce::AudioBuffer<float>& buffer) {
        levelMeter.processBlock(buffer);
    }
    
    void setKScale(KScale scale) {
        kScale = scale;
        updateReference();
    }
    
    // Get reading relative to 0 VU
    float getVUReading_dB(int channel = 0) const {
        float rms_dBFS = levelMeter.getRMSLevel_dB(channel);
        return rms_dBFS - referenceLevel_dBFS;
    }
    
    // Check if level is appropriate for chosen K-scale
    bool isInOptimalRange(int channel = 0) const {
        float vu = getVUReading_dB(channel);
        return vu >= -20.0f && vu <= 0.0f;
    }
    
    void reset() {
        levelMeter.reset();
    }

private:
    void updateReference() {
        switch (kScale) {
            case KScale::K12: referenceLevel_dBFS = -12.0f; break;
            case KScale::K14: referenceLevel_dBFS = -14.0f; break;
            case KScale::K20: referenceLevel_dBFS = -20.0f; break;
        }
    }
    
    KScale kScale;
    float referenceLevel_dBFS = -14.0f;
    LevelMeter levelMeter;
};

/**
 * Complete Metering Suite
 * All-in-one analysis tool
 */
class CompleteMeteringSystem {
public:
    void prepare(double sampleRate) {
        spectrumAnalyzer.prepare(sampleRate);
        levelMeter.prepare(sampleRate);
        phaseCorrelation.prepare(sampleRate);
        kMeter.prepare(sampleRate);
    }
    
    void processBlock(const juce::AudioBuffer<float>& buffer) {
        spectrumAnalyzer.pushBlock(buffer);
        levelMeter.processBlock(buffer);
        phaseCorrelation.processBlock(buffer);
        kMeter.processBlock(buffer);
    }
    
    // Component access
    SpectrumAnalyzer& getSpectrumAnalyzer() { return spectrumAnalyzer; }
    LevelMeter& getLevelMeter() { return levelMeter; }
    PhaseCorrelationMeter& getPhaseCorrelation() { return phaseCorrelation; }
    KSystemMeter& getKMeter() { return kMeter; }
    
    // Quick diagnostics
    struct MixDiagnostics {
        float peakLevel_dBFS;
        float rmsLevel_dBFS;
        float crestFactor_dB;
        float phaseCorrelation;
        bool clipping;
        bool phaseIssues;
        bool goodHeadroom;
        
        std::string getReport() const {
            std::string report;
            report += "Peak: " + std::to_string(peakLevel_dBFS) + " dBFS\n";
            report += "RMS: " + std::to_string(rmsLevel_dBFS) + " dBFS\n";
            report += "Crest: " + std::to_string(crestFactor_dB) + " dB\n";
            report += "Phase: " + std::to_string(phaseCorrelation) + "\n";
            report += "Status: ";
            if (clipping) report += "CLIPPING! ";
            if (phaseIssues) report += "PHASE ISSUES! ";
            if (goodHeadroom) report += "Good headroom";
            report += "\n";
            return report;
        }
    };
    
    MixDiagnostics getDiagnostics(int channel = 0) const {
        MixDiagnostics diag;
        
        diag.peakLevel_dBFS = levelMeter.getPeakLevel_dB(channel);
        diag.rmsLevel_dBFS = levelMeter.getRMSLevel_dB(channel);
        diag.crestFactor_dB = levelMeter.getCrestFactor_dB(channel);
        diag.phaseCorrelation = phaseCorrelation.getCorrelation();
        diag.clipping = levelMeter.isClipping(channel);
        diag.phaseIssues = (diag.phaseCorrelation < 0.0f);
        diag.goodHeadroom = (diag.peakLevel_dBFS < -6.0f); // At least 6dB headroom
        
        return diag;
    }
    
    void reset() {
        levelMeter.reset();
        phaseCorrelation.reset();
        kMeter.reset();
    }

private:
    SpectrumAnalyzer spectrumAnalyzer;
    LevelMeter levelMeter;
    PhaseCorrelationMeter phaseCorrelation;
    KSystemMeter kMeter;
};

/**
 * Frequency Band Analyzer
 * Analyze energy in specific frequency ranges
 */
class FrequencyBandAnalyzer {
public:
    struct BandEnergy {
        float subBass;      // 20-60 Hz
        float bass;         // 60-250 Hz
        float lowMids;      // 250-500 Hz
        float mids;         // 500-2000 Hz
        float upperMids;    // 2000-4000 Hz
        float presence;     // 4000-6000 Hz
        float brilliance;   // 6000-20000 Hz
    };
    
    void prepare(double sampleRate) {
        analyzer.prepare(sampleRate);
    }
    
    void processBlock(const juce::AudioBuffer<float>& buffer) {
        analyzer.pushBlock(buffer);
    }
    
    BandEnergy getBandEnergy() const {
        BandEnergy energy;
        
        energy.subBass = getAverageEnergyInRange(20.0f, 60.0f);
        energy.bass = getAverageEnergyInRange(60.0f, 250.0f);
        energy.lowMids = getAverageEnergyInRange(250.0f, 500.0f);
        energy.mids = getAverageEnergyInRange(500.0f, 2000.0f);
        energy.upperMids = getAverageEnergyInRange(2000.0f, 4000.0f);
        energy.presence = getAverageEnergyInRange(4000.0f, 6000.0f);
        energy.brilliance = getAverageEnergyInRange(6000.0f, 20000.0f);
        
        return energy;
    }

private:
    float getAverageEnergyInRange(float lowFreq, float highFreq) const {
        float sum = 0.0f;
        int count = 0;
        
        for (int bin = 0; bin < SpectrumAnalyzer::NUM_BINS; ++bin) {
            float freq = analyzer.getFrequencyForBin(bin);
            if (freq >= lowFreq && freq <= highFreq) {
                sum += analyzer.getMagnitudes()[bin];
                count++;
            }
        }
        
        return count > 0 ? sum / count : -100.0f;
    }
    
    SpectrumAnalyzer analyzer;
};

} // namespace MixingFundamentals
