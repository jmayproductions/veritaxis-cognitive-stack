"""
Sound System Engineering Knowledge Base
Contains professional sound system design and acoustic principles
"""

class SoundSystemEngineeringKnowledgeBase:
    """Knowledge base for sound system engineering and acoustic analysis"""
    
    def __init__(self):
        self.knowledge = {
            "room_acoustics": {
                "description": "Room acoustic analysis and treatment",
                "features": [
                    "RT60 reverberation time calculation",
                    "Sabine and Eyring equations",
                    "Early reflection modeling",
                    "Modal analysis for room modes",
                    "Standing wave detection",
                    "Acoustic treatment planning",
                    "Frequency-dependent absorption",
                    "Diffusion coefficient analysis"
                ],
                "code": """
// Room Acoustics Analyzer
class RoomAcousticsAnalyzer
{
public:
    struct RoomDimensions
    {
        float length;  // meters
        float width;   // meters
        float height;  // meters
    };
    
    struct AcousticProperties
    {
        float rt60;              // Reverberation time in seconds
        float volume;            // Room volume in cubic meters
        float surfaceArea;       // Total surface area in square meters
        float averageAbsorption; // Sabine absorption coefficient
    };
    
    void setRoomDimensions(float length, float width, float height)
    {
        room.length = length;
        room.width = width;
        room.height = height;
        
        calculateRoomModes();
    }
    
    void calculateRoomModes()
    {
        // Calculate axial, tangential, and oblique room modes
        // Axial modes (occur along one dimension)
        modes.clear();
        
        for (int nx = 1; nx <= 10; ++nx)
        {
            for (int ny = 0; ny <= 10; ++ny)
            {
                for (int nz = 0; nz <= 10; ++nz)
                {
                    if (nx == 0 && ny == 0 && nz == 0)
                        continue;
                    
                    // Speed of sound in air (343 m/s at 20°C)
                    float c = 343.0f;
                    
                    // Room mode frequency formula
                    float freq = (c / 2.0f) * std::sqrt(
                        std::pow(nx / room.length, 2.0f) +
                        std::pow(ny / room.width, 2.0f) +
                        std::pow(nz / room.height, 2.0f)
                    );
                    
                    if (freq < 300.0f) // Focus on low frequency modes
                    {
                        RoomMode mode;
                        mode.frequency = freq;
                        mode.nx = nx;
                        mode.ny = ny;
                        mode.nz = nz;
                        
                        // Classify mode type
                        int nonZero = (nx > 0 ? 1 : 0) + (ny > 0 ? 1 : 0) + (nz > 0 ? 1 : 0);
                        if (nonZero == 1)
                            mode.type = ModeType::Axial;
                        else if (nonZero == 2)
                            mode.type = ModeType::Tangential;
                        else
                            mode.type = ModeType::Oblique;
                        
                        modes.push_back(mode);
                    }
                }
            }
        }
        
        // Sort by frequency
        std::sort(modes.begin(), modes.end(), 
            [](const RoomMode& a, const RoomMode& b) { return a.frequency < b.frequency; });
    }
    
    float calculateRT60(float absorptionCoefficient)
    {
        // Sabine equation for reverberation time
        // RT60 = 0.161 * V / A
        // where V = volume (m³), A = total absorption (Sabines)
        
        float volume = room.length * room.width * room.height;
        float surfaceArea = 2.0f * (room.length * room.width +
                                     room.length * room.height +
                                     room.width * room.height);
        
        float totalAbsorption = surfaceArea * absorptionCoefficient;
        
        // Avoid division by zero
        if (totalAbsorption < 0.01f)
            totalAbsorption = 0.01f;
        
        float rt60 = 0.161f * volume / totalAbsorption;
        
        return rt60;
    }
    
    float calculateEyringRT60(float absorptionCoefficient)
    {
        // Eyring equation (more accurate for highly absorptive rooms)
        // RT60 = 0.161 * V / (-S * ln(1 - α))
        
        float volume = room.length * room.width * room.height;
        float surfaceArea = 2.0f * (room.length * room.width +
                                     room.length * room.height +
                                     room.width * room.height);
        
        float lnTerm = -std::log(1.0f - absorptionCoefficient);
        if (lnTerm < 0.001f)
            lnTerm = 0.001f;
        
        float rt60 = 0.161f * volume / (surfaceArea * lnTerm);
        
        return rt60;
    }
    
    std::vector<float> getModalFrequencies()
    {
        std::vector<float> frequencies;
        for (const auto& mode : modes)
        {
            frequencies.push_back(mode.frequency);
        }
        return frequencies;
    }
    
private:
    enum class ModeType
    {
        Axial,      // One dimension
        Tangential, // Two dimensions
        Oblique     // Three dimensions
    };
    
    struct RoomMode
    {
        float frequency;
        int nx, ny, nz;
        ModeType type;
    };
    
    RoomDimensions room;
    std::vector<RoomMode> modes;
};
"""
            },
            
            "speaker_crossover": {
                "description": "Active and passive crossover network design",
                "features": [
                    "Butterworth crossover filters",
                    "Linkwitz-Riley alignment",
                    "Bessel and Chebyshev filters",
                    "2-way, 3-way, 4-way systems",
                    "Phase-coherent summation",
                    "Time alignment compensation",
                    "Variable slope (6dB to 48dB/octave)",
                    "Driver protection"
                ],
                "code": """
// Active Crossover Network
class ActiveCrossoverNetwork
{
public:
    enum FilterType
    {
        Butterworth,  // Maximally flat magnitude
        LinkwitzRiley, // -6dB at crossover, phase coherent
        Bessel        // Maximally flat phase/group delay
    };
    
    enum Slope
    {
        Slope6dB,   // 1st order
        Slope12dB,  // 2nd order
        Slope18dB,  // 3rd order
        Slope24dB,  // 4th order
        Slope48dB   // 8th order
    };
    
    void configure3WaySystem(float lowMidFreq, float midHighFreq, Slope slope, FilterType type)
    {
        this->slope = slope;
        this->filterType = type;
        
        // Initialize filters for 3-way system:
        // - Low pass for woofer (< lowMidFreq)
        // - Band pass for midrange (lowMidFreq to midHighFreq)
        // - High pass for tweeter (> midHighFreq)
        
        configureLowPassFilter(lowMidFreq);
        configureBandPassFilter(lowMidFreq, midHighFreq);
        configureHighPassFilter(midHighFreq);
    }
    
    void configureLinkwitzRiley(float crossoverFreq, float sampleRate)
    {
        // Linkwitz-Riley crossover: two Butterworth filters in cascade
        // Results in -6dB at crossover point with perfect phase summation
        
        float omega = juce::MathConstants<float>::twoPi * crossoverFreq / sampleRate;
        float q = 0.7071f; // Butterworth Q
        
        // Calculate biquad coefficients for low pass
        float K = std::tan(omega / 2.0f);
        float norm = 1.0f / (1.0f + K / q + K * K);
        
        lpB0 = K * K * norm;
        lpB1 = 2.0f * lpB0;
        lpB2 = lpB0;
        lpA1 = 2.0f * (K * K - 1.0f) * norm;
        lpA2 = (1.0f - K / q + K * K) * norm;
        
        // High pass coefficients (mirror of low pass)
        hpB0 = 1.0f * norm;
        hpB1 = -2.0f * hpB0;
        hpB2 = hpB0;
        hpA1 = lpA1;
        hpA2 = lpA2;
    }
    
    void process3Way(float input, float& lowOut, float& midOut, float& highOut)
    {
        // Process through 3-way crossover
        lowOut = processLowPass(input);
        highOut = processHighPass(input);
        
        // Midrange is bandpass: high pass then low pass
        float midTemp = processHighPass(input, true); // Use second filter instance
        midOut = processLowPass(midTemp, true);
    }
    
    float processLowPass(float input, bool useSecondInstance = false)
    {
        // Cascaded biquads for Linkwitz-Riley
        float output = processBiquadLP(input, 0);
        
        if (slope >= Slope24dB)
        {
            output = processBiquadLP(output, 1); // Cascade for 24dB/octave
        }
        
        return output;
    }
    
    float processHighPass(float input, bool useSecondInstance = false)
    {
        float output = processBiquadHP(input, 0);
        
        if (slope >= Slope24dB)
        {
            output = processBiquadHP(output, 1);
        }
        
        return output;
    }
    
    float processBiquadLP(float input, int instance)
    {
        float output = lpB0 * input + lpB1 * lpZ1[instance] + lpB2 * lpZ2[instance]
                     - lpA1 * lpZ1Out[instance] - lpA2 * lpZ2Out[instance];
        
        lpZ2[instance] = lpZ1[instance];
        lpZ1[instance] = input;
        lpZ2Out[instance] = lpZ1Out[instance];
        lpZ1Out[instance] = output;
        
        return output;
    }
    
    float processBiquadHP(float input, int instance)
    {
        float output = hpB0 * input + hpB1 * hpZ1[instance] + hpB2 * hpZ2[instance]
                     - hpA1 * hpZ1Out[instance] - hpA2 * hpZ2Out[instance];
        
        hpZ2[instance] = hpZ1[instance];
        hpZ1[instance] = input;
        hpZ2Out[instance] = hpZ1Out[instance];
        hpZ1Out[instance] = output;
        
        return output;
    }
    
    void addTimeAlignment(int driver, float delayMs, float sampleRate)
    {
        // Compensate for physical offset of drivers
        int delaySamples = static_cast<int>(delayMs * sampleRate / 1000.0f);
        timeAlignmentDelays[driver] = delaySamples;
    }
    
private:
    Slope slope = Slope24dB;
    FilterType filterType = LinkwitzRiley;
    
    // Biquad coefficients
    float lpB0 = 0.0f, lpB1 = 0.0f, lpB2 = 0.0f, lpA1 = 0.0f, lpA2 = 0.0f;
    float hpB0 = 0.0f, hpB1 = 0.0f, hpB2 = 0.0f, hpA1 = 0.0f, hpA2 = 0.0f;
    
    // Filter state (2 instances for cascading)
    std::array<float, 2> lpZ1{}, lpZ2{}, lpZ1Out{}, lpZ2Out{};
    std::array<float, 2> hpZ1{}, hpZ2{}, hpZ1Out{}, hpZ2Out{};
    
    std::array<int, 4> timeAlignmentDelays{};
    
    void configureLowPassFilter(float freq) {}
    void configureBandPassFilter(float low, float high) {}
    void configureHighPassFilter(float freq) {}
};
"""
            },
            
            "line_array_physics": {
                "description": "Line array speaker system physics and beam steering",
                "features": [
                    "Wavefront curvature modeling",
                    "Beam steering and shading",
                    "Coupling region analysis",
                    "J-curve optimization",
                    "Splay angle calculation",
                    "Coverage prediction",
                    "Phase alignment between elements",
                    "Ground reflection compensation"
                ],
                "code": """
// Line Array Physics Simulator
class LineArraySimulator
{
public:
    struct ArrayElement
    {
        float xPosition;
        float yPosition;
        float zPosition;
        float splayAngle; // degrees
        float amplitude;
        float delay;      // milliseconds
    };
    
    void configureLineArray(int numElements, float elementSpacing)
    {
        elements.clear();
        
        for (int i = 0; i < numElements; ++i)
        {
            ArrayElement element;
            element.xPosition = 0.0f;
            element.yPosition = i * elementSpacing;
            element.zPosition = 0.0f;
            element.splayAngle = 0.0f;
            element.amplitude = 1.0f;
            element.delay = 0.0f;
            
            elements.push_back(element);
        }
        
        calculateOptimalSplay();
    }
    
    void calculateOptimalSplay()
    {
        // Calculate J-curve splay angles for optimal coverage
        // Tighter splay at top (far throw), wider at bottom (near fill)
        
        int numElements = static_cast<int>(elements.size());
        
        for (int i = 0; i < numElements; ++i)
        {
            // Progressive splay angle
            float ratio = static_cast<float>(i) / numElements;
            
            // Top boxes: 0-2 degrees (long throw)
            // Middle boxes: 2-4 degrees
            // Bottom boxes: 4-8 degrees (near fill)
            float splay = 2.0f + ratio * 6.0f;
            
            elements[i].splayAngle = splay;
        }
    }
    
    void applyShadingForBeamControl(float targetDistance)
    {
        // Apply amplitude and delay shading to control beam pattern
        // Elements aimed at target distance get full amplitude
        // Elements aimed elsewhere get reduced amplitude
        
        for (size_t i = 0; i < elements.size(); ++i)
        {
            float elementDistance = calculateElementDistance(i, targetDistance);
            
            // Distance from target affects amplitude (simple linear model)
            float distanceFactor = 1.0f - std::abs(elementDistance - targetDistance) / 100.0f;
            distanceFactor = juce::jlimit(0.3f, 1.0f, distanceFactor);
            
            elements[i].amplitude = distanceFactor;
            
            // Calculate delay for wavefront alignment
            float speedOfSound = 343.0f; // m/s
            float timeOffset = elementDistance / speedOfSound;
            elements[i].delay = timeOffset * 1000.0f; // Convert to ms
        }
    }
    
    float calculateElementDistance(int elementIndex, float targetDistance)
    {
        // Calculate distance from element to target point
        // Simplified: assumes target is straight ahead
        float angle = elements[elementIndex].splayAngle * juce::MathConstants<float>::pi / 180.0f;
        float distance = targetDistance / std::cos(angle);
        return distance;
    }
    
    float calculateCouplingFrequency(float elementSpacing)
    {
        // Frequency below which array elements couple acoustically
        // f_coupling = c / (2 * d)
        // where c = speed of sound, d = element spacing
        
        float speedOfSound = 343.0f; // m/s
        float couplingFreq = speedOfSound / (2.0f * elementSpacing);
        
        return couplingFreq;
    }
    
    void processWithBeamSteering(juce::AudioBuffer<float>& buffer, float beamAngle)
    {
        // Apply time delays and amplitude shading for beam steering
        
        for (size_t i = 0; i < elements.size(); ++i)
        {
            // Calculate delay based on beam angle and element position
            float speedOfSound = 343.0f; // m/s
            float sampleRate = 48000.0f;
            
            float geometricDelay = (elements[i].yPosition * std::sin(beamAngle)) / speedOfSound;
            int delaySamples = static_cast<int>(geometricDelay * sampleRate);
            
            // Apply delay and amplitude to this element's signal
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
                {
                    int readPos = sample - delaySamples;
                    if (readPos >= 0 && readPos < buffer.getNumSamples())
                    {
                        float value = buffer.getSample(ch, readPos) * elements[i].amplitude;
                        buffer.setSample(ch, sample, value);
                    }
                }
            }
        }
    }
    
private:
    std::vector<ArrayElement> elements;
};
"""
            },
            
            "feedback_suppression": {
                "description": "Acoustic feedback detection and suppression",
                "features": [
                    "Notch filter bank for feedback elimination",
                    "Automatic feedback detection",
                    "Gain before feedback measurement",
                    "Narrow-band notch placement",
                    "Dynamic filter allocation",
                    "Feedback frequency tracking",
                    "Potential feedback prevention",
                    "Live adaptation during performance"
                ],
                "code": """
// Automatic Feedback Suppressor
class FeedbackSuppressor
{
public:
    struct NotchFilter
    {
        float frequency;
        float q;
        float gain;
        bool active;
        int lifetimeFrames;
        
        // Biquad coefficients
        float b0, b1, b2, a1, a2;
        float z1, z2, z1Out, z2Out;
    };
    
    void prepare(float sampleRate, int maxNotches = 12)
    {
        this->sampleRate = sampleRate;
        
        notches.clear();
        for (int i = 0; i < maxNotches; ++i)
        {
            NotchFilter notch;
            notch.frequency = 0.0f;
            notch.q = 50.0f; // Very narrow notch
            notch.gain = -40.0f; // -40dB cut
            notch.active = false;
            notch.lifetimeFrames = 0;
            
            notches.push_back(notch);
        }
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer)
    {
        // Detect feedback frequencies
        std::vector<float> feedbackFrequencies = detectFeedback(buffer);
        
        // Allocate notches to detected feedback
        for (float freq : feedbackFrequencies)
        {
            allocateNotch(freq);
        }
        
        // Process audio through active notches
        for (auto& notch : notches)
        {
            if (notch.active)
            {
                applyNotchFilter(buffer, notch);
                
                // Age out notches
                notch.lifetimeFrames--;
                if (notch.lifetimeFrames <= 0)
                {
                    notch.active = false;
                }
            }
        }
    }
    
    std::vector<float> detectFeedback(const juce::AudioBuffer<float>& buffer)
    {
        std::vector<float> feedbackFreqs;
        
        // FFT analysis to detect narrow-band peaks
        const int fftSize = 2048;
        std::vector<float> fftData(fftSize * 2, 0.0f);
        
        // Copy audio to FFT buffer
        for (int i = 0; i < std::min(fftSize, buffer.getNumSamples()); ++i)
        {
            fftData[i * 2] = buffer.getSample(0, i); // Real
        }
        
        // Would perform FFT here
        // juce::dsp::FFT fft(std::log2(fftSize));
        // fft.performRealOnlyForwardTransform(fftData.data());
        
        // Detect narrow peaks in spectrum
        for (int bin = 10; bin < fftSize / 2; ++bin)
        {
            float real = fftData[bin * 2];
            float imag = fftData[bin * 2 + 1];
            float magnitude = std::sqrt(real * real + imag * imag);
            
            // Check if this bin is significantly louder than neighbors
            float prevMag = std::sqrt(fftData[(bin-1)*2] * fftData[(bin-1)*2] +
                                     fftData[(bin-1)*2+1] * fftData[(bin-1)*2+1]);
            float nextMag = std::sqrt(fftData[(bin+1)*2] * fftData[(bin+1)*2] +
                                     fftData[(bin+1)*2+1] * fftData[(bin+1)*2+1]);
            
            float threshold = 5.0f; // 5x louder than neighbors
            if (magnitude > threshold * prevMag && magnitude > threshold * nextMag)
            {
                // Potential feedback frequency
                float freq = (bin * sampleRate) / fftSize;
                feedbackFreqs.push_back(freq);
            }
        }
        
        return feedbackFreqs;
    }
    
    void allocateNotch(float frequency)
    {
        // Check if notch already exists near this frequency
        for (auto& notch : notches)
        {
            if (notch.active && std::abs(notch.frequency - frequency) < 10.0f)
            {
                // Refresh existing notch
                notch.lifetimeFrames = static_cast<int>(sampleRate * 5.0f); // 5 second lifetime
                return;
            }
        }
        
        // Find inactive notch
        for (auto& notch : notches)
        {
            if (!notch.active)
            {
                notch.frequency = frequency;
                notch.active = true;
                notch.lifetimeFrames = static_cast<int>(sampleRate * 5.0f);
                
                // Calculate notch filter coefficients
                calculateNotchCoefficients(notch);
                
                return;
            }
        }
    }
    
    void calculateNotchCoefficients(NotchFilter& notch)
    {
        // Notch filter biquad coefficients
        float omega = juce::MathConstants<float>::twoPi * notch.frequency / sampleRate;
        float alpha = std::sin(omega) / (2.0f * notch.q);
        
        float gainLinear = std::pow(10.0f, notch.gain / 20.0f);
        
        notch.b0 = 1.0f;
        notch.b1 = -2.0f * std::cos(omega);
        notch.b2 = 1.0f;
        notch.a1 = notch.b1;
        notch.a2 = 1.0f - alpha;
        
        float norm = 1.0f / (1.0f + alpha);
        notch.b0 *= norm;
        notch.b1 *= norm;
        notch.b2 *= norm;
        notch.a1 *= norm;
        notch.a2 *= norm;
        
        // Reset filter state
        notch.z1 = notch.z2 = notch.z1Out = notch.z2Out = 0.0f;
    }
    
    void applyNotchFilter(juce::AudioBuffer<float>& buffer, NotchFilter& notch)
    {
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float input = buffer.getSample(ch, i);
                
                float output = notch.b0 * input + notch.b1 * notch.z1 + notch.b2 * notch.z2
                             - notch.a1 * notch.z1Out - notch.a2 * notch.z2Out;
                
                notch.z2 = notch.z1;
                notch.z1 = input;
                notch.z2Out = notch.z1Out;
                notch.z1Out = output;
                
                buffer.setSample(ch, i, output);
            }
        }
    }
    
private:
    float sampleRate = 48000.0f;
    std::vector<NotchFilter> notches;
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
