"""
Glitch Effects Processing Knowledge Base
Contains glitch effects, buffer manipulation, and creative audio mangling
"""

class GlitchEffectsKnowledgeBase:
    """Knowledge base for glitch effects and creative audio processing"""
    
    def __init__(self):
        self.knowledge = {
            "buffer_manipulation": {
                "description": "Audio buffer capture and manipulation techniques",
                "features": [
                    "Circular buffers",
                    "Reverse playback",
                    "Variable-speed playback",
                    "Slice extraction",
                    "Ping-pong looping",
                    "Random slice selection",
                    "Buffer crossfading",
                    "Grain windowing"
                ],
                "code": """
// Glitch Buffer Manipulation
class GlitchBuffers
{
public:
    class CircularBuffer
    {
    public:
        void setSize(int maxSamples)
        {
            buffer.resize(maxSamples, 0.0f);
            writePos = 0;
        }
        
        void writeSample(float sample)
        {
            buffer[writePos] = sample;
            writePos = (writePos + 1) % buffer.size();
        }
        
        float readDelayed(int delaySamples)
        {
            int readPos = writePos - delaySamples;
            while (readPos < 0)
                readPos += buffer.size();
            
            return buffer[readPos];
        }
        
        float readInterpolated(float position)
        {
            int index = static_cast<int>(position);
            float frac = position - index;
            
            index %= buffer.size();
            int nextIndex = (index + 1) % buffer.size();
            
            return buffer[index] + frac * (buffer[nextIndex] - buffer[index]);
        }
        
    private:
        std::vector<float> buffer;
        int writePos = 0;
    };
    
    class ReversePlayer
    {
    public:
        // Ping-pong playback between two points
        
        void capture(const float* input, int numSamples)
        {
            buffer.clear();
            buffer.insert(buffer.end(), input, input + numSamples);
            
            playPosition = 0.0f;
            direction = 1.0f;  // Forward
        }
        
        float getNextSample(float pointA, float pointB)
        {
            // pointA and pointB are 0.0 to 1.0
            float startPos = pointA * buffer.size();
            float endPos = pointB * buffer.size();
            
            // Clamp play position
            if (playPosition >= endPos)
            {
                playPosition = endPos;
                direction = -1.0f;  // Reverse
            }
            else if (playPosition <= startPos)
            {
                playPosition = startPos;
                direction = 1.0f;   // Forward
            }
            
            // Read with interpolation
            int index = static_cast<int>(playPosition);
            float frac = playPosition - index;
            
            if (index >= buffer.size() - 1)
                return buffer.back();
            
            float sample = buffer[index] + frac * (buffer[index + 1] - buffer[index]);
            
            // Advance position
            playPosition += direction;
            
            return sample;
        }
        
    private:
        std::vector<float> buffer;
        float playPosition = 0.0f;
        float direction = 1.0f;
    };
    
    class SliceExtractor
    {
    public:
        // Extract random slices from buffer history
        
        void setBufferSize(int numSamples)
        {
            historyBuffer.resize(numSamples, 0.0f);
            writeIndex = 0;
        }
        
        void writeSample(float sample)
        {
            historyBuffer[writeIndex] = sample;
            writeIndex = (writeIndex + 1) % historyBuffer.size();
        }
        
        std::vector<float> extractRandomSlice(float minTime, float maxTime,
                                             float range, float sampleRate)
        {
            // Calculate slice length
            float sliceTime = minTime + random.nextFloat() * (maxTime - minTime);
            int sliceLength = static_cast<int>(sliceTime * sampleRate);
            
            // Calculate how far back to look
            int maxLookback = static_cast<int>(range * historyBuffer.size());
            int lookback = random.nextInt(maxLookback);
            
            // Extract slice
            std::vector<float> slice;
            slice.resize(sliceLength);
            
            int startPos = writeIndex - lookback - sliceLength;
            while (startPos < 0)
                startPos += historyBuffer.size();
            
            for (int i = 0; i < sliceLength; ++i)
            {
                int index = (startPos + i) % historyBuffer.size();
                slice[i] = historyBuffer[index];
            }
            
            return slice;
        }
        
    private:
        std::vector<float> historyBuffer;
        int writeIndex = 0;
        juce::Random random;
    };
};
"""
            },
            
            "time_manipulation": {
                "description": "Tape stop, retrigger, and time-stretch effects",
                "features": [
                    "Tape stop (pitch bend)",
                    "Speed up/slow down",
                    "Stutter/retrigger",
                    "Beat repeat",
                    "Variable-rate playback",
                    "Granular time-stretch",
                    "Pitch ramping",
                    "Decay envelopes"
                ],
                "code": """
// Time Manipulation Effects
class TimeManipulation
{
public:
    class TapeStop
    {
    public:
        enum PlayMode
        {
            StopStart,      // Slow down then speed up continuously
            StopOnly,       // Only slow down
            StartStop,      // Speed up then slow down
            StartOnly       // Only speed up
        };
        
        void trigger(PlayMode mode)
        {
            this->mode = mode;
            phase = 0.0f;
            active = true;
        }
        
        float processSample(float input, float slowDownTime, float speedUpTime,
                          float sampleRate)
        {
            if (!active)
                return input;
            
            // Write to buffer
            buffer.writeSample(input);
            
            // Calculate playback speed based on mode and phase
            float speed = calculateSpeed(phase, slowDownTime, speedUpTime, sampleRate);
            
            // Read from buffer at variable speed
            readPosition += speed;
            
            if (readPosition >= buffer.getSize())
                readPosition = 0.0f;
            
            phase += 1.0f / sampleRate;
            
            return buffer.readInterpolated(readPosition);
        }
        
    private:
        float calculateSpeed(float time, float slowDown, float speedUp, float sampleRate)
        {
            switch (mode)
            {
                case StopStart:
                {
                    float cycleTime = slowDown + speedUp;
                    float t = std::fmod(time, cycleTime);
                    
                    if (t < slowDown)
                        return 1.0f - (t / slowDown);  // Decelerate to 0
                    else
                        return (t - slowDown) / speedUp;  // Accelerate to 1
                }
                
                case StopOnly:
                    return juce::jmax(0.0f, 1.0f - time / slowDown);
                
                case StartStop:
                {
                    float cycleTime = speedUp + slowDown;
                    float t = std::fmod(time, cycleTime);
                    
                    if (t < speedUp)
                        return t / speedUp;  // Accelerate to 1
                    else
                        return 1.0f - ((t - speedUp) / slowDown);  // Decelerate to 0
                }
                
                case StartOnly:
                    return juce::jmin(1.0f, time / speedUp);
            }
            
            return 1.0f;
        }
        
        CircularBuffer buffer;
        float phase = 0.0f;
        float readPosition = 0.0f;
        PlayMode mode = StopStart;
        bool active = false;
    };
    
    class Retrigger
    {
    public:
        // Stutter effect with variable speed and decay
        
        void capture(const float* input, int captureLength)
        {
            capturedBuffer.clear();
            capturedBuffer.insert(capturedBuffer.end(), input, input + captureLength);
            
            playPosition = 0.0f;
            repeatCount = 0;
        }
        
        float getNextSample(float initialSpeed, float finalSpeed,
                          float transitionTime, float decay, float sampleRate)
        {
            if (capturedBuffer.empty())
                return 0.0f;
            
            // Calculate current speed
            float progress = repeatCount / (transitionTime * sampleRate / capturedBuffer.size());
            progress = juce::jlimit(0.0f, 1.0f, progress);
            
            float speed = initialSpeed + (finalSpeed - initialSpeed) * progress;
            
            // Read sample with interpolation
            int index = static_cast<int>(playPosition);
            float frac = playPosition - index;
            
            if (index >= capturedBuffer.size() - 1)
            {
                // Loop back
                playPosition = 0.0f;
                repeatCount++;
                index = 0;
            }
            
            float sample = capturedBuffer[index] + frac * (capturedBuffer[index + 1] - capturedBuffer[index]);
            
            // Apply decay per repeat
            float amplitude = std::pow(1.0f - decay, static_cast<float>(repeatCount));
            
            // Advance play position
            playPosition += speed;
            
            return sample * amplitude;
        }
        
    private:
        std::vector<float> capturedBuffer;
        float playPosition = 0.0f;
        int repeatCount = 0;
    };
    
    class GranularStretcher
    {
    public:
        // Granular time-stretch for slowdown effects
        
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
        }
        
        float processSample(float input, float speed, float grainSize,
                          float jitter, float smoothing)
        {
            // Write input to buffer
            inputBuffer.writeSample(input);
            
            // Update grain parameters
            currentGrainSize = grainSize + (random.nextFloat() * 2.0f - 1.0f) * jitter;
            int grainSamples = static_cast<int>(currentGrainSize * 0.001f * sampleRate);
            
            // Generate grain with window
            if (grainPosition == 0)
            {
                // Start new grain
                grainStartPos = inputBuffer.getWritePosition() - grainSamples;
            }
            
            // Read grain with Hann window
            float windowPos = static_cast<float>(grainPosition) / grainSamples;
            float window = 0.5f * (1.0f - std::cos(2.0f * juce::MathConstants<float>::pi * windowPos));
            
            float sample = inputBuffer.readDelayed(grainSamples - grainPosition) * window;
            
            // Advance grain position
            grainPosition++;
            
            if (grainPosition >= grainSamples)
            {
                grainPosition = 0;  // Start new grain
            }
            
            // Crossfade between grains
            float smoothedSample = smoothing * prevSample + (1.0f - smoothing) * sample;
            prevSample = smoothedSample;
            
            return smoothedSample;
        }
        
    private:
        CircularBuffer inputBuffer;
        float currentGrainSize = 50.0f;  // ms
        int grainPosition = 0;
        int grainStartPos = 0;
        float prevSample = 0.0f;
        float sampleRate = 48000.0f;
        juce::Random random;
    };
};
"""
            },
            
            "sequencer_effects": {
                "description": "Pattern-based effect triggering and gating",
                "features": [
                    "Step sequencer",
                    "Effect block placement",
                    "Tempo synchronization",
                    "Quantized triggering",
                    "Pattern looping",
                    "Multi-effect chaining",
                    "MIDI note triggering",
                    "Scene management"
                ],
                "code": """
// Pattern Sequencer for Glitch Effects
class GlitchSequencer
{
public:
    struct EffectBlock
    {
        int startBeat;       // 0-7 (for 8-beat pattern)
        int lengthBeats;
        std::string effectType;
        bool active;
    };
    
    struct Pattern
    {
        int durationBeats;   // 1-8
        int divisionsPerBeat;  // 2-8
        bool looping;
        std::vector<EffectBlock> blocks;
    };
    
    class PatternPlayer
    {
    public:
        void setPattern(const Pattern& pattern)
        {
            this->pattern = pattern;
            currentBeat = 0.0f;
        }
        
        void process(float bpm, int numSamples, float sampleRate)
        {
            float beatsPerSecond = bpm / 60.0f;
            float samplesPerBeat = sampleRate / beatsPerSecond;
            
            for (int i = 0; i < numSamples; ++i)
            {
                // Update beat position
                currentBeat += 1.0f / samplesPerBeat;
                
                // Check for looping
                if (currentBeat >= pattern.durationBeats)
                {
                    if (pattern.looping)
                        currentBeat = 0.0f;
                    else
                        currentBeat = pattern.durationBeats;  // Stop
                }
                
                // Check which effects should be active
                updateActiveEffects();
            }
        }
        
        std::vector<std::string> getActiveEffects() const
        {
            return activeEffects;
        }
        
    private:
        void updateActiveEffects()
        {
            activeEffects.clear();
            
            for (const auto& block : pattern.blocks)
            {
                float blockStart = static_cast<float>(block.startBeat);
                float blockEnd = blockStart + block.lengthBeats;
                
                if (currentBeat >= blockStart && currentBeat < blockEnd && block.active)
                {
                    activeEffects.push_back(block.effectType);
                }
            }
        }
        
        Pattern pattern;
        float currentBeat = 0.0f;
        std::vector<std::string> activeEffects;
    };
    
    class TranceGate
    {
    public:
        // 16-step volume sequencer
        
        void setSequence(const std::vector<float>& levels)
        {
            stepLevels = levels;
            if (stepLevels.size() > 16)
                stepLevels.resize(16);
        }
        
        float processSample(float input, float stepTime, float smoothing)
        {
            // Calculate current step
            stepCounter += 1.0f;
            
            if (stepCounter >= stepTime * sampleRate)
            {
                stepCounter = 0.0f;
                currentStep = (currentStep + 1) % stepLevels.size();
            }
            
            // Get target level
            float targetLevel = stepLevels[currentStep];
            
            // Smooth transition
            currentLevel += (targetLevel - currentLevel) * (1.0f - smoothing);
            
            return input * currentLevel;
        }
        
        void prepare(float sampleRate)
        {
            this->sampleRate = sampleRate;
        }
        
    private:
        std::vector<float> stepLevels;
        int currentStep = 0;
        float stepCounter = 0.0f;
        float currentLevel = 1.0f;
        float sampleRate = 48000.0f;
    };
};
"""
            },
            
            "degradation_effects": {
                "description": "Bit crushing, distortion, and lo-fi processing",
                "features": [
                    "Sample rate reduction",
                    "Bit depth reduction",
                    "Signed/unsigned quantization",
                    "Wave folding",
                    "Hard/soft clipping",
                    "Rectification",
                    "Envelope follower FM",
                    "Dynamic degradation"
                ],
                "code": """
// Audio Degradation Effects
class DegradationEffects
{
public:
    class BitCrusher
    {
    public:
        enum QuantMode
        {
            Signed,    // Bias toward DC
            Unsigned   // No bias
        };
        
        float processSample(float input, int bitDepth, float frequency,
                          QuantMode mode, float sampleRate)
        {
            // Sample rate reduction (sample and hold)
            sampleCounter += frequency;
            
            if (sampleCounter >= sampleRate)
            {
                sampleCounter -= sampleRate;
                heldSample = input;
            }
            
            // Bit depth reduction
            int levels = 1 << bitDepth;  // 2^bitDepth
            
            float quantized;
            if (mode == Signed)
            {
                // Signed: -1.0 to +1.0
                quantized = std::floor(heldSample * levels / 2.0f) / (levels / 2.0f);
            }
            else
            {
                // Unsigned: 0.0 to 1.0, then shift back
                float normalized = (heldSample + 1.0f) * 0.5f;
                quantized = std::floor(normalized * levels) / levels;
                quantized = quantized * 2.0f - 1.0f;
            }
            
            return quantized;
        }
        
    private:
        float heldSample = 0.0f;
        float sampleCounter = 0.0f;
    };
    
    class Distortion
    {
    public:
        enum Mode
        {
            Razor,   // Hard clipping
            Shape,   // Soft clipping (tanh)
            Fold,    // Wave folding
            Shift    // Rectification + octave shift
        };
        
        float processSample(float input, Mode mode, float drive, float tone)
        {
            // Apply drive
            float driven = input * drive;
            
            float output;
            
            switch (mode)
            {
                case Razor:
                    // Hard clipping
                    output = juce::jlimit(-1.0f, 1.0f, driven);
                    break;
                
                case Shape:
                    // Soft clipping (sigmoid)
                    output = std::tanh(driven);
                    break;
                
                case Fold:
                    // Wave folding
                    output = std::abs(std::fmod(driven + 1.0f, 4.0f) - 2.0f) - 1.0f;
                    break;
                
                case Shift:
                    // Rectification
                    output = std::abs(driven);
                    break;
            }
            
            // Apply tone control (simple high-shelf)
            output = toneFilter.processSample(output);
            toneFilter.setCoefficients(BiquadFilter::HighShelf, 48000.0f,
                                      4000.0f, 0.707f, tone);
            
            return output;
        }
        
    private:
        BiquadFilter toneFilter;
    };
    
    class EnvelopeFollower
    {
    public:
        // Track amplitude envelope for modulation
        
        void setParameters(float attackMs, float releaseMs, float sampleRate)
        {
            attackCoeff = std::exp(-1.0f / (attackMs * 0.001f * sampleRate));
            releaseCoeff = std::exp(-1.0f / (releaseMs * 0.001f * sampleRate));
        }
        
        float processSample(float input)
        {
            float inputLevel = std::abs(input);
            
            if (inputLevel > envelope)
                envelope = attackCoeff * envelope + (1.0f - attackCoeff) * inputLevel;
            else
                envelope = releaseCoeff * envelope + (1.0f - releaseCoeff) * inputLevel;
            
            return envelope;
        }
        
        float getEnvelope() const { return envelope; }
        
    private:
        float envelope = 0.0f;
        float attackCoeff = 0.99f;
        float releaseCoeff = 0.999f;
    };
};
"""
            }
        }
    
    def get_knowledge(self, category: str) -> dict:
        """Retrieve knowledge for a specific category"""
        return self.knowledge.get(category, {})
    
    def get_all_categories(self) -> list:
        """Get list of all knowledge categories"""
        return list(self.knowledge.keys())
