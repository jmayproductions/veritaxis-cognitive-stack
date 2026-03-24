"""Oscillator Designs Knowledge Base.

Advanced oscillator implementations:
- Analog oscillators (PolyBLEP, BLIT, DPW)
- Digital oscillators (PM, hard sync, waveshaping)
- Noise generators (White/pink/brown, S&H)
- Super oscillators (Unison stacks, stereo spread)

Production-ready oscillator DSP for JUCE VST.
"""

from typing import Dict, List, Optional

# Analog Oscillators
ANALOG_OSCILLATORS = {
    "polyblep": {
        "description": "PolyBLEP anti-aliased oscillator",
        "features": ["Saw", "Square", "Pulse", "Triangle", "PolyBLEP correction"],
        "code": """
class PolyBLEPOscillator
{
public:
    enum WaveformType { Saw, Square, Triangle, Pulse };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        phase = 0.0f;
    }
    
    void setFrequency(float freq)
    {
        frequency = freq;
        phaseIncrement = frequency / sampleRate;
    }
    
    void setWaveform(WaveformType type)
    {
        waveform = type;
    }
    
    void setPulseWidth(float width)
    {
        pulseWidth = juce::jlimit(0.01f, 0.99f, width);
    }
    
    float processSample()
    {
        float sample = 0.0f;
        
        switch (waveform)
        {
            case Saw:
                sample = phase * 2.0f - 1.0f;
                sample -= polyBLEP(phase);
                break;
            
            case Square:
                sample = (phase < 0.5f) ? 1.0f : -1.0f;
                sample += polyBLEP(phase);
                sample -= polyBLEP(fmodf(phase + 0.5f, 1.0f));
                break;
            
            case Pulse:
                sample = (phase < pulseWidth) ? 1.0f : -1.0f;
                sample += polyBLEP(phase);
                sample -= polyBLEP(fmodf(phase + (1.0f - pulseWidth), 1.0f));
                break;
            
            case Triangle:
                if (phase < 0.25f)
                    sample = phase * 4.0f;
                else if (phase < 0.75f)
                    sample = 2.0f - phase * 4.0f;
                else
                    sample = phase * 4.0f - 4.0f;
                
                sample = integratePolyBLEP(sample);
                break;
        }
        
        phase += phaseIncrement;
        while (phase >= 1.0f) phase -= 1.0f;
        
        return sample;
    }
    
private:
    float polyBLEP(float t)
    {
        float dt = phaseIncrement;
        
        // 0 <= t < 1
        if (t < dt)
        {
            t /= dt;
            return t + t - t * t - 1.0f;
        }
        // -1 < t < 0
        else if (t > 1.0f - dt)
        {
            t = (t - 1.0f) / dt;
            return t * t + t + t + 1.0f;
        }
        
        return 0.0f;
    }
    
    float integratePolyBLEP(float sample)
    {
        // Simple leaky integrator for triangle
        static float integrated = 0.0f;
        integrated = integrated * 0.999f + sample * 0.001f;
        return integrated * 4.0f;
    }
    
    float sampleRate = 44100.0f;
    float frequency = 440.0f;
    float phase = 0.0f;
    float phaseIncrement = 0.0f;
    float pulseWidth = 0.5f;
    WaveformType waveform = Saw;
};
"""
    },
    
    "blit": {
        "description": "Band-Limited Impulse Train oscillator",
        "features": ["Perfect band-limiting", "Sinc function"],
        "code": """
class BLITOscillator
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        phase = 0.0f;
        leakyIntegrator = 0.0f;
    }
    
    void setFrequency(float freq)
    {
        frequency = freq;
        updateParameters();
    }
    
    float processSample()
    {
        float sample = 0.0f;
        
        // Generate BLIT
        if (std::abs(std::sin(juce::MathConstants<float>::pi * phase)) < 0.0001f)
        {
            sample = numHarmonics;
        }
        else
        {
            float numerator = std::sin(juce::MathConstants<float>::pi * numHarmonics * phase);
            float denominator = numHarmonics * std::sin(juce::MathConstants<float>::pi * phase);
            sample = numerator / denominator;
        }
        
        // Leaky integration for sawtooth
        leakyIntegrator = 0.999f * leakyIntegrator + sample;
        
        phase += phaseIncrement;
        while (phase >= 1.0f) phase -= 1.0f;
        
        return (leakyIntegrator - dcOffset) * 0.5f;
    }
    
private:
    void updateParameters()
    {
        phaseIncrement = frequency / sampleRate;
        numHarmonics = (int)(sampleRate / (2.0f * frequency));
        dcOffset = 1.0f / numHarmonics;
    }
    
    float sampleRate = 44100.0f;
    float frequency = 440.0f;
    float phase = 0.0f;
    float phaseIncrement = 0.0f;
    float numHarmonics = 50.0f;
    float leakyIntegrator = 0.0f;
    float dcOffset = 0.02f;
};
"""
    }
}

# Digital Oscillators
DIGITAL_OSCILLATORS = {
    "phase_modulation": {
        "description": "Through-zero phase modulation oscillator",
        "features": ["PM synthesis", "Through-zero FM", "DX-style"],
        "code": """
class PhaseModulationOscillator
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        carrierPhase = 0.0f;
        modulatorPhase = 0.0f;
    }
    
    void setCarrierFrequency(float freq)
    {
        carrierFreq = freq;
        carrierIncrement = carrierFreq / sampleRate;
    }
    
    void setModulatorFrequency(float freq)
    {
        modulatorFreq = freq;
        modulatorIncrement = modulatorFreq / sampleRate;
    }
    
    void setModulationIndex(float index)
    {
        modulationIndex = juce::jlimit(0.0f, 10.0f, index);
    }
    
    float processSample()
    {
        // Generate modulator
        float modulator = std::sin(2.0f * juce::MathConstants<float>::pi * modulatorPhase);
        
        // Apply phase modulation
        float modulatedPhase = carrierPhase + modulationIndex * modulator;
        
        // Generate carrier with modulated phase
        float output = std::sin(2.0f * juce::MathConstants<float>::pi * modulatedPhase);
        
        // Advance phases
        carrierPhase += carrierIncrement;
        modulatorPhase += modulatorIncrement;
        
        while (carrierPhase >= 1.0f) carrierPhase -= 1.0f;
        while (modulatorPhase >= 1.0f) modulatorPhase -= 1.0f;
        
        return output;
    }
    
private:
    float sampleRate = 44100.0f;
    
    float carrierFreq = 440.0f;
    float carrierPhase = 0.0f;
    float carrierIncrement = 0.0f;
    
    float modulatorFreq = 440.0f;
    float modulatorPhase = 0.0f;
    float modulatorIncrement = 0.0f;
    
    float modulationIndex = 1.0f;
};
"""
    },
    
    "hard_sync": {
        "description": "Hard sync oscillator with PolyBLEP",
        "features": ["Master/slave sync", "Anti-aliased"],
        "code": """
class HardSyncOscillator
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        masterPhase = 0.0f;
        slavePhase = 0.0f;
    }
    
    void setMasterFrequency(float freq)
    {
        masterFreq = freq;
        masterIncrement = masterFreq / sampleRate;
    }
    
    void setSlaveFrequency(float freq)
    {
        slaveFreq = freq;
        slaveIncrement = slaveFreq / sampleRate;
    }
    
    float processSample()
    {
        // Generate slave sawtooth
        float sample = slavePhase * 2.0f - 1.0f;
        sample -= polyBLEP(slavePhase, slaveIncrement);
        
        // Check for master reset
        float prevMasterPhase = masterPhase;
        masterPhase += masterIncrement;
        
        if (prevMasterPhase < 1.0f && masterPhase >= 1.0f)
        {
            // Sync occurred - reset slave phase
            float syncPoint = (1.0f - prevMasterPhase) / masterIncrement;
            slavePhase = syncPoint * slaveIncrement;
        }
        else
        {
            slavePhase += slaveIncrement;
        }
        
        while (masterPhase >= 1.0f) masterPhase -= 1.0f;
        while (slavePhase >= 1.0f) slavePhase -= 1.0f;
        
        return sample;
    }
    
private:
    float polyBLEP(float t, float dt)
    {
        if (t < dt)
        {
            t /= dt;
            return t + t - t * t - 1.0f;
        }
        else if (t > 1.0f - dt)
        {
            t = (t - 1.0f) / dt;
            return t * t + t + t + 1.0f;
        }
        return 0.0f;
    }
    
    float sampleRate = 44100.0f;
    
    float masterFreq = 440.0f;
    float masterPhase = 0.0f;
    float masterIncrement = 0.0f;
    
    float slaveFreq = 880.0f;
    float slavePhase = 0.0f;
    float slaveIncrement = 0.0f;
};
"""
    }
}

# Noise Generators
NOISE_GENERATORS = {
    "noise_types": {
        "description": "White, pink, and brown noise generators",
        "features": ["White", "Pink (Voss-McCartney)", "Brown"],
        "code": """
class NoiseGenerator
{
public:
    enum NoiseType { White, Pink, Brown };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        brownState = 0.0f;
        
        // Initialize pink noise generator
        for (int i = 0; i < 16; ++i)
            pinkRows[i] = 0.0f;
        pinkRunning = 0;
    }
    
    void setType(NoiseType type)
    {
        noiseType = type;
    }
    
    float processSample()
    {
        switch (noiseType)
        {
            case White:
                return generateWhite();
            
            case Pink:
                return generatePink();
            
            case Brown:
                return generateBrown();
        }
        
        return 0.0f;
    }
    
private:
    float generateWhite()
    {
        return random.nextFloat() * 2.0f - 1.0f;
    }
    
    float generatePink()
    {
        // Voss-McCartney algorithm
        int lastRunning = pinkRunning;
        pinkRunning++;
        
        int diff = lastRunning ^ pinkRunning;
        
        float sum = 0.0f;
        for (int i = 0; i < 16; ++i)
        {
            if (diff & (1 << i))
                pinkRows[i] = random.nextFloat() * 2.0f - 1.0f;
            sum += pinkRows[i];
        }
        
        return sum / 16.0f;
    }
    
    float generateBrown()
    {
        float white = generateWhite();
        brownState = (brownState + white * 0.1f) * 0.95f;
        return brownState * 3.5f;
    }
    
    float sampleRate = 44100.0f;
    NoiseType noiseType = White;
    juce::Random random;
    
    float brownState = 0.0f;
    float pinkRows[16];
    int pinkRunning = 0;
};
"""
    },
    
    "sample_and_hold": {
        "description": "Sample & hold random generator",
        "features": ["Stepped random", "Smoothing"],
        "code": """
class SampleAndHoldGenerator
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        setRate(10.0f);
    }
    
    void setRate(float hz)
    {
        rate = hz;
        samplesPerStep = static_cast<int>(sampleRate / rate);
    }
    
    void setSmoothing(float amount)
    {
        smoothing = juce::jlimit(0.0f, 1.0f, amount);
        smoothCoeff = 1.0f - smoothing;
    }
    
    float processSample()
    {
        if (++sampleCounter >= samplesPerStep)
        {
            sampleCounter = 0;
            currentValue = random.nextFloat() * 2.0f - 1.0f;
        }
        
        // Smooth transition
        smoothedValue = smoothedValue * smoothing + currentValue * smoothCoeff;
        
        return smoothedValue;
    }
    
private:
    float sampleRate = 44100.0f;
    float rate = 10.0f;
    int samplesPerStep = 4410;
    int sampleCounter = 0;
    
    float currentValue = 0.0f;
    float smoothedValue = 0.0f;
    float smoothing = 0.0f;
    float smoothCoeff = 1.0f;
    
    juce::Random random;
};
"""
    }
}

# Super Oscillators
SUPER_OSCILLATORS = {
    "unison": {
        "description": "Unison oscillator stack with detune and spread",
        "features": ["Multi-voice", "Detune curves", "Stereo spread", "Phase randomization"],
        "code": """
class UnisonOscillator
{
public:
    static constexpr int MAX_VOICES = 16;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        for (int i = 0; i < MAX_VOICES; ++i)
        {
            phases[i] = random.nextFloat();
            pans[i] = (float)i / (float)(MAX_VOICES - 1) * 2.0f - 1.0f;
        }
    }
    
    void setFrequency(float freq)
    {
        baseFrequency = freq;
        updateVoices();
    }
    
    void setVoices(int count)
    {
        numVoices = juce::jlimit(1, MAX_VOICES, count);
        updateVoices();
    }
    
    void setDetune(float cents)
    {
        detuneCents = juce::jlimit(0.0f, 100.0f, cents);
        updateVoices();
    }
    
    void setStereoSpread(float amount)
    {
        stereoSpread = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void processSample(float& left, float& right)
    {
        left = 0.0f;
        right = 0.0f;
        
        float gainPerVoice = 1.0f / std::sqrt((float)numVoices);
        
        for (int i = 0; i < numVoices; ++i)
        {
            float sample = std::sin(2.0f * juce::MathConstants<float>::pi * phases[i]);
            
            // Stereo positioning
            float pan = pans[i] * stereoSpread;
            float leftGain = std::cos((pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f);
            float rightGain = std::sin((pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f);
            
            left += sample * leftGain * gainPerVoice;
            right += sample * rightGain * gainPerVoice;
            
            phases[i] += increments[i];
            while (phases[i] >= 1.0f) phases[i] -= 1.0f;
        }
    }
    
private:
    void updateVoices()
    {
        for (int i = 0; i < numVoices; ++i)
        {
            float offset = (float)i - (float)(numVoices - 1) * 0.5f;
            float detuneAmount = offset / (float)numVoices * detuneCents;
            float detuneRatio = std::pow(2.0f, detuneAmount / 1200.0f);
            
            float frequency = baseFrequency * detuneRatio;
            increments[i] = frequency / sampleRate;
        }
    }
    
    float sampleRate = 44100.0f;
    float baseFrequency = 440.0f;
    int numVoices = 7;
    float detuneCents = 20.0f;
    float stereoSpread = 1.0f;
    
    float phases[MAX_VOICES];
    float increments[MAX_VOICES];
    float pans[MAX_VOICES];
    
    juce::Random random;
};
"""
    }
}


class OscillatorDesignsKnowledgeBase:
    """Knowledge base for oscillator designs."""
    
    def __init__(self):
        self.analog = ANALOG_OSCILLATORS
        self.digital = DIGITAL_OSCILLATORS
        self.noise = NOISE_GENERATORS
        self.super_osc = SUPER_OSCILLATORS
    
    def get_polyblep_oscillator(self) -> Optional[Dict]:
        """Get PolyBLEP anti-aliased oscillator."""
        return self.analog.get("polyblep")
    
    def get_blit_oscillator(self) -> Optional[Dict]:
        """Get BLIT oscillator."""
        return self.analog.get("blit")
    
    def get_phase_modulation(self) -> Optional[Dict]:
        """Get phase modulation oscillator."""
        return self.digital.get("phase_modulation")
    
    def get_hard_sync(self) -> Optional[Dict]:
        """Get hard sync oscillator."""
        return self.digital.get("hard_sync")
    
    def get_noise_generator(self) -> Optional[Dict]:
        """Get noise generators."""
        return self.noise.get("noise_types")
    
    def get_sample_and_hold(self) -> Optional[Dict]:
        """Get sample & hold generator."""
        return self.noise.get("sample_and_hold")
    
    def get_unison_oscillator(self) -> Optional[Dict]:
        """Get unison oscillator stack."""
        return self.super_osc.get("unison")
    
    def list_analog_types(self) -> List[str]:
        """List analog oscillator types."""
        return ["PolyBLEP", "BLIT", "DPW"]
    
    def list_noise_types(self) -> List[str]:
        """List noise types."""
        return ["White", "Pink", "Brown"]


__all__ = [
    'ANALOG_OSCILLATORS',
    'DIGITAL_OSCILLATORS',
    'NOISE_GENERATORS',
    'SUPER_OSCILLATORS',
    'OscillatorDesignsKnowledgeBase'
]
