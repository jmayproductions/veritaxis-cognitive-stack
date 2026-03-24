"""Physical Modeling Synthesis Knowledge Base.

Advanced physical modeling:
- Karplus-Strong string synthesis
- Digital waveguide (strings, wind instruments)
- Modal synthesis (resonant modes)
- Physical models (plucked, bowed, wind, percussion)
- Excitation sources (noise, bow, mallet, breath)

Based on research by Julius O. Smith III and others.
"""

from typing import Dict, List, Optional

# Excitation Sources
EXCITATION_SOURCES = {
    "noise_burst": {
        "description": "Noise burst excitation for plucked strings",
        "features": ["Shaped envelope", "Filtered noise", "Attack time control"],
        "code": """
class NoiseBurstExcitation
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
    }
    
    void trigger(float brightness = 0.5f)
    {
        active = true;
        age = 0.0f;
        this->brightness = juce::jlimit(0.0f, 1.0f, brightness);
        
        // Attack time: brighter = shorter
        attackSamples = sampleRate * 0.001f * (1.0f - brightness * 0.8f);
    }
    
    float processSample()
    {
        if (!active) return 0.0f;
        
        // Generate noise
        float noise = (random.nextFloat() - 0.5f) * 2.0f;
        
        // Exponential decay envelope
        float envelope = std::exp(-age / attackSamples);
        
        // Filter based on brightness
        float cutoff = 5000.0f + brightness * 15000.0f;
        float f = 2.0f * std::sin(juce::MathConstants<float>::pi * cutoff / sampleRate);
        lpState += f * (noise - lpState);
        
        age += 1.0f;
        
        if (envelope < 0.001f)
            active = false;
        
        return lpState * envelope;
    }
    
private:
    float sampleRate = 44100.0f;
    float brightness = 0.5f;
    float attackSamples = 44.1f;
    float age = 0.0f;
    float lpState = 0.0f;
    bool active = false;
    juce::Random random;
};
"""
    },
    "bow_friction": {
        "description": "Bow-string friction model for bowed strings",
        "features": ["Non-linear friction curve", "Bow velocity control", "Bow pressure"],
        "code": """
class BowFrictionExcitation
{
public:
    void setBowVelocity(float velocity)
    {
        // Bow speed: slow = smooth, fast = aggressive
        bowVelocity = juce::jlimit(0.0f, 1.0f, velocity);
    }
    
    void setBowPressure(float pressure)
    {
        // Bow pressure: light = airy, heavy = forced
        bowPressure = juce::jlimit(0.0f, 1.0f, pressure);
    }
    
    float calculateFriction(float stringVelocity)
    {
        // Relative velocity between bow and string
        float relativeVelocity = bowVelocity - stringVelocity;
        
        // Non-linear friction curve (hyperbolic tangent)
        float frictionForce = std::tanh(relativeVelocity * 10.0f) * bowPressure;
        
        return frictionForce;
    }
    
private:
    float bowVelocity = 0.5f;
    float bowPressure = 0.5f;
};
"""
    },
    "mallet_strike": {
        "description": "Mallet strike excitation for percussion",
        "features": ["4 mallet types", "Contact time modeling", "Velocity-dependent hardness"],
        "code": """
class MalletStrikeExcitation
{
public:
    enum MalletType
    {
        Soft,      // Felt, yarn (marimba)
        Medium,    // Rubber (xylophone)
        Hard,      // Plastic, wood (glockenspiel)
        Wood       // Wooden sticks (drums)
    };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
    }
    
    void setMalletType(MalletType type)
    {
        malletType = type;
        
        switch (type)
        {
            case Soft:
                contactTime = 0.005f;   // 5ms
                hardness = 0.2f;
                break;
            case Medium:
                contactTime = 0.003f;   // 3ms
                hardness = 0.5f;
                break;
            case Hard:
                contactTime = 0.001f;   // 1ms
                hardness = 0.8f;
                break;
            case Wood:
                contactTime = 0.0005f;  // 0.5ms
                hardness = 1.0f;
                break;
        }
    }
    
    void trigger(float velocity)
    {
        active = true;
        age = 0.0f;
        this->velocity = velocity;
        
        // Contact duration in samples
        contactSamples = sampleRate * contactTime;
    }
    
    float processSample()
    {
        if (!active) return 0.0f;
        
        float phase = age / contactSamples;
        
        if (phase >= 1.0f)
        {
            active = false;
            return 0.0f;
        }
        
        // Half-sine contact pulse
        float pulse = std::sin(phase * juce::MathConstants<float>::pi);
        
        // Apply hardness (spectral content)
        pulse = std::pow(pulse, 1.0f / (hardness + 0.1f));
        
        age += 1.0f;
        
        return pulse * velocity;
    }
    
private:
    float sampleRate = 44100.0f;
    MalletType malletType = Medium;
    float contactTime = 0.003f;
    float hardness = 0.5f;
    float contactSamples = 132.3f;
    float velocity = 1.0f;
    float age = 0.0f;
    bool active = false;
};
"""
    },
    "breath_pressure": {
        "description": "Breath pressure excitation for wind instruments",
        "features": ["Attack/release envelope", "Vibrato", "Breath noise"],
        "code": """
class BreathPressureExcitation
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        vibratoPhase = 0.0f;
    }
    
    void noteOn()
    {
        active = true;
        envelope = 0.0f;
        targetEnvelope = 1.0f;
    }
    
    void noteOff()
    {
        targetEnvelope = 0.0f;
    }
    
    void setBreathPressure(float pressure)
    {
        breathPressure = juce::jlimit(0.0f, 1.0f, pressure);
    }
    
    void setVibratoRate(float hz)
    {
        vibratoRate = juce::jlimit(1.0f, 10.0f, hz);
    }
    
    void setVibratoDepth(float depth)
    {
        vibratoDepth = juce::jlimit(0.0f, 0.1f, depth);
    }
    
    void setBreathNoise(float amount)
    {
        breathNoise = juce::jlimit(0.0f, 0.3f, amount);
    }
    
    float processSample()
    {
        // Attack/release envelope
        float rate = (targetEnvelope > envelope) ? 0.001f : 0.002f;
        envelope += (targetEnvelope - envelope) * rate;
        
        if (envelope < 0.001f && targetEnvelope == 0.0f)
            active = false;
        
        // Vibrato
        float vibrato = std::sin(vibratoPhase * juce::MathConstants<float>::twoPi);
        vibratoPhase += vibratoRate / sampleRate;
        if (vibratoPhase >= 1.0f) vibratoPhase -= 1.0f;
        
        float modulation = 1.0f + vibrato * vibratoDepth;
        
        // Breath noise (turbulence)
        float noise = (random.nextFloat() - 0.5f) * breathNoise;
        
        float pressure = (breathPressure + noise) * envelope * modulation;
        
        return juce::jlimit(-1.0f, 1.0f, pressure);
    }
    
private:
    float sampleRate = 44100.0f;
    float breathPressure = 0.7f;
    float vibratoRate = 5.0f;
    float vibratoDepth = 0.02f;
    float breathNoise = 0.05f;
    float vibratoPhase = 0.0f;
    float envelope = 0.0f;
    float targetEnvelope = 0.0f;
    bool active = false;
    juce::Random random;
};
"""
    }
}

# Waveguide Synthesis
WAVEGUIDE_SYNTHESIS = {
    "karplus_strong": {
        "description": "Karplus-Strong string synthesis (classic plucked string)",
        "features": ["Noise excitation", "Delay line", "Loop filter", "Dispersion"],
        "code": """
class KarplusStrongString
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        // Allocate maximum delay line
        maxDelaySize = static_cast<int>(sampleRate / 20.0f);  // 20 Hz min
        delayLine.resize(maxDelaySize, 0.0f);
        
        excitation.prepare(sampleRate);
    }
    
    void noteOn(float frequency, float brightness = 0.5f)
    {
        // Calculate delay length
        delaySamples = sampleRate / frequency;
        
        // Account for loop filter delay
        delaySamples -= 0.5f;
        
        // Trigger excitation
        excitation.trigger(brightness);
        
        // Set damping based on brightness
        damping = 0.9f + brightness * 0.099f;
        
        // Clear delay line
        std::fill(delayLine.begin(), delayLine.end(), 0.0f);
        writePos = 0;
        
        // Fill with excitation
        for (int i = 0; i < static_cast<int>(delaySamples); i++)
        {
            delayLine[i] = excitation.processSample();
        }
    }
    
    void setDamping(float d)
    {
        damping = juce::jlimit(0.8f, 0.999f, d);
    }
    
    void setInharmonicity(float ih)
    {
        // String stretch (piano-like inharmonicity)
        inharmonicity = juce::jlimit(0.0f, 0.1f, ih);
    }
    
    float processSample()
    {
        // Read from delay line
        float readPos = writePos - delaySamples;
        if (readPos < 0.0f) readPos += maxDelaySize;
        
        int index = static_cast<int>(readPos);
        float frac = readPos - index;
        
        int nextIndex = (index + 1) % maxDelaySize;
        float sample = delayLine[index] * (1.0f - frac) + 
                       delayLine[nextIndex] * frac;
        
        // Loop filter (averaging for damping)
        float filtered = (sample + prevSample) * 0.5f * damping;
        prevSample = sample;
        
        // All-pass dispersion filter (string stretch)
        if (inharmonicity > 0.0f)
        {
            float allpass = filtered + prevAllpass * inharmonicity;
            filtered = allpass - filtered * inharmonicity;
            prevAllpass = allpass;
        }
        
        // DC blocker
        dcBlockerOut = filtered - dcBlockerIn + 0.995f * dcBlockerOut;
        dcBlockerIn = filtered;
        
        // Write back to delay line
        delayLine[writePos] = dcBlockerOut;
        writePos = (writePos + 1) % maxDelaySize;
        
        return dcBlockerOut;
    }
    
private:
    float sampleRate = 44100.0f;
    float delaySamples = 100.0f;
    float damping = 0.99f;
    float inharmonicity = 0.0f;
    int maxDelaySize = 2205;
    int writePos = 0;
    
    std::vector<float> delayLine;
    NoiseBurstExcitation excitation;
    
    float prevSample = 0.0f;
    float prevAllpass = 0.0f;
    float dcBlockerIn = 0.0f;
    float dcBlockerOut = 0.0f;
};
"""
    }
}

# Modal Synthesis
MODAL_SYNTHESIS = {
    "modal_resonator": {
        "description": "Modal synthesis with resonant mode banks",
        "features": ["Multiple modes", "Exponential decay", "Mallet excitation"],
        "code": """
struct ResonantMode
{
    float frequency;
    float amplitude;
    float decay;      // Decay time in seconds
    
    // Biquad filter coefficients
    float b0, b1, b2, a1, a2;
    float x1 = 0.0f, x2 = 0.0f;
    float y1 = 0.0f, y2 = 0.0f;
};

class ModalResonator
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        malletExcite.prepare(sampleRate);
    }
    
    void addMode(float frequency, float amplitude, float decay)
    {
        if (modes.size() >= 16) return;  // Max 16 modes
        
        ResonantMode mode;
        mode.frequency = frequency;
        mode.amplitude = amplitude;
        mode.decay = decay;
        
        // Design resonator filter (second-order IIR)
        float omega = juce::MathConstants<float>::twoPi * frequency / sampleRate;
        float r = std::exp(-1.0f / (decay * sampleRate));  // Pole radius
        
        mode.b0 = (1.0f - r) * std::sin(omega);
        mode.b1 = 0.0f;
        mode.b2 = 0.0f;
        mode.a1 = -2.0f * r * std::cos(omega);
        mode.a2 = r * r;
        
        modes.push_back(mode);
    }
    
    void clearModes()
    {
        modes.clear();
    }
    
    void trigger(float velocity, MalletStrikeExcitation::MalletType mallet)
    {
        malletExcite.setMalletType(mallet);
        malletExcite.trigger(velocity);
        
        // Reset mode states
        for (auto& mode : modes)
        {
            mode.x1 = mode.x2 = 0.0f;
            mode.y1 = mode.y2 = 0.0f;
        }
    }
    
    float processSample()
    {
        // Get excitation
        float excitation = malletExcite.processSample();
        
        float output = 0.0f;
        
        // Process all modes
        for (auto& mode : modes)
        {
            // Biquad filter
            float x0 = excitation;
            float y0 = mode.b0 * x0 + mode.b1 * mode.x1 + mode.b2 * mode.x2
                     - mode.a1 * mode.y1 - mode.a2 * mode.y2;
            
            mode.x2 = mode.x1;
            mode.x1 = x0;
            mode.y2 = mode.y1;
            mode.y1 = y0;
            
            output += y0 * mode.amplitude;
        }
        
        return output;
    }
    
private:
    float sampleRate = 44100.0f;
    std::vector<ResonantMode> modes;
    MalletStrikeExcitation malletExcite;
};
"""
    }
}

# Physical Models
PHYSICAL_MODELS = {
    "plucked_string": {
        "description": "Plucked string model (guitar, harp)",
        "code": """
class PluckedStringModel
{
public:
    void prepare(double sampleRate)
    {
        karplusStrong.prepare(sampleRate);
    }
    
    void noteOn(int midiNote, float velocity)
    {
        float frequency = juce::MidiMessage::getMidiNoteInHertz(midiNote);
        float brightness = velocity;  // Velocity controls brightness
        
        karplusStrong.noteOn(frequency, brightness);
        karplusStrong.setDamping(0.995f);
        karplusStrong.setInharmonicity(0.02f);  // Slight string stretch
    }
    
    float processSample()
    {
        return karplusStrong.processSample();
    }
    
private:
    KarplusStrongString karplusStrong;
};
"""
    },
    "bowed_string": {
        "description": "Bowed string model (violin, cello)",
        "code": """
class BowedStringModel
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        maxDelaySize = static_cast<int>(sampleRate / 20.0f);
        delayLine.resize(maxDelaySize, 0.0f);
        
        bowFriction.setBowVelocity(0.5f);
        bowFriction.setBowPressure(0.5f);
    }
    
    void noteOn(float frequency)
    {
        delaySamples = sampleRate / frequency;
        std::fill(delayLine.begin(), delayLine.end(), 0.0f);
        writePos = 0;
    }
    
    void setBowVelocity(float velocity)
    {
        bowFriction.setBowVelocity(velocity);
    }
    
    void setBowPressure(float pressure)
    {
        bowFriction.setBowPressure(pressure);
    }
    
    float processSample()
    {
        // Read string velocity
        int readPos = (writePos - static_cast<int>(delaySamples) + maxDelaySize) % maxDelaySize;
        float stringVelocity = delayLine[readPos];
        
        // Calculate bow friction force
        float frictionForce = bowFriction.calculateFriction(stringVelocity);
        
        // Add to string
        float newVelocity = stringVelocity + frictionForce * 0.1f;
        
        // Low-pass filter (damping)
        newVelocity = (newVelocity + prevSample) * 0.5f * 0.999f;
        prevSample = newVelocity;
        
        // Write to delay line
        delayLine[writePos] = newVelocity;
        writePos = (writePos + 1) % maxDelaySize;
        
        return newVelocity;
    }
    
private:
    float sampleRate = 44100.0f;
    float delaySamples = 100.0f;
    int maxDelaySize = 2205;
    int writePos = 0;
    std::vector<float> delayLine;
    BowFrictionExcitation bowFriction;
    float prevSample = 0.0f;
};
"""
    },
    "percussion": {
        "description": "Percussion model (bells, metal bars, drums)",
        "code": """
class PercussionModel
{
public:
    enum PercussionType
    {
        Bell,
        MetalBar,
        WoodBar,
        Drum
    };
    
    void prepare(double sampleRate)
    {
        modalSynth.prepare(sampleRate);
    }
    
    void setPercussionType(PercussionType type)
    {
        modalSynth.clearModes();
        
        switch (type)
        {
            case Bell:
                // Inharmonic bell modes (similar to granular bell)
                modalSynth.addMode(200.0f, 1.0f, 3.0f);
                modalSynth.addMode(200.0f * std::sqrt(2.0f), 0.8f, 2.5f);
                modalSynth.addMode(200.0f * std::sqrt(3.0f), 0.6f, 2.0f);
                modalSynth.addMode(200.0f * std::sqrt(5.0f), 0.4f, 1.5f);
                modalSynth.addMode(200.0f * std::sqrt(8.0f), 0.3f, 1.0f);
                break;
            
            case MetalBar:
                // Harmonic overtones with long decay
                modalSynth.addMode(440.0f, 1.0f, 4.0f);
                modalSynth.addMode(880.0f, 0.7f, 3.5f);
                modalSynth.addMode(1320.0f, 0.5f, 3.0f);
                modalSynth.addMode(1760.0f, 0.3f, 2.5f);
                break;
            
            case WoodBar:
                // Slight inharmonicity, shorter decay
                modalSynth.addMode(440.0f, 1.0f, 1.5f);
                modalSynth.addMode(880.0f * 0.98f, 0.6f, 1.2f);
                modalSynth.addMode(1320.0f * 0.96f, 0.3f, 0.8f);
                break;
            
            case Drum:
                // Inharmonic with fast decay
                modalSynth.addMode(100.0f, 1.0f, 0.5f);
                modalSynth.addMode(156.0f, 0.8f, 0.4f);
                modalSynth.addMode(220.0f, 0.5f, 0.3f);
                modalSynth.addMode(280.0f, 0.3f, 0.2f);
                break;
        }
    }
    
    void trigger(float velocity)
    {
        modalSynth.trigger(velocity, MalletStrikeExcitation::Medium);
    }
    
    float processSample()
    {
        return modalSynth.processSample();
    }
    
private:
    ModalResonator modalSynth;
};
"""
    }
}


class PhysicalModelingKnowledgeBase:
    """Knowledge base for physical modeling synthesis."""
    
    def __init__(self):
        self.excitation = EXCITATION_SOURCES
        self.waveguide = WAVEGUIDE_SYNTHESIS
        self.modal = MODAL_SYNTHESIS
        self.models = PHYSICAL_MODELS
    
    def get_excitation(self, excite_type: str) -> Optional[Dict]:
        """Get excitation source (noise_burst, bow_friction, mallet_strike, breath_pressure)."""
        return self.excitation.get(excite_type)
    
    def get_waveguide(self) -> Optional[Dict]:
        """Get Karplus-Strong waveguide implementation."""
        return self.waveguide.get("karplus_strong")
    
    def get_modal_resonator(self) -> Optional[Dict]:
        """Get modal synthesis resonator."""
        return self.modal.get("modal_resonator")
    
    def get_physical_model(self, model_type: str) -> Optional[Dict]:
        """Get physical model (plucked_string, bowed_string, percussion)."""
        return self.models.get(model_type)
    
    def list_excitation_types(self) -> List[str]:
        """List available excitation sources."""
        return list(self.excitation.keys())
    
    def list_physical_models(self) -> List[str]:
        """List available physical models."""
        return list(self.models.keys())


__all__ = [
    'EXCITATION_SOURCES',
    'WAVEGUIDE_SYNTHESIS',
    'MODAL_SYNTHESIS',
    'PHYSICAL_MODELS',
    'PhysicalModelingKnowledgeBase'
]
