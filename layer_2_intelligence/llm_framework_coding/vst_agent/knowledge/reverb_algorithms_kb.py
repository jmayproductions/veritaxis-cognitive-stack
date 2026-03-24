"""Reverb Algorithms Knowledge Base.

Reverb implementations:
- Algorithmic reverb (Schroeder, FDN, diffusion)
- Early reflections (Room modeling, geometric)
- Convolution reverb (IR processing, partitioned)
- Reverb modulation (Shimmer, freeze, chorus)

Production-ready reverb DSP for JUCE VST.
"""

from typing import Dict, List, Optional

# Algorithmic Reverb
ALGORITHMIC_REVERB = {
    "schroeder_reverb": {
        "description": "Classic Schroeder reverb with parallel combs and series allpass",
        "features": ["Parallel combs", "Series allpass", "Diffusion"],
        "code": """
class AllPassFilter
{
public:
    void setSize(int delaySamples)
    {
        buffer.setSize(1, delaySamples);
        buffer.clear();
        writePos = 0;
    }
    
    void setFeedback(float fb)
    {
        feedback = juce::jlimit(-0.99f, 0.99f, fb);
    }
    
    float processSample(float input)
    {
        int readPos = writePos;
        float delayed = buffer.getSample(0, readPos);
        
        float output = -input + delayed;
        buffer.setSample(0, writePos, input + delayed * feedback);
        
        writePos = (writePos + 1) % buffer.getNumSamples();
        return output;
    }
    
private:
    juce::AudioBuffer<float> buffer;
    int writePos = 0;
    float feedback = 0.5f;
};

class CombFilter
{
public:
    void setSize(int delaySamples)
    {
        buffer.setSize(1, delaySamples);
        buffer.clear();
        writePos = 0;
    }
    
    void setFeedback(float fb)
    {
        feedback = juce::jlimit(0.0f, 0.99f, fb);
    }
    
    void setDamping(float damp)
    {
        damping = juce::jlimit(0.0f, 1.0f, damp);
    }
    
    float processSample(float input)
    {
        int readPos = writePos;
        float delayed = buffer.getSample(0, readPos);
        
        // Damped feedback
        filterStore = delayed * (1.0f - damping) + filterStore * damping;
        buffer.setSample(0, writePos, input + filterStore * feedback);
        
        writePos = (writePos + 1) % buffer.getNumSamples();
        return delayed;
    }
    
private:
    juce::AudioBuffer<float> buffer;
    int writePos = 0;
    float feedback = 0.5f;
    float damping = 0.5f;
    float filterStore = 0.0f;
};

class SchroederReverb
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        // Parallel comb filters (prime number delays)
        combs[0].setSize(1557);
        combs[1].setSize(1617);
        combs[2].setSize(1491);
        combs[3].setSize(1422);
        
        for (int i = 0; i < 4; ++i)
        {
            combs[i].setFeedback(0.84f);
            combs[i].setDamping(0.2f);
        }
        
        // Series allpass filters
        allpasses[0].setSize(225);
        allpasses[1].setSize(556);
        allpasses[2].setSize(441);
        allpasses[3].setSize(341);
        
        for (int i = 0; i < 4; ++i)
            allpasses[i].setFeedback(0.5f);
    }
    
    float processSample(float input)
    {
        float combSum = 0.0f;
        
        // Parallel comb filters
        for (int i = 0; i < 4; ++i)
            combSum += combs[i].processSample(input);
        
        combSum *= 0.25f;
        
        // Series allpass filters
        float output = combSum;
        for (int i = 0; i < 4; ++i)
            output = allpasses[i].processSample(output);
        
        return output;
    }
    
private:
    float sampleRate = 44100.0f;
    CombFilter combs[4];
    AllPassFilter allpasses[4];
};
"""
    },
    
    "fdn_reverb": {
        "description": "Feedback Delay Network reverb",
        "features": ["8-channel FDN", "Hadamard matrix", "Modal density"],
        "code": """
class FDNReverb
{
public:
    static constexpr int NUM_DELAYS = 8;
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        // Prime number delay lengths for diffusion
        int delayLengths[NUM_DELAYS] = {1051, 1123, 1237, 1361, 1481, 1619, 1747, 1873};
        
        for (int i = 0; i < NUM_DELAYS; ++i)
        {
            delayLines[i].setSize(1, delayLengths[i]);
            delayLines[i].clear();
            writePos[i] = 0;
            filterStore[i] = 0.0f;
        }
    }
    
    void setDecayTime(float seconds)
    {
        decayTime = juce::jmax(0.1f, seconds);
        updateFeedback();
    }
    
    void setDamping(float amount)
    {
        damping = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    float processSample(float input)
    {
        float delayOutputs[NUM_DELAYS];
        
        // Read from delay lines
        for (int i = 0; i < NUM_DELAYS; ++i)
        {
            int readPos = writePos[i];
            delayOutputs[i] = delayLines[i].getSample(0, readPos);
        }
        
        // Hadamard matrix feedback (8x8)
        float feedbackSignals[NUM_DELAYS];
        hadamardTransform(delayOutputs, feedbackSignals);
        
        // Write back to delay lines with damping
        for (int i = 0; i < NUM_DELAYS; ++i)
        {
            float signal = input + feedbackSignals[i] * feedback;
            
            // Damping filter
            filterStore[i] = signal * (1.0f - damping) + filterStore[i] * damping;
            
            delayLines[i].setSample(0, writePos[i], filterStore[i]);
            writePos[i] = (writePos[i] + 1) % delayLines[i].getNumSamples();
        }
        
        // Mix outputs
        float output = 0.0f;
        for (int i = 0; i < NUM_DELAYS; ++i)
            output += delayOutputs[i];
        
        return output / (float)NUM_DELAYS;
    }
    
private:
    void hadamardTransform(const float* input, float* output)
    {
        // 8x8 Hadamard matrix
        const float scale = 1.0f / std::sqrt(8.0f);
        output[0] = (input[0] + input[1] + input[2] + input[3] + input[4] + input[5] + input[6] + input[7]) * scale;
        output[1] = (input[0] - input[1] + input[2] - input[3] + input[4] - input[5] + input[6] - input[7]) * scale;
        output[2] = (input[0] + input[1] - input[2] - input[3] + input[4] + input[5] - input[6] - input[7]) * scale;
        output[3] = (input[0] - input[1] - input[2] + input[3] + input[4] - input[5] - input[6] + input[7]) * scale;
        output[4] = (input[0] + input[1] + input[2] + input[3] - input[4] - input[5] - input[6] - input[7]) * scale;
        output[5] = (input[0] - input[1] + input[2] - input[3] - input[4] + input[5] - input[6] + input[7]) * scale;
        output[6] = (input[0] + input[1] - input[2] - input[3] - input[4] - input[5] + input[6] + input[7]) * scale;
        output[7] = (input[0] - input[1] - input[2] + input[3] - input[4] + input[5] + input[6] - input[7]) * scale;
    }
    
    void updateFeedback()
    {
        feedback = std::pow(0.001f, 1.0f / (decayTime * sampleRate / 1500.0f));
    }
    
    float sampleRate = 44100.0f;
    juce::AudioBuffer<float> delayLines[NUM_DELAYS];
    int writePos[NUM_DELAYS];
    float filterStore[NUM_DELAYS];
    float feedback = 0.9f;
    float decayTime = 2.0f;
    float damping = 0.5f;
};
"""
    }
}

# Early Reflections
EARLY_REFLECTIONS = {
    "early_reflections": {
        "description": "Geometric early reflection modeling",
        "features": ["Room modeling", "Wall reflections", "Air absorption"],
        "code": """
class EarlyReflectionsProcessor
{
public:
    struct Reflection
    {
        float delayMs;
        float gain;
        int channel; // 0=left, 1=right
    };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        int maxDelay = static_cast<int>(sampleRate * 0.1f); // 100ms max
        delayBuffer.setSize(2, maxDelay);
        delayBuffer.clear();
        writePos = 0;
    }
    
    void setRoomSize(float width, float length, float height)
    {
        roomWidth = width;
        roomLength = length;
        roomHeight = height;
        generateReflections();
    }
    
    void setWallAbsorption(float absorption)
    {
        wallAbsorption = juce::jlimit(0.0f, 1.0f, absorption);
    }
    
    void processSample(float inputL, float inputR, float& outputL, float& outputR)
    {
        // Write input
        delayBuffer.setSample(0, writePos, inputL);
        delayBuffer.setSample(1, writePos, inputR);
        
        outputL = 0.0f;
        outputR = 0.0f;
        
        // Sum all reflections
        for (const auto& refl : reflections)
        {
            int delaySamples = static_cast<int>(refl.delayMs * 0.001f * sampleRate);
            int readPos = (writePos - delaySamples + delayBuffer.getNumSamples()) 
                         % delayBuffer.getNumSamples();
            
            float sample = delayBuffer.getSample(refl.channel, readPos) * refl.gain;
            
            if (refl.channel == 0)
                outputL += sample;
            else
                outputR += sample;
        }
        
        writePos = (writePos + 1) % delayBuffer.getNumSamples();
    }
    
private:
    void generateReflections()
    {
        reflections.clear();
        
        float speedOfSound = 343.0f; // m/s
        
        // First-order wall reflections
        // Left wall
        float distance = roomWidth;
        reflections.push_back({distance / speedOfSound * 1000.0f, 
                              calculateGain(distance), 0});
        
        // Right wall
        reflections.push_back({distance / speedOfSound * 1000.0f, 
                              calculateGain(distance), 1});
        
        // Front/back walls
        distance = roomLength;
        reflections.push_back({distance / speedOfSound * 1000.0f, 
                              calculateGain(distance), 0});
        reflections.push_back({distance / speedOfSound * 1000.0f, 
                              calculateGain(distance), 1});
        
        // Floor/ceiling
        distance = roomHeight;
        reflections.push_back({distance / speedOfSound * 1000.0f, 
                              calculateGain(distance), 0});
        reflections.push_back({distance / speedOfSound * 1000.0f, 
                              calculateGain(distance), 1});
    }
    
    float calculateGain(float distance)
    {
        // Distance attenuation + wall absorption
        float distanceGain = 1.0f / (1.0f + distance);
        float absorptionGain = 1.0f - wallAbsorption;
        return distanceGain * absorptionGain;
    }
    
    float sampleRate = 44100.0f;
    juce::AudioBuffer<float> delayBuffer;
    int writePos = 0;
    
    float roomWidth = 5.0f;
    float roomLength = 7.0f;
    float roomHeight = 3.0f;
    float wallAbsorption = 0.3f;
    
    std::vector<Reflection> reflections;
};
"""
    }
}

# Convolution Reverb
CONVOLUTION_REVERB = {
    "partitioned_convolution": {
        "description": "Efficient partitioned FFT convolution",
        "features": ["Overlap-add", "FFT-based", "Low latency"],
        "code": """
class PartitionedConvolution
{
public:
    void prepare(double sampleRate, int blockSize)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        this->blockSize = blockSize;
        
        fftOrder = static_cast<int>(std::ceil(std::log2(blockSize * 2)));
        fftSize = 1 << fftOrder;
        
        fft = std::make_unique<juce::dsp::FFT>(fftOrder);
        
        inputBuffer.resize(fftSize * 2, 0.0f);
        outputBuffer.resize(fftSize * 2, 0.0f);
        overlapBuffer.resize(fftSize, 0.0f);
    }
    
    void loadImpulseResponse(const float* ir, int irLength)
    {
        irPartitions.clear();
        
        int numPartitions = (irLength + blockSize - 1) / blockSize;
        
        for (int p = 0; p < numPartitions; ++p)
        {
            std::vector<float> partition(fftSize * 2, 0.0f);
            
            int offset = p * blockSize;
            int length = juce::jmin(blockSize, irLength - offset);
            
            for (int i = 0; i < length; ++i)
                partition[i] = ir[offset + i];
            
            fft->performRealOnlyForwardTransform(partition.data());
            irPartitions.push_back(partition);
        }
    }
    
    void process(const float* input, float* output, int numSamples)
    {
        for (int i = 0; i < numSamples; ++i)
        {
            inputBuffer[bufferPos++] = input[i];
            
            if (bufferPos >= blockSize)
            {
                processBlock();
                bufferPos = 0;
            }
            
            output[i] = outputBuffer[outputPos++];
            if (outputPos >= blockSize)
                outputPos = 0;
        }
    }
    
private:
    void processBlock()
    {
        // Prepare FFT input
        std::vector<float> fftInput(fftSize * 2, 0.0f);
        std::copy(inputBuffer.begin(), inputBuffer.begin() + blockSize, fftInput.begin());
        
        fft->performRealOnlyForwardTransform(fftInput.data());
        
        // Convolve with each IR partition
        std::vector<float> convResult(fftSize * 2, 0.0f);
        
        for (const auto& irPartition : irPartitions)
        {
            // Complex multiplication
            for (int i = 0; i < fftSize; ++i)
            {
                float realA = fftInput[i];
                float imagA = fftInput[i + fftSize];
                float realB = irPartition[i];
                float imagB = irPartition[i + fftSize];
                
                convResult[i] += realA * realB - imagA * imagB;
                convResult[i + fftSize] += realA * imagB + imagA * realB;
            }
        }
        
        fft->performRealOnlyInverseTransform(convResult.data());
        
        // Overlap-add
        for (int i = 0; i < blockSize; ++i)
        {
            outputBuffer[i] = convResult[i] + overlapBuffer[i];
            overlapBuffer[i] = convResult[i + blockSize];
        }
    }
    
    float sampleRate = 44100.0f;
    int blockSize = 512;
    int fftOrder = 10;
    int fftSize = 1024;
    
    std::unique_ptr<juce::dsp::FFT> fft;
    std::vector<float> inputBuffer;
    std::vector<float> outputBuffer;
    std::vector<float> overlapBuffer;
    std::vector<std::vector<float>> irPartitions;
    
    int bufferPos = 0;
    int outputPos = 0;
};
"""
    }
}

# Reverb Modulation
REVERB_MODULATION = {
    "shimmer_reverb": {
        "description": "Shimmer reverb with pitch shifting",
        "features": ["Pitch shifting", "Ethereal effect", "Feedback"],
        "code": """
class ShimmerReverb
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        delayBuffer.setSize(1, static_cast<int>(sampleRate * 2.0f));
        delayBuffer.clear();
        writePos = 0;
        
        reverb.prepare(sampleRate);
    }
    
    void setShimmerAmount(float amount)
    {
        shimmerAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setPitchShift(float semitones)
    {
        pitchShift = semitones;
        pitchRatio = std::pow(2.0f, semitones / 12.0f);
    }
    
    float processSample(float input)
    {
        // Read with pitch shift
        float readPos = writePos - (sampleRate * 0.5f) / pitchRatio;
        if (readPos < 0) readPos += delayBuffer.getNumSamples();
        
        int readPosInt = static_cast<int>(readPos);
        float frac = readPos - readPosInt;
        
        int nextPos = (readPosInt + 1) % delayBuffer.getNumSamples();
        float delayed = delayBuffer.getSample(0, readPosInt) * (1.0f - frac) +
                       delayBuffer.getSample(0, nextPos) * frac;
        
        // Shimmer feedback
        float feedback = delayed * shimmerAmount * 0.7f;
        delayBuffer.setSample(0, writePos, input + feedback);
        
        writePos = (writePos + 1) % delayBuffer.getNumSamples();
        
        // Process through reverb
        float output = reverb.processSample(input + delayed * shimmerAmount);
        
        return output;
    }
    
private:
    float sampleRate = 44100.0f;
    juce::AudioBuffer<float> delayBuffer;
    int writePos = 0;
    
    float shimmerAmount = 0.5f;
    float pitchShift = 12.0f;
    float pitchRatio = 2.0f;
    
    SchroederReverb reverb;
};
"""
    },
    
    "freeze_reverb": {
        "description": "Freeze reverb with infinite sustain",
        "features": ["Infinite decay", "Unity gain feedback"],
        "code": """
class FreezeReverb
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        fdn.prepare(sampleRate);
    }
    
    void setFreeze(bool shouldFreeze)
    {
        freeze = shouldFreeze;
        
        if (freeze)
            fdn.setDecayTime(100.0f); // Very long decay
        else
            fdn.setDecayTime(2.0f);
    }
    
    float processSample(float input)
    {
        float reverbInput = freeze ? 0.0f : input;
        return fdn.processSample(reverbInput);
    }
    
private:
    float sampleRate = 44100.0f;
    FDNReverb fdn;
    bool freeze = false;
};
"""
    }
}


class ReverbAlgorithmsKnowledgeBase:
    """Knowledge base for reverb algorithms."""
    
    def __init__(self):
        self.algorithmic = ALGORITHMIC_REVERB
        self.early_reflections = EARLY_REFLECTIONS
        self.convolution = CONVOLUTION_REVERB
        self.modulation = REVERB_MODULATION
    
    def get_schroeder_reverb(self) -> Optional[Dict]:
        """Get Schroeder reverb."""
        return self.algorithmic.get("schroeder_reverb")
    
    def get_fdn_reverb(self) -> Optional[Dict]:
        """Get FDN reverb."""
        return self.algorithmic.get("fdn_reverb")
    
    def get_early_reflections(self) -> Optional[Dict]:
        """Get early reflections processor."""
        return self.early_reflections.get("early_reflections")
    
    def get_partitioned_convolution(self) -> Optional[Dict]:
        """Get partitioned convolution."""
        return self.convolution.get("partitioned_convolution")
    
    def get_shimmer_reverb(self) -> Optional[Dict]:
        """Get shimmer reverb."""
        return self.modulation.get("shimmer_reverb")
    
    def get_freeze_reverb(self) -> Optional[Dict]:
        """Get freeze reverb."""
        return self.modulation.get("freeze_reverb")
    
    def list_reverb_types(self) -> List[str]:
        """List reverb types."""
        return ["Schroeder", "FDN", "Convolution", "Shimmer", "Freeze"]


__all__ = [
    'ALGORITHMIC_REVERB',
    'EARLY_REFLECTIONS',
    'CONVOLUTION_REVERB',
    'REVERB_MODULATION',
    'ReverbAlgorithmsKnowledgeBase'
]
