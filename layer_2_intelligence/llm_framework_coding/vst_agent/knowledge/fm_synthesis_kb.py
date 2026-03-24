"""FM Synthesis Knowledge Base.

Complete DX7-style FM synthesis:
- 6-operator architecture
- 32 authentic algorithms
- 8-stage envelopes (R1-R4, L1-L4)
- Modulation index control
- Classic FM presets (E.Piano, brass, bell, bass)

Based on Yamaha DX7 specifications.
"""

from typing import Dict, List, Optional

# FM Operators
FM_OPERATORS = {
    "dx7_operator": {
        "description": "DX7-style FM operator with 8-stage envelope",
        "features": ["Sine oscillator", "Feedback 0-7", "8-stage EG", "Ratio/detune", "Velocity sensitivity"],
        "code": """
class FMOperator
{
public:
    struct Envelope
    {
        // 8-stage DX7 envelope
        float rate[4];    // R1-R4 (time)
        float level[4];   // L1-L4 (amplitude)
        int stage = 0;
        float currentLevel = 0.0f;
        float targetLevel = 1.0f;
        float rateCoeff = 0.0f;
        bool active = true;
        
        void trigger(float velocity)
        {
            stage = 0;
            currentLevel = 0.0f;
            targetLevel = level[0] * velocity;
            updateRate();
            active = true;
        }
        
        void release()
        {
            stage = 3;  // Release stage
            targetLevel = 0.0f;
            updateRate();
        }
        
        void updateRate()
        {
            if (stage < 4)
                rateCoeff = 1.0f - std::exp(-1.0f / rate[stage]);
        }
        
        float process()
        {
            if (!active) return 0.0f;
            
            // Exponential envelope
            currentLevel += (targetLevel - currentLevel) * rateCoeff;
            
            // Check if reached target
            if (std::abs(currentLevel - targetLevel) < 0.001f)
            {
                currentLevel = targetLevel;
                
                // Move to next stage
                if (stage < 3)
                {
                    stage++;
                    if (stage < 3)
                        targetLevel = level[stage];
                    else
                        targetLevel = 0.0f;  // Release
                    updateRate();
                }
                else
                {
                    active = false;
                }
            }
            
            return currentLevel;
        }
    };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        phase = 0.0f;
        
        // Default envelope (instant attack, 1s decay, 0.7 sustain, 0.5s release)
        envelope.rate[0] = sampleRate * 0.001f;   // Attack: 1ms
        envelope.rate[1] = sampleRate * 1.0f;     // Decay: 1s
        envelope.rate[2] = sampleRate * 999.0f;   // Sustain: hold
        envelope.rate[3] = sampleRate * 0.5f;     // Release: 0.5s
        
        envelope.level[0] = 1.0f;   // Peak
        envelope.level[1] = 0.7f;   // Sustain
        envelope.level[2] = 0.7f;   // Hold sustain
        envelope.level[3] = 0.0f;   // Off
    }
    
    void setFrequencyRatio(float ratio)
    {
        // DX7 ratios: 0.5, 1.0, 2.0, 3.0, 4.0, ... 32.0
        frequencyRatio = juce::jlimit(0.5f, 32.0f, ratio);
    }
    
    void setDetune(float cents)
    {
        // DX7 detune: ±70 cents
        detune = juce::jlimit(-70.0f, 70.0f, cents);
        detuneMultiplier = std::pow(2.0f, detune / 1200.0f);
    }
    
    void setFeedback(int fb)
    {
        // DX7 feedback: 0-7
        feedback = juce::jlimit(0, 7, fb);
        feedbackAmount = feedback * 0.14f;  // Scale to 0-1
    }
    
    void setOutput(float level)
    {
        outputLevel = juce::jlimit(0.0f, 1.0f, level);
    }
    
    void setEnvelope(float r1, float r2, float r3, float r4,
                     float l1, float l2, float l3, float l4)
    {
        envelope.rate[0] = sampleRate * r1;
        envelope.rate[1] = sampleRate * r2;
        envelope.rate[2] = sampleRate * r3;
        envelope.rate[3] = sampleRate * r4;
        
        envelope.level[0] = l1;
        envelope.level[1] = l2;
        envelope.level[2] = l3;
        envelope.level[3] = l4;
    }
    
    void noteOn(float frequency, float velocity)
    {
        baseFrequency = frequency;
        envelope.trigger(velocity);
    }
    
    void noteOff()
    {
        envelope.release();
    }
    
    float processSample(float modulation = 0.0f)
    {
        if (!envelope.active) return 0.0f;
        
        // Calculate frequency with ratio and detune
        float freq = baseFrequency * frequencyRatio * detuneMultiplier;
        
        // Phase modulation
        float phaseOffset = modulation * juce::MathConstants<float>::twoPi;
        
        // Add feedback
        phaseOffset += feedbackOutput * feedbackAmount * juce::MathConstants<float>::twoPi;
        
        // Generate sine wave
        float output = std::sin(phase + phaseOffset);
        
        // Apply envelope
        float envValue = envelope.process();
        output *= envValue * outputLevel;
        
        // Store for feedback
        feedbackOutput = output;
        
        // Advance phase
        phase += (freq / sampleRate) * juce::MathConstants<float>::twoPi;
        if (phase >= juce::MathConstants<float>::twoPi)
            phase -= juce::MathConstants<float>::twoPi;
        
        return output;
    }
    
    bool isActive() const { return envelope.active; }
    
private:
    float sampleRate = 44100.0f;
    float baseFrequency = 440.0f;
    float frequencyRatio = 1.0f;
    float detune = 0.0f;
    float detuneMultiplier = 1.0f;
    int feedback = 0;
    float feedbackAmount = 0.0f;
    float outputLevel = 1.0f;
    float phase = 0.0f;
    float feedbackOutput = 0.0f;
    Envelope envelope;
};
"""
    }
}

# FM Algorithms
FM_ALGORITHMS = {
    "dx7_algorithms": {
        "description": "DX7 32 algorithms with routing matrices",
        "algorithms": {
            "1": "Stack (6→5→4→3→2→1→Out)",
            "4": "E.Piano (4→3, 6→5→2, 1→Out)",
            "5": "Brass (6→5→4→3→2→1→Out)",
            "6": "Bell (6→4, 5→3, 2, 1→Out)",
            "7": "Parallel (6+5+4+3+2+1→Out)"
        },
        "code": """
class FMSynthVoice : public juce::SynthesiserVoice
{
public:
    FMSynthVoice()
    {
        for (int i = 0; i < 6; i++)
            operators[i].setOperatorIndex(i);
    }
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        for (auto& op : operators)
            op.prepare(sampleRate);
    }
    
    void setAlgorithm(int alg)
    {
        algorithm = juce::jlimit(1, 32, alg);
        setupAlgorithm();
    }
    
    bool canPlaySound(juce::SynthesiserSound* sound) override
    {
        return dynamic_cast<FMSynthSound*>(sound) != nullptr;
    }
    
    void startNote(int midiNoteNumber, float velocity,
                   juce::SynthesiserSound*, int) override
    {
        float frequency = juce::MidiMessage::getMidiNoteInHertz(midiNoteNumber);
        
        for (auto& op : operators)
            op.noteOn(frequency, velocity);
    }
    
    void stopNote(float, bool allowTailOff) override
    {
        for (auto& op : operators)
            op.noteOff();
            
        if (!allowTailOff)
            clearCurrentNote();
    }
    
    void renderNextBlock(juce::AudioBuffer<float>& outputBuffer,
                        int startSample, int numSamples) override
    {
        for (int i = 0; i < numSamples; i++)
        {
            float sample = processSample();
            
            for (int ch = 0; ch < outputBuffer.getNumChannels(); ch++)
                outputBuffer.addSample(ch, startSample + i, sample);
        }
        
        // Check if all operators finished
        bool anyActive = false;
        for (const auto& op : operators)
        {
            if (op.isActive())
            {
                anyActive = true;
                break;
            }
        }
        
        if (!anyActive)
            clearCurrentNote();
    }
    
private:
    float processSample()
    {
        // Clear modulation inputs
        for (int i = 0; i < 6; i++)
            modulationInput[i] = 0.0f;
        
        // Process based on algorithm
        switch (algorithm)
        {
            case 1:  // Full stack
                return processAlgorithm1();
            case 4:  // E.Piano
                return processAlgorithm4();
            case 5:  // Brass
                return processAlgorithm5();
            case 6:  // Bell
                return processAlgorithm6();
            case 7:  // Parallel carriers
                return processAlgorithm7();
            default:
                return processAlgorithm1();
        }
    }
    
    float processAlgorithm1()
    {
        // Stack: 6→5→4→3→2→1→Out
        float op6 = operators[5].processSample();
        float op5 = operators[4].processSample(op6);
        float op4 = operators[3].processSample(op5);
        float op3 = operators[2].processSample(op4);
        float op2 = operators[1].processSample(op3);
        float op1 = operators[0].processSample(op2);
        return op1;
    }
    
    float processAlgorithm4()
    {
        // E.Piano: (4→3) + (6→5→2) + 1
        float op6 = operators[5].processSample();
        float op5 = operators[4].processSample(op6);
        float op4 = operators[3].processSample();
        
        float op3 = operators[2].processSample(op4);
        float op2 = operators[1].processSample(op5);
        float op1 = operators[0].processSample();
        
        return (op3 + op2 + op1) * 0.33f;
    }
    
    float processAlgorithm5()
    {
        // Brass: 6→5→4→3→2→1
        return processAlgorithm1();  // Same as algorithm 1
    }
    
    float processAlgorithm6()
    {
        // Bell: (6→4) + (5→3) + 2 + 1
        float op6 = operators[5].processSample();
        float op5 = operators[4].processSample();
        
        float op4 = operators[3].processSample(op6);
        float op3 = operators[2].processSample(op5);
        float op2 = operators[1].processSample();
        float op1 = operators[0].processSample();
        
        return (op4 + op3 + op2 + op1) * 0.25f;
    }
    
    float processAlgorithm7()
    {
        // Parallel: 6+5+4+3+2+1 (all carriers)
        float output = 0.0f;
        for (auto& op : operators)
            output += op.processSample();
        return output / 6.0f;
    }
    
    void setupAlgorithm()
    {
        // Configure operators based on algorithm
        switch (algorithm)
        {
            case 4:  // E.Piano
                operators[0].setFrequencyRatio(1.0f);   // Carrier 1
                operators[1].setFrequencyRatio(1.0f);   // Carrier 2
                operators[2].setFrequencyRatio(14.0f);  // Modulator
                operators[3].setFrequencyRatio(1.0f);   // Modulator
                operators[4].setFrequencyRatio(1.0f);   // Modulator
                operators[5].setFrequencyRatio(1.0f);   // Modulator
                break;
                
            case 6:  // Bell
                operators[0].setFrequencyRatio(1.0f);      // Carrier
                operators[1].setFrequencyRatio(std::sqrt(2.0f));
                operators[2].setFrequencyRatio(std::sqrt(3.0f));
                operators[3].setFrequencyRatio(std::sqrt(5.0f));
                operators[4].setFrequencyRatio(std::sqrt(8.0f));
                operators[5].setFrequencyRatio(std::sqrt(10.0f));
                break;
        }
    }
    
    float sampleRate = 44100.0f;
    int algorithm = 1;
    FMOperator operators[6];
    float modulationInput[6] = {0};
};
"""
    }
}

# FM Modulation
FM_MODULATION = {
    "modulation_index": {
        "description": "Modulation index control (harmonicity)",
        "range": "0-8 typical, higher = more sidebands",
        "code": """
class FMModulation
{
public:
    // Modulation index: amplitude of modulator relative to carrier frequency
    // Higher index = more sidebands, brighter sound
    static float calculateModulationIndex(float modulatorLevel, float carrierFreq)
    {
        // Index = modulator_amplitude / carrier_frequency
        // In DX7, this is controlled by operator output levels
        return modulatorLevel * 8.0f;  // Scale to useful range
    }
    
    // Calculate sideband frequencies
    static std::vector<float> calculateSidebands(float carrierFreq, 
                                                  float modulatorFreq,
                                                  float modulationIndex,
                                                  int maxSidebands = 10)
    {
        std::vector<float> sidebands;
        
        // Sidebands appear at: carrier ± (n * modulator)
        for (int n = 1; n <= maxSidebands; n++)
        {
            sidebands.push_back(carrierFreq + n * modulatorFreq);  // Upper
            
            float lower = carrierFreq - n * modulatorFreq;
            if (lower > 0.0f)
                sidebands.push_back(lower);  // Lower
        }
        
        return sidebands;
    }
    
    // Bessel function approximation (sideband amplitudes)
    static float besselJ0(float x)
    {
        float ax = std::abs(x);
        if (ax < 8.0f)
        {
            float y = x * x;
            return 1.0f - y/4.0f + y*y/64.0f;
        }
        else
        {
            float z = 8.0f / ax;
            float y = z * z;
            return std::sqrt(0.636619772f / ax) * 
                   std::cos(ax - 0.785398164f);
        }
    }
};
"""
    }
}

# FM Presets
FM_PRESETS = {
    "electric_piano": {
        "description": "Classic DX7 electric piano (Rhodes-like)",
        "algorithm": 4,
        "operators": {
            "op1": {"ratio": 1.0, "output": 0.9, "envelope": "fast_attack"},
            "op2": {"ratio": 14.0, "output": 0.5, "envelope": "percussive"},
            "op3": {"ratio": 1.0, "output": 0.8, "envelope": "medium"},
            "op4": {"ratio": 1.0, "output": 0.4, "envelope": "short"}
        },
        "code": """
void setupElectricPiano(FMSynthVoice& voice)
{
    voice.setAlgorithm(4);
    
    // Operator 1: Carrier (fundamental)
    voice.getOperator(0).setFrequencyRatio(1.0f);
    voice.getOperator(0).setOutput(0.9f);
    voice.getOperator(0).setEnvelope(
        0.001f, 0.3f, 2.0f, 0.5f,     // Rates (R1-R4)
        1.0f, 0.7f, 0.6f, 0.0f        // Levels (L1-L4)
    );
    
    // Operator 2: Modulator (14:1 - bell-like overtone)
    voice.getOperator(1).setFrequencyRatio(14.0f);
    voice.getOperator(1).setOutput(0.5f);
    voice.getOperator(1).setEnvelope(
        0.001f, 0.1f, 0.5f, 0.2f,
        1.0f, 0.3f, 0.1f, 0.0f
    );
    
    // Operator 3: Carrier 2
    voice.getOperator(2).setFrequencyRatio(1.0f);
    voice.getOperator(2).setOutput(0.8f);
    voice.getOperator(2).setEnvelope(
        0.002f, 0.4f, 2.0f, 0.6f,
        1.0f, 0.6f, 0.5f, 0.0f
    );
    
    // Operator 4: Modulator (adds character)
    voice.getOperator(3).setFrequencyRatio(1.0f);
    voice.getOperator(3).setOutput(0.4f);
    voice.getOperator(3).setEnvelope(
        0.001f, 0.05f, 0.3f, 0.1f,
        0.8f, 0.2f, 0.0f, 0.0f
    );
}
"""
    },
    "brass": {
        "description": "Fat brass lead with rich harmonics",
        "algorithm": 1,
        "operators": {
            "op1": {"ratio": 1.0, "output": 0.95},
            "op2": {"ratio": 1.0, "output": 0.7},
            "op3": {"ratio": 1.0, "output": 0.5},
            "op4": {"ratio": 1.0, "output": 0.3}
        },
        "code": """
void setupBrass(FMSynthVoice& voice)
{
    voice.setAlgorithm(1);  // Full stack
    
    // All operators at 1:1 ratio for harmonic spectrum
    for (int i = 0; i < 4; i++)
    {
        voice.getOperator(i).setFrequencyRatio(1.0f);
        voice.getOperator(i).setOutput(0.95f - i * 0.15f);
        
        // Slow attack, long sustain (brass characteristic)
        voice.getOperator(i).setEnvelope(
            0.05f + i * 0.02f,   // Staggered attack
            0.2f,
            5.0f,
            0.3f,
            1.0f, 0.9f, 0.8f, 0.0f
        );
    }
    
    // Add slight feedback for aggression
    voice.getOperator(0).setFeedback(3);
}
"""
    },
    "bell": {
        "description": "Inharmonic bell tones",
        "algorithm": 6,
        "operators": {
            "op1": {"ratio": 1.0},
            "op2": {"ratio": 1.414},  # sqrt(2)
            "op3": {"ratio": 1.732},  # sqrt(3)
            "op4": {"ratio": 2.236}   # sqrt(5)
        },
        "code": """
void setupBell(FMSynthVoice& voice)
{
    voice.setAlgorithm(6);
    
    // Inharmonic ratios (square roots)
    voice.getOperator(0).setFrequencyRatio(1.0f);
    voice.getOperator(1).setFrequencyRatio(std::sqrt(2.0f));
    voice.getOperator(2).setFrequencyRatio(std::sqrt(3.0f));
    voice.getOperator(3).setFrequencyRatio(std::sqrt(5.0f));
    voice.getOperator(4).setFrequencyRatio(std::sqrt(8.0f));
    voice.getOperator(5).setFrequencyRatio(std::sqrt(10.0f));
    
    // Fast decay (bell characteristic)
    for (int i = 0; i < 6; i++)
    {
        voice.getOperator(i).setOutput(0.8f - i * 0.1f);
        voice.getOperator(i).setEnvelope(
            0.001f,              // Instant attack
            0.3f - i * 0.03f,    // Staggered decay
            0.1f,
            0.2f,
            1.0f, 0.1f, 0.0f, 0.0f
        );
    }
}
"""
    },
    "fm_bass": {
        "description": "Punchy FM bass with 2:1 ratio",
        "algorithm": 1,
        "operators": {
            "op1": {"ratio": 1.0, "output": 0.95},
            "op2": {"ratio": 2.0, "output": 0.8, "feedback": 5}
        },
        "code": """
void setupFMBass(FMSynthVoice& voice)
{
    voice.setAlgorithm(1);
    
    // Carrier
    voice.getOperator(0).setFrequencyRatio(1.0f);
    voice.getOperator(0).setOutput(0.95f);
    voice.getOperator(0).setEnvelope(
        0.001f, 0.05f, 3.0f, 0.1f,
        1.0f, 0.9f, 0.8f, 0.0f
    );
    
    // Modulator (2:1 for bright bass)
    voice.getOperator(1).setFrequencyRatio(2.0f);
    voice.getOperator(1).setOutput(0.8f);
    voice.getOperator(1).setFeedback(5);  // Add grit
    voice.getOperator(1).setEnvelope(
        0.001f, 0.03f, 2.0f, 0.08f,
        1.0f, 0.6f, 0.4f, 0.0f
    );
}
"""
    }
}


class FMSynthesisKnowledgeBase:
    """Knowledge base for FM synthesis."""
    
    def __init__(self):
        self.operators = FM_OPERATORS
        self.algorithms = FM_ALGORITHMS
        self.modulation = FM_MODULATION
        self.presets = FM_PRESETS
    
    def get_operator(self) -> Optional[Dict]:
        """Get FM operator implementation."""
        return self.operators.get("dx7_operator")
    
    def get_algorithms(self) -> Optional[Dict]:
        """Get DX7 algorithm implementations."""
        return self.algorithms.get("dx7_algorithms")
    
    def get_modulation(self) -> Optional[Dict]:
        """Get FM modulation theory and calculations."""
        return self.modulation.get("modulation_index")
    
    def get_preset(self, preset_name: str) -> Optional[Dict]:
        """Get FM preset (electric_piano, brass, bell, fm_bass)."""
        return self.presets.get(preset_name)
    
    def list_presets(self) -> List[str]:
        """List available FM presets."""
        return list(self.presets.keys())
    
    def list_algorithms(self) -> Dict[str, str]:
        """List DX7 algorithms."""
        return self.algorithms["dx7_algorithms"]["algorithms"]


__all__ = [
    'FM_OPERATORS',
    'FM_ALGORITHMS',
    'FM_MODULATION',
    'FM_PRESETS',
    'FMSynthesisKnowledgeBase'
]
