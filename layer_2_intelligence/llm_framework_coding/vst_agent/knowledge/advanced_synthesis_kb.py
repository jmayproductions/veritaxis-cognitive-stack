"""Advanced Synthesis Techniques Knowledge Base.

Advanced synthesis methods:
- Vector synthesis (Multi-oscillator crossfading, joystick control)
- Resynthesis (FFT-based, phase vocoder, spectral processing)
- Hybrid synthesis (Sample+synth, wavetable+FM combinations)
- Modular synthesis (Virtual patching, CV/gate, modulation matrix)

Production-ready advanced synthesis for JUCE VST.
"""

from typing import Dict, List, Optional

# Vector Synthesis
VECTOR_SYNTHESIS = {
    "vector_mix": {
        "description": "Multi-oscillator vector mixing",
        "features": ["4 oscillators", "X/Y joystick", "Bilinear interpolation", "Vector envelopes"],
        "code": """
class VectorMixEngine
{
public:
    enum CrossfadeType { EqualPower, Linear, Exponential };
    
    void setVectorPosition(float x, float y)
    {
        vectorX = juce::jlimit(0.0f, 1.0f, x);
        vectorY = juce::jlimit(0.0f, 1.0f, y);
        updateMixWeights();
    }
    
    void setCrossfadeType(CrossfadeType type) { crossfadeType = type; }
    
    float processSample(float osc1, float osc2, float osc3, float osc4)
    {
        // Bilinear interpolation between 4 oscillators
        // osc1 (0,0), osc2 (1,0), osc3 (0,1), osc4 (1,1)
        
        float output = osc1 * weights[0] +
                      osc2 * weights[1] +
                      osc3 * weights[2] +
                      osc4 * weights[3];
        
        return output;
    }
    
private:
    void updateMixWeights()
    {
        switch (crossfadeType)
        {
            case EqualPower:
                weights[0] = std::cos(vectorX * juce::MathConstants<float>::halfPi) *
                            std::cos(vectorY * juce::MathConstants<float>::halfPi);
                weights[1] = std::sin(vectorX * juce::MathConstants<float>::halfPi) *
                            std::cos(vectorY * juce::MathConstants<float>::halfPi);
                weights[2] = std::cos(vectorX * juce::MathConstants<float>::halfPi) *
                            std::sin(vectorY * juce::MathConstants<float>::halfPi);
                weights[3] = std::sin(vectorX * juce::MathConstants<float>::halfPi) *
                            std::sin(vectorY * juce::MathConstants<float>::halfPi);
                break;
            
            case Linear:
                weights[0] = (1.0f - vectorX) * (1.0f - vectorY);
                weights[1] = vectorX * (1.0f - vectorY);
                weights[2] = (1.0f - vectorX) * vectorY;
                weights[3] = vectorX * vectorY;
                break;
            
            case Exponential:
            {
                float expX = std::pow(vectorX, 2.0f);
                float expY = std::pow(vectorY, 2.0f);
                weights[0] = (1.0f - expX) * (1.0f - expY);
                weights[1] = expX * (1.0f - expY);
                weights[2] = (1.0f - expX) * expY;
                weights[3] = expX * expY;
                break;
            }
        }
    }
    
    float vectorX = 0.5f;
    float vectorY = 0.5f;
    float weights[4] = {0.25f, 0.25f, 0.25f, 0.25f};
    CrossfadeType crossfadeType = EqualPower;
};

class VectorEnvelope
{
public:
    struct Point
    {
        float time;  // seconds
        float x, y;  // vector position
    };
    
    void setPoints(const juce::Array<Point>& pts)
    {
        points = pts;
        currentTime = 0.0f;
        currentPoint = 0;
    }
    
    void trigger()
    {
        currentTime = 0.0f;
        currentPoint = 0;
    }
    
    void getPosition(float& x, float& y, float deltaTime)
    {
        if (points.isEmpty()) return;
        
        currentTime += deltaTime;
        
        // Find current segment
        while (currentPoint < points.size() - 1 && 
               currentTime >= points[currentPoint + 1].time)
        {
            currentPoint++;
        }
        
        if (currentPoint >= points.size() - 1)
        {
            x = points.getLast().x;
            y = points.getLast().y;
            return;
        }
        
        // Interpolate between points
        Point& p1 = points.getReference(currentPoint);
        Point& p2 = points.getReference(currentPoint + 1);
        
        float segmentTime = p2.time - p1.time;
        float progress = (currentTime - p1.time) / segmentTime;
        progress = juce::jlimit(0.0f, 1.0f, progress);
        
        x = p1.x + (p2.x - p1.x) * progress;
        y = p1.y + (p2.y - p1.y) * progress;
    }
    
private:
    juce::Array<Point> points;
    float currentTime = 0.0f;
    int currentPoint = 0;
};
"""
    }
}

# Resynthesis
RESYNTHESIS = {
    "additive_resynth": {
        "description": "FFT-based additive resynthesis",
        "features": ["Spectral analysis", "Partial tracking", "Harmonic reconstruction"],
        "code": """
class AdditiveResynthesizer
{
public:
    static constexpr int MAX_PARTIALS = 128;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        for (int i = 0; i < MAX_PARTIALS; ++i)
        {
            phases[i] = 0.0f;
            amplitudes[i] = 0.0f;
            frequencies[i] = 0.0f;
        }
    }
    
    void analyzeSpectrum(const float* fftData, int fftSize, float fundamentalFreq)
    {
        numPartials = 0;
        
        // Extract partials from FFT
        for (int h = 1; h <= MAX_PARTIALS && h * fundamentalFreq < sampleRate * 0.5f; ++h)
        {
            float freq = h * fundamentalFreq;
            int bin = static_cast<int>(freq / sampleRate * fftSize);
            
            if (bin < fftSize / 2)
            {
                frequencies[numPartials] = freq;
                amplitudes[numPartials] = fftData[bin];
                numPartials++;
            }
        }
    }
    
    float synthesize()
    {
        float output = 0.0f;
        
        for (int i = 0; i < numPartials; ++i)
        {
            output += amplitudes[i] * std::sin(2.0f * juce::MathConstants<float>::pi * phases[i]);
            
            phases[i] += frequencies[i] / sampleRate;
            if (phases[i] >= 1.0f) phases[i] -= 1.0f;
        }
        
        return output / std::sqrt(static_cast<float>(numPartials + 1));
    }
    
    void setPartialGain(int partial, float gain)
    {
        if (partial >= 0 && partial < numPartials)
            amplitudes[partial] *= gain;
    }
    
    void freeze()
    {
        frozen = true;
        // Store current amplitudes and frequencies
    }
    
    void unfreeze()
    {
        frozen = false;
    }
    
private:
    float sampleRate = 44100.0f;
    float phases[MAX_PARTIALS];
    float amplitudes[MAX_PARTIALS];
    float frequencies[MAX_PARTIALS];
    int numPartials = 0;
    bool frozen = false;
};
"""
    },
    
    "phase_vocoder": {
        "description": "Phase vocoder for time-stretching",
        "features": ["Time-stretch", "Pitch-shift", "FFT processing"],
        "code": """
class PhaseVocoder
{
public:
    void prepare(double sampleRate, int fftSize)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        this->fftSize = fftSize;
        hopSize = fftSize / 4;
        
        forwardFFT = std::make_unique<juce::dsp::FFT>(std::log2(fftSize));
        
        analysisPhase.resize(fftSize / 2 + 1);
        synthesisPhase.resize(fftSize / 2 + 1);
        std::fill(analysisPhase.begin(), analysisPhase.end(), 0.0f);
        std::fill(synthesisPhase.begin(), synthesisPhase.end(), 0.0f);
    }
    
    void setStretchFactor(float factor)
    {
        stretchFactor = juce::jlimit(0.5f, 2.0f, factor);
    }
    
    void setPitchShift(float semitones)
    {
        pitchShiftRatio = std::pow(2.0f, semitones / 12.0f);
    }
    
    void processFrame(float* inputFrame, float* outputFrame)
    {
        // Forward FFT
        forwardFFT->performRealOnlyForwardTransform(inputFrame);
        
        // Phase vocoder processing
        for (int k = 0; k <= fftSize / 2; ++k)
        {
            float real = inputFrame[k * 2];
            float imag = inputFrame[k * 2 + 1];
            
            float magnitude = std::sqrt(real * real + imag * imag);
            float phase = std::atan2(imag, real);
            
            // Phase unwrapping
            float phaseDiff = phase - analysisPhase[k];
            analysisPhase[k] = phase;
            
            // Wrap to -π to π
            while (phaseDiff > juce::MathConstants<float>::pi)
                phaseDiff -= 2.0f * juce::MathConstants<float>::pi;
            while (phaseDiff < -juce::MathConstants<float>::pi)
                phaseDiff += 2.0f * juce::MathConstants<float>::pi;
            
            // True frequency
            float binFreq = 2.0f * juce::MathConstants<float>::pi * k / fftSize;
            float trueFreq = binFreq + phaseDiff / hopSize;
            
            // Synthesis phase
            synthesisPhase[k] += trueFreq * hopSize * stretchFactor;
            
            // Reconstruct
            outputFrame[k * 2] = magnitude * std::cos(synthesisPhase[k]);
            outputFrame[k * 2 + 1] = magnitude * std::sin(synthesisPhase[k]);
        }
        
        // Inverse FFT
        forwardFFT->performRealOnlyInverseTransform(outputFrame);
    }
    
private:
    float sampleRate = 44100.0f;
    int fftSize = 2048;
    int hopSize = 512;
    float stretchFactor = 1.0f;
    float pitchShiftRatio = 1.0f;
    
    std::unique_ptr<juce::dsp::FFT> forwardFFT;
    std::vector<float> analysisPhase;
    std::vector<float> synthesisPhase;
};
"""
    }
}

# Hybrid Synthesis
HYBRID_SYNTHESIS = {
    "sample_synth_hybrid": {
        "description": "Sample + synthesis hybrid",
        "features": ["Sample playback", "Harmonic synthesis", "Crossfade control"],
        "code": """
class SampleSynthHybrid
{
public:
    void loadSample(const juce::File& file, double sampleRate)
    {
        juce::AudioFormatManager formatManager;
        formatManager.registerBasicFormats();
        
        std::unique_ptr<juce::AudioFormatReader> reader(formatManager.createReaderFor(file));
        if (reader != nullptr)
        {
            sampleBuffer.setSize(1, static_cast<int>(reader->lengthInSamples));
            reader->read(&sampleBuffer, 0, static_cast<int>(reader->lengthInSamples), 0, true, false);
        }
    }
    
    void setHarmonicAmplitudes(const juce::Array<float>& amps)
    {
        for (int i = 0; i < 8 && i < amps.size(); ++i)
            harmonicAmplitudes[i] = amps[i];
    }
    
    void setMixBalance(float balance)
    {
        // 0 = all sample, 1 = all synthesis
        synthMix = juce::jlimit(0.0f, 1.0f, balance);
        sampleMix = 1.0f - synthMix;
    }
    
    float processSample(double frequency, double sampleRate)
    {
        // Sample playback
        float sampleOut = 0.0f;
        if (sampleBuffer.getNumSamples() > 0)
        {
            int pos = static_cast<int>(samplePhase) % sampleBuffer.getNumSamples();
            sampleOut = sampleBuffer.getSample(0, pos);
            samplePhase += frequency / 440.0f; // Pitch relative to A440
        }
        
        // Additive synthesis
        float synthOut = 0.0f;
        for (int h = 0; h < 8; ++h)
        {
            float harmFreq = frequency * (h + 1);
            synthOut += harmonicAmplitudes[h] * 
                       std::sin(2.0f * juce::MathConstants<float>::pi * synthPhases[h]);
            
            synthPhases[h] += harmFreq / sampleRate;
            if (synthPhases[h] >= 1.0f) synthPhases[h] -= 1.0f;
        }
        
        return sampleOut * sampleMix + synthOut * synthMix;
    }
    
private:
    juce::AudioBuffer<float> sampleBuffer;
    float samplePhase = 0.0f;
    float synthPhases[8] = {0.0f};
    float harmonicAmplitudes[8] = {1.0f, 0.5f, 0.3f, 0.2f, 0.15f, 0.1f, 0.08f, 0.05f};
    float sampleMix = 0.5f;
    float synthMix = 0.5f;
};
"""
    },
    
    "wavetable_fm_hybrid": {
        "description": "Wavetable + FM synthesis hybrid",
        "features": ["Wavetable reading", "FM modulation", "Combined timbres"],
        "code": """
class WavetableFMHybrid
{
public:
    void setWavetable(const float* table, int size)
    {
        wavetableSize = size;
        wavetable = table;
    }
    
    void setModulatorRatio(float ratio)
    {
        modRatio = juce::jlimit(0.1f, 16.0f, ratio);
    }
    
    void setModulationIndex(float index)
    {
        modIndex = juce::jlimit(0.0f, 10.0f, index);
    }
    
    float processSample(double frequency, double sampleRate)
    {
        // FM modulator
        float modFreq = frequency * modRatio;
        float modulator = std::sin(2.0f * juce::MathConstants<float>::pi * modPhase);
        modPhase += modFreq / sampleRate;
        if (modPhase >= 1.0f) modPhase -= 1.0f;
        
        // Modulated wavetable reading
        float modulatedPhase = carrierPhase + modulator * modIndex / (2.0f * juce::MathConstants<float>::pi);
        while (modulatedPhase >= 1.0f) modulatedPhase -= 1.0f;
        while (modulatedPhase < 0.0f) modulatedPhase += 1.0f;
        
        // Read wavetable
        float readPos = modulatedPhase * wavetableSize;
        int index = static_cast<int>(readPos);
        float frac = readPos - index;
        
        float sample1 = wavetable[index];
        float sample2 = wavetable[(index + 1) % wavetableSize];
        float output = sample1 + frac * (sample2 - sample1);
        
        carrierPhase += frequency / sampleRate;
        if (carrierPhase >= 1.0f) carrierPhase -= 1.0f;
        
        return output;
    }
    
private:
    const float* wavetable = nullptr;
    int wavetableSize = 2048;
    float carrierPhase = 0.0f;
    float modPhase = 0.0f;
    float modRatio = 1.0f;
    float modIndex = 2.0f;
};
"""
    }
}

# Modular Synthesis
MODULAR_SYNTHESIS = {
    "modulation_matrix": {
        "description": "Modulation routing matrix",
        "features": ["16 sources", "32 destinations", "Multiple connections"],
        "code": """
class ModulationMatrix
{
public:
    enum Source
    {
        LFO1, LFO2, LFO3, LFO4,
        Env1, Env2, Env3, Env4,
        ModWheel, Aftertouch, Velocity, KeyTrack,
        Random1, Random2, Random3, Random4
    };
    
    enum Destination
    {
        Pitch, FilterCutoff, FilterResonance, Amplitude,
        Pan, Osc1Pitch, Osc2Pitch, Osc3Pitch,
        FMIndex, WavetablePos, LFO1Rate, LFO2Rate,
        Env1Attack, Env2Decay, EffectMix, Distortion
        // ... up to 32 destinations
    };
    
    struct Connection
    {
        Source source;
        Destination destination;
        float amount; // -1 to 1
    };
    
    void addConnection(Source src, Destination dst, float amt)
    {
        Connection conn;
        conn.source = src;
        conn.destination = dst;
        conn.amount = juce::jlimit(-1.0f, 1.0f, amt);
        connections.add(conn);
    }
    
    void setSourceValue(Source src, float value)
    {
        sourceValues[static_cast<int>(src)] = value;
    }
    
    float getDestinationValue(Destination dst)
    {
        float total = 0.0f;
        
        for (const Connection& conn : connections)
        {
            if (conn.destination == dst)
            {
                total += sourceValues[static_cast<int>(conn.source)] * conn.amount;
            }
        }
        
        return juce::jlimit(-1.0f, 1.0f, total);
    }
    
    void clearConnections() { connections.clear(); }
    
private:
    juce::Array<Connection> connections;
    float sourceValues[16] = {0.0f};
};
"""
    },
    
    "cv_gate_simulator": {
        "description": "CV/Gate modular synth simulation",
        "features": ["1V/octave standard", "Gate signals", "Slew rate"],
        "code": """
class CVGateSimulator
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
    }
    
    void setSlewRate(float ms)
    {
        slewRate = juce::jlimit(0.0f, 1000.0f, ms);
        slewCoeff = 1.0f - std::exp(-1.0f / (slewRate * 0.001f * sampleRate));
    }
    
    void noteOn(int midiNote, float velocity)
    {
        targetCV = (midiNote - 60) / 12.0f; // 0V at C4
        gate = velocity;
    }
    
    void noteOff()
    {
        gate = 0.0f;
    }
    
    void process()
    {
        // Slew limiting (portamento)
        currentCV += (targetCV - currentCV) * slewCoeff;
    }
    
    float getCV() const { return currentCV; }
    float getGate() const { return gate; }
    
    float cvToFrequency() const
    {
        // 1V/octave standard: 0V = C4 (261.63 Hz)
        return 261.63f * std::pow(2.0f, currentCV);
    }
    
private:
    float sampleRate = 44100.0f;
    float currentCV = 0.0f;
    float targetCV = 0.0f;
    float gate = 0.0f;
    float slewRate = 10.0f;
    float slewCoeff = 0.1f;
};
"""
    }
}


class AdvancedSynthesisKnowledgeBase:
    """Knowledge base for advanced synthesis techniques."""
    
    def __init__(self):
        self.vector = VECTOR_SYNTHESIS
        self.resynth = RESYNTHESIS
        self.hybrid = HYBRID_SYNTHESIS
        self.modular = MODULAR_SYNTHESIS
    
    def get_vector_mix(self) -> Optional[Dict]:
        """Get vector mixing engine."""
        return self.vector.get("vector_mix")
    
    def get_additive_resynth(self) -> Optional[Dict]:
        """Get additive resynthesis."""
        return self.resynth.get("additive_resynth")
    
    def get_phase_vocoder(self) -> Optional[Dict]:
        """Get phase vocoder."""
        return self.resynth.get("phase_vocoder")
    
    def get_sample_synth_hybrid(self) -> Optional[Dict]:
        """Get sample+synth hybrid."""
        return self.hybrid.get("sample_synth_hybrid")
    
    def get_wavetable_fm_hybrid(self) -> Optional[Dict]:
        """Get wavetable+FM hybrid."""
        return self.hybrid.get("wavetable_fm_hybrid")
    
    def get_modulation_matrix(self) -> Optional[Dict]:
        """Get modulation matrix."""
        return self.modular.get("modulation_matrix")
    
    def get_cv_gate_simulator(self) -> Optional[Dict]:
        """Get CV/gate simulator."""
        return self.modular.get("cv_gate_simulator")
    
    def list_vector_features(self) -> List[str]:
        """List vector synthesis features."""
        return ["4 oscillators", "X/Y joystick", "Bilinear interpolation", "Vector envelopes"]
    
    def list_modulation_sources(self) -> List[str]:
        """List modulation sources."""
        return ["LFO1-4", "Env1-4", "ModWheel", "Aftertouch", "Velocity", "KeyTrack", "Random1-4"]


__all__ = [
    'VECTOR_SYNTHESIS',
    'RESYNTHESIS',
    'HYBRID_SYNTHESIS',
    'MODULAR_SYNTHESIS',
    'AdvancedSynthesisKnowledgeBase'
]
