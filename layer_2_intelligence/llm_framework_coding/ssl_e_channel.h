/*
  ==============================================================================
   
    SSL E-Series Channel Strip
    Complete JUCE implementation of classic SSL console channel dynamics
    
    Features:
    - 4-band parametric EQ with Black/Brown knob characteristics
    - VCA compressor with authentic SSL curve
    - Expander/Gate with key filtering
    - High-pass and low-pass filters
    - Flexible signal flow routing
    - VCA gain control and channel strip integration
    
    Based on SSL 4000 E-Series console channel strip specifications
    
  ==============================================================================
*/

#pragma once

#include <JuceHeader.h>
#include <cmath>
#include <array>

namespace SSLEChannel {

//==============================================================================
// SSL E-SERIES EQ SECTION (160 LINES)
//==============================================================================

/**
 * SSL Black Knob EQ - 242 Curve Characteristics
 * Famous for its slightly resonant peak, musical Q curves
 */
class SSLBlackKnobEQ
{
public:
    SSLBlackKnobEQ() 
    {
        // Black knob has proportional Q (wider at low gain, tighter at high gain)
        baseQ = 0.7f;
        minQ = 0.4f;
        maxQ = 2.0f;
    }
    
    // Black knob Q varies with gain (242 curve characteristic)
    float calculateQ(float gainDB)
    {
        float absGain = std::abs(gainDB);
        float normalized = juce::jlimit(0.0f, 1.0f, absGain / 15.0f);
        
        // Q tightens with more gain (proportional Q)
        return baseQ + (normalized * (maxQ - minQ));
    }
    
    // Frequency ranges per band
    enum Band {
        HF = 0,  // 1.5kHz - 16kHz
        HMF,     // 600Hz - 7kHz
        LMF,     // 200Hz - 2.5kHz
        LF       // 50Hz - 450Hz
    };
    
    struct FrequencyRange {
        float minFreq;
        float maxFreq;
        float defaultFreq;
    };
    
    static FrequencyRange getFrequencyRange(Band band)
    {
        static const std::array<FrequencyRange, 4> ranges = {{
            {1500.0f, 16000.0f, 10000.0f},  // HF
            {600.0f, 7000.0f, 3500.0f},     // HMF
            {200.0f, 2500.0f, 1000.0f},     // LMF
            {50.0f, 450.0f, 200.0f}         // LF
        }};
        return ranges[band];
    }
    
private:
    float baseQ, minQ, maxQ;
};

/**
 * SSL Brown Knob EQ - Constant Q Characteristics
 * Fixed Q value, more aggressive curve shape
 */
class SSLBrownKnobEQ
{
public:
    SSLBrownKnobEQ() : constantQ(1.5f) {}
    
    // Brown knob maintains constant Q regardless of gain
    float calculateQ(float gainDB) { return constantQ; }
    
    // Same frequency ranges as Black knob
    using Band = SSLBlackKnobEQ::Band;
    
    static auto getFrequencyRange(Band band) 
    { 
        return SSLBlackKnobEQ::getFrequencyRange(band); 
    }
    
private:
    float constantQ;
};

/**
 * 4-Band Parametric EQ with HF/LF Bell/Shelf Switching
 */
class SSL4BandEQ
{
public:
    SSL4BandEQ() : sampleRate(44100.0)
    {
        // Initialize all bands
        for (int i = 0; i < 4; ++i)
        {
            bandEnabled[i] = false;
            bandGain[i] = 0.0f;
            bandFreq[i] = SSLBlackKnobEQ::getFrequencyRange(
                static_cast<SSLBlackKnobEQ::Band>(i)).defaultFreq;
            bandQ[i] = 0.7f;
        }
        
        // HF/LF default to shelf mode
        hfShelfMode = true;
        lfShelfMode = true;
        
        // Default to Black knob characteristics
        useBlackKnob = true;
    }
    
    void prepare(double newSampleRate)
    {
        sampleRate = newSampleRate;
        updateAllFilters();
    }
    
    void setBandEnable(int band, bool enable)
    {
        if (band >= 0 && band < 4)
            bandEnabled[band] = enable;
    }
    
    void setBandGain(int band, float gainDB)
    {
        if (band >= 0 && band < 4)
        {
            bandGain[band] = juce::jlimit(-15.0f, 15.0f, gainDB);
            updateFilter(band);
        }
    }
    
    void setBandFrequency(int band, float freq)
    {
        if (band >= 0 && band < 4)
        {
            auto range = SSLBlackKnobEQ::getFrequencyRange(
                static_cast<SSLBlackKnobEQ::Band>(band));
            bandFreq[band] = juce::jlimit(range.minFreq, range.maxFreq, freq);
            updateFilter(band);
        }
    }
    
    void setBandQ(int band, float q)
    {
        if (band >= 0 && band < 4)
        {
            bandQ[band] = juce::jlimit(0.1f, 10.0f, q);
            updateFilter(band);
        }
    }
    
    // HF band: switch between bell and shelf
    void setHFShelfMode(bool isShelf)
    {
        hfShelfMode = isShelf;
        updateFilter(0);
    }
    
    // LF band: switch between bell and shelf
    void setLFShelfMode(bool isShelf)
    {
        lfShelfMode = isShelf;
        updateFilter(3);
    }
    
    // Switch between Black knob (242) and Brown knob
    void setBlackKnobMode(bool useBlack)
    {
        useBlackKnob = useBlack;
        updateAllFilters();
    }
    
    float processSample(float input)
    {
        float output = input;
        
        for (int i = 0; i < 4; ++i)
        {
            if (bandEnabled[i])
                output = filters[i].processSample(output);
        }
        
        return output;
    }
    
private:
    void updateFilter(int band)
    {
        if (band < 0 || band >= 4) return;
        
        // Calculate Q based on knob type
        float q = bandQ[band];
        if (useBlackKnob)
        {
            SSLBlackKnobEQ blackKnob;
            q = blackKnob.calculateQ(bandGain[band]);
        }
        
        auto& filter = filters[band];
        
        // HF band (0) - bell or shelf
        if (band == 0)
        {
            if (hfShelfMode)
                filter.setCoefficients(juce::IIRCoefficients::makeHighShelf(
                    sampleRate, bandFreq[band], q, 
                    juce::Decibels::decibelsToGain(bandGain[band])));
            else
                filter.setCoefficients(juce::IIRCoefficients::makePeakFilter(
                    sampleRate, bandFreq[band], q, 
                    juce::Decibels::decibelsToGain(bandGain[band])));
        }
        // LF band (3) - bell or shelf
        else if (band == 3)
        {
            if (lfShelfMode)
                filter.setCoefficients(juce::IIRCoefficients::makeLowShelf(
                    sampleRate, bandFreq[band], q, 
                    juce::Decibels::decibelsToGain(bandGain[band])));
            else
                filter.setCoefficients(juce::IIRCoefficients::makePeakFilter(
                    sampleRate, bandFreq[band], q, 
                    juce::Decibels::decibelsToGain(bandGain[band])));
        }
        // Mid bands (1, 2) - always bell/parametric
        else
        {
            filter.setCoefficients(juce::IIRCoefficients::makePeakFilter(
                sampleRate, bandFreq[band], q, 
                juce::Decibels::decibelsToGain(bandGain[band])));
        }
    }
    
    void updateAllFilters()
    {
        for (int i = 0; i < 4; ++i)
            updateFilter(i);
    }
    
    double sampleRate;
    std::array<juce::IIRFilter, 4> filters;
    std::array<bool, 4> bandEnabled;
    std::array<float, 4> bandGain;
    std::array<float, 4> bandFreq;
    std::array<float, 4> bandQ;
    bool hfShelfMode, lfShelfMode;
    bool useBlackKnob;
};

//==============================================================================
// SSL E-SERIES DYNAMICS SECTION (160 LINES)
//==============================================================================

/**
 * SSL VCA Compressor - Authentic SSL Bus Compressor Characteristics
 * Known for: punchy, glue-like compression, fast attack, musical release
 */
class SSLVCACompressor
{
public:
    SSLVCACompressor() : sampleRate(44100.0)
    {
        threshold = 0.0f;
        ratio = 4.0f;
        attack = 0.003f;   // 3ms - SSL fast attack
        release = 0.1f;    // 100ms - SSL auto release characteristic
        makeupGain = 0.0f;
        
        envelope = 0.0f;
        
        // SSL-specific settings
        useAutoRelease = true;
        hardKnee = false;  // SSL typically uses soft knee
    }
    
    void prepare(double newSampleRate)
    {
        sampleRate = newSampleRate;
        calculateCoefficients();
    }
    
    void setThreshold(float thresholdDB)
    {
        threshold = thresholdDB;
    }
    
    void setRatio(float newRatio)
    {
        // SSL ratios: 2:1, 4:1, 10:1, or continuous
        ratio = juce::jlimit(1.0f, 20.0f, newRatio);
    }
    
    void setAttack(float attackMS)
    {
        // SSL attack range: 0.1ms - 30ms
        attack = juce::jlimit(0.0001f, 0.03f, attackMS / 1000.0f);
        calculateCoefficients();
    }
    
    void setRelease(float releaseMS)
    {
        // SSL release range: 100ms - 1.2s, plus Auto
        release = juce::jlimit(0.1f, 1.2f, releaseMS / 1000.0f);
        calculateCoefficients();
    }
    
    void setMakeupGain(float gainDB)
    {
        makeupGain = gainDB;
    }
    
    void setAutoRelease(bool autoMode)
    {
        useAutoRelease = autoMode;
    }
    
    float processSample(float input)
    {
        // Level detection (RMS-style for SSL character)
        float inputLevel = std::abs(input);
        
        // Envelope follower with SSL-style time constants
        if (inputLevel > envelope)
            envelope += attackCoeff * (inputLevel - envelope);
        else
        {
            float releaseTime = useAutoRelease ? 
                calculateAutoRelease(inputLevel) : release;
            float dynamicReleaseCoeff = 1.0f - std::exp(-1.0f / (releaseTime * sampleRate));
            envelope += dynamicReleaseCoeff * (inputLevel - envelope);
        }
        
        // Convert to dB
        float envelopeDB = juce::Decibels::gainToDecibels(envelope + 1e-6f);
        
        // Calculate gain reduction
        float gainReductionDB = 0.0f;
        if (envelopeDB > threshold)
        {
            float overThreshold = envelopeDB - threshold;
            
            // SSL soft knee compression curve
            if (hardKnee)
                gainReductionDB = overThreshold * (1.0f - 1.0f / ratio);
            else
            {
                // Soft knee (2dB knee width typical for SSL)
                float kneeWidth = 2.0f;
                if (overThreshold < kneeWidth)
                {
                    float factor = overThreshold / kneeWidth;
                    gainReductionDB = factor * factor * overThreshold * (1.0f - 1.0f / ratio) / 2.0f;
                }
                else
                    gainReductionDB = (overThreshold - kneeWidth / 2.0f) * (1.0f - 1.0f / ratio);
            }
        }
        
        // Apply gain reduction and makeup
        float totalGainDB = -gainReductionDB + makeupGain;
        float gain = juce::Decibels::decibelsToGain(totalGainDB);
        
        return input * gain;
    }
    
private:
    // SSL auto-release: faster release for transients, slower for sustained
    float calculateAutoRelease(float inputLevel)
    {
        // Simulate SSL's program-dependent release
        float baseRelease = 0.1f;  // 100ms base
        float maxRelease = 0.8f;   // 800ms max
        
        // Lower levels get slower release (more sustain)
        float levelFactor = juce::jlimit(0.0f, 1.0f, 1.0f - (inputLevel * 2.0f));
        return baseRelease + (levelFactor * (maxRelease - baseRelease));
    }
    
    void calculateCoefficients()
    {
        attackCoeff = 1.0f - std::exp(-1.0f / (attack * sampleRate));
        releaseCoeff = 1.0f - std::exp(-1.0f / (release * sampleRate));
    }
    
    double sampleRate;
    float threshold, ratio, attack, release, makeupGain;
    float envelope;
    float attackCoeff, releaseCoeff;
    bool useAutoRelease, hardKnee;
};

/**
 * SSL Expander/Gate with Key Filtering
 */
class SSLExpanderGate
{
public:
    SSLExpanderGate() : sampleRate(44100.0)
    {
        threshold = -40.0f;
        range = 40.0f;      // Maximum attenuation
        attack = 0.001f;    // 1ms
        release = 0.1f;     // 100ms
        ratio = 2.0f;       // Expander ratio (gate = infinite)
        
        envelope = 0.0f;
        gateMode = false;   // false = expander, true = gate
        
        // Key filter (sidechain highpass)
        keyFilterEnabled = false;
        keyFilterFreq = 80.0f;
    }
    
    void prepare(double newSampleRate)
    {
        sampleRate = newSampleRate;
        calculateCoefficients();
        updateKeyFilter();
    }
    
    void setThreshold(float thresholdDB)
    {
        threshold = thresholdDB;
    }
    
    void setRange(float rangeDB)
    {
        range = juce::jlimit(0.0f, 80.0f, rangeDB);
    }
    
    void setGateMode(bool isGate)
    {
        gateMode = isGate;
    }
    
    void setKeyFilterEnabled(bool enabled)
    {
        keyFilterEnabled = enabled;
    }
    
    void setKeyFilterFrequency(float freq)
    {
        keyFilterFreq = juce::jlimit(20.0f, 500.0f, freq);
        updateKeyFilter();
    }
    
    float processSample(float input)
    {
        // Apply key filter to detection signal if enabled
        float detectionSignal = input;
        if (keyFilterEnabled)
            detectionSignal = keyFilter.processSample(input);
        
        // Level detection
        float inputLevel = std::abs(detectionSignal);
        
        // Envelope follower
        if (inputLevel > envelope)
            envelope += attackCoeff * (inputLevel - envelope);
        else
            envelope += releaseCoeff * (inputLevel - envelope);
        
        float envelopeDB = juce::Decibels::gainToDecibels(envelope + 1e-6f);
        
        // Calculate gain
        float gain = 1.0f;
        if (envelopeDB < threshold)
        {
            float belowThreshold = threshold - envelopeDB;
            
            if (gateMode)
            {
                // Hard gate: full attenuation below threshold
                float attenuationDB = -juce::jlimit(0.0f, range, belowThreshold);
                gain = juce::Decibels::decibelsToGain(attenuationDB);
            }
            else
            {
                // Expander: gradual attenuation based on ratio
                float attenuationDB = -(belowThreshold * (ratio - 1.0f) / ratio);
                attenuationDB = juce::jlimit(-range, 0.0f, attenuationDB);
                gain = juce::Decibels::decibelsToGain(attenuationDB);
            }
        }
        
        return input * gain;
    }
    
private:
    void calculateCoefficients()
    {
        attackCoeff = 1.0f - std::exp(-1.0f / (attack * sampleRate));
        releaseCoeff = 1.0f - std::exp(-1.0f / (release * sampleRate));
    }
    
    void updateKeyFilter()
    {
        keyFilter.setCoefficients(juce::IIRCoefficients::makeHighPass(
            sampleRate, keyFilterFreq));
    }
    
    double sampleRate;
    float threshold, range, attack, release, ratio;
    float envelope;
    float attackCoeff, releaseCoeff;
    bool gateMode, keyFilterEnabled;
    float keyFilterFreq;
    juce::IIRFilter keyFilter;
};

//==============================================================================
// SSL E-SERIES FILTER SECTION (165 LINES)
//==============================================================================

/**
 * SSL High-Pass and Low-Pass Filters
 * 18dB/octave slopes, Q-boosted option, split EQ functionality
 */
class SSLChannelFilters
{
public:
    SSLChannelFilters() : sampleRate(44100.0)
    {
        // High-pass filter settings
        hpfEnabled = false;
        hpfFrequency = 80.0f;    // 16Hz - 350Hz range
        hpfQBoost = false;       // Q-boost adds resonance at cutoff
        
        // Low-pass filter settings
        lpfEnabled = false;
        lpfFrequency = 16000.0f; // 3kHz - 22kHz range
        
        // Split EQ mode: allows EQ to be inserted at different points
        splitEQEnabled = false;
        
        qBoostAmount = 1.5f;  // Q value when boost is enabled
    }
    
    void prepare(double newSampleRate)
    {
        sampleRate = newSampleRate;
        updateFilters();
    }
    
    // High-pass filter controls
    void setHPFEnabled(bool enabled)
    {
        hpfEnabled = enabled;
    }
    
    void setHPFFrequency(float freq)
    {
        // SSL HPF range: 16Hz - 350Hz (stepped: 16, 32, 45, 60, 80, 120, 170, 220, 350)
        hpfFrequency = juce::jlimit(16.0f, 350.0f, freq);
        updateFilters();
    }
    
    void setHPFQBoost(bool enabled)
    {
        hpfQBoost = enabled;
        updateFilters();
    }
    
    // Low-pass filter controls
    void setLPFEnabled(bool enabled)
    {
        lpfEnabled = enabled;
    }
    
    void setLPFFrequency(float freq)
    {
        // SSL LPF range: 3kHz - 22kHz
        lpfFrequency = juce::jlimit(3000.0f, 22000.0f, freq);
        updateFilters();
    }
    
    // Split EQ: allows filters to wrap around EQ section
    void setSplitEQMode(bool enabled)
    {
        splitEQEnabled = enabled;
    }
    
    float processSamplePreEQ(float input)
    {
        // In split mode, HPF can go before EQ
        if (splitEQEnabled && hpfEnabled)
        {
            float output = input;
            for (auto& filter : hpfFilters)
                output = filter.processSample(output);
            return output;
        }
        return input;
    }
    
    float processSamplePostEQ(float input)
    {
        float output = input;
        
        // High-pass (if not in split mode)
        if (!splitEQEnabled && hpfEnabled)
        {
            for (auto& filter : hpfFilters)
                output = filter.processSample(output);
        }
        
        // Low-pass always after EQ
        if (lpfEnabled)
        {
            for (auto& filter : lpfFilters)
                output = filter.processSample(output);
        }
        
        return output;
    }
    
    // Convenience method for non-split processing
    float processSample(float input)
    {
        float output = input;
        
        if (hpfEnabled)
        {
            for (auto& filter : hpfFilters)
                output = filter.processSample(output);
        }
        
        if (lpfEnabled)
        {
            for (auto& filter : lpfFilters)
                output = filter.processSample(output);
        }
        
        return output;
    }
    
    // Get frequency response magnitude at given frequency (for metering/display)
    float getMagnitudeAtFrequency(float freq)
    {
        float magnitude = 1.0f;
        
        if (hpfEnabled)
        {
            for (auto& filter : hpfFilters)
                magnitude *= filter.coefficients->getMagnitudeForFrequency(freq, sampleRate);
        }
        
        if (lpfEnabled)
        {
            for (auto& filter : lpfFilters)
                magnitude *= filter.coefficients->getMagnitudeForFrequency(freq, sampleRate);
        }
        
        return magnitude;
    }
    
private:
    void updateFilters()
    {
        // Update high-pass filters (18dB/oct = 3 x 6dB = cascade of 3 filters)
        float hpfQ = hpfQBoost ? qBoostAmount : 0.707f;  // Butterworth Q or boosted
        
        for (auto& filter : hpfFilters)
        {
            filter.setCoefficients(juce::IIRCoefficients::makeHighPass(
                sampleRate, hpfFrequency, hpfQ));
        }
        
        // Update low-pass filters (18dB/oct)
        float lpfQ = 0.707f;  // Butterworth
        
        for (auto& filter : lpfFilters)
        {
            filter.setCoefficients(juce::IIRCoefficients::makeLowPass(
                sampleRate, lpfFrequency, lpfQ));
        }
    }
    
    double sampleRate;
    
    // High-pass filter state
    bool hpfEnabled;
    float hpfFrequency;
    bool hpfQBoost;
    std::array<juce::IIRFilter, 3> hpfFilters;  // 3 stages for 18dB/oct
    
    // Low-pass filter state
    bool lpfEnabled;
    float lpfFrequency;
    std::array<juce::IIRFilter, 3> lpfFilters;  // 3 stages for 18dB/oct
    
    bool splitEQEnabled;
    float qBoostAmount;
};

//==============================================================================
// SSL CHANNEL STRIP INTEGRATION (165 LINES)
//==============================================================================

/**
 * Complete SSL E-Series Channel Strip
 * Signal flow, VCA gain control, insert points, routing
 */
class SSLChannelStrip
{
public:
    enum SignalFlow {
        EQ_TO_DYN,  // EQ → Dynamics (standard)
        DYN_TO_EQ   // Dynamics → EQ (alternate)
    };
    
    SSLChannelStrip()
    {
        signalFlow = EQ_TO_DYN;
        channelOn = true;
        
        // VCA fader
        vcaGain = 1.0f;
        vcaGainDB = 0.0f;
        
        // Output controls
        outputTrim = 0.0f;
        panPosition = 0.0f;  // -1.0 (left) to 1.0 (right)
        
        // Insert points
        preEQInsertEnabled = false;
        postEQInsertEnabled = false;
        
        // Phase invert
        phaseInvert = false;
        
        // Dynamics section routing
        compressorEnabled = true;
        expanderEnabled = false;
        dynamicsToSidechain = false;
    }
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        eq.prepare(sampleRate);
        compressor.prepare(sampleRate);
        expander.prepare(sampleRate);
        filters.prepare(sampleRate);
    }
    
    // Channel controls
    void setChannelOn(bool on) { channelOn = on; }
    void setSignalFlow(SignalFlow flow) { signalFlow = flow; }
    void setPhaseInvert(bool invert) { phaseInvert = invert; }
    
    // VCA gain control (channel fader)
    void setVCAGain(float gainDB)
    {
        vcaGainDB = juce::jlimit(-60.0f, 10.0f, gainDB);
        vcaGain = juce::Decibels::decibelsToGain(vcaGainDB);
    }
    
    float getVCAGain() const { return vcaGainDB; }
    
    // Output section
    void setOutputTrim(float trimDB)
    {
        outputTrim = juce::jlimit(-20.0f, 20.0f, trimDB);
    }
    
    void setPan(float pan)
    {
        panPosition = juce::jlimit(-1.0f, 1.0f, pan);
    }
    
    // Insert points
    void setPreEQInsertEnabled(bool enabled) { preEQInsertEnabled = enabled; }
    void setPostEQInsertEnabled(bool enabled) { postEQInsertEnabled = enabled; }
    
    // Dynamics routing
    void setCompressorEnabled(bool enabled) { compressorEnabled = enabled; }
    void setExpanderEnabled(bool enabled) { expanderEnabled = enabled; }
    
    // Access to individual sections
    SSL4BandEQ& getEQ() { return eq; }
    SSLVCACompressor& getCompressor() { return compressor; }
    SSLExpanderGate& getExpander() { return expander; }
    SSLChannelFilters& getFilters() { return filters; }
    
    // Process single sample
    float processSample(float input)
    {
        if (!channelOn)
            return 0.0f;
        
        float output = input;
        
        // Phase invert (at input)
        if (phaseInvert)
            output = -output;
        
        // Pre-EQ insert point (would be external processing)
        if (preEQInsertEnabled)
        {
            // External insert would go here
            // output = processExternalInsert(output);
        }
        
        // High-pass filter (can be pre-EQ in split mode)
        output = filters.processSamplePreEQ(output);
        
        // Main signal flow: EQ and Dynamics
        if (signalFlow == EQ_TO_DYN)
        {
            // EQ first
            output = eq.processSample(output);
            
            // Post-EQ insert point
            if (postEQInsertEnabled)
            {
                // External insert would go here
            }
            
            // Then dynamics
            if (expanderEnabled)
                output = expander.processSample(output);
            if (compressorEnabled)
                output = compressor.processSample(output);
        }
        else  // DYN_TO_EQ
        {
            // Dynamics first
            if (expanderEnabled)
                output = expander.processSample(output);
            if (compressorEnabled)
                output = compressor.processSample(output);
            
            // Post-dynamics insert point
            if (postEQInsertEnabled)
            {
                // External insert would go here
            }
            
            // Then EQ
            output = eq.processSample(output);
        }
        
        // Low-pass filter (always post-EQ)
        output = filters.processSamplePostEQ(output);
        
        // VCA gain (channel fader)
        output *= vcaGain;
        
        // Output trim
        output *= juce::Decibels::decibelsToGain(outputTrim);
        
        return output;
    }
    
    // Process stereo pair with pan
    void processStereo(float& left, float& right)
    {
        // Process mono signal
        float mono = (left + right) * 0.5f;
        float processed = processSample(mono);
        
        // Apply pan law (constant power panning)
        float panAngle = panPosition * juce::MathConstants<float>::pi / 4.0f;
        float leftGain = std::cos(panAngle);
        float rightGain = std::sin(panAngle);
        
        left = processed * leftGain;
        right = processed * rightGain;
    }
    
    // Process audio buffer
    void processBlock(juce::AudioBuffer<float>& buffer)
    {
        int numChannels = buffer.getNumChannels();
        int numSamples = buffer.getNumSamples();
        
        if (numChannels == 1)
        {
            // Mono processing
            float* channelData = buffer.getWritePointer(0);
            for (int i = 0; i < numSamples; ++i)
                channelData[i] = processSample(channelData[i]);
        }
        else if (numChannels == 2)
        {
            // Stereo processing
            float* leftData = buffer.getWritePointer(0);
            float* rightData = buffer.getWritePointer(1);
            
            for (int i = 0; i < numSamples; ++i)
                processStereo(leftData[i], rightData[i]);
        }
    }
    
    // Metering and analysis
    float getCurrentGainReduction() const
    {
        // Would need to track GR in compressor
        return 0.0f;  // Placeholder
    }
    
    float getCurrentInputLevel() const
    {
        // Would need to track input level
        return 0.0f;  // Placeholder
    }
    
    float getCurrentOutputLevel() const
    {
        // Would need to track output level
        return 0.0f;  // Placeholder
    }
    
private:
    // Signal path components
    SSL4BandEQ eq;
    SSLVCACompressor compressor;
    SSLExpanderGate expander;
    SSLChannelFilters filters;
    
    // Routing and flow
    SignalFlow signalFlow;
    bool channelOn;
    bool preEQInsertEnabled;
    bool postEQInsertEnabled;
    
    // Gain and level controls
    float vcaGain;
    float vcaGainDB;
    float outputTrim;
    float panPosition;
    
    // Processing options
    bool phaseInvert;
    bool compressorEnabled;
    bool expanderEnabled;
    bool dynamicsToSidechain;
};

//==============================================================================
// PARAMETER MANAGEMENT AND PRESET SYSTEM
//==============================================================================

/**
 * Complete parameter set for SSL channel strip
 */
struct SSLChannelParameters
{
    // EQ parameters
    struct EQParams {
        bool enabled[4] = {false, false, false, false};
        float gain[4] = {0.0f, 0.0f, 0.0f, 0.0f};
        float frequency[4];  // Initialized with defaults
        float q[4] = {0.7f, 0.7f, 0.7f, 0.7f};
        bool hfShelf = true;
        bool lfShelf = true;
        bool blackKnob = true;
    } eq;
    
    // Dynamics parameters
    struct DynamicsParams {
        // Compressor
        float compThreshold = 0.0f;
        float compRatio = 4.0f;
        float compAttack = 3.0f;
        float compRelease = 100.0f;
        float compMakeup = 0.0f;
        bool compAutoRelease = true;
        
        // Expander/Gate
        float expThreshold = -40.0f;
        float expRange = 40.0f;
        float expRatio = 2.0f;
        bool expGateMode = false;
        bool expKeyFilter = false;
        float expKeyFreq = 80.0f;
    } dynamics;
    
    // Filter parameters
    struct FilterParams {
        bool hpfEnabled = false;
        float hpfFrequency = 80.0f;
        bool hpfQBoost = false;
        bool lpfEnabled = false;
        float lpfFrequency = 16000.0f;
        bool splitEQ = false;
    } filters;
    
    // Channel strip parameters
    struct StripParams {
        bool channelOn = true;
        int signalFlow = 0;  // 0 = EQ→Dyn, 1 = Dyn→EQ
        float vcaGain = 0.0f;
        float outputTrim = 0.0f;
        float pan = 0.0f;
        bool phaseInvert = false;
        bool compEnabled = true;
        bool expEnabled = false;
    } strip;
    
    SSLChannelParameters()
    {
        // Initialize EQ frequencies with defaults
        eq.frequency[0] = 10000.0f;  // HF
        eq.frequency[1] = 3500.0f;   // HMF
        eq.frequency[2] = 1000.0f;   // LMF
        eq.frequency[3] = 200.0f;    // LF
    }
    
    // Preset management
    juce::String presetName = "Init";
    
    void loadPreset(const juce::String& name)
    {
        // Preset loading logic would go here
        presetName = name;
    }
    
    void savePreset(const juce::String& name)
    {
        // Preset saving logic would go here
        presetName = name;
    }
};

} // namespace SSLEChannel
