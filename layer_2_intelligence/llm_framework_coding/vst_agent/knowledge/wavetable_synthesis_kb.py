"""Wavetable Synthesis Knowledge Base.

Advanced wavetable synthesis:
- Wavetable engine (Multi-table morphing, interpolation)
- Wavetable generation (Bandlimited, Fourier synthesis)
- Wavetable effects (Position modulation, spectral morphing)
- Wavetable presets (Classic waveforms, vocal formants)

Production-ready wavetable DSP for JUCE VST.
"""

from typing import Dict, List, Optional

# Wavetable Engine
WAVETABLE_ENGINE = {
    "wavetable_oscillator": {
        "description": "Multi-table morphing wavetable oscillator",
        "features": ["Linear/cubic interpolation", "Position scanning", "Phase distortion"],
        "code": """
class Wavetable
{
public:
    Wavetable(int tableSize = 2048) : size(tableSize)
    {
        data.resize(tableSize + 3); // Extra samples for interpolation
    }
    
    void fillFromFunction(std::function<float(float)> func)
    {
        for (int i = 0; i < size; ++i)
        {
            float phase = (float)i / (float)size;
            data[i] = func(phase);
        }
        wrapExtraSamples();
    }
    
    float getSampleLinear(float position) const
    {
        float index = position * (float)size;
        int i0 = (int)index;
        float frac = index - (float)i0;
        
        float y0 = data[i0];
        float y1 = data[i0 + 1];
        
        return y0 + frac * (y1 - y0);
    }
    
    float getSampleCubic(float position) const
    {
        float index = position * (float)size;
        int i1 = (int)index;
        float frac = index - (float)i1;
        
        int i0 = i1 - 1;
        int i2 = i1 + 1;
        int i3 = i1 + 2;
        
        // Hermite interpolation
        float y0 = data[i0 + 1];
        float y1 = data[i1 + 1];
        float y2 = data[i2 + 1];
        float y3 = data[i3 + 1];
        
        float c0 = y1;
        float c1 = 0.5f * (y2 - y0);
        float c2 = y0 - 2.5f * y1 + 2.0f * y2 - 0.5f * y3;
        float c3 = 0.5f * (y3 - y0) + 1.5f * (y1 - y2);
        
        return ((c3 * frac + c2) * frac + c1) * frac + c0;
    }
    
    int getSize() const { return size; }
    
    std::vector<float>& getData() { return data; }
    
private:
    void wrapExtraSamples()
    {
        data[size] = data[0];
        data[size + 1] = data[1];
        data[size + 2] = data[2];
    }
    
    int size;
    std::vector<float> data;
};

class WavetableOscillator
{
public:
    enum InterpolationMode { Linear, Cubic };
    
    void prepare(double sampleRate, int numTables = 8)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        tables.clear();
        for (int i = 0; i < numTables; ++i)
            tables.push_back(Wavetable(2048));
    }
    
    void setFrequency(float freq)
    {
        frequency = freq;
        phaseIncrement = frequency / sampleRate;
    }
    
    void setTablePosition(float pos)
    {
        tablePosition = juce::jlimit(0.0f, 1.0f, pos);
    }
    
    void setWavetablePosition(float pos)
    {
        wavetablePosition = pos;
        while (wavetablePosition >= 1.0f) wavetablePosition -= 1.0f;
        while (wavetablePosition < 0.0f) wavetablePosition += 1.0f;
    }
    
    void setPhaseDistortion(float amount)
    {
        phaseDistortion = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setInterpolation(InterpolationMode mode)
    {
        interpolationMode = mode;
    }
    
    float processSample()
    {
        // Phase distortion
        float distortedPhase = phase;
        if (phaseDistortion > 0.0f)
        {
            // Polynomial phase warping
            distortedPhase = phase + phaseDistortion * (phase * phase - phase);
        }
        
        // Multi-table morphing
        float tableIndex = tablePosition * (float)(tables.size() - 1);
        int table1 = (int)tableIndex;
        int table2 = juce::jmin(table1 + 1, (int)tables.size() - 1);
        float tableFrac = tableIndex - (float)table1;
        
        float sample1, sample2;
        if (interpolationMode == Linear)
        {
            sample1 = tables[table1].getSampleLinear(distortedPhase);
            sample2 = tables[table2].getSampleLinear(distortedPhase);
        }
        else
        {
            sample1 = tables[table1].getSampleCubic(distortedPhase);
            sample2 = tables[table2].getSampleCubic(distortedPhase);
        }
        
        float output = sample1 + tableFrac * (sample2 - sample1);
        
        // Advance phase
        phase += phaseIncrement + wavetablePosition * 0.01f;
        while (phase >= 1.0f) phase -= 1.0f;
        
        return output;
    }
    
    std::vector<Wavetable>& getTables() { return tables; }
    
private:
    float sampleRate = 44100.0f;
    std::vector<Wavetable> tables;
    
    float frequency = 440.0f;
    float phase = 0.0f;
    float phaseIncrement = 0.0f;
    float tablePosition = 0.0f;
    float wavetablePosition = 0.0f;
    float phaseDistortion = 0.0f;
    
    InterpolationMode interpolationMode = Cubic;
};
"""
    }
}

# Wavetable Generation
WAVETABLE_GENERATION = {
    "fourier_synthesis": {
        "description": "Bandlimited wavetable generation",
        "features": ["Additive synthesis", "Bandlimited harmonics", "Custom spectra"],
        "code": """
class WavetableGenerator
{
public:
    static void generateSaw(Wavetable& table, float sampleRate, float baseFrequency)
    {
        int maxHarmonic = getMaxHarmonic(sampleRate, baseFrequency);
        
        auto& data = table.getData();
        int size = table.getSize();
        
        for (int i = 0; i < size; ++i)
        {
            float phase = (float)i / (float)size;
            float sample = 0.0f;
            
            for (int h = 1; h <= maxHarmonic; ++h)
            {
                float amplitude = 1.0f / (float)h;
                sample += amplitude * std::sin(2.0f * juce::MathConstants<float>::pi * (float)h * phase);
            }
            
            data[i] = sample * 0.5f;
        }
    }
    
    static void generateSquare(Wavetable& table, float sampleRate, float baseFrequency)
    {
        int maxHarmonic = getMaxHarmonic(sampleRate, baseFrequency);
        
        auto& data = table.getData();
        int size = table.getSize();
        
        for (int i = 0; i < size; ++i)
        {
            float phase = (float)i / (float)size;
            float sample = 0.0f;
            
            for (int h = 1; h <= maxHarmonic; h += 2) // Odd harmonics only
            {
                float amplitude = 1.0f / (float)h;
                sample += amplitude * std::sin(2.0f * juce::MathConstants<float>::pi * (float)h * phase);
            }
            
            data[i] = sample * 0.6f;
        }
    }
    
    static void generateTriangle(Wavetable& table, float sampleRate, float baseFrequency)
    {
        int maxHarmonic = getMaxHarmonic(sampleRate, baseFrequency);
        
        auto& data = table.getData();
        int size = table.getSize();
        
        for (int i = 0; i < size; ++i)
        {
            float phase = (float)i / (float)size;
            float sample = 0.0f;
            
            for (int h = 1; h <= maxHarmonic; h += 2)
            {
                float amplitude = 1.0f / ((float)h * (float)h);
                float sign = (h % 4 == 1) ? 1.0f : -1.0f;
                sample += sign * amplitude * std::sin(2.0f * juce::MathConstants<float>::pi * (float)h * phase);
            }
            
            data[i] = sample * 0.8f;
        }
    }
    
    static void generatePulse(Wavetable& table, float sampleRate, float baseFrequency, float pulseWidth)
    {
        int maxHarmonic = getMaxHarmonic(sampleRate, baseFrequency);
        
        auto& data = table.getData();
        int size = table.getSize();
        
        for (int i = 0; i < size; ++i)
        {
            float phase = (float)i / (float)size;
            float sample = 0.0f;
            
            for (int h = 1; h <= maxHarmonic; ++h)
            {
                float amplitude = 2.0f * std::sin(juce::MathConstants<float>::pi * (float)h * pulseWidth) / 
                                 (juce::MathConstants<float>::pi * (float)h);
                sample += amplitude * std::cos(2.0f * juce::MathConstants<float>::pi * (float)h * (phase - 0.5f));
            }
            
            data[i] = sample * 0.5f;
        }
    }
    
    static void generateFromSpectrum(Wavetable& table, const std::vector<float>& harmonicAmplitudes)
    {
        auto& data = table.getData();
        int size = table.getSize();
        
        for (int i = 0; i < size; ++i)
        {
            float phase = (float)i / (float)size;
            float sample = 0.0f;
            
            for (int h = 0; h < harmonicAmplitudes.size(); ++h)
            {
                sample += harmonicAmplitudes[h] * std::sin(2.0f * juce::MathConstants<float>::pi * (float)(h + 1) * phase);
            }
            
            data[i] = sample;
        }
        
        normalize(table);
    }
    
private:
    static int getMaxHarmonic(float sampleRate, float baseFrequency)
    {
        return (int)(sampleRate * 0.45f / baseFrequency);
    }
    
    static void normalize(Wavetable& table)
    {
        auto& data = table.getData();
        float maxVal = 0.0f;
        
        for (float sample : data)
            maxVal = juce::jmax(maxVal, std::abs(sample));
        
        if (maxVal > 0.0f)
        {
            for (float& sample : data)
                sample /= maxVal;
        }
    }
};
"""
    }
}

# Wavetable Effects
WAVETABLE_EFFECTS = {
    "spectral_morphing": {
        "description": "FFT-based spectral morphing and harmonic manipulation",
        "features": ["Harmonic warping", "Spectral morphing", "Formant filtering"],
        "code": """
class WavetableEffects
{
public:
    static void harmonicWarp(Wavetable& table, float oddAmount, float evenAmount)
    {
        int size = table.getSize();
        juce::dsp::FFT fft(static_cast<int>(std::log2(size)));
        std::vector<std::complex<float>> spectrum(size);
        
        // Forward FFT
        auto& data = table.getData();
        for (int i = 0; i < size; ++i)
            spectrum[i] = std::complex<float>(data[i], 0.0f);
        
        fft.perform(spectrum.data(), spectrum.data(), false);
        
        // Warp harmonics
        for (int i = 1; i < size / 2; ++i)
        {
            float scale = 1.0f;
            if (i % 2 == 1) // Odd harmonics
                scale = 1.0f + oddAmount;
            else // Even harmonics
                scale = 1.0f + evenAmount;
            
            spectrum[i] *= scale;
            spectrum[size - i] *= scale;
        }
        
        // Inverse FFT
        fft.perform(spectrum.data(), spectrum.data(), true);
        
        for (int i = 0; i < size; ++i)
            data[i] = spectrum[i].real() / (float)size;
    }
    
    static void spectralMorph(Wavetable& target, const Wavetable& source1, 
                             const Wavetable& source2, float amount)
    {
        int size = target.getSize();
        juce::dsp::FFT fft(static_cast<int>(std::log2(size)));
        
        std::vector<std::complex<float>> spectrum1(size);
        std::vector<std::complex<float>> spectrum2(size);
        
        // FFT of both sources
        auto& data1 = const_cast<Wavetable&>(source1).getData();
        auto& data2 = const_cast<Wavetable&>(source2).getData();
        
        for (int i = 0; i < size; ++i)
        {
            spectrum1[i] = std::complex<float>(data1[i], 0.0f);
            spectrum2[i] = std::complex<float>(data2[i], 0.0f);
        }
        
        fft.perform(spectrum1.data(), spectrum1.data(), false);
        fft.perform(spectrum2.data(), spectrum2.data(), false);
        
        // Interpolate magnitudes, preserve phase
        std::vector<std::complex<float>> morphed(size);
        for (int i = 0; i < size; ++i)
        {
            float mag1 = std::abs(spectrum1[i]);
            float mag2 = std::abs(spectrum2[i]);
            float phase1 = std::arg(spectrum1[i]);
            
            float morphedMag = mag1 + amount * (mag2 - mag1);
            morphed[i] = std::polar(morphedMag, phase1);
        }
        
        // Inverse FFT
        fft.perform(morphed.data(), morphed.data(), true);
        
        auto& targetData = target.getData();
        for (int i = 0; i < size; ++i)
            targetData[i] = morphed[i].real() / (float)size;
    }
    
    static void applyFormant(Wavetable& table, float f1, float f2, float f3, float sampleRate)
    {
        auto& data = table.getData();
        int size = table.getSize();
        
        // Create formant filter (resonant peak)
        juce::IIRCoefficients formant1 = juce::IIRCoefficients::makePeakFilter(sampleRate, f1, 1.0f, 12.0f);
        juce::IIRCoefficients formant2 = juce::IIRCoefficients::makePeakFilter(sampleRate, f2, 1.0f, 12.0f);
        juce::IIRCoefficients formant3 = juce::IIRCoefficients::makePeakFilter(sampleRate, f3, 1.0f, 12.0f);
        
        juce::IIRFilter filter1, filter2, filter3;
        filter1.setCoefficients(formant1);
        filter2.setCoefficients(formant2);
        filter3.setCoefficients(formant3);
        
        // Apply filtering
        for (int i = 0; i < size; ++i)
        {
            float sample = data[i];
            sample = filter1.processSingleSampleRaw(sample);
            sample = filter2.processSingleSampleRaw(sample);
            sample = filter3.processSingleSampleRaw(sample);
            data[i] = sample * 0.3f;
        }
    }
};
"""
    }
}

# Wavetable Presets
WAVETABLE_PRESETS = {
    "preset_packs": {
        "description": "Classic wavetable preset collections",
        "packs": ["Basic", "Analog", "Digital", "Vocal", "Organic"],
        "code": """
class WavetablePresets
{
public:
    static void loadBasicPack(std::vector<Wavetable>& tables, float sampleRate)
    {
        tables.clear();
        tables.resize(8);
        
        // Sine
        WavetableGenerator::generateFromSpectrum(tables[0], {1.0f});
        
        // Saw
        WavetableGenerator::generateSaw(tables[1], sampleRate, 110.0f);
        
        // Square
        WavetableGenerator::generateSquare(tables[2], sampleRate, 110.0f);
        
        // Triangle
        WavetableGenerator::generateTriangle(tables[3], sampleRate, 110.0f);
        
        // Pulse 25%
        WavetableGenerator::generatePulse(tables[4], sampleRate, 110.0f, 0.25f);
        
        // Pulse 12.5%
        WavetableGenerator::generatePulse(tables[5], sampleRate, 110.0f, 0.125f);
        
        // Harmonics 1,3,5
        WavetableGenerator::generateFromSpectrum(tables[6], {1.0f, 0.0f, 0.5f, 0.0f, 0.25f});
        
        // Harmonics 1,2,4,8
        WavetableGenerator::generateFromSpectrum(tables[7], {1.0f, 0.5f, 0.0f, 0.25f, 0.0f, 0.0f, 0.0f, 0.125f});
    }
    
    static void loadVocalPack(std::vector<Wavetable>& tables, float sampleRate)
    {
        tables.clear();
        tables.resize(5);
        
        // Vowel formants (F1, F2, F3)
        struct Vowel { float f1, f2, f3; };
        Vowel vowels[] = {
            {730.0f, 1090.0f, 2440.0f}, // /a/
            {270.0f, 2290.0f, 3010.0f}, // /i/
            {300.0f, 870.0f, 2240.0f},  // /u/
            {530.0f, 1840.0f, 2480.0f}, // /e/
            {570.0f, 840.0f, 2410.0f}   // /o/
        };
        
        for (int i = 0; i < 5; ++i)
        {
            WavetableGenerator::generateSaw(tables[i], sampleRate, 110.0f);
            WavetableEffects::applyFormant(tables[i], vowels[i].f1, vowels[i].f2, 
                                          vowels[i].f3, sampleRate);
        }
    }
    
    static void loadOrganicPack(std::vector<Wavetable>& tables, float sampleRate)
    {
        tables.clear();
        tables.resize(8);
        
        juce::Random random;
        
        for (int t = 0; t < 8; ++t)
        {
            std::vector<float> harmonics;
            
            for (int h = 0; h < 32; ++h)
            {
                // Pink noise spectrum (1/f)
                float amplitude = 1.0f / (float)(h + 1);
                amplitude *= 0.5f + random.nextFloat() * 0.5f;
                harmonics.push_back(amplitude);
            }
            
            WavetableGenerator::generateFromSpectrum(tables[t], harmonics);
        }
    }
};
"""
    }
}


class WavetableSynthesisKnowledgeBase:
    """Knowledge base for wavetable synthesis."""
    
    def __init__(self):
        self.engine = WAVETABLE_ENGINE
        self.generation = WAVETABLE_GENERATION
        self.effects = WAVETABLE_EFFECTS
        self.presets = WAVETABLE_PRESETS
    
    def get_wavetable_oscillator(self) -> Optional[Dict]:
        """Get wavetable oscillator with morphing."""
        return self.engine.get("wavetable_oscillator")
    
    def get_fourier_synthesis(self) -> Optional[Dict]:
        """Get bandlimited wavetable generation."""
        return self.generation.get("fourier_synthesis")
    
    def get_spectral_morphing(self) -> Optional[Dict]:
        """Get spectral morphing effects."""
        return self.effects.get("spectral_morphing")
    
    def get_preset_packs(self) -> Optional[Dict]:
        """Get wavetable preset packs."""
        return self.presets.get("preset_packs")
    
    def list_interpolation_modes(self) -> List[str]:
        """List interpolation modes."""
        return ["Linear", "Cubic"]
    
    def list_preset_packs(self) -> List[str]:
        """List preset packs."""
        return ["Basic", "Analog", "Digital", "Vocal", "Organic"]


__all__ = [
    'WAVETABLE_ENGINE',
    'WAVETABLE_GENERATION',
    'WAVETABLE_EFFECTS',
    'WAVETABLE_PRESETS',
    'WavetableSynthesisKnowledgeBase'
]
