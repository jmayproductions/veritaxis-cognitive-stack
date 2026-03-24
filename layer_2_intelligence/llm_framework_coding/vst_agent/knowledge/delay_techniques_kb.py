"""Delay Techniques Knowledge Base.

Delay effect implementations:
- Basic delays (Simple, ping-pong, multi-tap)
- Modulated delays (Chorus, flanger, phaser)
- Tape delays (Wow/flutter, saturation, vintage)
- Rhythmic delays (BPM-sync, groove, polyrhythmic)

Production-ready delay DSP for JUCE VST.
"""

from typing import Dict, List, Optional

# Basic Delays
BASIC_DELAYS = {
    "delay_line": {
        "description": "Core delay line with fractional interpolation",
        "features": ["Fractional delay", "Linear interpolation", "Circular buffer"],
        "code": """
class SimpleDelayLine
{
public:
    void setMaximumDelayInSamples(int maxDelay)
    {
        buffer.setSize(1, maxDelay);
        buffer.clear();
        writePos = 0;
    }
    
    void setDelaySamples(float delay)
    {
        delaySamples = juce::jlimit(0.0f, (float)buffer.getNumSamples() - 1.0f, delay);
    }
    
    void pushSample(float sample)
    {
        buffer.setSample(0, writePos, sample);
        writePos = (writePos + 1) % buffer.getNumSamples();
    }
    
    float popSample()
    {
        float readPos = (float)writePos - delaySamples;
        while (readPos < 0.0f) readPos += (float)buffer.getNumSamples();
        
        int readPosInt = (int)readPos;
        float frac = readPos - (float)readPosInt;
        
        int nextPos = (readPosInt + 1) % buffer.getNumSamples();
        
        float y0 = buffer.getSample(0, readPosInt);
        float y1 = buffer.getSample(0, nextPos);
        
        return y0 + frac * (y1 - y0);
    }
    
private:
    juce::AudioBuffer<float> buffer;
    int writePos = 0;
    float delaySamples = 0.0f;
};
"""
    },
    
    "ping_pong_delay": {
        "description": "Stereo ping-pong delay with cross-feedback",
        "features": ["Cross-feedback", "Stereo bounce", "Independent timing"],
        "code": """
class PingPongDelay
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        int maxDelay = static_cast<int>(sampleRate * 2.0f);
        leftDelay.setMaximumDelayInSamples(maxDelay);
        rightDelay.setMaximumDelayInSamples(maxDelay);
    }
    
    void setDelayTime(float ms)
    {
        float samples = ms * 0.001f * sampleRate;
        leftDelay.setDelaySamples(samples);
        rightDelay.setDelaySamples(samples);
    }
    
    void setFeedback(float fb)
    {
        feedback = juce::jlimit(0.0f, 0.95f, fb);
    }
    
    void processSample(float inputL, float inputR, float& outputL, float& outputR)
    {
        float delayedL = leftDelay.popSample();
        float delayedR = rightDelay.popSample();
        
        // Cross-feedback for ping-pong
        leftDelay.pushSample(inputL + delayedR * feedback);
        rightDelay.pushSample(inputR + delayedL * feedback);
        
        outputL = inputL + delayedL;
        outputR = inputR + delayedR;
    }
    
private:
    float sampleRate = 44100.0f;
    SimpleDelayLine leftDelay;
    SimpleDelayLine rightDelay;
    float feedback = 0.5f;
};
"""
    },
    
    "multi_tap_delay": {
        "description": "Multi-tap delay with individual tap panning",
        "features": ["Multiple taps", "Pan control", "Independent gains"],
        "code": """
class MultiTapDelay
{
public:
    static constexpr int MAX_TAPS = 8;
    
    struct Tap
    {
        float delayMs;
        float gain;
        float pan; // -1 to 1
    };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        int maxDelay = static_cast<int>(sampleRate * 2.0f);
        delayLine.setMaximumDelayInSamples(maxDelay);
    }
    
    void setTap(int index, float delayMs, float gain, float pan)
    {
        if (index >= 0 && index < MAX_TAPS)
        {
            taps[index].delayMs = delayMs;
            taps[index].gain = gain;
            taps[index].pan = juce::jlimit(-1.0f, 1.0f, pan);
        }
    }
    
    void processSample(float input, float& outputL, float& outputR)
    {
        delayLine.pushSample(input);
        
        outputL = 0.0f;
        outputR = 0.0f;
        
        for (int i = 0; i < MAX_TAPS; ++i)
        {
            if (taps[i].gain > 0.0f)
            {
                float samples = taps[i].delayMs * 0.001f * sampleRate;
                delayLine.setDelaySamples(samples);
                
                float delayed = delayLine.popSample() * taps[i].gain;
                
                // Pan law
                float leftGain = std::cos((taps[i].pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f);
                float rightGain = std::sin((taps[i].pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f);
                
                outputL += delayed * leftGain;
                outputR += delayed * rightGain;
            }
        }
    }
    
private:
    float sampleRate = 44100.0f;
    SimpleDelayLine delayLine;
    Tap taps[MAX_TAPS];
};
"""
    }
}

# Modulated Delays
MODULATED_DELAYS = {
    "chorus": {
        "description": "Chorus effect with multiple voices",
        "features": ["3 voices", "Independent LFOs", "Depth control"],
        "code": """
class ChorusEffect
{
public:
    static constexpr int NUM_VOICES = 3;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        int maxDelay = static_cast<int>(sampleRate * 0.05f);
        for (int i = 0; i < NUM_VOICES; ++i)
        {
            delays[i].setMaximumDelayInSamples(maxDelay);
            lfoPhase[i] = (float)i / (float)NUM_VOICES;
        }
    }
    
    void setRate(float hz)
    {
        lfoRate = juce::jlimit(0.1f, 10.0f, hz);
        lfoIncrement = lfoRate / sampleRate;
    }
    
    void setDepth(float depth)
    {
        this->depth = juce::jlimit(0.0f, 1.0f, depth);
    }
    
    float processSample(float input)
    {
        float output = input;
        
        for (int i = 0; i < NUM_VOICES; ++i)
        {
            // LFO modulation
            float lfo = std::sin(2.0f * juce::MathConstants<float>::pi * lfoPhase[i]);
            float baseDelay = 10.0f + (float)i * 5.0f; // 10-20ms
            float modDelay = baseDelay + lfo * depth * 10.0f;
            
            delays[i].setDelaySamples(modDelay * 0.001f * sampleRate);
            delays[i].pushSample(input);
            
            output += delays[i].popSample();
            
            lfoPhase[i] += lfoIncrement;
            if (lfoPhase[i] >= 1.0f) lfoPhase[i] -= 1.0f;
        }
        
        return output / (float)(NUM_VOICES + 1);
    }
    
private:
    float sampleRate = 44100.0f;
    SimpleDelayLine delays[NUM_VOICES];
    float lfoPhase[NUM_VOICES];
    float lfoRate = 0.5f;
    float lfoIncrement = 0.0f;
    float depth = 0.5f;
};
"""
    },
    
    "flanger": {
        "description": "Flanger effect with resonant feedback",
        "features": ["Short delay", "Feedback", "LFO modulation"],
        "code": """
class FlangerEffect
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        int maxDelay = static_cast<int>(sampleRate * 0.020f); // 20ms max
        delayLine.setMaximumDelayInSamples(maxDelay);
        lfoPhase = 0.0f;
    }
    
    void setRate(float hz)
    {
        lfoRate = juce::jlimit(0.01f, 10.0f, hz);
        lfoIncrement = lfoRate / sampleRate;
    }
    
    void setDepth(float depth)
    {
        this->depth = juce::jlimit(0.0f, 1.0f, depth);
    }
    
    void setFeedback(float fb)
    {
        feedback = juce::jlimit(-0.95f, 0.95f, fb);
    }
    
    float processSample(float input)
    {
        // LFO
        float lfo = std::sin(2.0f * juce::MathConstants<float>::pi * lfoPhase);
        float delayMs = 1.0f + lfo * depth * 10.0f; // 1-11ms
        
        delayLine.setDelaySamples(delayMs * 0.001f * sampleRate);
        
        float delayed = delayLine.popSample();
        delayLine.pushSample(input + delayed * feedback);
        
        lfoPhase += lfoIncrement;
        if (lfoPhase >= 1.0f) lfoPhase -= 1.0f;
        
        return input + delayed;
    }
    
private:
    float sampleRate = 44100.0f;
    SimpleDelayLine delayLine;
    float lfoPhase = 0.0f;
    float lfoRate = 0.5f;
    float lfoIncrement = 0.0f;
    float depth = 0.5f;
    float feedback = 0.7f;
};
"""
    }
}

# Tape Delays
TAPE_DELAYS = {
    "tape_delay": {
        "description": "Vintage tape delay with wow/flutter and saturation",
        "features": ["Wow/flutter", "Tape saturation", "Head modeling"],
        "code": """
class TapeDelay
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        int maxDelay = static_cast<int>(sampleRate * 2.0f);
        delayLine.setMaximumDelayInSamples(maxDelay);
        
        wowPhase = 0.0f;
        flutterPhase = 0.0f;
        
        // Tape head lowpass filter
        headFilter.setCoefficients(juce::IIRCoefficients::makeLowPass(sampleRate, 8000.0f, 0.7f));
    }
    
    void setDelayTime(float ms)
    {
        baseDelayMs = ms;
    }
    
    void setWowFlutter(float amount)
    {
        wowFlutterAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setSaturation(float amount)
    {
        saturation = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setFeedback(float fb)
    {
        feedback = juce::jlimit(0.0f, 0.95f, fb);
    }
    
    float processSample(float input)
    {
        // Wow (slow speed variation)
        float wow = std::sin(2.0f * juce::MathConstants<float>::pi * wowPhase) * wowFlutterAmount * 5.0f;
        wowPhase += 0.5f / sampleRate;
        if (wowPhase >= 1.0f) wowPhase -= 1.0f;
        
        // Flutter (fast speed variation)
        float flutter = std::sin(2.0f * juce::MathConstants<float>::pi * flutterPhase) * wowFlutterAmount * 2.0f;
        flutterPhase += 6.0f / sampleRate;
        if (flutterPhase >= 1.0f) flutterPhase -= 1.0f;
        
        // Modulated delay time
        float modulatedDelay = baseDelayMs + wow + flutter;
        delayLine.setDelaySamples(modulatedDelay * 0.001f * sampleRate);
        
        float delayed = delayLine.popSample();
        
        // Tape head filtering
        delayed = headFilter.processSingleSampleRaw(delayed);
        
        // Tape saturation
        if (saturation > 0.0f)
        {
            float drive = 1.0f + saturation * 3.0f;
            delayed = std::tanh(delayed * drive) / drive;
        }
        
        delayLine.pushSample(input + delayed * feedback);
        
        return delayed;
    }
    
private:
    float sampleRate = 44100.0f;
    SimpleDelayLine delayLine;
    juce::IIRFilter headFilter;
    
    float baseDelayMs = 500.0f;
    float wowFlutterAmount = 0.5f;
    float saturation = 0.3f;
    float feedback = 0.5f;
    
    float wowPhase = 0.0f;
    float flutterPhase = 0.0f;
};
"""
    }
}

# Rhythmic Delays
RHYTHMIC_DELAYS = {
    "bpm_synced_delay": {
        "description": "BPM-synced delay with note divisions",
        "features": ["BPM sync", "Note divisions", "Dotted/triplet"],
        "code": """
class BPMSyncedDelay
{
public:
    enum NoteDivision
    {
        Whole,      // 1/1
        Half,       // 1/2
        Quarter,    // 1/4
        Eighth,     // 1/8
        Sixteenth,  // 1/16
        DottedHalf, // 1/2.
        DottedQuarter, // 1/4.
        DottedEighth,  // 1/8.
        TripletHalf,   // 1/2T
        TripletQuarter, // 1/4T
        TripletEighth   // 1/8T
    };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        int maxDelay = static_cast<int>(sampleRate * 4.0f);
        leftDelay.setMaximumDelayInSamples(maxDelay);
        rightDelay.setMaximumDelayInSamples(maxDelay);
    }
    
    void setBPM(float bpm)
    {
        this->bpm = juce::jlimit(20.0f, 300.0f, bpm);
        updateDelayTime();
    }
    
    void setNoteDivision(NoteDivision division)
    {
        this->division = division;
        updateDelayTime();
    }
    
    void setFeedback(float fb)
    {
        feedback = juce::jlimit(0.0f, 0.95f, fb);
    }
    
    void setPingPong(bool enabled)
    {
        pingPong = enabled;
    }
    
    void processSample(float inputL, float inputR, float& outputL, float& outputR)
    {
        float delayedL = leftDelay.popSample();
        float delayedR = rightDelay.popSample();
        
        if (pingPong)
        {
            leftDelay.pushSample(inputL + delayedR * feedback);
            rightDelay.pushSample(inputR + delayedL * feedback);
        }
        else
        {
            leftDelay.pushSample(inputL + delayedL * feedback);
            rightDelay.pushSample(inputR + delayedR * feedback);
        }
        
        outputL = inputL + delayedL;
        outputR = inputR + delayedR;
    }
    
private:
    void updateDelayTime()
    {
        float beatDuration = 60.0f / bpm; // seconds per beat
        float noteLength = 1.0f;
        
        switch (division)
        {
            case Whole: noteLength = 4.0f; break;
            case Half: noteLength = 2.0f; break;
            case Quarter: noteLength = 1.0f; break;
            case Eighth: noteLength = 0.5f; break;
            case Sixteenth: noteLength = 0.25f; break;
            case DottedHalf: noteLength = 3.0f; break;
            case DottedQuarter: noteLength = 1.5f; break;
            case DottedEighth: noteLength = 0.75f; break;
            case TripletHalf: noteLength = 4.0f / 3.0f; break;
            case TripletQuarter: noteLength = 2.0f / 3.0f; break;
            case TripletEighth: noteLength = 1.0f / 3.0f; break;
        }
        
        float delaySeconds = beatDuration * noteLength;
        float delaySamples = delaySeconds * sampleRate;
        
        leftDelay.setDelaySamples(delaySamples);
        rightDelay.setDelaySamples(delaySamples);
    }
    
    float sampleRate = 44100.0f;
    SimpleDelayLine leftDelay;
    SimpleDelayLine rightDelay;
    
    float bpm = 120.0f;
    NoteDivision division = Quarter;
    float feedback = 0.5f;
    bool pingPong = false;
};
"""
    },
    
    "groove_delay": {
        "description": "Groove delay with swing and shuffle",
        "features": ["Swing timing", "Shuffle", "Humanization"],
        "code": """
class GrooveDelay
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        int maxDelay = static_cast<int>(sampleRate * 2.0f);
        delayLine.setMaximumDelayInSamples(maxDelay);
    }
    
    void setBPM(float bpm)
    {
        this->bpm = juce::jlimit(20.0f, 300.0f, bpm);
        sixteenthNoteSamples = (60.0f / bpm) * 0.25f * sampleRate;
    }
    
    void setSwing(float amount)
    {
        swing = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    float processSample(float input)
    {
        // Apply swing to every other 16th note
        beatCounter += 1.0f;
        
        if (beatCounter >= sixteenthNoteSamples)
        {
            beatCounter = 0.0f;
            isOffBeat = !isOffBeat;
            
            if (isOffBeat)
            {
                // Delay off-beat notes
                float swingDelay = swing * sixteenthNoteSamples * 0.5f;
                currentDelay = sixteenthNoteSamples + swingDelay;
            }
            else
            {
                currentDelay = sixteenthNoteSamples;
            }
        }
        
        delayLine.setDelaySamples(currentDelay);
        delayLine.pushSample(input);
        
        return delayLine.popSample();
    }
    
private:
    float sampleRate = 44100.0f;
    SimpleDelayLine delayLine;
    
    float bpm = 120.0f;
    float swing = 0.5f;
    float sixteenthNoteSamples = 2756.25f;
    float beatCounter = 0.0f;
    float currentDelay = 0.0f;
    bool isOffBeat = false;
};
"""
    }
}


class DelayTechniquesKnowledgeBase:
    """Knowledge base for delay techniques."""
    
    def __init__(self):
        self.basic = BASIC_DELAYS
        self.modulated = MODULATED_DELAYS
        self.tape = TAPE_DELAYS
        self.rhythmic = RHYTHMIC_DELAYS
    
    def get_delay_line(self) -> Optional[Dict]:
        """Get basic delay line."""
        return self.basic.get("delay_line")
    
    def get_ping_pong_delay(self) -> Optional[Dict]:
        """Get ping-pong delay."""
        return self.basic.get("ping_pong_delay")
    
    def get_multi_tap_delay(self) -> Optional[Dict]:
        """Get multi-tap delay."""
        return self.basic.get("multi_tap_delay")
    
    def get_chorus(self) -> Optional[Dict]:
        """Get chorus effect."""
        return self.modulated.get("chorus")
    
    def get_flanger(self) -> Optional[Dict]:
        """Get flanger effect."""
        return self.modulated.get("flanger")
    
    def get_tape_delay(self) -> Optional[Dict]:
        """Get tape delay."""
        return self.tape.get("tape_delay")
    
    def get_bpm_synced_delay(self) -> Optional[Dict]:
        """Get BPM-synced delay."""
        return self.rhythmic.get("bpm_synced_delay")
    
    def get_groove_delay(self) -> Optional[Dict]:
        """Get groove delay."""
        return self.rhythmic.get("groove_delay")
    
    def list_delay_types(self) -> List[str]:
        """List delay types."""
        return ["Simple", "Ping-pong", "Multi-tap", "Chorus", "Flanger", 
                "Tape", "BPM-synced", "Groove"]


__all__ = [
    'BASIC_DELAYS',
    'MODULATED_DELAYS',
    'TAPE_DELAYS',
    'RHYTHMIC_DELAYS',
    'DelayTechniquesKnowledgeBase'
]
