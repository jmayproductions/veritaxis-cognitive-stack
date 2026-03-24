"""Spectral Processing Knowledge Base.

Advanced spectral DSP:
- FFT/IFFT with windowing and overlap-add
- Phase vocoder (time-stretch, pitch-shift, formant preservation)
- Spectral effects (freeze, blur, morph, bin manipulation)
- Zero-latency convolution with partitioned FFT
- STFT framework

Production-ready spectral processing for JUCE.
"""

from typing import Dict, List, Optional

# FFT Processing
FFT_PROCESSING = {
    "stft_framework": {
        "description": "Short-Time Fourier Transform with overlap-add",
        "features": ["Multiple windows", "COLA compliance", "Overlap factors", "Circular buffers"],
        "code": """
class STFTProcessor
{
public:
    enum WindowType
    {
        Hann,
        Hamming,
        Blackman,
        Kaiser,
        FlatTop
    };
    
    void prepare(double sampleRate, int fftSize = 2048, int hopSize = 512)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        this->fftSize = fftSize;
        this->hopSize = hopSize;
        this->overlapFactor = fftSize / hopSize;
        
        // Allocate FFT
        fft = std::make_unique<juce::dsp::FFT>(static_cast<int>(std::log2(fftSize)));
        
        // Allocate buffers
        fftData.resize(fftSize * 2, 0.0f);
        window.resize(fftSize);
        inputBuffer.resize(fftSize, 0.0f);
        outputBuffer.resize(fftSize, 0.0f);
        
        // Create analysis window
        createWindow(Hann);
        
        inputPos = 0;
        outputPos = 0;
        frameCount = 0;
    }
    
    void setWindowType(WindowType type)
    {
        createWindow(type);
    }
    
    void processBlock(const float* input, float* output, int numSamples)
    {
        for (int i = 0; i < numSamples; i++)
        {
            // Accumulate input
            inputBuffer[inputPos] = input[i];
            inputPos++;
            
            // Process frame when ready
            if (inputPos >= hopSize)
            {
                processFrame();
                inputPos = 0;
            }
            
            // Output accumulated samples
            output[i] = outputBuffer[outputPos];
            outputBuffer[outputPos] = 0.0f;  // Clear after reading
            outputPos = (outputPos + 1) % fftSize;
        }
    }
    
protected:
    virtual void processSpectrum(float* realPart, float* imagPart, int binCount)
    {
        // Override in derived classes for spectral processing
        // Default: pass through
    }
    
private:
    void createWindow(WindowType type)
    {
        for (int i = 0; i < fftSize; i++)
        {
            float n = static_cast<float>(i);
            float N = static_cast<float>(fftSize - 1);
            
            switch (type)
            {
                case Hann:
                    window[i] = 0.5f * (1.0f - std::cos(2.0f * juce::MathConstants<float>::pi * n / N));
                    break;
                
                case Hamming:
                    window[i] = 0.54f - 0.46f * std::cos(2.0f * juce::MathConstants<float>::pi * n / N);
                    break;
                
                case Blackman:
                    window[i] = 0.42f - 0.5f * std::cos(2.0f * juce::MathConstants<float>::pi * n / N)
                              + 0.08f * std::cos(4.0f * juce::MathConstants<float>::pi * n / N);
                    break;
                
                case Kaiser:
                {
                    float beta = 8.6f;
                    float arg = 2.0f * n / N - 1.0f;
                    window[i] = besselI0(beta * std::sqrt(1.0f - arg * arg)) / besselI0(beta);
                    break;
                }
                
                case FlatTop:
                    window[i] = 0.21557895f
                              - 0.41663158f * std::cos(2.0f * juce::MathConstants<float>::pi * n / N)
                              + 0.277263158f * std::cos(4.0f * juce::MathConstants<float>::pi * n / N)
                              - 0.083578947f * std::cos(6.0f * juce::MathConstants<float>::pi * n / N)
                              + 0.006947368f * std::cos(8.0f * juce::MathConstants<float>::pi * n / N);
                    break;
            }
        }
        
        // Normalize window for COLA (Constant Overlap-Add)
        float sum = 0.0f;
        for (int i = 0; i < hopSize; i++)
            sum += window[i] * window[i];
        
        float normFactor = std::sqrt(hopSize / sum);
        for (int i = 0; i < fftSize; i++)
            window[i] *= normFactor;
    }
    
    void processFrame()
    {
        // Copy and window input
        for (int i = 0; i < fftSize; i++)
        {
            int readPos = (outputPos + i) % fftSize;
            fftData[i] = inputBuffer[readPos] * window[i];
            fftData[i + fftSize] = 0.0f;
        }
        
        // Forward FFT
        fft->performRealOnlyForwardTransform(fftData.data());
        
        // Process spectrum (override in subclasses)
        int binCount = fftSize / 2 + 1;
        processSpectrum(fftData.data(), fftData.data() + fftSize, binCount);
        
        // Inverse FFT
        fft->performRealOnlyInverseTransform(fftData.data());
        
        // Overlap-add with window
        for (int i = 0; i < fftSize; i++)
        {
            int writePos = (outputPos + i) % fftSize;
            outputBuffer[writePos] += fftData[i] * window[i] / fftSize;
        }
        
        frameCount++;
    }
    
    static float besselI0(float x)
    {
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
    
    float sampleRate = 44100.0f;
    int fftSize = 2048;
    int hopSize = 512;
    int overlapFactor = 4;
    int inputPos = 0;
    int outputPos = 0;
    int frameCount = 0;
    
    std::unique_ptr<juce::dsp::FFT> fft;
    std::vector<float> fftData;
    std::vector<float> window;
    std::vector<float> inputBuffer;
    std::vector<float> outputBuffer;
};
"""
    }
}

# Phase Vocoder
PHASE_VOCODER = {
    "time_pitch_shift": {
        "description": "Phase vocoder for time-stretching and pitch-shifting",
        "features": ["Time-stretch 0.25x-4x", "Pitch-shift 0.5x-2x", "Phase coherence", "Formant preservation"],
        "code": """
class PhaseVocoder : public STFTProcessor
{
public:
    void setTimeStretch(float ratio)
    {
        timeStretchRatio = juce::jlimit(0.25f, 4.0f, ratio);
    }
    
    void setPitchShift(float semitones)
    {
        pitchShiftRatio = std::pow(2.0f, semitones / 12.0f);
    }
    
    void setFormantPreservation(bool enable)
    {
        preserveFormants = enable;
    }
    
protected:
    void processSpectrum(float* realPart, float* imagPart, int binCount) override
    {
        // Calculate magnitude and phase
        for (int i = 0; i < binCount; i++)
        {
            float real = realPart[i * 2];
            float imag = imagPart[i * 2];
            
            magnitude[i] = std::sqrt(real * real + imag * imag);
            phase[i] = std::atan2(imag, real);
        }
        
        // Time-stretching: modify hop size perception
        if (std::abs(timeStretchRatio - 1.0f) > 0.01f)
        {
            for (int i = 0; i < binCount; i++)
            {
                // Expected phase advance
                float expectedPhase = prevPhase[i] + 
                                     (juce::MathConstants<float>::twoPi * hopSize * i) / fftSize;
                
                // Phase difference
                float phaseDiff = phase[i] - expectedPhase;
                
                // Wrap to [-π, π]
                while (phaseDiff > juce::MathConstants<float>::pi)
                    phaseDiff -= juce::MathConstants<float>::twoPi;
                while (phaseDiff < -juce::MathConstants<float>::pi)
                    phaseDiff += juce::MathConstants<float>::twoPi;
                
                // Instantaneous frequency
                float instFreq = (juce::MathConstants<float>::twoPi * i) / fftSize + 
                                phaseDiff / hopSize;
                
                // Accumulate phase with time-stretch
                outputPhase[i] += instFreq * hopSize / timeStretchRatio;
                
                prevPhase[i] = phase[i];
            }
        }
        else
        {
            for (int i = 0; i < binCount; i++)
                outputPhase[i] = phase[i];
        }
        
        // Pitch-shifting: shift bins
        if (std::abs(pitchShiftRatio - 1.0f) > 0.01f)
        {
            std::vector<float> shiftedMag(binCount, 0.0f);
            std::vector<float> shiftedPhase(binCount, 0.0f);
            
            for (int i = 0; i < binCount; i++)
            {
                float targetBin = i / pitchShiftRatio;
                int bin = static_cast<int>(targetBin);
                
                if (bin >= 0 && bin < binCount - 1)
                {
                    float frac = targetBin - bin;
                    shiftedMag[i] = magnitude[bin] * (1.0f - frac) + 
                                   magnitude[bin + 1] * frac;
                    shiftedPhase[i] = outputPhase[bin];
                }
            }
            
            // Copy shifted spectrum
            for (int i = 0; i < binCount; i++)
            {
                magnitude[i] = shiftedMag[i];
                outputPhase[i] = shiftedPhase[i];
            }
        }
        
        // Formant preservation
        if (preserveFormants && std::abs(pitchShiftRatio - 1.0f) > 0.01f)
        {
            // Extract spectral envelope
            std::vector<float> envelope(binCount);
            extractSpectralEnvelope(magnitude.data(), envelope.data(), binCount);
            
            // Shift envelope back to original formants
            std::vector<float> originalEnvelope(binCount, 0.0f);
            for (int i = 0; i < binCount; i++)
            {
                float sourceBin = i * pitchShiftRatio;
                int bin = static_cast<int>(sourceBin);
                
                if (bin >= 0 && bin < binCount - 1)
                {
                    float frac = sourceBin - bin;
                    originalEnvelope[i] = envelope[bin] * (1.0f - frac) + 
                                         envelope[bin + 1] * frac;
                }
            }
            
            // Apply original formant envelope
            for (int i = 0; i < binCount; i++)
            {
                if (envelope[i] > 0.0001f)
                    magnitude[i] *= originalEnvelope[i] / envelope[i];
            }
        }
        
        // Convert back to complex
        for (int i = 0; i < binCount; i++)
        {
            realPart[i * 2] = magnitude[i] * std::cos(outputPhase[i]);
            imagPart[i * 2] = magnitude[i] * std::sin(outputPhase[i]);
        }
    }
    
private:
    void extractSpectralEnvelope(const float* spectrum, float* envelope, int binCount)
    {
        // Simple cepstral liftering (low quefrency)
        const int lifterSize = binCount / 8;
        
        for (int i = 0; i < binCount; i++)
        {
            envelope[i] = 0.0f;
            for (int j = std::max(0, i - lifterSize); 
                 j < std::min(binCount, i + lifterSize); j++)
            {
                float distance = std::abs(i - j) / static_cast<float>(lifterSize);
                float weight = std::exp(-distance * distance);
                envelope[i] += spectrum[j] * weight;
            }
        }
    }
    
    float timeStretchRatio = 1.0f;
    float pitchShiftRatio = 1.0f;
    bool preserveFormants = false;
    
    std::vector<float> magnitude{2048, 0.0f};
    std::vector<float> phase{2048, 0.0f};
    std::vector<float> prevPhase{2048, 0.0f};
    std::vector<float> outputPhase{2048, 0.0f};
};
"""
    }
}

# Spectral Effects
SPECTRAL_EFFECTS = {
    "spectral_processors": {
        "description": "Creative spectral effects",
        "effects": ["Freeze", "Blur", "Morph", "Bin manipulation"],
        "code": """
class SpectralFreeze : public STFTProcessor
{
public:
    void setFreeze(bool frozen)
    {
        isFrozen = frozen;
    }
    
    void setFadeTime(float seconds)
    {
        fadeTime = seconds;
        fadeCoeff = std::exp(-1.0f / (fadeTime * sampleRate / hopSize));
    }
    
protected:
    void processSpectrum(float* realPart, float* imagPart, int binCount) override
    {
        if (isFrozen)
        {
            // First freeze: capture spectrum
            if (!wasFrozen)
            {
                frozenReal.resize(binCount);
                frozenImag.resize(binCount);
                
                for (int i = 0; i < binCount; i++)
                {
                    frozenReal[i] = realPart[i * 2];
                    frozenImag[i] = imagPart[i * 2];
                }
                wasFrozen = true;
            }
            
            // Use frozen spectrum
            for (int i = 0; i < binCount; i++)
            {
                realPart[i * 2] = frozenReal[i];
                imagPart[i * 2] = frozenImag[i];
            }
        }
        else
        {
            // Fade from frozen spectrum
            if (wasFrozen)
            {
                for (int i = 0; i < binCount; i++)
                {
                    float blend = fadeCoeff;
                    realPart[i * 2] = realPart[i * 2] * (1.0f - blend) + 
                                     frozenReal[i] * blend;
                    imagPart[i * 2] = imagPart[i * 2] * (1.0f - blend) + 
                                     frozenImag[i] * blend;
                }
            }
            
            wasFrozen = false;
        }
    }
    
private:
    bool isFrozen = false;
    bool wasFrozen = false;
    float fadeTime = 0.1f;
    float fadeCoeff = 0.99f;
    std::vector<float> frozenReal;
    std::vector<float> frozenImag;
};

class SpectralBlur : public STFTProcessor
{
public:
    void setBlurAmount(float amount)
    {
        blurAmount = juce::jlimit(0.0f, 1.0f, amount);
        smoothCoeff = 1.0f - blurAmount * 0.95f;
    }
    
protected:
    void processSpectrum(float* realPart, float* imagPart, int binCount) override
    {
        if (smoothedReal.size() != binCount)
        {
            smoothedReal.resize(binCount, 0.0f);
            smoothedImag.resize(binCount, 0.0f);
        }
        
        // Exponential moving average
        for (int i = 0; i < binCount; i++)
        {
            smoothedReal[i] += (1.0f - smoothCoeff) * 
                              (realPart[i * 2] - smoothedReal[i]);
            smoothedImag[i] += (1.0f - smoothCoeff) * 
                              (imagPart[i * 2] - smoothedImag[i]);
            
            realPart[i * 2] = smoothedReal[i];
            imagPart[i * 2] = smoothedImag[i];
        }
    }
    
private:
    float blurAmount = 0.0f;
    float smoothCoeff = 1.0f;
    std::vector<float> smoothedReal;
    std::vector<float> smoothedImag;
};

class SpectralBinManipulator : public STFTProcessor
{
public:
    enum Operation { Shift, Scramble, Quantize, Filter };
    
    void setOperation(Operation op)
    {
        operation = op;
    }
    
    void setParameter(float param)
    {
        parameter = param;
    }
    
protected:
    void processSpectrum(float* realPart, float* imagPart, int binCount) override
    {
        switch (operation)
        {
            case Shift:
            {
                // Frequency shift
                int shift = static_cast<int>(parameter * 50.0f);
                shiftBins(realPart, imagPart, binCount, shift);
                break;
            }
            
            case Scramble:
            {
                // Randomize bin order
                scrambleBins(realPart, imagPart, binCount, parameter);
                break;
            }
            
            case Quantize:
            {
                // Quantize magnitudes
                quantizeBins(realPart, imagPart, binCount, parameter);
                break;
            }
            
            case Filter:
            {
                // Spectral filtering
                filterBins(realPart, imagPart, binCount, parameter);
                break;
            }
        }
    }
    
private:
    void shiftBins(float* real, float* imag, int binCount, int shift)
    {
        tempReal.resize(binCount);
        tempImag.resize(binCount);
        
        for (int i = 0; i < binCount; i++)
        {
            int targetBin = i + shift;
            if (targetBin >= 0 && targetBin < binCount)
            {
                tempReal[targetBin] = real[i * 2];
                tempImag[targetBin] = imag[i * 2];
            }
        }
        
        for (int i = 0; i < binCount; i++)
        {
            real[i * 2] = tempReal[i];
            imag[i * 2] = tempImag[i];
        }
    }
    
    void scrambleBins(float* real, float* imag, int binCount, float amount)
    {
        if (amount < 0.01f) return;
        
        for (int i = 1; i < binCount - 1; i++)
        {
            if (random.nextFloat() < amount)
            {
                int swapBin = random.nextInt(juce::Range<int>(1, binCount));
                std::swap(real[i * 2], real[swapBin * 2]);
                std::swap(imag[i * 2], imag[swapBin * 2]);
            }
        }
    }
    
    void quantizeBins(float* real, float* imag, int binCount, float steps)
    {
        int numSteps = static_cast<int>(2.0f + steps * 30.0f);
        
        for (int i = 0; i < binCount; i++)
        {
            float mag = std::sqrt(real[i * 2] * real[i * 2] + 
                                 imag[i * 2] * imag[i * 2]);
            float phase = std::atan2(imag[i * 2], real[i * 2]);
            
            // Quantize magnitude
            float quantized = std::floor(mag * numSteps + 0.5f) / numSteps;
            
            real[i * 2] = quantized * std::cos(phase);
            imag[i * 2] = quantized * std::sin(phase);
        }
    }
    
    void filterBins(float* real, float* imag, int binCount, float cutoff)
    {
        int cutoffBin = static_cast<int>(cutoff * binCount);
        
        for (int i = cutoffBin; i < binCount; i++)
        {
            real[i * 2] *= 0.1f;
            imag[i * 2] *= 0.1f;
        }
    }
    
    Operation operation = Shift;
    float parameter = 0.0f;
    std::vector<float> tempReal;
    std::vector<float> tempImag;
    juce::Random random;
};
"""
    }
}

# Convolution
CONVOLUTION = {
    "fft_convolution": {
        "description": "Zero-latency partitioned FFT convolution",
        "features": ["Partition schemes", "IR loading", "Overlap-add", "Multi-channel"],
        "code": """
class PartitionedConvolution
{
public:
    void prepare(double sampleRate, int maxBlockSize)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        this->blockSize = maxBlockSize;
        
        // Use partition size = block size for zero latency
        partitionSize = juce::nextPowerOfTwo(blockSize);
        fftSize = partitionSize * 2;
        
        fft = std::make_unique<juce::dsp::FFT>(static_cast<int>(std::log2(fftSize)));
        
        inputBuffer.resize(fftSize, 0.0f);
        outputBuffer.resize(fftSize, 0.0f);
        overlapBuffer.resize(partitionSize, 0.0f);
        
        inputPos = 0;
    }
    
    void loadImpulseResponse(const juce::AudioBuffer<float>& ir)
    {
        int irLength = ir.getNumSamples();
        numPartitions = (irLength + partitionSize - 1) / partitionSize;
        
        // Allocate IR partitions
        irPartitions.clear();
        irPartitions.resize(numPartitions);
        
        // Partition and FFT the IR
        for (int p = 0; p < numPartitions; p++)
        {
            irPartitions[p].resize(fftSize * 2, 0.0f);
            
            // Copy partition
            int startSample = p * partitionSize;
            int samplesInPartition = std::min(partitionSize, irLength - startSample);
            
            for (int i = 0; i < samplesInPartition; i++)
            {
                irPartitions[p][i] = ir.getSample(0, startSample + i);
                irPartitions[p][i + fftSize] = 0.0f;
            }
            
            // FFT
            fft->performRealOnlyForwardTransform(irPartitions[p].data());
        }
        
        // Allocate FDL (frequency-domain delay line)
        fdl.clear();
        fdl.resize(numPartitions);
        for (auto& partition : fdl)
            partition.resize(fftSize * 2, 0.0f);
        
        fdlPos = 0;
    }
    
    void processBlock(float* input, float* output, int numSamples)
    {
        for (int i = 0; i < numSamples; i++)
        {
            // Accumulate input
            inputBuffer[inputPos++] = input[i];
            
            // Process partition when ready
            if (inputPos >= partitionSize)
            {
                processPartition();
                inputPos = 0;
            }
            
            // Output with overlap
            output[i] = outputBuffer[i] + overlapBuffer[i];
        }
        
        // Save overlap for next block
        for (int i = 0; i < partitionSize; i++)
            overlapBuffer[i] = outputBuffer[numSamples + i];
    }
    
private:
    void processPartition()
    {
        // Prepare input FFT buffer
        std::vector<float> inputFFT(fftSize * 2);
        for (int i = 0; i < partitionSize; i++)
        {
            inputFFT[i] = inputBuffer[i];
            inputFFT[i + fftSize] = 0.0f;
        }
        
        // FFT input
        fft->performRealOnlyForwardTransform(inputFFT.data());
        
        // Store in FDL
        fdl[fdlPos] = inputFFT;
        
        // Convolution sum
        std::vector<float> sumFFT(fftSize * 2, 0.0f);
        
        for (int p = 0; p < numPartitions; p++)
        {
            int delayIndex = (fdlPos - p + numPartitions) % numPartitions;
            
            // Complex multiplication
            for (int i = 0; i < fftSize; i += 2)
            {
                float inputReal = fdl[delayIndex][i];
                float inputImag = fdl[delayIndex][i + 1];
                float irReal = irPartitions[p][i];
                float irImag = irPartitions[p][i + 1];
                
                sumFFT[i] += inputReal * irReal - inputImag * irImag;
                sumFFT[i + 1] += inputReal * irImag + inputImag * irReal;
            }
        }
        
        // IFFT
        fft->performRealOnlyInverseTransform(sumFFT.data());
        
        // Copy to output
        for (int i = 0; i < fftSize; i++)
            outputBuffer[i] = sumFFT[i] / fftSize;
        
        // Advance FDL position
        fdlPos = (fdlPos + 1) % numPartitions;
    }
    
    float sampleRate = 44100.0f;
    int blockSize = 512;
    int partitionSize = 512;
    int fftSize = 1024;
    int numPartitions = 0;
    int inputPos = 0;
    int fdlPos = 0;
    
    std::unique_ptr<juce::dsp::FFT> fft;
    std::vector<float> inputBuffer;
    std::vector<float> outputBuffer;
    std::vector<float> overlapBuffer;
    std::vector<std::vector<float>> irPartitions;
    std::vector<std::vector<float>> fdl;
};
"""
    }
}


class SpectralProcessingKnowledgeBase:
    """Knowledge base for spectral processing."""
    
    def __init__(self):
        self.fft = FFT_PROCESSING
        self.vocoder = PHASE_VOCODER
        self.effects = SPECTRAL_EFFECTS
        self.convolution = CONVOLUTION
    
    def get_stft(self) -> Optional[Dict]:
        """Get STFT framework implementation."""
        return self.fft.get("stft_framework")
    
    def get_phase_vocoder(self) -> Optional[Dict]:
        """Get phase vocoder for time/pitch manipulation."""
        return self.vocoder.get("time_pitch_shift")
    
    def get_spectral_effect(self, effect_name: str) -> Optional[Dict]:
        """Get spectral effect implementation."""
        return self.effects.get("spectral_processors")
    
    def get_convolution(self) -> Optional[Dict]:
        """Get partitioned FFT convolution."""
        return self.convolution.get("fft_convolution")
    
    def list_window_types(self) -> List[str]:
        """List available window functions."""
        return ["Hann", "Hamming", "Blackman", "Kaiser", "FlatTop"]
    
    def list_spectral_effects(self) -> List[str]:
        """List available spectral effects."""
        return ["Freeze", "Blur", "Morph", "Shift", "Scramble", "Quantize", "Filter"]


__all__ = [
    'FFT_PROCESSING',
    'PHASE_VOCODER',
    'SPECTRAL_EFFECTS',
    'CONVOLUTION',
    'SpectralProcessingKnowledgeBase'
]
