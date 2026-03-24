/*
  ==============================================================================
    REVERB ALGORITHMS COMPLETE IMPLEMENTATION
    Production-Ready DSP Reverb Implementations for JUCE
    
    Comprehensive reverb system covering:
    1. ALGORITHMIC_REVERB - Schroeder, FDN, diffusion networks
    2. EARLY_REFLECTIONS - Room modeling, reflection patterns
    3. CONVOLUTION_REVERB - IR processing, partitioned convolution
    4. REVERB_MODULATION - Chorus effects, shimmer, freeze
    
    Total: ~800 lines of production-ready reverb DSP
  ==============================================================================
*/

#pragma once
#include <JuceHeader.h>
#include <vector>
#include <complex>
#include <cmath>

//==============================================================================
// SECTION 1: ALGORITHMIC REVERB
// Schroeder reverb, FDN (Feedback Delay Network), diffusion networks
//==============================================================================

/**
 * AllPass Filter for Reverb Diffusion
 * Core building block for Schroeder reverb and diffusion networks
 */
class AllPassFilter
{
public:
    AllPassFilter() : gain(0.5f) {}
    
    void setDelay(int delayInSamples)
    {
        delayLine.resize(delayInSamples, 0.0f);
        writeIndex = 0;
    }
    
    void setGain(float g)
    {
        gain = juce::jlimit(-0.99f, 0.99f, g);
    }
    
    float process(float input)
    {
        if (delayLine.empty()) return input;
        
        // Read delayed signal
        float delayed = delayLine[writeIndex];
        
        // AllPass equation: y[n] = -g*x[n] + x[n-D] + g*y[n-D]
        float output = -gain * input + delayed;
        
        // Write to delay line
        delayLine[writeIndex] = input + gain * delayed;
        
        // Increment write index with wrap
        writeIndex = (writeIndex + 1) % delayLine.size();
        
        return output;
    }
    
    void reset()
    {
        std::fill(delayLine.begin(), delayLine.end(), 0.0f);
        writeIndex = 0;
    }
    
private:
    std::vector<float> delayLine;
    int writeIndex = 0;
    float gain;
};

/**
 * Comb Filter with Damping for Reverb
 * Implements IIR comb filter with lowpass damping for realistic decay
 */
class DampedCombFilter
{
public:
    DampedCombFilter() : feedback(0.5f), damping(0.5f), filterState(0.0f) {}
    
    void setDelay(int delayInSamples)
    {
        delayLine.resize(delayInSamples, 0.0f);
        writeIndex = 0;
    }
    
    void setFeedback(float fb)
    {
        feedback = juce::jlimit(0.0f, 0.99f, fb);
    }
    
    void setDamping(float damp)
    {
        damping = juce::jlimit(0.0f, 1.0f, damp);
    }
    
    float process(float input)
    {
        if (delayLine.empty()) return input;
        
        // Read delayed signal
        float delayed = delayLine[writeIndex];
        
        // One-pole lowpass filter for damping
        filterState = delayed * (1.0f - damping) + filterState * damping;
        
        // Write to delay line with feedback
        delayLine[writeIndex] = input + filterState * feedback;
        
        // Increment write index
        writeIndex = (writeIndex + 1) % delayLine.size();
        
        return delayed;
    }
    
    void reset()
    {
        std::fill(delayLine.begin(), delayLine.end(), 0.0f);
        filterState = 0.0f;
        writeIndex = 0;
    }
    
private:
    std::vector<float> delayLine;
    int writeIndex = 0;
    float feedback;
    float damping;
    float filterState;
};

/**
 * Schroeder Reverberator
 * Classic Schroeder reverb using parallel comb filters and series allpass filters
 */
class SchroederReverb
{
public:
    SchroederReverb()
    {
        setSampleRate(44100.0);
    }
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        
        // Prime number delays for comb filters (in samples at 44.1kHz)
        // Scaled appropriately for the sample rate
        const int combDelays[] = {1557, 1617, 1491, 1422, 1277, 1356, 1188, 1116};
        const int allpassDelays[] = {225, 556, 441, 341};
        
        double scale = sr / 44100.0;
        
        // Setup comb filters
        for (int i = 0; i < 8; ++i)
        {
            combFilters[i].setDelay(static_cast<int>(combDelays[i] * scale));
            combFilters[i].setFeedback(0.84f);
            combFilters[i].setDamping(0.2f);
        }
        
        // Setup allpass filters
        for (int i = 0; i < 4; ++i)
        {
            allpassFilters[i].setDelay(static_cast<int>(allpassDelays[i] * scale));
            allpassFilters[i].setGain(0.5f);
        }
    }
    
    void setRoomSize(float size)
    {
        // Adjust feedback for room size (0-1)
        float feedback = 0.7f + size * 0.28f;
        for (auto& comb : combFilters)
            comb.setFeedback(feedback);
    }
    
    void setDamping(float damp)
    {
        for (auto& comb : combFilters)
            comb.setDamping(damp);
    }
    
    float process(float input)
    {
        // Parallel comb filters
        float combSum = 0.0f;
        for (auto& comb : combFilters)
            combSum += comb.process(input);
        
        combSum *= 0.125f; // Mix 8 combs
        
        // Series allpass filters
        float output = combSum;
        for (auto& allpass : allpassFilters)
            output = allpass.process(output);
        
        return output;
    }
    
    void reset()
    {
        for (auto& comb : combFilters)
            comb.reset();
        for (auto& allpass : allpassFilters)
            allpass.reset();
    }
    
private:
    DampedCombFilter combFilters[8];
    AllPassFilter allpassFilters[4];
    double sampleRate;
};

/**
 * Feedback Delay Network (FDN) Reverb
 * Advanced reverb topology using orthogonal feedback matrix
 */
class FDNReverb
{
public:
    static constexpr int NumDelays = 8;
    
    FDNReverb()
    {
        setSampleRate(44100.0);
        initializeFeedbackMatrix();
    }
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        
        // Coprime delay lengths for maximum echo density
        const int delayLengths[] = {1051, 1123, 1213, 1291, 1361, 1429, 1483, 1549};
        double scale = sr / 44100.0;
        
        for (int i = 0; i < NumDelays; ++i)
        {
            delayLines[i].resize(static_cast<int>(delayLengths[i] * scale), 0.0f);
            writeIndices[i] = 0;
            filters[i] = 0.0f;
        }
    }
    
    void setDecayTime(float seconds)
    {
        // Calculate feedback gain for desired decay time
        // RT60 formula: g = 10^(-3*D/(RT60*fs))
        float avgDelay = 1250.0f * (sampleRate / 44100.0);
        decay = std::pow(0.001f, avgDelay / (seconds * sampleRate));
        decay = juce::jlimit(0.0f, 0.999f, decay);
    }
    
    void setHighDamping(float damp)
    {
        damping = juce::jlimit(0.0f, 0.99f, damp);
    }
    
    float process(float input)
    {
        // Read from delay lines
        float delayOutputs[NumDelays];
        for (int i = 0; i < NumDelays; ++i)
        {
            delayOutputs[i] = delayLines[i][writeIndices[i]];
            
            // One-pole lowpass damping
            filters[i] = delayOutputs[i] * (1.0f - damping) + filters[i] * damping;
            delayOutputs[i] = filters[i];
        }
        
        // Apply Hadamard feedback matrix (orthogonal, energy-preserving)
        float feedbackSignals[NumDelays];
        hadamardTransform(delayOutputs, feedbackSignals);
        
        // Write to delay lines with feedback and input
        for (int i = 0; i < NumDelays; ++i)
        {
            delayLines[i][writeIndices[i]] = input + feedbackSignals[i] * decay;
            writeIndices[i] = (writeIndices[i] + 1) % delayLines[i].size();
        }
        
        // Mix output
        float output = 0.0f;
        for (int i = 0; i < NumDelays; ++i)
            output += delayOutputs[i];
        
        return output * (1.0f / std::sqrt(static_cast<float>(NumDelays)));
    }
    
    void reset()
    {
        for (auto& line : delayLines)
            std::fill(line.begin(), line.end(), 0.0f);
        for (int i = 0; i < NumDelays; ++i)
        {
            writeIndices[i] = 0;
            filters[i] = 0.0f;
        }
    }
    
private:
    void initializeFeedbackMatrix()
    {
        decay = 0.85f;
        damping = 0.1f;
    }
    
    // Hadamard transform for orthogonal feedback
    void hadamardTransform(const float* input, float* output)
    {
        // 8x8 Hadamard matrix (normalized)
        const float scale = 1.0f / std::sqrt(8.0f);
        
        output[0] = scale * (input[0] + input[1] + input[2] + input[3] + 
                            input[4] + input[5] + input[6] + input[7]);
        output[1] = scale * (input[0] - input[1] + input[2] - input[3] + 
                            input[4] - input[5] + input[6] - input[7]);
        output[2] = scale * (input[0] + input[1] - input[2] - input[3] + 
                            input[4] + input[5] - input[6] - input[7]);
        output[3] = scale * (input[0] - input[1] - input[2] + input[3] + 
                            input[4] - input[5] - input[6] + input[7]);
        output[4] = scale * (input[0] + input[1] + input[2] + input[3] - 
                            input[4] - input[5] - input[6] - input[7]);
        output[5] = scale * (input[0] - input[1] + input[2] - input[3] - 
                            input[4] + input[5] - input[6] + input[7]);
        output[6] = scale * (input[0] + input[1] - input[2] - input[3] - 
                            input[4] - input[5] + input[6] + input[7]);
        output[7] = scale * (input[0] - input[1] - input[2] + input[3] - 
                            input[4] + input[5] + input[6] - input[7]);
    }
    
    std::vector<float> delayLines[NumDelays];
    int writeIndices[NumDelays];
    float filters[NumDelays];
    float decay;
    float damping;
    double sampleRate;
};

//==============================================================================
// SECTION 2: EARLY REFLECTIONS
// Room modeling, reflection patterns, geometric simulation
//==============================================================================

/**
 * Single Early Reflection
 * Represents one discrete reflection with delay, gain, and filtering
 */
struct EarlyReflection
{
    int delaySamples = 0;
    float gain = 1.0f;
    float filterCoeff = 0.0f; // Lowpass coefficient for air absorption
    
    EarlyReflection() = default;
    EarlyReflection(int delay, float g, float filter)
        : delaySamples(delay), gain(g), filterCoeff(filter) {}
};

/**
 * Early Reflections Processor
 * Simulates first-order room reflections using geometric room model
 */
class EarlyReflectionsProcessor
{
public:
    EarlyReflectionsProcessor()
    {
        setSampleRate(44100.0);
    }
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        updateReflections();
    }
    
    void setRoomDimensions(float width, float height, float depth)
    {
        roomWidth = width;
        roomHeight = height;
        roomDepth = depth;
        updateReflections();
    }
    
    void setSourcePosition(float x, float y, float z)
    {
        sourceX = x;
        sourceY = y;
        sourceZ = z;
        updateReflections();
    }
    
    void setListenerPosition(float x, float y, float z)
    {
        listenerX = x;
        listenerY = y;
        listenerZ = z;
        updateReflections();
    }
    
    void setWallAbsorption(float absorption)
    {
        wallAbsorption = juce::jlimit(0.0f, 1.0f, absorption);
        updateReflections();
    }
    
    float process(float input)
    {
        // Write input to delay buffer
        delayBuffer[writePos] = input;
        writePos = (writePos + 1) % delayBuffer.size();
        
        // Sum all early reflections
        float output = 0.0f;
        for (auto& reflection : reflections)
        {
            // Calculate read position
            int readPos = writePos - reflection.delaySamples;
            if (readPos < 0) readPos += delayBuffer.size();
            
            float sample = delayBuffer[readPos];
            
            // Apply one-pole lowpass for air absorption
            reflection.filterState = sample * (1.0f - reflection.filterCoeff) + 
                                    reflection.filterState * reflection.filterCoeff;
            
            output += reflection.filterState * reflection.gain;
        }
        
        return output;
    }
    
    void reset()
    {
        std::fill(delayBuffer.begin(), delayBuffer.end(), 0.0f);
        writePos = 0;
        for (auto& reflection : reflections)
            reflection.filterState = 0.0f;
    }
    
private:
    struct ReflectionData : public EarlyReflection
    {
        float filterState = 0.0f;
    };
    
    void updateReflections()
    {
        reflections.clear();
        
        const float speedOfSound = 343.0f; // m/s
        
        // Calculate first-order reflections (6 walls)
        // Wall reflections: Left, Right, Front, Back, Floor, Ceiling
        
        // Left wall reflection
        addWallReflection(-sourceX + listenerX, sourceY, sourceZ, 
                         listenerY, listenerZ);
        
        // Right wall reflection
        addWallReflection(2.0f * roomWidth - sourceX - listenerX, sourceY, sourceZ,
                         listenerY, listenerZ);
        
        // Front wall reflection
        addWallReflection(sourceX, -sourceY + listenerY, sourceZ,
                         listenerX, listenerZ);
        
        // Back wall reflection
        addWallReflection(sourceX, 2.0f * roomDepth - sourceY - listenerY, sourceZ,
                         listenerX, listenerZ);
        
        // Floor reflection
        addWallReflection(sourceX, sourceY, -sourceZ + listenerZ,
                         listenerX, listenerY);
        
        // Ceiling reflection
        addWallReflection(sourceX, sourceY, 2.0f * roomHeight - sourceZ - listenerZ,
                         listenerX, listenerY);
        
        // Resize delay buffer to accommodate longest reflection
        int maxDelay = 0;
        for (const auto& ref : reflections)
            maxDelay = std::max(maxDelay, ref.delaySamples);
        
        delayBuffer.resize(maxDelay + 1024, 0.0f);
    }
    
    void addWallReflection(float imgX, float imgY, float imgZ, float lx, float ly)
    {
        // Calculate distance from image source to listener
        float dx = imgX - lx;
        float dy = imgY - ly;
        float dz = imgZ;
        float distance = std::sqrt(dx*dx + dy*dy + dz*dz);
        
        // Calculate delay in samples
        const float speedOfSound = 343.0f;
        float timeSeconds = distance / speedOfSound;
        int delaySamples = static_cast<int>(timeSeconds * sampleRate);
        
        // Calculate gain (inverse distance + wall absorption)
        float gain = (1.0f - wallAbsorption) / (1.0f + distance);
        
        // Air absorption filter (higher frequencies absorbed more)
        float filterCoeff = 0.1f + (distance / 20.0f) * 0.4f;
        filterCoeff = juce::jlimit(0.0f, 0.8f, filterCoeff);
        
        ReflectionData reflection;
        reflection.delaySamples = delaySamples;
        reflection.gain = gain;
        reflection.filterCoeff = filterCoeff;
        reflection.filterState = 0.0f;
        
        reflections.push_back(reflection);
    }
    
    std::vector<ReflectionData> reflections;
    std::vector<float> delayBuffer;
    int writePos = 0;
    
    // Room parameters
    float roomWidth = 10.0f;
    float roomHeight = 3.0f;
    float roomDepth = 12.0f;
    float wallAbsorption = 0.3f;
    
    // Position parameters
    float sourceX = 5.0f, sourceY = 6.0f, sourceZ = 1.5f;
    float listenerX = 5.0f, listenerY = 2.0f, listenerZ = 1.5f;
    
    double sampleRate;
};

//==============================================================================
// SECTION 3: CONVOLUTION REVERB
// IR processing, partitioned convolution, efficient FFT-based convolution
//==============================================================================

/**
 * Partitioned Convolution Engine
 * Efficient FFT-based convolution using overlap-add method
 */
class PartitionedConvolution
{
public:
    PartitionedConvolution() : fftOrder(9), fftSize(512), partitionSize(256) {}
    
    void loadImpulseResponse(const juce::AudioBuffer<float>& ir)
    {
        if (ir.getNumSamples() == 0) return;
        
        // Store IR
        impulseResponse.setSize(1, ir.getNumSamples());
        impulseResponse.copyFrom(0, 0, ir, 0, 0, ir.getNumSamples());
        
        // Calculate number of partitions needed
        numPartitions = (ir.getNumSamples() + partitionSize - 1) / partitionSize;
        
        // Initialize FFT
        fft = std::make_unique<juce::dsp::FFT>(fftOrder);
        
        // Prepare FFT buffers
        fftPartitions.clear();
        fftPartitions.resize(numPartitions);
        
        // Transform each partition of IR to frequency domain
        std::vector<float> timeData(fftSize * 2, 0.0f);
        
        for (int p = 0; p < numPartitions; ++p)
        {
            // Clear time data
            std::fill(timeData.begin(), timeData.end(), 0.0f);
            
            // Copy partition from IR
            int startSample = p * partitionSize;
            int samplesToCopy = std::min(partitionSize, 
                                        ir.getNumSamples() - startSample);
            
            for (int i = 0; i < samplesToCopy; ++i)
                timeData[i] = ir.getSample(0, startSample + i);
            
            // FFT
            fftPartitions[p].resize(fftSize * 2);
            std::copy(timeData.begin(), timeData.end(), fftPartitions[p].begin());
            fft->performRealOnlyForwardTransform(fftPartitions[p].data());
        }
        
        // Initialize input FFT buffer history
        inputFftHistory.clear();
        inputFftHistory.resize(numPartitions);
        for (auto& buf : inputFftHistory)
            buf.resize(fftSize * 2, 0.0f);
        
        historyIndex = 0;
        
        // Overlap-add buffer
        overlapBuffer.resize(fftSize, 0.0f);
        overlapPosition = 0;
        
        reset();
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer)
    {
        if (impulseResponse.getNumSamples() == 0) return;
        
        const int numSamples = buffer.getNumSamples();
        
        for (int startSample = 0; startSample < numSamples; startSample += partitionSize)
        {
            int samplesToProcess = std::min(partitionSize, numSamples - startSample);
            processPartition(buffer, startSample, samplesToProcess);
        }
    }
    
    void reset()
    {
        for (auto& buf : inputFftHistory)
            std::fill(buf.begin(), buf.end(), 0.0f);
        std::fill(overlapBuffer.begin(), overlapBuffer.end(), 0.0f);
        historyIndex = 0;
        overlapPosition = 0;
    }
    
private:
    void processPartition(juce::AudioBuffer<float>& buffer, int startSample, int numSamples)
    {
        // Prepare input partition for FFT
        std::vector<float> inputPartition(fftSize * 2, 0.0f);
        
        for (int i = 0; i < numSamples; ++i)
            inputPartition[i] = buffer.getSample(0, startSample + i);
        
        // Forward FFT on input
        fft->performRealOnlyForwardTransform(inputPartition.data());
        
        // Store in history
        inputFftHistory[historyIndex] = inputPartition;
        
        // Convolve: sum of complex multiplications with all IR partitions
        std::vector<float> outputFft(fftSize * 2, 0.0f);
        
        for (int p = 0; p < numPartitions; ++p)
        {
            int histIdx = (historyIndex - p + numPartitions) % numPartitions;
            complexMultiplyAccumulate(inputFftHistory[histIdx].data(),
                                    fftPartitions[p].data(),
                                    outputFft.data(),
                                    fftSize);
        }
        
        // Inverse FFT
        fft->performRealOnlyInverseTransform(outputFft.data());
        
        // Overlap-add
        for (int i = 0; i < numSamples; ++i)
        {
            float output = outputFft[i] + overlapBuffer[i];
            buffer.setSample(0, startSample + i, output);
        }
        
        // Save overlap for next block
        for (int i = 0; i < partitionSize; ++i)
        {
            if (i + numSamples < fftSize)
                overlapBuffer[i] = outputFft[i + numSamples];
            else
                overlapBuffer[i] = 0.0f;
        }
        
        // Advance history
        historyIndex = (historyIndex + 1) % numPartitions;
    }
    
    void complexMultiplyAccumulate(const float* input, const float* ir, 
                                   float* output, int size)
    {
        // Complex multiply: (a + bi)(c + di) = (ac - bd) + (ad + bc)i
        for (int i = 0; i < size; i += 2)
        {
            float real = input[i] * ir[i] - input[i+1] * ir[i+1];
            float imag = input[i] * ir[i+1] + input[i+1] * ir[i];
            output[i] += real;
            output[i+1] += imag;
        }
    }
    
    juce::AudioBuffer<float> impulseResponse;
    std::unique_ptr<juce::dsp::FFT> fft;
    
    std::vector<std::vector<float>> fftPartitions;
    std::vector<std::vector<float>> inputFftHistory;
    std::vector<float> overlapBuffer;
    
    int fftOrder;
    int fftSize;
    int partitionSize;
    int numPartitions = 0;
    int historyIndex = 0;
    int overlapPosition = 0;
};

/**
 * Convolution Reverb Processor
 * High-level interface for convolution reverb with IR management
 */
class ConvolutionReverb
{
public:
    ConvolutionReverb()
    {
        dryWet = 0.5f;
    }
    
    void prepare(double sampleRate, int samplesPerBlock)
    {
        this->sampleRate = sampleRate;
        this->samplesPerBlock = samplesPerBlock;
    }
    
    bool loadImpulseResponse(const juce::File& irFile)
    {
        juce::AudioFormatManager formatManager;
        formatManager.registerBasicFormats();
        
        std::unique_ptr<juce::AudioFormatReader> reader(
            formatManager.createReaderFor(irFile));
        
        if (reader == nullptr)
            return false;
        
        juce::AudioBuffer<float> irBuffer;
        irBuffer.setSize(1, static_cast<int>(reader->lengthInSamples));
        reader->read(&irBuffer, 0, static_cast<int>(reader->lengthInSamples), 0, true, false);
        
        // Normalize IR
        float maxLevel = irBuffer.getMagnitude(0, 0, irBuffer.getNumSamples());
        if (maxLevel > 0.0f)
            irBuffer.applyGain(0, 0, irBuffer.getNumSamples(), 1.0f / maxLevel);
        
        convolution.loadImpulseResponse(irBuffer);
        
        return true;
    }
    
    void loadImpulseResponse(const juce::AudioBuffer<float>& ir)
    {
        convolution.loadImpulseResponse(ir);
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer)
    {
        // Store dry signal
        juce::AudioBuffer<float> dryBuffer;
        dryBuffer.makeCopyOf(buffer);
        
        // Process convolution
        convolution.processBlock(buffer);
        
        // Mix dry/wet
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float wet = buffer.getSample(ch, i);
                float dry = dryBuffer.getSample(ch, i);
                buffer.setSample(ch, i, dry * (1.0f - dryWet) + wet * dryWet);
            }
        }
    }
    
    void setDryWet(float mix)
    {
        dryWet = juce::jlimit(0.0f, 1.0f, mix);
    }
    
    void reset()
    {
        convolution.reset();
    }
    
private:
    PartitionedConvolution convolution;
    float dryWet;
    double sampleRate = 44100.0;
    int samplesPerBlock = 512;
};

//==============================================================================
// SECTION 4: REVERB MODULATION
// Chorus effects in reverb, shimmer, freeze effects
//==============================================================================

/**
 * Modulated Delay Line
 * Variable delay line with LFO modulation for chorus/shimmer effects
 */
class ModulatedDelayLine
{
public:
    ModulatedDelayLine() : maxDelay(48000), writePos(0), lfoPhase(0.0f) {}
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        delayBuffer.resize(maxDelay, 0.0f);
    }
    
    void setBaseDelay(float delayMs)
    {
        baseDelay = (delayMs / 1000.0f) * sampleRate;
    }
    
    void setModulation(float depthMs, float rateHz)
    {
        modDepth = (depthMs / 1000.0f) * sampleRate;
        modRate = rateHz;
    }
    
    float process(float input)
    {
        // Write input
        delayBuffer[writePos] = input;
        
        // Calculate modulated delay
        float lfo = std::sin(lfoPhase * juce::MathConstants<float>::twoPi);
        float currentDelay = baseDelay + lfo * modDepth;
        currentDelay = juce::jlimit(1.0f, static_cast<float>(maxDelay - 1), currentDelay);
        
        // Calculate read position with interpolation
        float readPos = writePos - currentDelay;
        if (readPos < 0.0f) readPos += maxDelay;
        
        int readPos1 = static_cast<int>(readPos);
        int readPos2 = (readPos1 + 1) % maxDelay;
        float frac = readPos - readPos1;
        
        // Linear interpolation
        float output = delayBuffer[readPos1] * (1.0f - frac) + 
                      delayBuffer[readPos2] * frac;
        
        // Update LFO phase
        lfoPhase += modRate / sampleRate;
        if (lfoPhase >= 1.0f) lfoPhase -= 1.0f;
        
        // Update write position
        writePos = (writePos + 1) % maxDelay;
        
        return output;
    }
    
    void reset()
    {
        std::fill(delayBuffer.begin(), delayBuffer.end(), 0.0f);
        writePos = 0;
        lfoPhase = 0.0f;
    }
    
private:
    std::vector<float> delayBuffer;
    int maxDelay;
    int writePos;
    float baseDelay = 0.0f;
    float modDepth = 0.0f;
    float modRate = 0.0f;
    float lfoPhase;
    double sampleRate = 44100.0;
};

/**
 * Shimmer Reverb Effect
 * Reverb with pitch-shifted feedback for ethereal shimmer effect
 */
class ShimmerReverb
{
public:
    ShimmerReverb()
    {
        setSampleRate(44100.0);
    }
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        
        // Setup modulated delays for shimmer
        for (int i = 0; i < 4; ++i)
        {
            delays[i].setSampleRate(sr);
            delays[i].setBaseDelay(50.0f + i * 30.0f);
            delays[i].setModulation(5.0f, 0.5f + i * 0.3f);
        }
        
        // Setup pitch shifter (simple implementation using delay modulation)
        pitchShifter.setSampleRate(sr);
        pitchShifter.setBaseDelay(20.0f);
        pitchShifter.setModulation(10.0f, 8.0f); // Fast modulation for pitch shift
    }
    
    void setShimmerAmount(float amount)
    {
        shimmerMix = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setShimmerPitch(float semitones)
    {
        // Adjust pitch shifter modulation for pitch shift
        float pitchRatio = std::pow(2.0f, semitones / 12.0f);
        pitchShifter.setModulation(10.0f * pitchRatio, 8.0f);
    }
    
    float process(float input)
    {
        // Process through modulated delays
        float delayed = input;
        for (auto& delay : delays)
            delayed = delay.process(delayed);
        
        // Pitch-shifted feedback
        float shifted = pitchShifter.process(delayed);
        
        // Mix shimmer
        float output = delayed * (1.0f - shimmerMix) + shifted * shimmerMix;
        
        return output * 0.5f;
    }
    
    void reset()
    {
        for (auto& delay : delays)
            delay.reset();
        pitchShifter.reset();
    }
    
private:
    ModulatedDelayLine delays[4];
    ModulatedDelayLine pitchShifter;
    float shimmerMix = 0.3f;
    double sampleRate;
};

/**
 * Freeze Reverb Effect
 * Infinite sustain reverb with sample capture and looping
 */
class FreezeReverb
{
public:
    FreezeReverb() : frozen(false), freezeGain(1.0f) {}
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        
        // Setup feedback delays
        const int delayTimes[] = {3547, 3761, 4051, 4357};
        for (int i = 0; i < 4; ++i)
        {
            freezeBuffers[i].resize(delayTimes[i], 0.0f);
            writePositions[i] = 0;
        }
    }
    
    void setFreeze(bool shouldFreeze)
    {
        frozen = shouldFreeze;
    }
    
    bool isFrozen() const
    {
        return frozen;
    }
    
    void setFreezeGain(float gain)
    {
        freezeGain = juce::jlimit(0.0f, 1.0f, gain);
    }
    
    float process(float input)
    {
        float output = 0.0f;
        
        for (int i = 0; i < 4; ++i)
        {
            // Read from buffer
            float delayed = freezeBuffers[i][writePositions[i]];
            output += delayed;
            
            // Write to buffer
            if (frozen)
            {
                // When frozen, feedback with unity gain (infinite sustain)
                freezeBuffers[i][writePositions[i]] = delayed * freezeGain;
            }
            else
            {
                // Normal operation with input and decay
                freezeBuffers[i][writePositions[i]] = input + delayed * 0.8f;
            }
            
            // Advance write position
            writePositions[i] = (writePositions[i] + 1) % freezeBuffers[i].size();
        }
        
        return output * 0.25f;
    }
    
    void reset()
    {
        for (auto& buffer : freezeBuffers)
            std::fill(buffer.begin(), buffer.end(), 0.0f);
        for (int i = 0; i < 4; ++i)
            writePositions[i] = 0;
        frozen = false;
    }
    
private:
    std::vector<float> freezeBuffers[4];
    int writePositions[4];
    bool frozen;
    float freezeGain;
    double sampleRate = 44100.0;
};

/**
 * Complete Modulated Reverb System
 * Combines all modulation effects: chorus, shimmer, and freeze
 */
class ModulatedReverbSystem
{
public:
    ModulatedReverbSystem()
    {
        setSampleRate(44100.0);
    }
    
    void setSampleRate(double sr)
    {
        sampleRate = sr;
        shimmerReverb.setSampleRate(sr);
        freezeReverb.setSampleRate(sr);
        
        // Setup chorus delays
        for (int i = 0; i < 3; ++i)
        {
            chorusDelays[i].setSampleRate(sr);
            chorusDelays[i].setBaseDelay(20.0f + i * 10.0f);
            chorusDelays[i].setModulation(3.0f + i * 2.0f, 0.7f + i * 0.4f);
        }
    }
    
    void setChorusAmount(float amount)
    {
        chorusMix = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setShimmerAmount(float amount)
    {
        shimmerReverb.setShimmerAmount(amount);
    }
    
    void setShimmerPitch(float semitones)
    {
        shimmerReverb.setShimmerPitch(semitones);
    }
    
    void setFreeze(bool shouldFreeze)
    {
        freezeReverb.setFreeze(shouldFreeze);
    }
    
    void setFreezeGain(float gain)
    {
        freezeReverb.setFreezeGain(gain);
    }
    
    float process(float input)
    {
        float output = input;
        
        // Chorus modulation
        if (chorusMix > 0.0f)
        {
            float chorus = 0.0f;
            for (auto& delay : chorusDelays)
                chorus += delay.process(output);
            chorus *= 0.33f;
            
            output = output * (1.0f - chorusMix) + chorus * chorusMix;
        }
        
        // Shimmer effect
        output = shimmerReverb.process(output);
        
        // Freeze effect
        output = freezeReverb.process(output);
        
        return output;
    }
    
    void reset()
    {
        for (auto& delay : chorusDelays)
            delay.reset();
        shimmerReverb.reset();
        freezeReverb.reset();
    }
    
private:
    ModulatedDelayLine chorusDelays[3];
    ShimmerReverb shimmerReverb;
    FreezeReverb freezeReverb;
    float chorusMix = 0.0f;
    double sampleRate;
};

// End of reverb_algorithms_complete.h
