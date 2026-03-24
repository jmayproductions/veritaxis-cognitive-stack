"""Genre Production Knowledge Base.

Genre-specific production techniques:
- Trap production (808 bass, hi-hat rolls, vocal chops)
- Dubstep production (Wobble bass, half-time, buildups)
- House production (Four-on-floor, sidechain, classic chords)
- Techno production (Rolling hi-hats, acid bass, industrial)

Production-ready genre-specific implementations.
"""

from typing import Dict, List, Optional

# Trap Production
TRAP_PRODUCTION = {
    "trap_elements": {
        "description": "Trap production elements and patterns",
        "features": ["808 bass", "Hi-hat rolls", "Snare fills", "Vocal chops"],
        "code": """
class Trap808Bass
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        oscillator.prepare({sampleRate, 512, 1});
        filter.prepare({sampleRate, 512, 1});
    }
    
    void trigger(float note, float velocity, bool slide = false)
    {
        targetFreq = juce::MidiMessage::getMidiNoteInHertz(static_cast<int>(note));
        
        if (slide)
        {
            // Slide from current to target frequency
            slideActive = true;
            slideStep = (targetFreq - currentFreq) / (sampleRate * 0.1f); // 100ms slide
        }
        else
        {
            currentFreq = targetFreq;
            slideActive = false;
        }
        
        // Pitch envelope (quick drop)
        pitchEnvelope = 1.0f;
        pitchEnvelopeDecay = 0.995f;
        
        // Amplitude envelope
        ampEnvelope = velocity;
        ampDecay = 0.9995f;
    }
    
    float process()
    {
        // Apply pitch slide
        if (slideActive)
        {
            currentFreq += slideStep;
            if (std::abs(currentFreq - targetFreq) < 1.0f)
            {
                currentFreq = targetFreq;
                slideActive = false;
            }
        }
        
        // Pitch envelope modulation
        float pitchMod = 1.0f + (pitchEnvelope - 1.0f) * 0.5f; // ±50%
        float freq = currentFreq * pitchMod;
        
        oscillator.setFrequency(freq);
        float sample = oscillator.processSample(0.0f);
        
        // Apply amp envelope
        sample *= ampEnvelope;
        
        // Update envelopes
        pitchEnvelope *= pitchEnvelopeDecay;
        ampEnvelope *= ampDecay;
        
        return sample;
    }
    
private:
    juce::dsp::Oscillator<float> oscillator{[](float x) { return std::sin(x); }};
    juce::dsp::IIR::Filter<float> filter;
    double sampleRate = 44100.0;
    float currentFreq = 50.0f;
    float targetFreq = 50.0f;
    bool slideActive = false;
    float slideStep = 0.0f;
    float pitchEnvelope = 1.0f;
    float pitchEnvelopeDecay = 0.995f;
    float ampEnvelope = 1.0f;
    float ampDecay = 0.9995f;
};

class TrapHiHatRoll
{
public:
    enum Pattern { Sixteenths, Triplets, ThirtySeconds, Accelerating };
    
    void trigger(Pattern pattern, float duration)
    {
        currentPattern = pattern;
        rollDuration = duration;
        rollPosition = 0.0f;
        active = true;
    }
    
    bool processRoll(double sampleRate, float& velocity)
    {
        if (!active)
            return false;
        
        float sampleTime = 1.0f / static_cast<float>(sampleRate);
        rollPosition += sampleTime;
        
        if (rollPosition >= rollDuration)
        {
            active = false;
            return false;
        }
        
        // Calculate note timing based on pattern
        float noteInterval = 0.0f;
        
        switch (currentPattern)
        {
            case Sixteenths:
                noteInterval = 60.0f / (tempo * 4.0f); // 16th notes
                break;
            case Triplets:
                noteInterval = 60.0f / (tempo * 6.0f); // 16th triplets
                break;
            case ThirtySeconds:
                noteInterval = 60.0f / (tempo * 8.0f); // 32nd notes
                break;
            case Accelerating:
                // Accelerate over duration
                float progress = rollPosition / rollDuration;
                noteInterval = 60.0f / (tempo * 4.0f * (1.0f + progress * 3.0f));
                break;
        }
        
        // Check if we should trigger a note
        int currentNote = static_cast<int>(rollPosition / noteInterval);
        if (currentNote > lastNoteTriggered)
        {
            lastNoteTriggered = currentNote;
            velocity = 0.7f + (currentNote % 4 == 0 ? 0.3f : 0.0f); // Accent every 4th
            return true;
        }
        
        return false;
    }
    
private:
    Pattern currentPattern = Sixteenths;
    float rollDuration = 1.0f;
    float rollPosition = 0.0f;
    bool active = false;
    int lastNoteTriggered = -1;
    float tempo = 140.0f;
};

class TrapSnareLayer
{
public:
    void prepare(double sampleRate)
    {
        for (auto& osc : oscillators)
            osc.prepare({sampleRate, 512, 1});
        
        noise.prepare({sampleRate, 512, 1});
    }
    
    void trigger()
    {
        // Layered snare: tonal component + noise
        oscillators[0].setFrequency(200.0f); // Body
        oscillators[1].setFrequency(350.0f); // Overtone
        
        envelope = 1.0f;
        pitchEnv = 1.0f;
    }
    
    float process()
    {
        // Tonal components with pitch envelope
        float tonal = 0.0f;
        for (int i = 0; i < 2; ++i)
        {
            oscillators[i].setFrequency(oscillators[i].getFrequency() * pitchEnv);
            tonal += oscillators[i].processSample(0.0f) * 0.3f;
        }
        
        // Noise component
        float noiseSample = (random.nextFloat() * 2.0f - 1.0f) * 0.7f;
        
        // Mix and apply envelope
        float output = (tonal + noiseSample) * envelope;
        
        // Update envelopes
        envelope *= 0.95f;
        pitchEnv *= 0.98f;
        
        return output;
    }
    
private:
    std::array<juce::dsp::Oscillator<float>, 2> oscillators{
        juce::dsp::Oscillator<float>{[](float x) { return std::sin(x); }},
        juce::dsp::Oscillator<float>{[](float x) { return std::sin(x); }}
    };
    juce::dsp::Oscillator<float> noise{[](float) { return 0.0f; }};
    juce::Random random;
    float envelope = 0.0f;
    float pitchEnv = 1.0f;
};

class TrapVocalChop
{
public:
    void loadSample(const juce::AudioBuffer<float>& sample)
    {
        vocalSample = sample;
    }
    
    void triggerChop(int chopIndex, float length, bool stutter = false)
    {
        int chopSize = vocalSample.getNumSamples() / 16; // 16 chops
        chopStart = chopIndex * chopSize;
        chopLength = static_cast<int>(length * chopSize);
        chopPosition = 0;
        stutterActive = stutter;
        
        if (stutterActive)
            stutterInterval = chopLength / 4;
    }
    
    float process()
    {
        if (chopPosition >= chopLength)
            return 0.0f;
        
        int samplePos = chopStart + (chopPosition % chopLength);
        
        if (stutterActive && (chopPosition % stutterInterval) < stutterInterval / 2)
            return 0.0f; // Stutter effect
        
        float sample = vocalSample.getSample(0, samplePos);
        chopPosition++;
        
        return sample;
    }
    
private:
    juce::AudioBuffer<float> vocalSample;
    int chopStart = 0;
    int chopLength = 0;
    int chopPosition = 0;
    bool stutterActive = false;
    int stutterInterval = 0;
};
"""
    }
}

# Dubstep Production
DUBSTEP_PRODUCTION = {
    "dubstep_elements": {
        "description": "Dubstep production elements",
        "features": ["Wobble bass", "LFO modulation", "Half-time drums", "Buildups"],
        "code": """
class DubstepWobbleBass
{
public:
    void prepare(double sampleRate)
    {
        oscillator.prepare({sampleRate, 512, 1});
        filter.prepare({sampleRate, 512, 1});
        lfo.prepare({sampleRate, 512, 1});
    }
    
    void setWobbleRate(float hz)
    {
        lfo.setFrequency(hz);
    }
    
    void setWobbleShape(int shape)
    {
        // 0=sine, 1=square, 2=saw, 3=formant
        wobbleShape = shape;
    }
    
    float process(float note)
    {
        float freq = juce::MidiMessage::getMidiNoteInHertz(static_cast<int>(note));
        
        // Multiple oscillators for richness
        oscillator.setFrequency(freq);
        float osc1 = oscillator.processSample(0.0f);
        
        oscillator.setFrequency(freq * 1.005f); // Slight detune
        float osc2 = oscillator.processSample(0.0f);
        
        float mixed = (osc1 + osc2) * 0.5f;
        
        // LFO modulates filter cutoff
        float lfoValue = lfo.processSample(0.0f);
        
        if (wobbleShape == 3) // Formant wobble
            lfoValue = applyFormantCurve(lfoValue);
        
        float cutoff = 200.0f + lfoValue * 4000.0f;
        
        filter.coefficients = juce::dsp::IIR::Coefficients<float>::makeLowPass(
            44100.0, cutoff, 5.0); // High resonance
        
        return filter.processSample(mixed);
    }
    
private:
    float applyFormantCurve(float lfo)
    {
        // Vowel-like formant movement
        float abs = std::abs(lfo);
        return lfo * (1.0f + abs * 2.0f); // Emphasize peaks
    }
    
    juce::dsp::Oscillator<float> oscillator{[](float x) { 
        return std::sin(x) + 0.3f * std::sin(2.0f * x); // Add harmonic
    }};
    juce::dsp::IIR::Filter<float> filter;
    juce::dsp::Oscillator<float> lfo{[](float x) { return std::sin(x); }};
    int wobbleShape = 0;
};

class DubstepHalfTime
{
public:
    void processHalfTime(juce::AudioBuffer<float>& buffer, bool halfTimeActive)
    {
        if (!halfTimeActive)
            return;
        
        // Time-stretch drums to half speed
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = buffer.getNumSamples() - 1; i >= 0; --i)
            {
                int sourceIndex = i / 2;
                if (sourceIndex < buffer.getNumSamples())
                    data[i] = data[sourceIndex];
                else
                    data[i] = 0.0f;
            }
        }
    }
    
    void addSnareReverb(juce::AudioBuffer<float>& buffer, int snarePosition)
    {
        // Huge reverb tail on snare (signature dubstep sound)
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            float snareSample = data[snarePosition];
            
            // Add reverb tail
            for (int i = snarePosition; i < buffer.getNumSamples(); ++i)
            {
                float decay = std::exp(-(i - snarePosition) * 0.001f);
                data[i] += snareSample * decay * 0.5f;
            }
        }
    }
};

class DubstepBuildup
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        whiteNoise.prepare({sampleRate, 512, 1});
        highpass.prepare({sampleRate, 512, 1});
    }
    
    float processRiser(float position)
    {
        // position 0.0 to 1.0 (start to drop)
        
        // Rising white noise with highpass sweep
        float noise = (random.nextFloat() * 2.0f - 1.0f);
        
        float cutoff = 200.0f + position * 10000.0f;
        highpass.coefficients = juce::dsp::IIR::Coefficients<float>::makeHighPass(
            sampleRate, cutoff, 0.707);
        
        float filtered = highpass.processSample(noise);
        
        // Increase volume toward drop
        float gain = position * position; // Exponential rise
        
        return filtered * gain;
    }
    
    float processDrop()
    {
        // Massive impact sound
        if (dropSamples == 0)
        {
            dropEnvelope = 1.0f;
            dropSamples = static_cast<int>(sampleRate * 0.1); // 100ms impact
        }
        
        // Sub bass hit
        float freq = 50.0f + dropEnvelope * 200.0f; // Pitch sweep down
        float sample = std::sin(dropPhase);
        dropPhase += freq * 2.0f * juce::MathConstants<float>::pi / sampleRate;
        
        // Apply envelope
        sample *= dropEnvelope;
        dropEnvelope *= 0.95f;
        dropSamples--;
        
        return sample;
    }
    
private:
    double sampleRate = 44100.0;
    juce::dsp::Oscillator<float> whiteNoise;
    juce::dsp::IIR::Filter<float> highpass;
    juce::Random random;
    float dropEnvelope = 0.0f;
    float dropPhase = 0.0f;
    int dropSamples = 0;
};
"""
    }
}

# House Production
HOUSE_PRODUCTION = {
    "house_elements": {
        "description": "House music production elements",
        "features": ["Four-on-floor", "Sidechain", "Classic chords", "Groove"],
        "code": """
class FourOnFloorKick
{
public:
    void prepare(double sampleRate)
    {
        oscillator.prepare({sampleRate, 512, 1});
    }
    
    void trigger()
    {
        pitchEnvelope = 1.0f;
        ampEnvelope = 1.0f;
    }
    
    float process()
    {
        // Pitch envelope (quick drop from ~200Hz to ~50Hz)
        float freq = 50.0f + pitchEnvelope * 150.0f;
        oscillator.setFrequency(freq);
        
        float sample = oscillator.processSample(0.0f);
        sample *= ampEnvelope;
        
        // Fast decay
        pitchEnvelope *= 0.92f;
        ampEnvelope *= 0.94f;
        
        return sample;
    }
    
private:
    juce::dsp::Oscillator<float> oscillator{[](float x) { return std::sin(x); }};
    float pitchEnvelope = 0.0f;
    float ampEnvelope = 0.0f;
};

class SidechainPump
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
    }
    
    void triggerPump(float tempo)
    {
        // Reset pump envelope on kick
        pumpEnvelope = 0.0f;
        pumpTarget = 1.0f;
        
        // Calculate release time based on tempo
        float beatLength = 60.0f / tempo;
        pumpRelease = std::pow(0.001f, 1.0f / (sampleRate * beatLength * 0.5f));
    }
    
    float getPumpGain()
    {
        // Smooth envelope
        pumpEnvelope += (pumpTarget - pumpEnvelope) * 0.01f;
        
        // Release
        if (pumpEnvelope > 0.01f)
            pumpTarget *= pumpRelease;
        
        return pumpEnvelope;
    }
    
    void processSidechain(juce::AudioBuffer<float>& buffer)
    {
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float gain = getPumpGain();
                data[i] *= gain;
            }
        }
    }
    
private:
    double sampleRate = 44100.0;
    float pumpEnvelope = 1.0f;
    float pumpTarget = 1.0f;
    float pumpRelease = 0.999f;
};

class ClassicHouseChords
{
public:
    struct Chord
    {
        std::vector<int> notes;
        juce::String name;
    };
    
    Chord getMajor7(int root)
    {
        return {{root, root + 4, root + 7, root + 11}, "Maj7"};
    }
    
    Chord getMinor7(int root)
    {
        return {{root, root + 3, root + 7, root + 10}, "Min7"};
    }
    
    Chord getDominant7(int root)
    {
        return {{root, root + 4, root + 7, root + 10}, "Dom7"};
    }
    
    Chord getMinor9(int root)
    {
        return {{root, root + 3, root + 7, root + 10, root + 14}, "Min9"};
    }
    
    // Classic house progression: Dm7 - G7 - Cmaj7 - Fmaj7
    std::vector<Chord> getClassicProgression(int key = 60) // C
    {
        return {
            getMinor7(key + 2),  // Dm7
            getDominant7(key + 7), // G7
            getMajor7(key),      // Cmaj7
            getMajor7(key + 5)   // Fmaj7
        };
    }
};

class HouseGroove
{
public:
    void prepare(double sampleRate, float tempo)
    {
        this->sampleRate = sampleRate;
        this->tempo = tempo;
        samplesPerBeat = static_cast<int>(sampleRate * 60.0 / tempo);
    }
    
    void processGroove(juce::MidiBuffer& midi)
    {
        // Add shuffle/swing to hi-hats
        for (auto metadata : midi)
        {
            auto message = metadata.getMessage();
            
            if (message.isNoteOn())
            {
                int position = metadata.samplePosition;
                int beatPosition = position % samplesPerBeat;
                
                // Check if it's an off-beat (hi-hat)
                bool isOffBeat = (beatPosition > samplesPerBeat / 4) && 
                                (beatPosition < samplesPerBeat / 2);
                
                if (isOffBeat)
                {
                    // Delay off-beats slightly for shuffle
                    int shuffleOffset = static_cast<int>(samplesPerBeat * 0.08f);
                    message.setTimeStamp(metadata.samplePosition + shuffleOffset);
                }
            }
        }
    }
    
private:
    double sampleRate = 44100.0;
    float tempo = 128.0f;
    int samplesPerBeat = 0;
};
"""
    }
}

# Techno Production
TECHNO_PRODUCTION = {
    "techno_elements": {
        "description": "Techno production elements",
        "features": ["Rolling hi-hats", "Acid bass", "Industrial", "Minimal"],
        "code": """
class TechnoRollingHiHats
{
public:
    void prepare(double sampleRate, float tempo)
    {
        this->sampleRate = sampleRate;
        this->tempo = tempo;
    }
    
    void generateRoll(juce::MidiBuffer& midi, int startSample, int numBeats)
    {
        float samplesPerSixteenth = (sampleRate * 60.0f / tempo) / 4.0f;
        
        for (int i = 0; i < numBeats * 16; ++i)
        {
            int samplePos = startSample + static_cast<int>(i * samplesPerSixteenth);
            
            // Velocity variation
            float velocity = 0.6f + (i % 4 == 0 ? 0.3f : 0.0f); // Accent every 4th
            
            // Add micro-timing variations for groove
            int timing = samplePos + random.nextInt(static_cast<int>(samplesPerSixteenth * 0.05f));
            
            midi.addEvent(juce::MidiMessage::noteOn(1, 42, velocity), timing);
            midi.addEvent(juce::MidiMessage::noteOff(1, 42), timing + 100);
        }
    }
    
private:
    double sampleRate = 44100.0;
    float tempo = 130.0f;
    juce::Random random;
};

class AcidBass303
{
public:
    void prepare(double sampleRate)
    {
        oscillator.prepare({sampleRate, 512, 1});
        filter.prepare({sampleRate, 512, 1});
        envMod.prepare({sampleRate, 512, 1});
    }
    
    void trigger(int note, bool accent, bool slide)
    {
        targetNote = note;
        accentAmount = accent ? 1.0f : 0.5f;
        
        if (slide)
        {
            slideActive = true;
        }
        else
        {
            currentNote = note;
            slideActive = false;
        }
        
        envelope = accentAmount;
    }
    
    float process()
    {
        // Note slide
        if (slideActive)
        {
            currentNote += (targetNote - currentNote) * 0.01f;
            if (std::abs(currentNote - targetNote) < 0.1f)
            {
                currentNote = targetNote;
                slideActive = false;
            }
        }
        
        float freq = juce::MidiMessage::getMidiNoteInHertz(static_cast<int>(currentNote));
        
        // Sawtooth oscillator
        oscillator.setFrequency(freq);
        float sample = oscillator.processSample(0.0f);
        
        // Envelope modulates filter
        float cutoff = 200.0f + envelope * resonance * 5000.0f;
        filter.coefficients = juce::dsp::IIR::Coefficients<float>::makeLowPass(
            44100.0, cutoff, resonance);
        
        sample = filter.processSample(sample);
        
        // Decay envelope
        envelope *= 0.999f;
        
        return sample * accentAmount;
    }
    
    void setResonance(float res)
    {
        resonance = juce::jlimit(0.1f, 20.0f, res);
    }
    
private:
    juce::dsp::Oscillator<float> oscillator{[](float x) { 
        return 2.0f * (x / juce::MathConstants<float>::twoPi) - 1.0f; // Sawtooth
    }};
    juce::dsp::IIR::Filter<float> filter;
    juce::dsp::Oscillator<float> envMod{[](float x) { return std::sin(x); }};
    float currentNote = 36.0f;
    float targetNote = 36.0f;
    bool slideActive = false;
    float envelope = 0.0f;
    float accentAmount = 1.0f;
    float resonance = 10.0f;
};

class IndustrialPercussion
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
    }
    
    float processMetallic()
    {
        // Metallic percussion using filtered noise
        float noise = (random.nextFloat() * 2.0f - 1.0f);
        
        // Multiple resonant bandpass filters
        float output = 0.0f;
        std::vector<float> freqs = {800.0f, 1600.0f, 3200.0f, 6400.0f};
        
        for (float freq : freqs)
        {
            float resonant = applyBandpass(noise, freq, 50.0f);
            output += resonant * 0.25f;
        }
        
        return output * metalEnvelope;
    }
    
    void triggerMetalHit()
    {
        metalEnvelope = 1.0f;
    }
    
    void updateEnvelope()
    {
        metalEnvelope *= 0.97f; // Fast decay
    }
    
private:
    float applyBandpass(float input, float freq, float q)
    {
        // Simplified bandpass for demonstration
        return input * std::sin(freq * phase);
    }
    
    double sampleRate = 44100.0;
    juce::Random random;
    float metalEnvelope = 0.0f;
    float phase = 0.0f;
};

class MinimalTechnoPattern
{
public:
    void generatePattern(juce::MidiBuffer& midi, int barLength, float tempo)
    {
        // Minimal techno: sparse, repetitive, micro-variations
        float samplesPerBeat = (44100.0f * 60.0f / tempo);
        
        // Kick on every beat
        for (int beat = 0; beat < 4; ++beat)
        {
            int pos = static_cast<int>(beat * samplesPerBeat);
            midi.addEvent(juce::MidiMessage::noteOn(1, 36, 0.9f), pos);
        }
        
        // Hi-hat every other 8th
        for (int eighth = 0; eighth < 8; eighth += 2)
        {
            int pos = static_cast<int>(eighth * samplesPerBeat / 2.0f);
            float vel = 0.5f + (random.nextFloat() * 0.2f); // Slight variation
            midi.addEvent(juce::MidiMessage::noteOn(1, 42, vel), pos);
        }
        
        // Random percussion hits (1 in 8 chance per 16th)
        for (int sixteenth = 0; sixteenth < 16; ++sixteenth)
        {
            if (random.nextFloat() < 0.125f)
            {
                int pos = static_cast<int>(sixteenth * samplesPerBeat / 4.0f);
                midi.addEvent(juce::MidiMessage::noteOn(1, 37, 0.6f), pos);
            }
        }
    }
    
private:
    juce::Random random;
};
"""
    }
}


class GenreProductionKnowledgeBase:
    """Knowledge base for genre-specific production."""
    
    def __init__(self):
        self.trap = TRAP_PRODUCTION
        self.dubstep = DUBSTEP_PRODUCTION
        self.house = HOUSE_PRODUCTION
        self.techno = TECHNO_PRODUCTION
    
    def get_trap_elements(self) -> Optional[Dict]:
        """Get trap production elements."""
        return self.trap.get("trap_elements")
    
    def get_dubstep_elements(self) -> Optional[Dict]:
        """Get dubstep production elements."""
        return self.dubstep.get("dubstep_elements")
    
    def get_house_elements(self) -> Optional[Dict]:
        """Get house production elements."""
        return self.house.get("house_elements")
    
    def get_techno_elements(self) -> Optional[Dict]:
        """Get techno production elements."""
        return self.techno.get("techno_elements")
    
    def list_genres(self) -> List[str]:
        """List supported genres."""
        return ["Trap", "Dubstep", "House", "Techno"]
    
    def list_techniques(self, genre: str) -> List[str]:
        """List techniques for genre."""
        techniques = {
            "Trap": ["808 bass", "Hi-hat rolls", "Snare layers", "Vocal chops"],
            "Dubstep": ["Wobble bass", "LFO modulation", "Half-time", "Buildups"],
            "House": ["Four-on-floor", "Sidechain pump", "Classic chords", "Groove"],
            "Techno": ["Rolling hi-hats", "Acid bass", "Industrial", "Minimal patterns"]
        }
        return techniques.get(genre, [])


__all__ = [
    'TRAP_PRODUCTION',
    'DUBSTEP_PRODUCTION',
    'HOUSE_PRODUCTION',
    'TECHNO_PRODUCTION',
    'GenreProductionKnowledgeBase'
]
