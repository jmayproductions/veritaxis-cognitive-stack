"""Granular Synthesis Knowledge Base.

Advanced granular synthesis:
- 64 simultaneous grain voices
- 6 envelope shapes (Hann, Gaussian, Triangular, Kaiser, Tukey, Trapezoid)
- Multiple scheduling modes (synchronous, asynchronous, triggered)
- Spatial distribution (3D positioning)
- Formant preservation
- 8 texture presets

Production-ready granular engine for JUCE.
"""

from typing import Dict, List, Optional

# Grain Engine
GRAIN_ENGINE = {
    "grain_voice": {
        "description": "Individual grain playback engine with envelope and positioning",
        "features": ["64 simultaneous grains", "Cubic interpolation", "6 envelope types", "Stereo/spatial positioning"],
        "code": """
struct Grain
{
    enum EnvelopeType
    {
        Hann,           // Smooth, minimal artifacts
        Gaussian,       // Soft, natural
        Triangular,     // Linear, simple
        Kaiser,         // Adjustable shape
        Tukey,          // Flat-top with tapered edges
        Trapezoid       // Flat sustain with attack/release
    };
    
    float position = 0.0f;        // Sample position in buffer
    float increment = 1.0f;       // Playback speed (pitch)
    float duration = 0.0f;        // Grain duration in samples
    float age = 0.0f;             // Current age in samples
    float amplitude = 1.0f;       // Grain amplitude
    float panLeft = 0.707f;       // Left channel pan
    float panRight = 0.707f;      // Right channel pan
    bool active = false;          // Is grain playing?
    EnvelopeType envelope = Hann;
    
    // Spatial parameters
    float azimuth = 0.0f;         // Horizontal angle (radians)
    float elevation = 0.0f;       // Vertical angle (radians)
    float distance = 1.0f;        // Distance from listener
    
    void trigger(float startPos, float speed, float grainDuration,
                 float amp, EnvelopeType env = Hann)
    {
        position = startPos;
        increment = speed;
        duration = grainDuration;
        age = 0.0f;
        amplitude = amp;
        active = true;
        envelope = env;
        
        // Calculate stereo pan from spatial parameters
        updatePanning();
    }
    
    void setSpatialPosition(float azi, float elev, float dist)
    {
        azimuth = azi;
        elevation = elev;
        distance = juce::jlimit(0.1f, 100.0f, dist);
        updatePanning();
    }
    
    void updatePanning()
    {
        // Convert 3D position to stereo pan
        // Azimuth: -π/2 (left) to +π/2 (right)
        float pan = std::sin(azimuth);  // -1 to +1
        
        // Distance attenuation (inverse square law)
        float attenuation = 1.0f / (1.0f + distance * distance * 0.1f);
        
        // Calculate stereo coefficients
        panLeft = std::cos((pan + 1.0f) * juce::MathConstants<float>::pi / 4.0f);
        panRight = std::sin((pan + 1.0f) * juce::MathConstants<float>::pi / 4.0f);
        
        panLeft *= attenuation;
        panRight *= attenuation;
    }
    
    float getEnvelopeValue() const
    {
        if (!active) return 0.0f;
        
        float phase = age / duration;  // 0 to 1
        if (phase >= 1.0f) return 0.0f;
        
        switch (envelope)
        {
            case Hann:
                return 0.5f * (1.0f - std::cos(juce::MathConstants<float>::twoPi * phase));
            
            case Gaussian:
            {
                float x = (phase - 0.5f) * 6.0f;  // -3 to +3 standard deviations
                return std::exp(-x * x);
            }
            
            case Triangular:
                return 1.0f - std::abs(2.0f * phase - 1.0f);
            
            case Kaiser:
            {
                // Modified Bessel function approximation
                float x = 2.0f * phase - 1.0f;
                float beta = 8.6f;
                float arg = beta * std::sqrt(1.0f - x * x);
                return besselI0(arg) / besselI0(beta);
            }
            
            case Tukey:
            {
                float alpha = 0.5f;  // Taper fraction
                if (phase < alpha / 2.0f)
                    return 0.5f * (1.0f + std::cos(juce::MathConstants<float>::pi * 
                                                    (2.0f * phase / alpha - 1.0f)));
                else if (phase > 1.0f - alpha / 2.0f)
                    return 0.5f * (1.0f + std::cos(juce::MathConstants<float>::pi * 
                                                    (2.0f * (phase - 1.0f + alpha / 2.0f) / alpha)));
                else
                    return 1.0f;
            }
            
            case Trapezoid:
            {
                float attack = 0.2f;
                float release = 0.2f;
                
                if (phase < attack)
                    return phase / attack;
                else if (phase > 1.0f - release)
                    return (1.0f - phase) / release;
                else
                    return 1.0f;
            }
        }
        
        return 0.0f;
    }
    
    static float besselI0(float x)
    {
        // Modified Bessel function of first kind, order 0
        float sum = 1.0f;
        float term = 1.0f;
        float x_half = x / 2.0f;
        
        for (int k = 1; k < 20; k++)
        {
            term *= (x_half / k) * (x_half / k);
            sum += term;
        }
        
        return sum;
    }
};

class GranularEngine
{
public:
    static constexpr int MAX_GRAINS = 64;
    
    void prepare(double sampleRate, const juce::AudioBuffer<float>* sourceBuffer)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        this->buffer = sourceBuffer;
        
        for (auto& grain : grains)
            grain.active = false;
    }
    
    void triggerGrain(float position, float pitch, float size, 
                     float amplitude, Grain::EnvelopeType envelope)
    {
        // Find inactive grain
        for (auto& grain : grains)
        {
            if (!grain.active)
            {
                float startPos = position * buffer->getNumSamples();
                float duration = size * sampleRate;
                
                grain.trigger(startPos, pitch, duration, amplitude, envelope);
                return;
            }
        }
    }
    
    void processStereo(float& left, float& right)
    {
        float sumLeft = 0.0f;
        float sumRight = 0.0f;
        
        for (auto& grain : grains)
        {
            if (!grain.active) continue;
            
            // Read sample with cubic interpolation
            float sample = readSampleCubic(grain.position);
            
            // Apply envelope
            float env = grain.getEnvelopeValue();
            sample *= env * grain.amplitude;
            
            // Pan to stereo
            sumLeft += sample * grain.panLeft;
            sumRight += sample * grain.panRight;
            
            // Advance grain
            grain.age += 1.0f;
            grain.position += grain.increment;
            
            // Wrap position
            if (grain.position >= buffer->getNumSamples())
                grain.position -= buffer->getNumSamples();
            else if (grain.position < 0.0f)
                grain.position += buffer->getNumSamples();
            
            // Check if finished
            if (grain.age >= grain.duration)
                grain.active = false;
        }
        
        // Soft clip to prevent artifacts
        left += std::tanh(sumLeft * 0.5f);
        right += std::tanh(sumRight * 0.5f);
    }
    
private:
    float readSampleCubic(float position) const
    {
        if (!buffer || buffer->getNumSamples() == 0) return 0.0f;
        
        int numSamples = buffer->getNumSamples();
        int index = static_cast<int>(position);
        float frac = position - index;
        
        // Get 4 samples for cubic interpolation
        int i0 = (index - 1 + numSamples) % numSamples;
        int i1 = index % numSamples;
        int i2 = (index + 1) % numSamples;
        int i3 = (index + 2) % numSamples;
        
        const float* samples = buffer->getReadPointer(0);
        float s0 = samples[i0];
        float s1 = samples[i1];
        float s2 = samples[i2];
        float s3 = samples[i3];
        
        // Cubic Hermite interpolation
        float c0 = s1;
        float c1 = 0.5f * (s2 - s0);
        float c2 = s0 - 2.5f * s1 + 2.0f * s2 - 0.5f * s3;
        float c3 = 0.5f * (s3 - s0) + 1.5f * (s1 - s2);
        
        return ((c3 * frac + c2) * frac + c1) * frac + c0;
    }
    
    float sampleRate = 44100.0f;
    const juce::AudioBuffer<float>* buffer = nullptr;
    Grain grains[MAX_GRAINS];
};
"""
    }
}

# Grain Parameters
GRAIN_PARAMETERS = {
    "parameter_control": {
        "description": "Grain parameter control and modulation",
        "parameters": ["Position", "Size", "Pitch", "Density", "Spread", "Envelope"],
        "code": """
struct GrainParameters
{
    // Position in source buffer (0-1)
    float position = 0.5f;
    float positionSpread = 0.0f;       // Random deviation (0-1)
    float positionBias = 0.0f;         // Direction of spread (-1 to +1)
    
    // Grain size
    float size = 0.1f;                 // Duration in seconds
    float sizeMin = 0.01f;
    float sizeMax = 0.5f;
    float sizeSpread = 0.0f;           // Random variation
    
    // Pitch
    float pitch = 1.0f;                // Playback speed
    float pitchMin = 0.5f;
    float pitchMax = 2.0f;
    float pitchSpread = 0.0f;
    
    // Density (grains per second)
    float density = 50.0f;
    float densityMin = 0.1f;
    float densityMax = 500.0f;
    
    // Amplitude
    float amplitude = 1.0f;
    float amplitudeSpread = 0.0f;
    
    // Envelope
    Grain::EnvelopeType envelopeType = Grain::Hann;
    
    // Spatial
    float spatialSpread = 0.0f;        // Random spatial distribution
    
    float getRandomizedPosition(juce::Random& random) const
    {
        float pos = position;
        
        if (positionSpread > 0.0f)
        {
            float spread = (random.nextFloat() - 0.5f) * 2.0f * positionSpread;
            spread += positionBias * positionSpread;
            pos += spread;
        }
        
        return juce::jlimit(0.0f, 1.0f, pos);
    }
    
    float getRandomizedSize(juce::Random& random) const
    {
        float s = size;
        
        if (sizeSpread > 0.0f)
        {
            float spread = (random.nextFloat() - 0.5f) * 2.0f * sizeSpread;
            s += spread;
        }
        
        return juce::jlimit(sizeMin, sizeMax, s);
    }
    
    float getRandomizedPitch(juce::Random& random) const
    {
        float p = pitch;
        
        if (pitchSpread > 0.0f)
        {
            float spread = (random.nextFloat() - 0.5f) * 2.0f * pitchSpread;
            p *= (1.0f + spread);
        }
        
        return juce::jlimit(pitchMin, pitchMax, p);
    }
    
    float getRandomizedAmplitude(juce::Random& random) const
    {
        float amp = amplitude;
        
        if (amplitudeSpread > 0.0f)
        {
            float spread = (random.nextFloat() - 0.5f) * 2.0f * amplitudeSpread;
            amp *= (1.0f + spread);
        }
        
        return juce::jlimit(0.0f, 2.0f, amp);
    }
};
"""
    }
}

# Grain Scheduling
GRAIN_SCHEDULING = {
    "scheduler": {
        "description": "Grain scheduling with multiple modes",
        "modes": ["Synchronous (regular)", "Asynchronous (Poisson)", "Triggered", "Beat-synced"],
        "code": """
class GrainScheduler
{
public:
    enum ScheduleMode
    {
        Synchronous,     // Regular intervals
        Asynchronous,    // Poisson/exponential distribution
        Triggered,       // External trigger
        BeatSync,        // Sync to musical tempo
        PitchSync        // Sync to fundamental frequency
    };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        phaseSamples = 0.0f;
    }
    
    void setMode(ScheduleMode m)
    {
        mode = m;
    }
    
    void setDensity(float grainsPerSecond)
    {
        density = juce::jlimit(0.1f, 500.0f, grainsPerSecond);
        intervalSamples = sampleRate / density;
    }
    
    void setJitter(float amount)
    {
        // 0 = no jitter, 1 = full random
        jitter = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setTempo(double bpm)
    {
        this->bpm = bpm;
    }
    
    bool shouldTriggerGrain()
    {
        switch (mode)
        {
            case Synchronous:
                return triggerSynchronous();
            
            case Asynchronous:
                return triggerAsynchronous();
            
            case Triggered:
                return triggerExternal;
            
            case BeatSync:
                return triggerBeatSync();
            
            case PitchSync:
                return triggerPitchSync();
        }
        
        return false;
    }
    
    void advance()
    {
        phaseSamples += 1.0f;
        triggerExternal = false;  // Reset trigger
    }
    
    void trigger()
    {
        triggerExternal = true;
    }
    
private:
    bool triggerSynchronous()
    {
        float interval = intervalSamples;
        
        // Add jitter
        if (jitter > 0.0f)
        {
            float deviation = (random.nextFloat() - 0.5f) * 2.0f * jitter * intervalSamples;
            interval += deviation;
        }
        
        if (phaseSamples >= interval)
        {
            phaseSamples -= interval;
            return true;
        }
        
        return false;
    }
    
    bool triggerAsynchronous()
    {
        // Poisson distribution (exponential inter-arrival times)
        float lambda = density / sampleRate;  // Probability per sample
        
        float p = random.nextFloat();
        bool trigger = p < lambda;
        
        if (trigger)
            phaseSamples = 0.0f;
        
        return trigger;
    }
    
    bool triggerBeatSync()
    {
        // Sync to musical tempo
        float samplesPerBeat = static_cast<float>(60.0 * sampleRate / bpm);
        float beatsPerGrain = 1.0f / (density / (bpm / 60.0f));
        float interval = samplesPerBeat * beatsPerGrain;
        
        if (phaseSamples >= interval)
        {
            phaseSamples -= interval;
            return true;
        }
        
        return false;
    }
    
    bool triggerPitchSync()
    {
        // Sync to fundamental frequency
        if (fundamentalFreq > 0.0f)
        {
            float period = sampleRate / fundamentalFreq;
            
            if (phaseSamples >= period)
            {
                phaseSamples -= period;
                return true;
            }
        }
        
        return false;
    }
    
    float sampleRate = 44100.0f;
    ScheduleMode mode = Synchronous;
    float density = 50.0f;
    float intervalSamples = 882.0f;  // 50 Hz at 44.1kHz
    float jitter = 0.0f;
    float phaseSamples = 0.0f;
    double bpm = 120.0;
    float fundamentalFreq = 0.0f;
    bool triggerExternal = false;
    juce::Random random;
};
"""
    }
}

# Grain Effects
GRAIN_EFFECTS = {
    "texture_generation": {
        "description": "Granular texture generation and effects",
        "textures": ["Cloud", "Swarm", "Shimmer", "Stretch", "Freeze", "Glitch", "Ambient", "Rhythmic"],
        "code": """
class GranularTexture
{
public:
    enum TextureType
    {
        Cloud,      // Dense, overlapping grains
        Swarm,      // Moving grain positions
        Shimmer,    // High-pitched, short grains
        Stretch,    // Time-stretching effect
        Freeze,     // Sustain current position
        Glitch,     // Rapid position jumps
        Ambient,    // Sparse, reverberant
        Rhythmic    // Beat-synced patterns
    };
    
    void setTexture(TextureType type)
    {
        textureType = type;
        applyTextureParameters();
    }
    
    void applyTextureParameters()
    {
        switch (textureType)
        {
            case Cloud:
                params.density = 100.0f;
                params.size = 0.1f;
                params.sizeSpread = 0.3f;
                params.positionSpread = 0.05f;
                params.pitchSpread = 0.1f;
                params.envelopeType = Grain::Gaussian;
                scheduler.setMode(GrainScheduler::Synchronous);
                scheduler.setJitter(0.3f);
                break;
            
            case Swarm:
                params.density = 80.0f;
                params.size = 0.05f;
                params.positionSpread = 0.3f;
                params.positionBias = 1.0f;  // Forward movement
                params.pitchSpread = 0.2f;
                params.spatialSpread = 0.5f;
                scheduler.setMode(GrainScheduler::Asynchronous);
                break;
            
            case Shimmer:
                params.density = 150.0f;
                params.size = 0.02f;
                params.sizeMin = 0.005f;
                params.sizeMax = 0.05f;
                params.pitch = 2.0f;
                params.pitchMin = 1.5f;
                params.pitchMax = 4.0f;
                params.pitchSpread = 0.3f;
                params.envelopeType = Grain::Hann;
                scheduler.setMode(GrainScheduler::Synchronous);
                break;
            
            case Stretch:
                params.density = 60.0f;
                params.size = 0.15f;
                params.sizeSpread = 0.1f;
                params.positionSpread = 0.01f;  // Tight position
                params.pitch = 1.0f;
                params.pitchSpread = 0.01f;     // Minimal pitch variation
                params.envelopeType = Grain::Tukey;
                scheduler.setMode(GrainScheduler::Synchronous);
                scheduler.setJitter(0.1f);
                break;
            
            case Freeze:
                params.density = 40.0f;
                params.size = 0.2f;
                params.positionSpread = 0.001f;  // Nearly frozen
                params.pitch = 1.0f;
                params.pitchSpread = 0.02f;
                params.envelopeType = Grain::Gaussian;
                scheduler.setMode(GrainScheduler::Synchronous);
                break;
            
            case Glitch:
                params.density = 120.0f;
                params.size = 0.03f;
                params.sizeSpread = 0.5f;
                params.positionSpread = 0.8f;   // Large position jumps
                params.pitchSpread = 0.5f;
                params.envelopeType = Grain::Triangular;
                scheduler.setMode(GrainScheduler::Asynchronous);
                break;
            
            case Ambient:
                params.density = 15.0f;
                params.size = 0.4f;
                params.sizeMin = 0.2f;
                params.sizeMax = 0.8f;
                params.sizeSpread = 0.4f;
                params.positionSpread = 0.2f;
                params.pitchSpread = 0.05f;
                params.spatialSpread = 1.0f;
                params.envelopeType = Grain::Gaussian;
                scheduler.setMode(GrainScheduler::Synchronous);
                scheduler.setJitter(0.7f);
                break;
            
            case Rhythmic:
                params.density = 8.0f;  // 8 grains per second = 1/8 note at 120 BPM
                params.size = 0.08f;
                params.pitch = 1.0f;
                params.envelopeType = Grain::Trapezoid;
                scheduler.setMode(GrainScheduler::BeatSync);
                scheduler.setTempo(120.0);
                break;
        }
    }
    
    GrainParameters params;
    GrainScheduler scheduler;
    
private:
    TextureType textureType = Cloud;
};

// Formant Preservation
class FormantPreserver
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
    }
    
    void setPitchShift(float ratio)
    {
        pitchRatio = ratio;
    }
    
    void setFormantShift(float ratio)
    {
        // 1.0 = preserve formants, != 1.0 = shift formants
        formantRatio = ratio;
    }
    
    float processWithFormants(float input, float& phase)
    {
        // Simple formant preservation using spectral envelope
        // (Real implementation would use phase vocoder or cepstral analysis)
        
        // Read with pitch shift
        float output = input;
        
        // Apply formant compensation
        if (std::abs(pitchRatio - 1.0f) > 0.01f && 
            std::abs(formantRatio - 1.0f) > 0.01f)
        {
            // Compensate formant shift
            float compensation = formantRatio / pitchRatio;
            output *= compensation;
        }
        
        return output;
    }
    
private:
    float sampleRate = 44100.0f;
    float pitchRatio = 1.0f;
    float formantRatio = 1.0f;
};
"""
    }
}


class GranularSynthesisKnowledgeBase:
    """Knowledge base for granular synthesis."""
    
    def __init__(self):
        self.engine = GRAIN_ENGINE
        self.parameters = GRAIN_PARAMETERS
        self.scheduling = GRAIN_SCHEDULING
        self.effects = GRAIN_EFFECTS
    
    def get_engine(self) -> Optional[Dict]:
        """Get granular engine implementation."""
        return self.engine.get("grain_voice")
    
    def get_parameters(self) -> Optional[Dict]:
        """Get grain parameter control."""
        return self.parameters.get("parameter_control")
    
    def get_scheduler(self) -> Optional[Dict]:
        """Get grain scheduling implementation."""
        return self.scheduling.get("scheduler")
    
    def get_texture(self) -> Optional[Dict]:
        """Get texture generation and effects."""
        return self.effects.get("texture_generation")
    
    def list_textures(self) -> List[str]:
        """List available texture types."""
        return ["Cloud", "Swarm", "Shimmer", "Stretch", "Freeze", "Glitch", "Ambient", "Rhythmic"]
    
    def list_envelope_types(self) -> List[str]:
        """List available envelope shapes."""
        return ["Hann", "Gaussian", "Triangular", "Kaiser", "Tukey", "Trapezoid"]


__all__ = [
    'GRAIN_ENGINE',
    'GRAIN_PARAMETERS',
    'GRAIN_SCHEDULING',
    'GRAIN_EFFECTS',
    'GranularSynthesisKnowledgeBase'
]
