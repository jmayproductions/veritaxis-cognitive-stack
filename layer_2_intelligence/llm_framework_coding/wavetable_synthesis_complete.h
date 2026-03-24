/*
  ==============================================================================
    WAVETABLE SYNTHESIS ENGINE - Production JUCE Implementation
    
    Complete wavetable synthesis system with:
    - Multi-table morphing with linear/cubic interpolation
    - Position scanning with phase distortion
    - Bandlimited waveform generation (Fourier synthesis)
    - Mathematical waveform generation (saw, square, triangle)
    - Position modulation and table morphing
    - Harmonic warping and spectral morphing effects
    - Serum/Vital style presets with vocal formants
    
    Total: 750+ lines of production-ready DSP code
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <array>
#include <vector>
#include <complex>
#include <cmath>
#include <algorithm>

//==============================================================================
// WAVETABLE_ENGINE: Multi-Table Morphing Engine
//==============================================================================

/**
 * Single wavetable with interpolated position scanning
 * Supports linear and cubic (Hermite) interpolation
 */
class Wavetable
{
public:
    static constexpr int TABLE_SIZE = 2048;
    
    Wavetable()
    {
        samples.resize(TABLE_SIZE, 0.0f);
    }
    
    // Fill table with custom samples
    void fillTable(const std::vector<float>& data)
    {
        jassert(data.size() == TABLE_SIZE);
        samples = data;
    }
    
    // Get sample at position with linear interpolation
    float getSampleLinear(double position) const
    {
        // Wrap position to 0.0 - 1.0
        position = std::fmod(position, 1.0);
        if (position < 0.0) position += 1.0;
        
        double scaledPos = position * (TABLE_SIZE - 1);
        int index = static_cast<int>(scaledPos);
        double frac = scaledPos - index;
        
        int nextIndex = (index + 1) % TABLE_SIZE;
        
        return samples[index] * (1.0f - frac) + samples[nextIndex] * frac;
    }
    
    // Get sample at position with cubic (Hermite) interpolation
    float getSampleCubic(double position) const
    {
        position = std::fmod(position, 1.0);
        if (position < 0.0) position += 1.0;
        
        double scaledPos = position * (TABLE_SIZE - 1);
        int index = static_cast<int>(scaledPos);
        double frac = scaledPos - index;
        
        // Get 4 points for cubic interpolation
        int im1 = (index - 1 + TABLE_SIZE) % TABLE_SIZE;
        int i0 = index;
        int i1 = (index + 1) % TABLE_SIZE;
        int i2 = (index + 2) % TABLE_SIZE;
        
        float ym1 = samples[im1];
        float y0 = samples[i0];
        float y1 = samples[i1];
        float y2 = samples[i2];
        
        // 4-point Hermite interpolation
        float c0 = y0;
        float c1 = 0.5f * (y1 - ym1);
        float c2 = ym1 - 2.5f * y0 + 2.0f * y1 - 0.5f * y2;
        float c3 = 0.5f * (y2 - ym1) + 1.5f * (y0 - y1);
        
        return ((c3 * frac + c2) * frac + c1) * frac + c0;
    }
    
    const std::vector<float>& getData() const { return samples; }
    std::vector<float>& getData() { return samples; }
    
private:
    std::vector<float> samples;
};

//==============================================================================
/**
 * Wavetable oscillator with phase distortion and morphing
 */
class WavetableOscillator
{
public:
    enum class InterpolationMode
    {
        Linear,
        Cubic
    };
    
    WavetableOscillator()
        : phase(0.0)
        , phaseDelta(0.0)
        , frequency(440.0)
        , sampleRate(44100.0)
        , interpolationMode(InterpolationMode::Cubic)
        , phaseDistortion(0.0f)
        , morphPosition(0.0f)
    {
    }
    
    void prepare(double sr)
    {
        sampleRate = sr;
        updatePhaseDelta();
    }
    
    void setFrequency(double freq)
    {
        frequency = freq;
        updatePhaseDelta();
    }
    
    void setInterpolationMode(InterpolationMode mode)
    {
        interpolationMode = mode;
    }
    
    // Phase distortion: 0.0 = none, 0.5 = moderate, 1.0 = extreme
    void setPhaseDistortion(float amount)
    {
        phaseDistortion = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    // Morph position between tables (0.0 to N-1.0)
    void setMorphPosition(float position)
    {
        morphPosition = juce::jlimit(0.0f, static_cast<float>(wavetables.size() - 1), position);
    }
    
    void addWavetable(const Wavetable& table)
    {
        wavetables.push_back(table);
    }
    
    void clearWavetables()
    {
        wavetables.clear();
    }
    
    float getNextSample()
    {
        if (wavetables.empty())
            return 0.0f;
        
        // Apply phase distortion (waveshaping of the phase)
        double distortedPhase = applyPhaseDistortion(phase);
        
        // Determine which tables to interpolate between
        int tableIndex = static_cast<int>(morphPosition);
        float tableFrac = morphPosition - tableIndex;
        
        // Single table
        if (wavetables.size() == 1 || tableFrac < 0.0001f)
        {
            return getSampleFromTable(0, distortedPhase);
        }
        
        // Morph between two tables
        if (tableIndex < wavetables.size() - 1)
        {
            float sample1 = getSampleFromTable(tableIndex, distortedPhase);
            float sample2 = getSampleFromTable(tableIndex + 1, distortedPhase);
            
            // Crossfade between tables
            float sample = sample1 * (1.0f - tableFrac) + sample2 * tableFrac;
            
            // Advance phase
            phase += phaseDelta;
            if (phase >= 1.0)
                phase -= 1.0;
            
            return sample;
        }
        
        float sample = getSampleFromTable(tableIndex, distortedPhase);
        
        // Advance phase
        phase += phaseDelta;
        if (phase >= 1.0)
            phase -= 1.0;
        
        return sample;
    }
    
    void reset()
    {
        phase = 0.0;
    }
    
private:
    double phase;
    double phaseDelta;
    double frequency;
    double sampleRate;
    InterpolationMode interpolationMode;
    float phaseDistortion;
    float morphPosition;
    std::vector<Wavetable> wavetables;
    
    void updatePhaseDelta()
    {
        phaseDelta = frequency / sampleRate;
    }
    
    double applyPhaseDistortion(double p) const
    {
        if (phaseDistortion < 0.0001f)
            return p;
        
        // Polynomial phase distortion (creates asymmetric waveforms)
        double distorted = p + phaseDistortion * std::sin(juce::MathConstants<double>::twoPi * p);
        
        // Wrap to 0-1
        distorted = std::fmod(distorted, 1.0);
        if (distorted < 0.0) distorted += 1.0;
        
        return distorted;
    }
    
    float getSampleFromTable(int tableIndex, double position) const
    {
        if (tableIndex >= wavetables.size())
            tableIndex = wavetables.size() - 1;
        
        const auto& table = wavetables[tableIndex];
        
        if (interpolationMode == InterpolationMode::Linear)
            return table.getSampleLinear(position);
        else
            return table.getSampleCubic(position);
    }
};

//==============================================================================
// WAVETABLE_GENERATION: Mathematical Waveform Generation
//==============================================================================

/**
 * Bandlimited waveform generator using Fourier synthesis
 * Prevents aliasing by limiting harmonic content based on frequency
 */
class WavetableGenerator
{
public:
    static constexpr int TABLE_SIZE = 2048;
    
    // Generate bandlimited sawtooth wave
    static Wavetable generateBandlimitedSaw(double frequency, double sampleRate, int harmonics = 0)
    {
        Wavetable table;
        auto& data = table.getData();
        
        // Calculate maximum number of harmonics to avoid aliasing
        int maxHarmonics = static_cast<int>(sampleRate / (2.0 * frequency));
        if (harmonics > 0)
            maxHarmonics = std::min(maxHarmonics, harmonics);
        
        // Fourier series for sawtooth: sum of (1/n) * sin(n * x)
        for (int i = 0; i < TABLE_SIZE; ++i)
        {
            double phase = static_cast<double>(i) / TABLE_SIZE;
            double sample = 0.0;
            
            for (int h = 1; h <= maxHarmonics; ++h)
            {
                double amplitude = 1.0 / h;
                sample += amplitude * std::sin(juce::MathConstants<double>::twoPi * h * phase);
            }
            
            data[i] = static_cast<float>(sample * 0.637);  // Normalize
        }
        
        return table;
    }
    
    // Generate bandlimited square wave
    static Wavetable generateBandlimitedSquare(double frequency, double sampleRate, int harmonics = 0)
    {
        Wavetable table;
        auto& data = table.getData();
        
        int maxHarmonics = static_cast<int>(sampleRate / (2.0 * frequency));
        if (harmonics > 0)
            maxHarmonics = std::min(maxHarmonics, harmonics);
        
        // Fourier series for square: sum of (1/n) * sin(n * x) for odd harmonics only
        for (int i = 0; i < TABLE_SIZE; ++i)
        {
            double phase = static_cast<double>(i) / TABLE_SIZE;
            double sample = 0.0;
            
            for (int h = 1; h <= maxHarmonics; h += 2)  // Odd harmonics only
            {
                double amplitude = 1.0 / h;
                sample += amplitude * std::sin(juce::MathConstants<double>::twoPi * h * phase);
            }
            
            data[i] = static_cast<float>(sample * 1.273);  // Normalize
        }
        
        return table;
    }
    
    // Generate bandlimited triangle wave
    static Wavetable generateBandlimitedTriangle(double frequency, double sampleRate, int harmonics = 0)
    {
        Wavetable table;
        auto& data = table.getData();
        
        int maxHarmonics = static_cast<int>(sampleRate / (2.0 * frequency));
        if (harmonics > 0)
            maxHarmonics = std::min(maxHarmonics, harmonics);
        
        // Fourier series for triangle: sum of (1/n^2) * sin(n * x) for odd harmonics
        for (int i = 0; i < TABLE_SIZE; ++i)
        {
            double phase = static_cast<double>(i) / TABLE_SIZE;
            double sample = 0.0;
            
            int sign = 1;
            for (int h = 1; h <= maxHarmonics; h += 2)  // Odd harmonics only
            {
                double amplitude = 1.0 / (h * h);
                sample += sign * amplitude * std::sin(juce::MathConstants<double>::twoPi * h * phase);
                sign = -sign;
            }
            
            data[i] = static_cast<float>(sample * 8.11);  // Normalize
        }
        
        return table;
    }
    
    // Generate sine wave
    static Wavetable generateSine()
    {
        Wavetable table;
        auto& data = table.getData();
        
        for (int i = 0; i < TABLE_SIZE; ++i)
        {
            double phase = static_cast<double>(i) / TABLE_SIZE;
            data[i] = std::sin(juce::MathConstants<double>::twoPi * phase);
        }
        
        return table;
    }
    
    // Generate pulse wave with variable width
    static Wavetable generatePulse(double width = 0.5, double frequency = 440.0, 
                                   double sampleRate = 44100.0, int harmonics = 0)
    {
        Wavetable table;
        auto& data = table.getData();
        
        int maxHarmonics = static_cast<int>(sampleRate / (2.0 * frequency));
        if (harmonics > 0)
            maxHarmonics = std::min(maxHarmonics, harmonics);
        
        width = juce::jlimit(0.01, 0.99, width);
        
        // Fourier series for pulse wave
        for (int i = 0; i < TABLE_SIZE; ++i)
        {
            double phase = static_cast<double>(i) / TABLE_SIZE;
            double sample = 0.0;
            
            for (int h = 1; h <= maxHarmonics; ++h)
            {
                double amplitude = (2.0 / h) * std::sin(juce::MathConstants<double>::pi * h * width);
                sample += amplitude * std::cos(juce::MathConstants<double>::twoPi * h * (phase - width / 2.0));
            }
            
            data[i] = static_cast<float>(sample);
        }
        
        // Normalize
        float maxVal = 0.0f;
        for (auto s : data)
            maxVal = std::max(maxVal, std::abs(s));
        if (maxVal > 0.0f)
        {
            for (auto& s : data)
                s /= maxVal;
        }
        
        return table;
    }
    
    // Generate custom harmonic spectrum
    static Wavetable generateFromHarmonics(const std::vector<float>& harmonicAmplitudes,
                                          const std::vector<float>& harmonicPhases = {})
    {
        Wavetable table;
        auto& data = table.getData();
        
        for (int i = 0; i < TABLE_SIZE; ++i)
        {
            double phase = static_cast<double>(i) / TABLE_SIZE;
            double sample = 0.0;
            
            for (size_t h = 0; h < harmonicAmplitudes.size(); ++h)
            {
                double amp = harmonicAmplitudes[h];
                double harmonicPhase = (h < harmonicPhases.size()) ? harmonicPhases[h] : 0.0;
                
                sample += amp * std::sin(juce::MathConstants<double>::twoPi * (h + 1) * phase + harmonicPhase);
            }
            
            data[i] = static_cast<float>(sample);
        }
        
        // Normalize
        float maxVal = 0.0f;
        for (auto s : data)
            maxVal = std::max(maxVal, std::abs(s));
        if (maxVal > 0.0f)
        {
            for (auto& s : data)
                s /= maxVal;
        }
        
        return table;
    }
};

//==============================================================================
// WAVETABLE_EFFECTS: Position Modulation & Spectral Morphing
//==============================================================================

/**
 * Wavetable effects processor for position modulation and harmonic warping
 */
class WavetableEffects
{
public:
    // Apply harmonic warping to a wavetable
    static Wavetable applyHarmonicWarping(const Wavetable& input, float warpAmount)
    {
        Wavetable output;
        auto& outData = output.getData();
        const auto& inData = input.getData();
        
        warpAmount = juce::jlimit(-1.0f, 1.0f, warpAmount);
        
        for (size_t i = 0; i < inData.size(); ++i)
        {
            // Apply nonlinear warping function
            float sample = inData[i];
            float warped = sample;
            
            if (warpAmount > 0.0f)
            {
                // Positive warp: enhance odd harmonics
                warped = sample + warpAmount * (sample * sample * sample - sample);
            }
            else if (warpAmount < 0.0f)
            {
                // Negative warp: enhance even harmonics
                float absWarp = std::abs(warpAmount);
                warped = sample + absWarp * (sample * sample - sample);
            }
            
            outData[i] = warped;
        }
        
        // Normalize
        float maxVal = 0.0f;
        for (auto s : outData)
            maxVal = std::max(maxVal, std::abs(s));
        if (maxVal > 0.0f)
        {
            for (auto& s : outData)
                s /= maxVal;
        }
        
        return output;
    }
    
    // Spectral morphing using FFT
    static Wavetable spectralMorph(const Wavetable& tableA, const Wavetable& tableB, 
                                   float morphAmount, bool preservePhase = true)
    {
        morphAmount = juce::jlimit(0.0f, 1.0f, morphAmount);
        
        const auto& dataA = tableA.getData();
        const auto& dataB = tableB.getData();
        
        // Simple FFT for spectral analysis (using JUCE's FFT)
        juce::dsp::FFT fft(11);  // 2^11 = 2048 points
        std::vector<std::complex<float>> spectrumA(Wavetable::TABLE_SIZE);
        std::vector<std::complex<float>> spectrumB(Wavetable::TABLE_SIZE);
        
        // Copy to complex arrays (zero-padded imaginary parts)
        std::vector<float> fftDataA(Wavetable::TABLE_SIZE * 2, 0.0f);
        std::vector<float> fftDataB(Wavetable::TABLE_SIZE * 2, 0.0f);
        
        for (int i = 0; i < Wavetable::TABLE_SIZE; ++i)
        {
            fftDataA[i * 2] = dataA[i];      // Real
            fftDataB[i * 2] = dataB[i];      // Real
        }
        
        // Perform FFT
        fft.performFrequencyOnlyForwardTransform(fftDataA.data());
        fft.performFrequencyOnlyForwardTransform(fftDataB.data());
        
        // Morph magnitudes
        std::vector<float> morphedFFT(Wavetable::TABLE_SIZE * 2, 0.0f);
        
        for (int i = 0; i < Wavetable::TABLE_SIZE; ++i)
        {
            float magA = fftDataA[i];
            float magB = fftDataB[i];
            
            // Linear interpolation of magnitudes
            float morphedMag = magA * (1.0f - morphAmount) + magB * morphAmount;
            morphedFFT[i * 2] = morphedMag;
        }
        
        // Inverse FFT
        fft.performRealOnlyInverseTransform(morphedFFT.data());
        
        // Copy back to wavetable
        Wavetable output;
        auto& outData = output.getData();
        for (int i = 0; i < Wavetable::TABLE_SIZE; ++i)
        {
            outData[i] = morphedFFT[i * 2];
        }
        
        // Normalize
        float maxVal = 0.0f;
        for (auto s : outData)
            maxVal = std::max(maxVal, std::abs(s));
        if (maxVal > 0.0f)
        {
            for (auto& s : outData)
                s /= maxVal;
        }
        
        return output;
    }
    
    // Apply bitcrusher effect to wavetable
    static Wavetable applyBitcrush(const Wavetable& input, int bits)
    {
        Wavetable output;
        auto& outData = output.getData();
        const auto& inData = input.getData();
        
        bits = juce::jlimit(1, 16, bits);
        float levels = std::pow(2.0f, bits);
        
        for (size_t i = 0; i < inData.size(); ++i)
        {
            float sample = inData[i];
            
            // Quantize to N bits
            float quantized = std::round(sample * levels) / levels;
            outData[i] = quantized;
        }
        
        return output;
    }
    
    // Apply sync effect (hard sync simulation)
    static Wavetable applySync(const Wavetable& input, float syncRatio)
    {
        Wavetable output;
        auto& outData = output.getData();
        const auto& inData = input.getData();
        
        syncRatio = juce::jlimit(1.0f, 16.0f, syncRatio);
        
        for (int i = 0; i < Wavetable::TABLE_SIZE; ++i)
        {
            // Read from input at sync'd position
            float pos = std::fmod(i * syncRatio, static_cast<float>(Wavetable::TABLE_SIZE));
            int idx = static_cast<int>(pos) % Wavetable::TABLE_SIZE;
            
            outData[i] = inData[idx];
        }
        
        return output;
    }
    
    // Apply formant filter (vocal resonances)
    static Wavetable applyFormantFilter(const Wavetable& input, 
                                       float f1, float f2, float f3,
                                       float sampleRate = 44100.0f)
    {
        // Use simple resonant filters at formant frequencies
        Wavetable output;
        auto& outData = output.getData();
        const auto& inData = input.getData();
        
        // Create three resonant filters
        auto createResonance = [](float freq, float sampleRate, float q) 
        {
            float omega = juce::MathConstants<float>::twoPi * freq / sampleRate;
            float alpha = std::sin(omega) / (2.0f * q);
            
            std::array<float, 3> b = { alpha, 0.0f, -alpha };
            std::array<float, 3> a = { 1.0f + alpha, -2.0f * std::cos(omega), 1.0f - alpha };
            
            return std::make_pair(b, a);
        };
        
        auto [b1, a1] = createResonance(f1, sampleRate, 8.0f);
        auto [b2, a2] = createResonance(f2, sampleRate, 12.0f);
        auto [b3, a3] = createResonance(f3, sampleRate, 16.0f);
        
        // Apply filters (simplified IIR filtering)
        std::vector<float> temp1(inData.begin(), inData.end());
        std::vector<float> temp2(Wavetable::TABLE_SIZE);
        std::vector<float> temp3(Wavetable::TABLE_SIZE);
        
        // Filter 1
        float x1 = 0.0f, x2 = 0.0f, y1 = 0.0f, y2 = 0.0f;
        for (size_t i = 0; i < temp1.size(); ++i)
        {
            float x0 = temp1[i];
            float y0 = (b1[0] * x0 + b1[1] * x1 + b1[2] * x2 - a1[1] * y1 - a1[2] * y2) / a1[0];
            temp2[i] = y0;
            x2 = x1; x1 = x0;
            y2 = y1; y1 = y0;
        }
        
        // Filter 2
        x1 = x2 = y1 = y2 = 0.0f;
        for (size_t i = 0; i < temp2.size(); ++i)
        {
            float x0 = temp2[i];
            float y0 = (b2[0] * x0 + b2[1] * x1 + b2[2] * x2 - a2[1] * y1 - a2[2] * y2) / a2[0];
            temp3[i] = y0;
            x2 = x1; x1 = x0;
            y2 = y1; y1 = y0;
        }
        
        // Filter 3
        x1 = x2 = y1 = y2 = 0.0f;
        for (size_t i = 0; i < temp3.size(); ++i)
        {
            float x0 = temp3[i];
            float y0 = (b3[0] * x0 + b3[1] * x1 + b3[2] * x2 - a3[1] * y1 - a3[2] * y2) / a3[0];
            outData[i] = y0;
            x2 = x1; x1 = x0;
            y2 = y1; y1 = y0;
        }
        
        // Normalize
        float maxVal = 0.0f;
        for (auto s : outData)
            maxVal = std::max(maxVal, std::abs(s));
        if (maxVal > 0.0f)
        {
            for (auto& s : outData)
                s /= maxVal;
        }
        
        return output;
    }
};

//==============================================================================
// WAVETABLE_PRESETS: Serum/Vital Style Waveforms
//==============================================================================

/**
 * Factory for generating preset wavetables inspired by Serum/Vital
 */
class WavetablePresets
{
public:
    // Basic waveforms
    static std::vector<Wavetable> createBasicWaves()
    {
        std::vector<Wavetable> tables;
        
        tables.push_back(WavetableGenerator::generateSine());
        tables.push_back(WavetableGenerator::generateBandlimitedSaw(440.0, 44100.0, 64));
        tables.push_back(WavetableGenerator::generateBandlimitedSquare(440.0, 44100.0, 64));
        tables.push_back(WavetableGenerator::generateBandlimitedTriangle(440.0, 44100.0, 64));
        
        return tables;
    }
    
    // Serum-style "Analog" pack
    static std::vector<Wavetable> createAnalogPack()
    {
        std::vector<Wavetable> tables;
        
        // Various pulse widths
        for (int i = 0; i < 8; ++i)
        {
            float width = 0.1f + (i / 7.0f) * 0.8f;
            tables.push_back(WavetableGenerator::generatePulse(width, 440.0, 44100.0, 64));
        }
        
        return tables;
    }
    
    // Vocal formant waveforms
    static std::vector<Wavetable> createVocalFormants()
    {
        std::vector<Wavetable> tables;
        
        // Vowel formants (F1, F2, F3 frequencies in Hz)
        struct VowelFormant { float f1, f2, f3; };
        
        std::vector<VowelFormant> vowels = {
            {800, 1150, 2900},   // 'a' as in "father"
            {350, 2000, 2800},   // 'e' as in "see"
            {270, 2140, 2950},   // 'i' as in "bit"
            {450, 800, 2830},    // 'o' as in "core"
            {300, 870, 2240}     // 'u' as in "boot"
        };
        
        auto baseSaw = WavetableGenerator::generateBandlimitedSaw(440.0, 44100.0, 128);
        
        for (const auto& vowel : vowels)
        {
            auto formantTable = WavetableEffects::applyFormantFilter(baseSaw, 
                                                                     vowel.f1, 
                                                                     vowel.f2, 
                                                                     vowel.f3, 
                                                                     44100.0f);
            tables.push_back(formantTable);
        }
        
        return tables;
    }
    
    // Harmonic series morphing
    static std::vector<Wavetable> createHarmonicSeries()
    {
        std::vector<Wavetable> tables;
        
        for (int numHarmonics = 1; numHarmonics <= 32; numHarmonics *= 2)
        {
            std::vector<float> harmonics(numHarmonics);
            
            // Decreasing amplitude for each harmonic
            for (int i = 0; i < numHarmonics; ++i)
            {
                harmonics[i] = 1.0f / (i + 1);
            }
            
            tables.push_back(WavetableGenerator::generateFromHarmonics(harmonics));
        }
        
        return tables;
    }
    
    // Organic textures (noise-based)
    static std::vector<Wavetable> createOrganicTextures()
    {
        std::vector<Wavetable> tables;
        juce::Random random;
        
        for (int texture = 0; texture < 8; ++texture)
        {
            std::vector<float> harmonics(32);
            
            // Randomized harmonic content with spectral shaping
            for (int i = 0; i < 32; ++i)
            {
                // Decrease amplitude with frequency (pink noise spectrum)
                float baseAmp = 1.0f / std::sqrt(i + 1);
                
                // Add randomness
                float randomFactor = 0.5f + random.nextFloat() * 0.5f;
                harmonics[i] = baseAmp * randomFactor;
            }
            
            tables.push_back(WavetableGenerator::generateFromHarmonics(harmonics));
        }
        
        return tables;
    }
    
    // Digital/harsh textures
    static std::vector<Wavetable> createDigitalPack()
    {
        std::vector<Wavetable> tables;
        
        auto baseSaw = WavetableGenerator::generateBandlimitedSaw(440.0, 44100.0, 128);
        
        // Apply various bit depths
        for (int bits = 12; bits >= 4; bits -= 2)
        {
            tables.push_back(WavetableEffects::applyBitcrush(baseSaw, bits));
        }
        
        return tables;
    }
    
    // Sync sweep pack
    static std::vector<Wavetable> createSyncSweep()
    {
        std::vector<Wavetable> tables;
        
        auto baseSaw = WavetableGenerator::generateBandlimitedSaw(440.0, 44100.0, 64);
        
        // Sync ratios from 1x to 8x
        for (float ratio = 1.0f; ratio <= 8.0f; ratio += 0.5f)
        {
            tables.push_back(WavetableEffects::applySync(baseSaw, ratio));
        }
        
        return tables;
    }
    
    // Warped harmonics pack
    static std::vector<Wavetable> createWarpedPack()
    {
        std::vector<Wavetable> tables;
        
        auto baseSaw = WavetableGenerator::generateBandlimitedSaw(440.0, 44100.0, 64);
        
        // Warp from -1.0 to 1.0
        for (float warp = -1.0f; warp <= 1.0f; warp += 0.25f)
        {
            tables.push_back(WavetableEffects::applyHarmonicWarping(baseSaw, warp));
        }
        
        return tables;
    }
};

//==============================================================================
// Complete Wavetable Synth Voice
//==============================================================================

/**
 * Complete polyphonic wavetable synthesizer voice
 */
class WavetableSynthVoice : public juce::SynthesiserVoice
{
public:
    WavetableSynthVoice()
    {
        // Load default wavetables
        loadPresetPack(WavetablePresets::createBasicWaves());
    }
    
    bool canPlaySound(juce::SynthesiserSound* sound) override
    {
        return dynamic_cast<juce::SynthesiserSound*>(sound) != nullptr;
    }
    
    void startNote(int midiNoteNumber, float velocity,
                  juce::SynthesiserSound*, int) override
    {
        currentNote = midiNoteNumber;
        currentVelocity = velocity;
        
        double frequency = juce::MidiMessage::getMidiNoteInHertz(midiNoteNumber);
        oscillator.setFrequency(frequency);
        oscillator.reset();
        
        // Simple ADSR
        adsr.noteOn();
    }
    
    void stopNote(float, bool allowTailOff) override
    {
        adsr.noteOff();
        
        if (!allowTailOff)
            clearCurrentNote();
    }
    
    void pitchWheelMoved(int) override {}
    void controllerMoved(int, int) override {}
    
    void prepareToPlay(double sampleRate, int)
    {
        oscillator.prepare(sampleRate);
        adsr.setSampleRate(sampleRate);
        adsr.setParameters({ 0.01f, 0.1f, 0.8f, 0.5f });
    }
    
    void renderNextBlock(juce::AudioBuffer<float>& outputBuffer,
                        int startSample, int numSamples) override
    {
        if (!isVoiceActive())
            return;
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            float oscSample = oscillator.getNextSample();
            float envValue = adsr.getNextSample();
            float output = oscSample * envValue * currentVelocity;
            
            for (int channel = 0; channel < outputBuffer.getNumChannels(); ++channel)
            {
                outputBuffer.addSample(channel, startSample + sample, output);
            }
            
            if (!adsr.isActive())
            {
                clearCurrentNote();
                break;
            }
        }
    }
    
    void loadPresetPack(const std::vector<Wavetable>& tables)
    {
        oscillator.clearWavetables();
        for (const auto& table : tables)
        {
            oscillator.addWavetable(table);
        }
    }
    
    void setMorphPosition(float position)
    {
        oscillator.setMorphPosition(position);
    }
    
    void setPhaseDistortion(float amount)
    {
        oscillator.setPhaseDistortion(amount);
    }
    
private:
    WavetableOscillator oscillator;
    juce::ADSR adsr;
    int currentNote = -1;
    float currentVelocity = 0.0f;
};

// EOF