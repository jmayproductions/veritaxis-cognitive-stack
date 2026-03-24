"""Enhanced DSP pattern library."""

DSP_LIBRARY = {
    "gain_stage": {
        "description": "Simple gain/volume control with smoothing",
        "parameters": ["gain"],
        "complexity": "trivial",
        "code": """
class GainStage
{
public:
    void prepare(double sampleRate)
    {
        gainSmoothed.reset(sampleRate, 0.05); // 50ms ramp
    }
    
    void setGain(float newGain)
    {
        gainSmoothed.setTargetValue(newGain);
    }
    
    float processSample(float input)
    {
        return input * gainSmoothed.getNextValue();
    }
    
private:
    juce::LinearSmoothedValue<float> gainSmoothed;
};
""",
    },
    "biquad_filter": {
        "description": "Second-order IIR filter (lowpass, highpass, bandpass, notch, peak)",
        "parameters": ["frequency", "q", "gain"],
        "complexity": "moderate",
        "code": """
class BiquadFilter
{
public:
    enum FilterType { Lowpass, Highpass, Bandpass, Notch, Peak };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        reset();
    }
    
    void setCoefficients(FilterType type, float freq, float Q, float gain = 1.0f)
    {
        const float w0 = juce::MathConstants<float>::twoPi * freq / sampleRate;
        const float cosw0 = std::cos(w0);
        const float sinw0 = std::sin(w0);
        const float alpha = sinw0 / (2.0f * Q);
        const float A = std::sqrt(gain);
        
        float b0, b1, b2, a0, a1, a2;
        
        switch (type)
        {
            case Lowpass:
                b0 = (1.0f - cosw0) / 2.0f;
                b1 = 1.0f - cosw0;
                b2 = (1.0f - cosw0) / 2.0f;
                a0 = 1.0f + alpha;
                a1 = -2.0f * cosw0;
                a2 = 1.0f - alpha;
                break;
                
            case Highpass:
                b0 = (1.0f + cosw0) / 2.0f;
                b1 = -(1.0f + cosw0);
                b2 = (1.0f + cosw0) / 2.0f;
                a0 = 1.0f + alpha;
                a1 = -2.0f * cosw0;
                a2 = 1.0f - alpha;
                break;
                
            case Peak:
                b0 = 1.0f + alpha * A;
                b1 = -2.0f * cosw0;
                b2 = 1.0f - alpha * A;
                a0 = 1.0f + alpha / A;
                a1 = -2.0f * cosw0;
                a2 = 1.0f - alpha / A;
                break;
                
            default:
                b0 = 1.0f; b1 = 0.0f; b2 = 0.0f;
                a0 = 1.0f; a1 = 0.0f; a2 = 0.0f;
        }
        
        // Normalize
        this->b0 = b0 / a0;
        this->b1 = b1 / a0;
        this->b2 = b2 / a0;
        this->a1 = a1 / a0;
        this->a2 = a2 / a0;
    }
    
    float processSample(float input)
    {
        const float output = b0 * input + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2;
        
        x2 = x1;
        x1 = input;
        y2 = y1;
        y1 = output;
        
        return output;
    }
    
    void reset()
    {
        x1 = x2 = y1 = y2 = 0.0f;
    }
    
private:
    double sampleRate = 44100.0;
    float b0 = 1.0f, b1 = 0.0f, b2 = 0.0f;
    float a1 = 0.0f, a2 = 0.0f;
    float x1 = 0.0f, x2 = 0.0f;
    float y1 = 0.0f, y2 = 0.0f;
};
""",
    },
    "compressor": {
        "description": "Dynamic range compressor with RMS detection",
        "parameters": ["threshold", "ratio", "attack", "release", "makeup_gain"],
        "complexity": "advanced",
        "code": """
class Compressor
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        envelopeFilter.prepare(sampleRate);
        reset();
    }
    
    void setParameters(float thresholdDb, float ratio, float attackMs, float releaseMs)
    {
        this->thresholdDb = thresholdDb;
        this->ratio = ratio;
        
        // Calculate time constants
        attackCoeff = std::exp(-1.0f / (attackMs * 0.001f * sampleRate));
        releaseCoeff = std::exp(-1.0f / (releaseMs * 0.001f * sampleRate));
    }
    
    float processSample(float input)
    {
        // Calculate input level (dB)
        const float inputAbs = std::abs(input);
        const float inputDb = 20.0f * std::log10(inputAbs + 1e-10f);
        
        // Gain computer
        float gainReductionDb = 0.0f;
        if (inputDb > thresholdDb)
        {
            const float overshoot = inputDb - thresholdDb;
            gainReductionDb = overshoot * (1.0f - 1.0f / ratio);
        }
        
        // Ballistics (attack/release smoothing)
        const float coeff = (gainReductionDb > envelopeDb) ? attackCoeff : releaseCoeff;
        envelopeDb = gainReductionDb + coeff * (envelopeDb - gainReductionDb);
        
        // Convert to linear gain
        const float gainLinear = std::pow(10.0f, -envelopeDb / 20.0f);
        
        return input * gainLinear;
    }
    
    void reset()
    {
        envelopeDb = 0.0f;
    }
    
    float getGainReduction() const { return envelopeDb; }
    
private:
    double sampleRate = 44100.0;
    float thresholdDb = -10.0f;
    float ratio = 4.0f;
    float attackCoeff = 0.0f;
    float releaseCoeff = 0.0f;
    float envelopeDb = 0.0f;
    
    class OnePoleFilter
    {
    public:
        void prepare(double sr) { sampleRate = sr; }
        void setCutoff(float hz) { coeff = 1.0f - std::exp(-juce::MathConstants<float>::twoPi * hz / sampleRate); }
        float process(float in) { state += coeff * (in - state); return state; }
    private:
        double sampleRate = 44100.0;
        float coeff = 0.1f;
        float state = 0.0f;
    };
    
    OnePoleFilter envelopeFilter;
};
""",
    },
    "stereo_delay": {
        "description": "Stereo delay with feedback and cross-feedback",
        "parameters": ["delay_time_l", "delay_time_r", "feedback", "mix"],
        "complexity": "moderate",
        "code": """
class StereoDelay
{
public:
    void prepare(double sampleRate, int maxDelayMs = 2000)
    {
        this->sampleRate = sampleRate;
        const int maxSamples = static_cast<int>(maxDelayMs * 0.001 * sampleRate);
        
        delayBufferL.setSize(1, maxSamples);
        delayBufferR.setSize(1, maxSamples);
        delayBufferL.clear();
        delayBufferR.clear();
        
        writePos = 0;
    }
    
    void setParameters(float delayMsL, float delayMsR, float feedback, float mix)
    {
        delaySamplesL = static_cast<int>(delayMsL * 0.001f * sampleRate);
        delaySamplesR = static_cast<int>(delayMsR * 0.001f * sampleRate);
        this->feedback = feedback;
        this->mix = mix;
    }
    
    void processStereo(float& leftSample, float& rightSample)
    {
        const int bufferSize = delayBufferL.getNumSamples();
        
        // Calculate read positions
        int readPosL = (writePos - delaySamplesL + bufferSize) % bufferSize;
        int readPosR = (writePos - delaySamplesR + bufferSize) % bufferSize;
        
        // Read delayed samples
        const float delayedL = delayBufferL.getSample(0, readPosL);
        const float delayedR = delayBufferR.getSample(0, readPosR);
        
        // Calculate feedback
        const float feedbackL = leftSample + delayedL * feedback;
        const float feedbackR = rightSample + delayedR * feedback;
        
        // Write to delay buffers
        delayBufferL.setSample(0, writePos, feedbackL);
        delayBufferR.setSample(0, writePos, feedbackR);
        
        // Advance write position
        writePos = (writePos + 1) % bufferSize;
        
        // Mix dry/wet
        leftSample = leftSample * (1.0f - mix) + delayedL * mix;
        rightSample = rightSample * (1.0f - mix) + delayedR * mix;
    }
    
private:
    double sampleRate = 44100.0;
    juce::AudioBuffer<float> delayBufferL;
    juce::AudioBuffer<float> delayBufferR;
    int writePos = 0;
    int delaySamplesL = 0;
    int delaySamplesR = 0;
    float feedback = 0.5f;
    float mix = 0.5f;
};
""",
    },
    "oscillator": {
        "description": "Wavetable oscillator for synthesis",
        "parameters": ["frequency", "waveform"],
        "complexity": "moderate",
        "code": """
class Oscillator
{
public:
    enum Waveform { Sine, Saw, Square, Triangle };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        phase = 0.0f;
    }
    
    void setFrequency(float hz)
    {
        phaseIncrement = hz / sampleRate;
    }
    
    void setWaveform(Waveform wf)
    {
        waveform = wf;
    }
    
    float getNextSample()
    {
        float output = 0.0f;
        
        switch (waveform)
        {
            case Sine:
                output = std::sin(phase * juce::MathConstants<float>::twoPi);
                break;
                
            case Saw:
                output = 2.0f * phase - 1.0f;
                break;
                
            case Square:
                output = (phase < 0.5f) ? 1.0f : -1.0f;
                break;
                
            case Triangle:
                output = (phase < 0.5f) ? (4.0f * phase - 1.0f) : (3.0f - 4.0f * phase);
                break;
        }
        
        // Advance phase
        phase += phaseIncrement;
        if (phase >= 1.0f)
            phase -= 1.0f;
        
        return output;
    }
    
    void reset()
    {
        phase = 0.0f;
    }
    
private:
    double sampleRate = 44100.0;
    float phase = 0.0f;
    float phaseIncrement = 0.0f;
    Waveform waveform = Sine;
};
""",
    },
    "adsr_envelope": {
        "description": "ADSR envelope generator for synthesizers",
        "parameters": ["attack", "decay", "sustain", "release"],
        "complexity": "moderate",
        "code": """
class ADSREnvelope
{
public:
    enum class State { Idle, Attack, Decay, Sustain, Release };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        reset();
    }
    
    void reset()
    {
        currentLevel = 0.0f;
        state = State::Idle;
    }
    
    void noteOn()
    {
        state = State::Attack;
    }
    
    void noteOff()
    {
        if (state != State::Idle)
            state = State::Release;
    }
    
    void setParameters(float attackTime, float decayTime, float sustainLevel, float releaseTime)
    {
        // Convert times to increment per sample
        attackRate = 1.0f / (attackTime * sampleRate + 1.0f);
        decayRate = (1.0f - sustainLevel) / (decayTime * sampleRate + 1.0f);
        releaseRate = sustainLevel / (releaseTime * sampleRate + 1.0f);
        this->sustainLevel = sustainLevel;
    }
    
    float getNextValue()
    {
        switch (state)
        {
            case State::Idle:
                return 0.0f;
                
            case State::Attack:
                currentLevel += attackRate;
                if (currentLevel >= 1.0f)
                {
                    currentLevel = 1.0f;
                    state = State::Decay;
                }
                break;
                
            case State::Decay:
                currentLevel -= decayRate;
                if (currentLevel <= sustainLevel)
                {
                    currentLevel = sustainLevel;
                    state = State::Sustain;
                }
                break;
                
            case State::Sustain:
                currentLevel = sustainLevel;
                break;
                
            case State::Release:
                currentLevel -= releaseRate;
                if (currentLevel <= 0.0f)
                {
                    currentLevel = 0.0f;
                    state = State::Idle;
                }
                break;
        }
        
        return currentLevel;
    }
    
    bool isActive() const { return state != State::Idle; }
    
private:
    float sampleRate = 44100.0f;
    float currentLevel = 0.0f;
    State state = State::Idle;
    
    float attackRate = 0.01f;
    float decayRate = 0.001f;
    float sustainLevel = 0.7f;
    float releaseRate = 0.001f;
};
""",
    },
    "synth_voice": {
        "description": "Complete synthesizer voice with oscillator, filter, and envelope",
        "parameters": ["frequency", "cutoff", "resonance", "attack", "decay", "sustain", "release"],
        "complexity": "advanced",
        "code": """
class SynthVoice : public juce::SynthesiserVoice
{
public:
    bool canPlaySound(juce::SynthesiserSound* sound) override
    {
        return dynamic_cast<SynthSound*>(sound) != nullptr;
    }
    
    void startNote(int midiNoteNumber, float velocity, juce::SynthesiserSound*, int) override
    {
        currentMidiNote = midiNoteNumber;
        currentVelocity = velocity;
        
        // Set oscillator frequency
        auto freq = juce::MidiMessage::getMidiNoteInHertz(midiNoteNumber);
        oscillator.setFrequency(freq);
        
        // Trigger envelope
        envelope.noteOn();
        
        isActive = true;
    }
    
    void stopNote(float velocity, bool allowTailOff) override
    {
        if (allowTailOff)
            envelope.noteOff();
        else
        {
            clearCurrentNote();
            envelope.reset();
            isActive = false;
        }
    }
    
    void pitchWheelMoved(int newPitchWheelValue) override
    {
        // Apply pitch bend (±2 semitones)
        auto bend = (newPitchWheelValue - 8192) / 8192.0f * 2.0f;  // ±2 semitones
        auto freq = juce::MidiMessage::getMidiNoteInHertz(currentMidiNote + bend);
        oscillator.setFrequency(freq);
    }
    
    void controllerMoved(int controllerNumber, int newControllerValue) override
    {
        auto normalizedValue = newControllerValue / 127.0f;
        
        if (controllerNumber == 74)  // Brightness/Filter Cutoff
            filter.setCutoff(500.0f + normalizedValue * 10000.0f);
    }
    
    void renderNextBlock(juce::AudioBuffer<float>& outputBuffer, int startSample, int numSamples) override
    {
        if (!isActive)
            return;
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            // Generate oscillator sample
            float oscSample = oscillator.processSample();
            
            // Apply envelope
            float envValue = envelope.getNextValue();
            
            // Apply filter
            float filtered = filter.processSample(oscSample);
            
            // Apply velocity sensitivity
            float output = filtered * envValue * currentVelocity;
            
            // Write to output buffer (stereo)
            for (int channel = 0; channel < outputBuffer.getNumChannels(); ++channel)
                outputBuffer.addSample(channel, startSample + sample, output);
            
            // Check if voice finished
            if (!envelope.isActive())
            {
                clearCurrentNote();
                isActive = false;
                break;
            }
        }
    }
    
    void prepare(double sampleRate, int maxBlockSize)
    {
        oscillator.prepare(sampleRate);
        filter.prepare(sampleRate);
        envelope.prepare(sampleRate);
    }
    
private:
    Oscillator oscillator;
    BiquadFilter filter;
    ADSREnvelope envelope;
    
    int currentMidiNote = 0;
    float currentVelocity = 0.0f;
    bool isActive = false;
};

class SynthSound : public juce::SynthesiserSound
{
public:
    bool appliesToNote(int) override { return true; }
    bool appliesToChannel(int) override { return true; }
};
""",
    },
    "midi_arpeggiator": {
        "description": "MIDI arpeggiator with multiple patterns",
        "parameters": ["rate", "gate", "pattern", "octaves"],
        "complexity": "advanced",
        "code": """
class MIDIArpeggiator
{
public:
    enum class Pattern { Up, Down, UpDown, Random, Chord };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
    }
    
    void addNote(int midiNote)
    {
        if (std::find(heldNotes.begin(), heldNotes.end(), midiNote) == heldNotes.end())
        {
            heldNotes.push_back(midiNote);
            std::sort(heldNotes.begin(), heldNotes.end());
        }
    }
    
    void removeNote(int midiNote)
    {
        heldNotes.erase(std::remove(heldNotes.begin(), heldNotes.end(), midiNote), heldNotes.end());
        if (heldNotes.empty())
            currentIndex = 0;
    }
    
    void setPattern(Pattern newPattern) { pattern = newPattern; }
    void setRate(float hz) { stepInterval = static_cast<int>(sampleRate / hz); }
    void setOctaves(int num) { numOctaves = num; }
    
    void process(juce::MidiBuffer& midiBuffer, int numSamples)
    {
        if (heldNotes.empty())
            return;
        
        for (int sample = 0; sample < numSamples; ++sample)
        {
            if (++stepCounter >= stepInterval)
            {
                stepCounter = 0;
                
                // Turn off previous note
                if (currentNote >= 0)
                    midiBuffer.addEvent(juce::MidiMessage::noteOff(1, currentNote), sample);
                
                // Get next note from pattern
                currentNote = getNextNote();
                
                // Turn on new note
                if (currentNote >= 0)
                    midiBuffer.addEvent(juce::MidiMessage::noteOn(1, currentNote, 0.8f), sample);
            }
        }
    }
    
private:
    int getNextNote()
    {
        if (heldNotes.empty())
            return -1;
        
        int note = -1;
        
        switch (pattern)
        {
            case Pattern::Up:
                note = heldNotes[currentIndex];
                currentIndex = (currentIndex + 1) % (heldNotes.size() * numOctaves);
                break;
                
            case Pattern::Down:
                note = heldNotes[heldNotes.size() - 1 - (currentIndex % heldNotes.size())];
                currentIndex = (currentIndex + 1) % (heldNotes.size() * numOctaves);
                break;
                
            case Pattern::UpDown:
            {
                int totalSteps = heldNotes.size() * 2 - 2;
                int step = currentIndex % totalSteps;
                if (step < heldNotes.size())
                    note = heldNotes[step];
                else
                    note = heldNotes[totalSteps - step];
                currentIndex = (currentIndex + 1) % (totalSteps * numOctaves);
                break;
            }
                
            case Pattern::Random:
                note = heldNotes[juce::Random::getSystemRandom().nextInt(heldNotes.size())];
                break;
                
            case Pattern::Chord:
                // Play all notes simultaneously (handled differently)
                break;
        }
        
        // Add octave offset
        int octave = currentIndex / heldNotes.size();
        return note + (octave * 12);
    }
    
    double sampleRate = 44100.0;
    std::vector<int> heldNotes;
    Pattern pattern = Pattern::Up;
    int numOctaves = 1;
    int currentIndex = 0;
    int currentNote = -1;
    int stepCounter = 0;
    int stepInterval = 22050;  // Default: 2Hz at 44.1kHz
};
""",
    },
    "wavetable_oscillator": {
        "description": "Wavetable oscillator with morphing (Serum-style)",
        "parameters": ["position", "level", "phase", "detune"],
        "complexity": "advanced",
        "code": """
class WavetableOscillator
{
public:
    void prepare(double sampleRate, int samplesPerFrame = 2048, int numFrames = 256)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        this->samplesPerFrame = samplesPerFrame;
        this->numFrames = numFrames;
        
        // Pre-allocate wavetable
        wavetable.resize(numFrames * samplesPerFrame);
        loadDefaultWavetable();
    }
    
    void setFrequency(float freq)
    {
        phaseIncrement = freq / sampleRate * samplesPerFrame;
    }
    
    void setPosition(float pos)  // 0.0 to 1.0
    {
        tablePosition = juce::jlimit(0.0f, 1.0f, pos) * (numFrames - 1);
    }
    
    float processSample()
    {
        // Get frame indices for morphing
        int frame1 = static_cast<int>(tablePosition);
        int frame2 = juce::jmin(frame1 + 1, numFrames - 1);
        float frameFrac = tablePosition - frame1;
        
        // Get sample position within frame
        int samplePos = static_cast<int>(phase);
        float sampleFrac = phase - samplePos;
        
        // Interpolate within each frame
        float sample1 = interpolateSample(frame1, samplePos, sampleFrac);
        float sample2 = interpolateSample(frame2, samplePos, sampleFrac);
        
        // Morph between frames
        float output = sample1 + frameFrac * (sample2 - sample1);
        
        // Advance phase
        phase += phaseIncrement;
        if (phase >= samplesPerFrame)
            phase -= samplesPerFrame;
        
        return output;
    }
    
    void loadWavetable(const std::vector<float>& data)
    {
        jassert(data.size() == numFrames * samplesPerFrame);
        wavetable = data;
    }
    
private:
    float sampleRate = 44100.0f;
    int samplesPerFrame = 2048;
    int numFrames = 256;
    
    std::vector<float> wavetable;
    float phase = 0.0f;
    float phaseIncrement = 0.0f;
    float tablePosition = 0.0f;
    
    void loadDefaultWavetable()
    {
        // Generate basic waveforms morphing
        for (int frame = 0; frame < numFrames; ++frame)
        {
            float morph = frame / static_cast<float>(numFrames - 1);
            
            for (int s = 0; s < samplesPerFrame; ++s)
            {
                float t = s / static_cast<float>(samplesPerFrame);
                
                // Morph from sine to saw
                float sine = std::sin(juce::MathConstants<float>::twoPi * t);
                float saw = 2.0f * t - 1.0f;
                
                wavetable[frame * samplesPerFrame + s] = sine + morph * (saw - sine);
            }
        }
    }
    
    float interpolateSample(int frame, int samplePos, float frac)
    {
        int index = frame * samplesPerFrame + samplePos;
        int nextIndex = frame * samplesPerFrame + ((samplePos + 1) % samplesPerFrame);
        
        float s1 = wavetable[index];
        float s2 = wavetable[nextIndex];
        
        return s1 + frac * (s2 - s1);  // Linear interpolation
    }
};
""",
    },
    "modulation_matrix": {
        "description": "Advanced modulation routing system",
        "parameters": ["sources", "destinations", "amounts"],
        "complexity": "advanced",
        "code": """
class ModulationMatrix
{
public:
    static constexpr int MAX_SLOTS = 16;
    
    struct ModSlot
    {
        int sourceIndex = -1;
        int destIndex = -1;
        float amount = 0.0f;
        bool bipolar = true;
        bool enabled = false;
    };
    
    void setModulation(int slot, int source, int dest, float amount, bool bipolar = true)
    {
        if (slot >= 0 && slot < MAX_SLOTS)
        {
            slots[slot].sourceIndex = source;
            slots[slot].destIndex = dest;
            slots[slot].amount = amount;
            slots[slot].bipolar = bipolar;
            slots[slot].enabled = true;
        }
    }
    
    float getModulation(int destination, std::function<float(int)> sourceGetter)
    {
        float total = 0.0f;
        
        for (const auto& slot : slots)
        {
            if (slot.enabled && slot.destIndex == destination)
            {
                float sourceValue = sourceGetter(slot.sourceIndex);
                
                // Convert unipolar (0..1) to bipolar (-1..1) if needed
                if (slot.bipolar)
                    sourceValue = sourceValue * 2.0f - 1.0f;
                
                total += sourceValue * slot.amount;
            }
        }
        
        return juce::jlimit(-1.0f, 1.0f, total);
    }
    
    void clear()
    {
        for (auto& slot : slots)
            slot.enabled = false;
    }
    
private:
    std::array<ModSlot, MAX_SLOTS> slots;
};
""",
    },
    "unison_voices": {
        "description": "Unison voice spreading with detune",
        "parameters": ["voices", "detune", "spread"],
        "complexity": "moderate",
        "code": """
class UnisonVoices
{
public:
    void prepare(double sampleRate, int maxVoices = 8)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        voices.resize(maxVoices);
        
        for (auto& voice : voices)
            voice.oscillator.prepare(sampleRate);
    }
    
    void setNumVoices(int num)
    {
        numVoices = juce::jlimit(1, static_cast<int>(voices.size()), num);
        updateVoiceDetuning();
    }
    
    void setDetune(float cents)  // 0 to 100 cents
    {
        detuneCents = cents;
        updateVoiceDetuning();
    }
    
    void setStereoSpread(float spread)  // 0.0 to 1.0
    {
        stereoSpread = juce::jlimit(0.0f, 1.0f, spread);
    }
    
    void setFrequency(float freq)
    {
        baseFrequency = freq;
        updateVoiceDetuning();
    }
    
    void processStereo(float& left, float& right)
    {
        left = 0.0f;
        right = 0.0f;
        
        for (int i = 0; i < numVoices; ++i)
        {
            float sample = voices[i].oscillator.processSample();
            
            // Apply pan based on voice index
            float pan = voices[i].pan;
            float leftGain = std::cos(pan * juce::MathConstants<float>::halfPi);
            float rightGain = std::sin(pan * juce::MathConstants<float>::halfPi);
            
            left += sample * leftGain;
            right += sample * rightGain;
        }
        
        // Normalize by voice count to prevent clipping
        float gain = 1.0f / std::sqrt(static_cast<float>(numVoices));
        left *= gain;
        right *= gain;
    }
    
private:
    struct Voice
    {
        Oscillator oscillator;
        float detune = 1.0f;
        float pan = 0.5f;  // 0.0 = left, 0.5 = center, 1.0 = right
    };
    
    float sampleRate = 44100.0f;
    float baseFrequency = 440.0f;
    float detuneCents = 0.0f;
    float stereoSpread = 1.0f;
    int numVoices = 1;
    std::vector<Voice> voices;
    
    void updateVoiceDetuning()
    {
        if (numVoices == 1)
        {
            voices[0].detune = 1.0f;
            voices[0].pan = 0.5f;
            voices[0].oscillator.setFrequency(baseFrequency);
            return;
        }
        
        for (int i = 0; i < numVoices; ++i)
        {
            // Symmetric detuning around center
            float position = i / static_cast<float>(numVoices - 1);  // 0.0 to 1.0
            float offset = (position - 0.5f) * 2.0f;  // -1.0 to 1.0
            
            // Apply detune in cents
            float cents = offset * detuneCents;
            float ratio = std::pow(2.0f, cents / 1200.0f);
            voices[i].detune = ratio;
            voices[i].oscillator.setFrequency(baseFrequency * ratio);
            
            // Apply stereo spread
            voices[i].pan = 0.5f + offset * 0.5f * stereoSpread;
        }
    }
};
""",
    },
    "chorus": {
        "description": "Stereo chorus effect with LFO modulation",
        "parameters": ["rate", "depth", "feedback", "mix"],
        "complexity": "moderate",
        "code": """
class Chorus
{
public:
    void prepare(double sampleRate, int maxDelayMs = 50)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        int maxDelaySamples = static_cast<int>(maxDelayMs * sampleRate / 1000.0);
        
        delayLineL.setMaximumDelayInSamples(maxDelaySamples);
        delayLineR.setMaximumDelayInSamples(maxDelaySamples);
        delayLineL.reset();
        delayLineR.reset();
    }
    
    void setRate(float hz) { lfoRate = hz; }
    void setDepth(float d) { depth = juce::jlimit(0.0f, 1.0f, d); }
    void setMix(float m) { mix = juce::jlimit(0.0f, 1.0f, m); }
    
    void processStereo(float& left, float& right)
    {
        // Update LFO phase
        lfoPhase += lfoRate / sampleRate;
        if (lfoPhase >= 1.0f) lfoPhase -= 1.0f;
        
        // Generate stereo LFO (90 degrees out of phase)
        float lfoL = std::sin(juce::MathConstants<float>::twoPi * lfoPhase);
        float lfoR = std::sin(juce::MathConstants<float>::twoPi * (lfoPhase + 0.25f));
        
        // Calculate delay times (5-25ms modulation)
        float baseDelay = 15.0f;  // ms
        float modAmount = 10.0f * depth;  // ms
        
        float delayL = (baseDelay + modAmount * lfoL) * sampleRate / 1000.0f;
        float delayR = (baseDelay + modAmount * lfoR) * sampleRate / 1000.0f;
        
        delayLineL.pushSample(0, left);
        delayLineR.pushSample(0, right);
        
        float delayedL = delayLineL.popSample(0, delayL);
        float delayedR = delayLineR.popSample(0, delayR);
        
        // Mix wet/dry
        left = left * (1.0f - mix) + delayedL * mix;
        right = right * (1.0f - mix) + delayedR * mix;
    }
    
private:
    float sampleRate = 44100.0f;
    juce::dsp::DelayLine<float> delayLineL, delayLineR;
    float lfoPhase = 0.0f;
    float lfoRate = 0.5f;  // Hz
    float depth = 0.5f;
    float mix = 0.5f;
};
""",
    },
    "phaser": {
        "description": "Phaser effect with allpass filters",
        "parameters": ["rate", "depth", "feedback", "stages"],
        "complexity": "moderate",
        "code": """
class Phaser
{
public:
    void prepare(double sampleRate, int numStages = 4)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        this->numStages = numStages;
        
        allpassFilters.clear();
        for (int i = 0; i < numStages; ++i)
            allpassFilters.push_back(AllpassFilter());
    }
    
    void setRate(float hz) { lfoRate = hz; }
    void setDepth(float d) { depth = juce::jlimit(0.0f, 1.0f, d); }
    void setFeedback(float f) { feedback = juce::jlimit(0.0f, 0.95f, f); }
    
    float processSample(float input)
    {
        // Update LFO
        lfoPhase += lfoRate / sampleRate;
        if (lfoPhase >= 1.0f) lfoPhase -= 1.0f;
        
        float lfo = std::sin(juce::MathConstants<float>::twoPi * lfoPhase);
        
        // Modulate allpass frequency (200Hz - 2000Hz)
        float minFreq = 200.0f;
        float maxFreq = 2000.0f;
        float freq = minFreq + (maxFreq - minFreq) * (0.5f + 0.5f * lfo * depth);
        
        // Process through allpass chain with feedback
        float output = input + feedbackSample * feedback;
        
        for (auto& filter : allpassFilters)
        {
            filter.setFrequency(freq, sampleRate);
            output = filter.processSample(output);
        }
        
        feedbackSample = output;
        
        // Mix with dry
        return (input + output) * 0.5f;
    }
    
private:
    struct AllpassFilter
    {
        void setFrequency(float freq, float sr)
        {
            float tan_val = std::tan(juce::MathConstants<float>::pi * freq / sr);
            a1 = (tan_val - 1.0f) / (tan_val + 1.0f);
        }
        
        float processSample(float input)
        {
            float output = a1 * input + z1;
            z1 = input - a1 * output;
            return output;
        }
        
        float a1 = 0.0f;
        float z1 = 0.0f;
    };
    
    float sampleRate = 44100.0f;
    std::vector<AllpassFilter> allpassFilters;
    int numStages = 4;
    float lfoPhase = 0.0f;
    float lfoRate = 0.5f;
    float depth = 0.5f;
    float feedback = 0.5f;
    float feedbackSample = 0.0f;
};
""",
    },
    "distortion": {
        "description": "Waveshaping distortion with multiple modes",
        "parameters": ["drive", "mix", "output_gain"],
        "complexity": "simple",
        "code": """
class Distortion
{
public:
    enum Mode { Soft, Hard, Fuzz, Tube };
    
    void setDrive(float d) { drive = juce::jlimit(1.0f, 100.0f, d); }
    void setMix(float m) { mix = juce::jlimit(0.0f, 1.0f, m); }
    void setMode(Mode m) { mode = m; }
    
    float processSample(float input)
    {
        float driven = input * drive;
        float distorted = 0.0f;
        
        switch (mode)
        {
            case Soft:
                // Soft clipping (tanh)
                distorted = std::tanh(driven);
                break;
                
            case Hard:
                // Hard clipping
                distorted = juce::jlimit(-1.0f, 1.0f, driven);
                break;
                
            case Fuzz:
                // Fuzz (asymmetric clipping)
                if (driven > 0.0f)
                    distorted = std::tanh(driven * 2.0f) * 0.5f;
                else
                    distorted = juce::jlimit(-1.0f, 0.0f, driven);
                break;
                
            case Tube:
                // Tube-style saturation
                distorted = driven / (1.0f + std::abs(driven));
                break;
        }
        
        // Mix wet/dry
        return input * (1.0f - mix) + distorted * mix * outputGain;
    }
    
private:
    float drive = 1.0f;
    float mix = 0.5f;
    float outputGain = 0.5f;
    Mode mode = Soft;
};
""",
    },
    "reverb": {
        "description": "Simple reverb using juce::dsp::Reverb",
        "parameters": ["room_size", "damping", "wet", "dry", "width"],
        "complexity": "simple",
        "code": """
class SimpleReverb
{
public:
    void prepare(const juce::dsp::ProcessSpec& spec)
    {
        reverb.prepare(spec);
    }
    
    void setRoomSize(float size) 
    { 
        params.roomSize = juce::jlimit(0.0f, 1.0f, size);
        reverb.setParameters(params);
    }
    
    void setDamping(float damp) 
    { 
        params.damping = juce::jlimit(0.0f, 1.0f, damp);
        reverb.setParameters(params);
    }
    
    void setWetLevel(float wet) 
    { 
        params.wetLevel = juce::jlimit(0.0f, 1.0f, wet);
        reverb.setParameters(params);
    }
    
    void setDryLevel(float dry) 
    { 
        params.dryLevel = juce::jlimit(0.0f, 1.0f, dry);
        reverb.setParameters(params);
    }
    
    void setWidth(float width) 
    { 
        params.width = juce::jlimit(0.0f, 1.0f, width);
        reverb.setParameters(params);
    }
    
    template<typename ProcessContext>
    void process(const ProcessContext& context)
    {
        reverb.process(context);
    }
    
private:
    juce::dsp::Reverb reverb;
    juce::dsp::Reverb::Parameters params;
};
""",
    },
}

def get_dsp_pattern(algorithm_name: str) -> dict:
    """Get DSP pattern by name."""
    return DSP_LIBRARY.get(algorithm_name)


def list_dsp_patterns() -> list[str]:
    """List all available DSP patterns."""
    return list(DSP_LIBRARY.keys())


def get_dsp_description(algorithm_name: str) -> str:
    """Get algorithm description."""
    pattern = DSP_LIBRARY.get(algorithm_name)
    return pattern["description"] if pattern else ""
