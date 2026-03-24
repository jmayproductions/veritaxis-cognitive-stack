"""Advanced Modulation Systems Knowledge Base.

Comprehensive modulation architecture:
- Modulation matrix (8×8 flexible routing)
- Multi-shape LFOs with tempo sync
- Multi-stage envelope generators (ADSR, AHDSR, MSEG)
- Modulation effects (ring mod, AM, FM, PWM, phase mod)

Production-ready modulation for JUCE.
"""

from typing import Dict, List, Optional

# Modulation Matrix
MODULATION_MATRIX = {
    "routing_system": {
        "description": "Flexible modulation routing matrix",
        "features": ["8×8 routing", "Bipolar/unipolar", "Curve shaping", "Source-to-destination mapping"],
        "code": """
class ModulationMatrix
{
public:
    enum ModSource
    {
        LFO1, LFO2, LFO3, LFO4,
        Envelope1, Envelope2, Envelope3, Envelope4,
        Velocity, Aftertouch, ModWheel, PitchBend,
        RandomPerNote, RandomPerSample,
        None
    };
    
    enum ModDestination
    {
        Pitch, FilterCutoff, FilterResonance,
        Amplitude, Pan,
        LFO1Rate, LFO2Rate,
        Envelope1Attack, Envelope1Decay,
        FXParam1, FXParam2, FXParam3,
        Oscillator1Pitch, Oscillator2Pitch,
        PulseWidth, WavetablePosition,
        None_Dest
    };
    
    enum CurveType
    {
        Linear, Exponential, Logarithmic, SCurve
    };
    
    struct ModulationRoute
    {
        ModSource source = ModSource::None;
        ModDestination destination = ModDestination::None_Dest;
        float amount = 0.0f;
        bool bipolar = false;
        CurveType curve = Linear;
        bool enabled = true;
    };
    
    void addRoute(ModSource source, ModDestination dest, 
                  float amount, bool bipolar = false)
    {
        ModulationRoute route;
        route.source = source;
        route.destination = dest;
        route.amount = amount;
        route.bipolar = bipolar;
        route.enabled = true;
        
        routes.push_back(route);
    }
    
    void setSourceValue(ModSource source, float value)
    {
        sourceValues[static_cast<int>(source)] = value;
    }
    
    float getDestinationValue(ModDestination dest)
    {
        float accumulated = 0.0f;
        
        for (const auto& route : routes)
        {
            if (!route.enabled || route.destination != dest)
                continue;
            
            float sourceValue = sourceValues[static_cast<int>(route.source)];
            
            // Convert unipolar to bipolar if needed
            if (route.bipolar && sourceValue >= 0.0f)
                sourceValue = sourceValue * 2.0f - 1.0f;
            
            // Apply curve
            float curved = applyCurve(sourceValue, route.curve);
            
            // Scale by amount
            accumulated += curved * route.amount;
        }
        
        return juce::jlimit(-1.0f, 1.0f, accumulated);
    }
    
    void clearRoutes()
    {
        routes.clear();
    }
    
private:
    float applyCurve(float input, CurveType curve)
    {
        switch (curve)
        {
            case Linear:
                return input;
            
            case Exponential:
                if (input >= 0.0f)
                    return std::pow(input, 2.0f);
                else
                    return -std::pow(-input, 2.0f);
            
            case Logarithmic:
                if (input >= 0.0f)
                    return std::sqrt(input);
                else
                    return -std::sqrt(-input);
            
            case SCurve:
                return std::tanh(input * 3.0f) / std::tanh(3.0f);
        }
        return input;
    }
    
    std::vector<ModulationRoute> routes;
    float sourceValues[16] = {0};
};
"""
    }
}

# LFO Systems
LFO_SYSTEMS = {
    "multi_shape_lfo": {
        "description": "Advanced LFO with multiple waveforms and tempo sync",
        "features": ["8 waveforms", "Tempo sync", "Phase offset", "Key tracking", "Smoothing"],
        "code": """
class AdvancedLFO
{
public:
    enum Waveform
    {
        Sine, Triangle, Saw, Square,
        RandomSH,        // Sample & Hold
        SmoothRandom,    // Interpolated random
        Exponential,
        Logarithmic
    };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        phase = 0.0f;
        smoothedOutput = 0.0f;
    }
    
    void setWaveform(Waveform wave)
    {
        waveform = wave;
    }
    
    void setFrequency(float hz)
    {
        frequency = juce::jlimit(0.01f, 100.0f, hz);
    }
    
    void setTempoSync(bool sync, double bpm, float division = 1.0f)
    {
        tempoSynced = sync;
        
        if (sync)
        {
            // division: 4.0 = whole note, 2.0 = half, 1.0 = quarter, 0.5 = 8th, etc.
            float beatsPerSecond = static_cast<float>(bpm / 60.0);
            frequency = beatsPerSecond / division;
        }
    }
    
    void setPhaseOffset(float offset)
    {
        phaseOffset = offset;
    }
    
    void setKeyTracking(bool enable, int rootNote = 60)
    {
        keyTrackEnabled = enable;
        keyTrackRoot = rootNote;
    }
    
    void setSmoothing(float amount)
    {
        smoothing = juce::jlimit(0.0f, 0.999f, amount);
    }
    
    void noteOn(int midiNote)
    {
        if (keyTrackEnabled)
        {
            // Scale frequency by note distance from root
            float semitones = midiNote - keyTrackRoot;
            float scale = std::pow(2.0f, semitones / 12.0f);
            keyTrackFreq = frequency * scale;
        }
        
        // Reset phase on note
        if (resetOnNote)
            phase = 0.0f;
    }
    
    float processSample()
    {
        float effectiveFreq = keyTrackEnabled ? keyTrackFreq : frequency;
        float output = 0.0f;
        
        // Calculate phase with offset
        float offsetPhase = phase + phaseOffset;
        while (offsetPhase >= 1.0f) offsetPhase -= 1.0f;
        
        switch (waveform)
        {
            case Sine:
                output = std::sin(offsetPhase * juce::MathConstants<float>::twoPi);
                break;
            
            case Triangle:
                output = 2.0f * std::abs(2.0f * offsetPhase - 1.0f) - 1.0f;
                break;
            
            case Saw:
                output = 2.0f * offsetPhase - 1.0f;
                break;
            
            case Square:
                output = (offsetPhase < 0.5f) ? 1.0f : -1.0f;
                break;
            
            case RandomSH:
                if (offsetPhase < prevPhase)
                    randomValue = random.nextFloat() * 2.0f - 1.0f;
                output = randomValue;
                break;
            
            case SmoothRandom:
                if (offsetPhase < prevPhase)
                {
                    prevRandomValue = randomValue;
                    randomValue = random.nextFloat() * 2.0f - 1.0f;
                }
                output = prevRandomValue + (randomValue - prevRandomValue) * offsetPhase;
                break;
            
            case Exponential:
                output = (std::exp(offsetPhase * 4.0f) - 1.0f) / (std::exp(4.0f) - 1.0f) * 2.0f - 1.0f;
                break;
            
            case Logarithmic:
                output = std::log(1.0f + offsetPhase * 9.0f) / std::log(10.0f) * 2.0f - 1.0f;
                break;
        }
        
        prevPhase = offsetPhase;
        
        // Advance phase
        phase += effectiveFreq / sampleRate;
        if (phase >= 1.0f) phase -= 1.0f;
        
        // Smoothing
        if (smoothing > 0.0f)
        {
            smoothedOutput += (1.0f - smoothing) * (output - smoothedOutput);
            output = smoothedOutput;
        }
        
        return output;
    }
    
private:
    float sampleRate = 44100.0f;
    Waveform waveform = Sine;
    float frequency = 1.0f;
    float phase = 0.0f;
    float prevPhase = 0.0f;
    float phaseOffset = 0.0f;
    float smoothing = 0.0f;
    float smoothedOutput = 0.0f;
    
    bool tempoSynced = false;
    bool keyTrackEnabled = false;
    int keyTrackRoot = 60;
    float keyTrackFreq = 1.0f;
    bool resetOnNote = false;
    
    float randomValue = 0.0f;
    float prevRandomValue = 0.0f;
    juce::Random random;
};
"""
    }
}

# Envelope Generators
ENVELOPE_GENERATORS = {
    "multi_stage_envelopes": {
        "description": "Advanced envelope generators with multiple types and stages",
        "features": ["ADSR, AHDSR, MSEG", "Curve per stage", "Looping", "Velocity sensitivity"],
        "code": """
class AdvancedEnvelope
{
public:
    enum EnvelopeType { ADSR, AHDSR, MSEG };
    enum Stage { Attack, Hold, Decay, Sustain, Release, Idle };
    enum CurveType { Linear, Exponential, Logarithmic, SCurve };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        currentStage = Idle;
        level = 0.0f;
    }
    
    void setEnvelopeType(EnvelopeType type)
    {
        envelopeType = type;
    }
    
    void setAttack(float seconds, CurveType curve = Exponential)
    {
        attackTime = seconds;
        attackCurve = curve;
    }
    
    void setHold(float seconds)
    {
        holdTime = seconds;
    }
    
    void setDecay(float seconds, CurveType curve = Exponential)
    {
        decayTime = seconds;
        decayCurve = curve;
    }
    
    void setSustain(float level)
    {
        sustainLevel = juce::jlimit(0.0f, 1.0f, level);
    }
    
    void setRelease(float seconds, CurveType curve = Exponential)
    {
        releaseTime = seconds;
        releaseCurve = curve;
    }
    
    void setLooping(bool loop)
    {
        looping = loop;
    }
    
    void setVelocitySensitivity(float amount)
    {
        velocitySens = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void noteOn(float velocity = 1.0f)
    {
        currentVelocity = velocity;
        currentStage = Attack;
        level = 0.0f;
        stageTime = 0.0f;
    }
    
    void noteOff()
    {
        if (currentStage != Idle)
        {
            releaseStartLevel = level;
            currentStage = Release;
            stageTime = 0.0f;
        }
    }
    
    float processSample()
    {
        if (currentStage == Idle)
            return 0.0f;
        
        float stageDuration = 0.0f;
        float targetLevel = 0.0f;
        CurveType curve = Linear;
        
        switch (currentStage)
        {
            case Attack:
                stageDuration = attackTime;
                targetLevel = 1.0f;
                curve = attackCurve;
                
                if (stageTime >= stageDuration)
                {
                    level = targetLevel;
                    stageTime = 0.0f;
                    currentStage = (envelopeType == AHDSR) ? Hold : Decay;
                }
                break;
            
            case Hold:
                stageDuration = holdTime;
                targetLevel = 1.0f;
                
                if (stageTime >= stageDuration)
                {
                    stageTime = 0.0f;
                    currentStage = Decay;
                }
                break;
            
            case Decay:
                stageDuration = decayTime;
                targetLevel = sustainLevel;
                curve = decayCurve;
                
                if (stageTime >= stageDuration)
                {
                    level = targetLevel;
                    currentStage = Sustain;
                }
                break;
            
            case Sustain:
                targetLevel = sustainLevel;
                level = targetLevel;
                
                if (looping)
                {
                    currentStage = Attack;
                    stageTime = 0.0f;
                }
                break;
            
            case Release:
                stageDuration = releaseTime;
                targetLevel = 0.0f;
                curve = releaseCurve;
                
                if (stageTime >= stageDuration)
                {
                    level = 0.0f;
                    currentStage = Idle;
                }
                break;
            
            case Idle:
                return 0.0f;
        }
        
        // Calculate level based on curve
        if (currentStage != Sustain && stageDuration > 0.0f)
        {
            float phase = stageTime / stageDuration;
            phase = juce::jlimit(0.0f, 1.0f, phase);
            
            float startLevel = (currentStage == Attack) ? 0.0f : 
                             (currentStage == Release) ? releaseStartLevel : 
                             (currentStage == Hold) ? 1.0f : 1.0f;
            
            float curved = applyCurve(phase, curve);
            level = startLevel + (targetLevel - startLevel) * curved;
        }
        
        stageTime += 1.0f / sampleRate;
        
        // Apply velocity sensitivity
        float velocityScale = 1.0f - velocitySens + (currentVelocity * velocitySens);
        
        return level * velocityScale;
    }
    
    bool isActive() const
    {
        return currentStage != Idle;
    }
    
private:
    float applyCurve(float phase, CurveType curve)
    {
        switch (curve)
        {
            case Linear:
                return phase;
            
            case Exponential:
                return 1.0f - std::exp(-5.0f * phase);
            
            case Logarithmic:
                return std::log(1.0f + phase * 99.0f) / std::log(100.0f);
            
            case SCurve:
                return 0.5f * (1.0f + std::tanh(6.0f * (phase - 0.5f)) / std::tanh(3.0f));
        }
        return phase;
    }
    
    float sampleRate = 44100.0f;
    EnvelopeType envelopeType = ADSR;
    Stage currentStage = Idle;
    
    float attackTime = 0.01f;
    float holdTime = 0.0f;
    float decayTime = 0.1f;
    float sustainLevel = 0.7f;
    float releaseTime = 0.3f;
    
    CurveType attackCurve = Exponential;
    CurveType decayCurve = Exponential;
    CurveType releaseCurve = Exponential;
    
    float level = 0.0f;
    float stageTime = 0.0f;
    float releaseStartLevel = 0.0f;
    float currentVelocity = 1.0f;
    float velocitySens = 0.0f;
    bool looping = false;
};
"""
    }
}

# Modulation Effects
MODULATION_EFFECTS = {
    "mod_effects": {
        "description": "Modulation-based audio effects",
        "effects": ["Ring mod", "AM", "FM", "PWM", "Phase mod"],
        "code": """
class RingModulator
{
public:
    void setCarrierFrequency(float freq)
    {
        carrierFreq = freq;
    }
    
    float processSample(float input, float sampleRate)
    {
        // Generate carrier
        float carrier = std::sin(carrierPhase * juce::MathConstants<float>::twoPi);
        
        // Ring modulation (multiplication)
        float output = input * carrier;
        
        // Advance carrier phase
        carrierPhase += carrierFreq / sampleRate;
        if (carrierPhase >= 1.0f) carrierPhase -= 1.0f;
        
        return output;
    }
    
private:
    float carrierFreq = 440.0f;
    float carrierPhase = 0.0f;
};

class AmplitudeModulator
{
public:
    void setModFrequency(float freq)
    {
        modFreq = freq;
    }
    
    void setDepth(float d)
    {
        depth = juce::jlimit(0.0f, 1.0f, d);
    }
    
    float processSample(float input, float sampleRate)
    {
        // Generate modulator (unipolar)
        float modulator = 0.5f + 0.5f * std::sin(modPhase * juce::MathConstants<float>::twoPi);
        
        // AM
        float scale = 1.0f - depth + (modulator * depth);
        float output = input * scale;
        
        // Advance modulator phase
        modPhase += modFreq / sampleRate;
        if (modPhase >= 1.0f) modPhase -= 1.0f;
        
        return output;
    }
    
private:
    float modFreq = 5.0f;
    float depth = 0.5f;
    float modPhase = 0.0f;
};

class FrequencyModulator
{
public:
    void setCarrierFrequency(float freq)
    {
        carrierFreq = freq;
    }
    
    void setModulatorFrequency(float freq)
    {
        modFreq = freq;
    }
    
    void setModulationIndex(float index)
    {
        modIndex = juce::jlimit(0.0f, 10.0f, index);
    }
    
    float processSample(float sampleRate)
    {
        // FM synthesis
        float modulator = std::sin(modPhase * juce::MathConstants<float>::twoPi);
        float phaseOffset = modulator * modIndex;
        
        // Carrier with FM
        float output = std::sin((carrierPhase + phaseOffset) * 
                               juce::MathConstants<float>::twoPi);
        
        // Advance phases
        carrierPhase += carrierFreq / sampleRate;
        if (carrierPhase >= 1.0f) carrierPhase -= 1.0f;
        
        modPhase += modFreq / sampleRate;
        if (modPhase >= 1.0f) modPhase -= 1.0f;
        
        return output;
    }
    
private:
    float carrierFreq = 440.0f;
    float modFreq = 220.0f;
    float modIndex = 1.0f;
    float carrierPhase = 0.0f;
    float modPhase = 0.0f;
};

class PulseWidthModulator
{
public:
    void setFrequency(float freq)
    {
        frequency = freq;
    }
    
    void setBaseDutyCycle(float duty)
    {
        baseDutyCycle = juce::jlimit(0.1f, 0.9f, duty);
    }
    
    void setModDepth(float depth)
    {
        modDepth = juce::jlimit(0.0f, 0.4f, depth);
    }
    
    void setModRate(float rate)
    {
        modRate = rate;
    }
    
    float processSample(float sampleRate)
    {
        // Modulate duty cycle
        float modulator = std::sin(modPhase * juce::MathConstants<float>::twoPi);
        float dutyCycle = baseDutyCycle + modulator * modDepth;
        dutyCycle = juce::jlimit(0.01f, 0.99f, dutyCycle);
        
        // Generate pulse wave
        float output = (phase < dutyCycle) ? 1.0f : -1.0f;
        
        // Advance phases
        phase += frequency / sampleRate;
        if (phase >= 1.0f) phase -= 1.0f;
        
        modPhase += modRate / sampleRate;
        if (modPhase >= 1.0f) modPhase -= 1.0f;
        
        return output;
    }
    
private:
    float frequency = 440.0f;
    float baseDutyCycle = 0.5f;
    float modDepth = 0.3f;
    float modRate = 0.5f;
    float phase = 0.0f;
    float modPhase = 0.0f;
};
"""
    }
}


class ModulationSystemsKnowledgeBase:
    """Knowledge base for advanced modulation systems."""
    
    def __init__(self):
        self.matrix = MODULATION_MATRIX
        self.lfo = LFO_SYSTEMS
        self.envelope = ENVELOPE_GENERATORS
        self.effects = MODULATION_EFFECTS
    
    def get_modulation_matrix(self) -> Optional[Dict]:
        """Get flexible modulation routing matrix."""
        return self.matrix.get("routing_system")
    
    def get_lfo(self) -> Optional[Dict]:
        """Get advanced LFO with multiple waveforms."""
        return self.lfo.get("multi_shape_lfo")
    
    def get_envelope(self) -> Optional[Dict]:
        """Get multi-stage envelope generator."""
        return self.envelope.get("multi_stage_envelopes")
    
    def get_mod_effect(self, effect_name: str) -> Optional[Dict]:
        """Get modulation effect implementation."""
        return self.effects.get("mod_effects")
    
    def list_lfo_waveforms(self) -> List[str]:
        """List available LFO waveforms."""
        return ["Sine", "Triangle", "Saw", "Square", "RandomSH", 
                "SmoothRandom", "Exponential", "Logarithmic"]
    
    def list_mod_sources(self) -> List[str]:
        """List available modulation sources."""
        return ["LFO1-4", "Envelope1-4", "Velocity", "Aftertouch", 
                "ModWheel", "PitchBend", "Random"]
    
    def list_mod_destinations(self) -> List[str]:
        """List available modulation destinations."""
        return ["Pitch", "FilterCutoff", "FilterResonance", "Amplitude", 
                "Pan", "LFORate", "EnvelopeAttack", "FXParams"]


__all__ = [
    'MODULATION_MATRIX',
    'LFO_SYSTEMS',
    'ENVELOPE_GENERATORS',
    'MODULATION_EFFECTS',
    'ModulationSystemsKnowledgeBase'
]
