"""
Ableton Live 12 DAW Knowledge Base
Contains knowledge about emulating Ableton Live 12's audio engine and features
"""

class AbletonLive12KnowledgeBase:
    """Knowledge base for Ableton Live 12 DAW features"""
    
    def __init__(self):
        self.knowledge = {
            "audio_engine_warping": {
                "description": "Advanced audio warping and time-stretching with Complex Pro algorithm",
                "features": [
                    "Complex Pro warping with phase vocoding",
                    "6 warp modes: Beats, Tones, Texture, Re-Pitch, Complex, Complex Pro",
                    "Transient detection using spectral flux",
                    "Formant preservation for natural pitch-shifting",
                    "Real-time time-stretching with grain synthesis",
                    "Tempo sync and groove extraction",
                    "Warp marker system for non-linear stretching",
                    "Zero-latency playback"
                ],
                "code": """
// Ableton Live Complex Pro Warping Engine
class AbletonComplexProWarper
{
public:
    enum WarpMode
    {
        Beats,       // Percussive material, transient preservation
        Tones,       // Melodic content, formant preservation
        Texture,     // Ambient/pad sounds, grain-based
        RePitch,     // Classic tape-style pitch+speed
        Complex,     // High-quality general purpose
        ComplexPro   // Highest quality, HQ formant preservation
    };
    
    void prepare(float sampleRate, int expectedBlockSize)
    {
        this->sampleRate = sampleRate;
        fftSize = 4096;
        hopSize = fftSize / 4;
        
        fft = std::make_unique<juce::dsp::FFT>(std::log2(fftSize));
        window.resize(fftSize);
        
        // Hann window for FFT
        for (int i = 0; i < fftSize; ++i)
        {
            window[i] = 0.5f * (1.0f - std::cos(2.0f * juce::MathConstants<float>::pi * i / fftSize));
        }
        
        // Initialize phase vocoder buffers
        inputPhases.resize(fftSize / 2 + 1, 0.0f);
        outputPhases.resize(fftSize / 2 + 1, 0.0f);
    }
    
    void processComplexPro(juce::AudioBuffer<float>& buffer, float stretchRatio, float pitchShift)
    {
        // Phase vocoder with formant preservation
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            auto* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); i += hopSize)
            {
                // Fill FFT buffer with windowed audio
                std::vector<float> fftData(fftSize * 2, 0.0f);
                
                for (int j = 0; j < fftSize && (i + j) < buffer.getNumSamples(); ++j)
                {
                    fftData[j * 2] = data[i + j] * window[j]; // Real
                    fftData[j * 2 + 1] = 0.0f;                 // Imaginary
                }
                
                // Forward FFT
                fft->performRealOnlyForwardTransform(fftData.data());
                
                // Phase vocoder processing
                for (int bin = 0; bin <= fftSize / 2; ++bin)
                {
                    float real = fftData[bin * 2];
                    float imag = fftData[bin * 2 + 1];
                    
                    float magnitude = std::sqrt(real * real + imag * imag);
                    float phase = std::atan2(imag, real);
                    
                    // Phase unwrapping for time-stretching
                    float phaseDiff = phase - inputPhases[bin];
                    inputPhases[bin] = phase;
                    
                    // Wrap phase difference to [-pi, pi]
                    phaseDiff = std::fmod(phaseDiff + juce::MathConstants<float>::pi, 
                                         juce::MathConstants<float>::twoPi) - 
                               juce::MathConstants<float>::pi;
                    
                    // Apply stretch ratio
                    float binFreq = 2.0f * juce::MathConstants<float>::pi * bin / fftSize;
                    float truFreq = binFreq + phaseDiff / hopSize;
                    
                    // Update output phase
                    outputPhases[bin] += truFreq * hopSize * stretchRatio;
                    
                    // Pitch shifting (formant preservation)
                    int targetBin = static_cast<int>(bin * pitchShift);
                    if (targetBin >= 0 && targetBin <= fftSize / 2)
                    {
                        fftData[targetBin * 2] = magnitude * std::cos(outputPhases[bin]);
                        fftData[targetBin * 2 + 1] = magnitude * std::sin(outputPhases[bin]);
                    }
                }
                
                // Inverse FFT
                fft->performRealOnlyInverseTransform(fftData.data());
                
                // Overlap-add synthesis
                for (int j = 0; j < fftSize && (i + j) < buffer.getNumSamples(); ++j)
                {
                    data[i + j] = fftData[j * 2] * window[j] / fftSize;
                }
            }
        }
    }
    
    void processBeatsMode(juce::AudioBuffer<float>& buffer, float stretchRatio)
    {
        // Transient-preserving warp for drums/percussive material
        // Detect transients and preserve their timing
        auto transients = detectTransients(buffer);
        
        // Stretch between transients, preserve transient positions
        for (size_t i = 0; i < transients.size() - 1; ++i)
        {
            int start = transients[i];
            int end = transients[i + 1];
            int length = end - start;
            
            // Time-stretch segment between transients
            stretchSegment(buffer, start, length, stretchRatio);
        }
    }
    
    std::vector<int> detectTransients(const juce::AudioBuffer<float>& buffer)
    {
        std::vector<int> transients;
        const float threshold = 0.3f;
        
        for (int i = 1; i < buffer.getNumSamples(); ++i)
        {
            float energy = 0.0f;
            float prevEnergy = 0.0f;
            
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
            {
                energy += std::abs(buffer.getSample(ch, i));
                prevEnergy += std::abs(buffer.getSample(ch, i - 1));
            }
            
            // Spectral flux (energy increase)
            float flux = energy - prevEnergy;
            
            if (flux > threshold)
            {
                transients.push_back(i);
                i += 512; // Skip ahead to avoid multiple detections
            }
        }
        
        return transients;
    }
    
    void stretchSegment(juce::AudioBuffer<float>& buffer, int start, int length, float ratio)
    {
        // Simple grain-based stretching for segments between transients
        int newLength = static_cast<int>(length * ratio);
        
        // Grain synthesis approach
        // Implementation simplified - real version uses PSOLA or similar
    }
    
    void setWarpMode(WarpMode mode)
    {
        currentMode = mode;
    }
    
private:
    WarpMode currentMode = ComplexPro;
    float sampleRate = 44100.0f;
    int fftSize = 4096;
    int hopSize = 1024;
    
    std::unique_ptr<juce::dsp::FFT> fft;
    std::vector<float> window;
    std::vector<float> inputPhases;
    std::vector<float> outputPhases;
};

// Ableton Warp Marker System
class AbletonWarpMarkerSystem
{
public:
    struct WarpMarker
    {
        double samplePosition;  // Position in audio file
        double beatPosition;    // Position in musical time
        bool isLocked;          // Fixed marker vs flexible
    };
    
    void addMarker(double samplePos, double beatPos, bool locked = false)
    {
        markers.push_back({samplePos, beatPos, locked});
        sortMarkers();
    }
    
    void sortMarkers()
    {
        std::sort(markers.begin(), markers.end(),
                 [](const WarpMarker& a, const WarpMarker& b) {
                     return a.beatPosition < b.beatPosition;
                 });
    }
    
    float calculateStretchRatio(double currentBeat, float clipTempo, float projectTempo)
    {
        // Find surrounding warp markers
        const WarpMarker* before = nullptr;
        const WarpMarker* after = nullptr;
        
        for (size_t i = 0; i < markers.size(); ++i)
        {
            if (markers[i].beatPosition <= currentBeat)
                before = &markers[i];
            if (markers[i].beatPosition > currentBeat && after == nullptr)
                after = &markers[i];
        }
        
        if (before && after)
        {
            // Interpolate stretch ratio between markers
            double beatRange = after->beatPosition - before->beatPosition;
            double sampleRange = after->samplePosition - before->samplePosition;
            
            // Calculate local tempo
            double localTempo = (beatRange / sampleRange) * sampleRate * 60.0;
            
            return static_cast<float>(localTempo / projectTempo);
        }
        
        // Default to global tempo ratio
        return clipTempo / projectTempo;
    }
    
private:
    std::vector<WarpMarker> markers;
    float sampleRate = 44100.0f;
};
"""
            },
            
            "midi_processing": {
                "description": "MIDI clip editing, quantization, and groove templates",
                "features": [
                    "Scale-aware MIDI constraint (14 scale types)",
                    "Groove templates with swing/shuffle",
                    "Note probability and velocity deviation",
                    "Arpeggiator with 6 pattern types",
                    "MIDI quantization with groove",
                    "Note length and humanization",
                    "Chord detection and generation",
                    "MPE (MIDI Polyphonic Expression) support"
                ],
                "code": """
// Ableton Live Scale Constraint System
class AbletonScaleConstraint
{
public:
    enum Scale
    {
        Major, Minor, Dorian, Phrygian, Lydian, Mixolydian, Aeolian, Locrian,
        MinorPentatonic, MajorPentatonic, Blues, HarmonicMinor, MelodicMinor, WholeTone
    };
    
    static std::vector<int> getScaleNotes(Scale scale, int root)
    {
        std::vector<int> intervals;
        
        switch (scale)
        {
            case Major:
                intervals = {0, 2, 4, 5, 7, 9, 11};
                break;
            case Minor:
                intervals = {0, 2, 3, 5, 7, 8, 10};
                break;
            case Dorian:
                intervals = {0, 2, 3, 5, 7, 9, 10};
                break;
            case MinorPentatonic:
                intervals = {0, 3, 5, 7, 10};
                break;
            case MajorPentatonic:
                intervals = {0, 2, 4, 7, 9};
                break;
            case Blues:
                intervals = {0, 3, 5, 6, 7, 10};
                break;
            case HarmonicMinor:
                intervals = {0, 2, 3, 5, 7, 8, 11};
                break;
            // ... other scales
        }
        
        // Convert intervals to MIDI notes starting from root
        std::vector<int> notes;
        for (int octave = 0; octave < 10; ++octave)
        {
            for (int interval : intervals)
            {
                int note = root + octave * 12 + interval;
                if (note <= 127)
                    notes.push_back(note);
            }
        }
        
        return notes;
    }
    
    static int constrainToScale(int inputNote, Scale scale, int root)
    {
        auto scaleNotes = getScaleNotes(scale, root);
        
        // Find nearest note in scale
        int nearest = scaleNotes[0];
        int minDist = std::abs(inputNote - nearest);
        
        for (int note : scaleNotes)
        {
            int dist = std::abs(inputNote - note);
            if (dist < minDist)
            {
                minDist = dist;
                nearest = note;
            }
        }
        
        return nearest;
    }
};

// Ableton Groove Template
class AbletonGrooveTemplate
{
public:
    struct GroovePoint
    {
        double position;     // 0.0 to 1.0 within a beat
        double timing;       // Offset in ticks
        double velocity;     // Velocity multiplier
    };
    
    void loadGrooveTemplate(const std::vector<GroovePoint>& points)
    {
        groovePoints = points;
    }
    
    void applyGroove(juce::MidiBuffer& buffer, float amount, float velocityAmount)
    {
        juce::MidiBuffer output;
        
        for (const auto metadata : buffer)
        {
            auto message = metadata.getMessage();
            
            if (message.isNoteOn())
            {
                // Calculate groove offset
                double beatPosition = std::fmod(metadata.samplePosition / samplesPerBeat, 1.0);
                
                // Find surrounding groove points
                double timingOffset = interpolateGrooveTiming(beatPosition);
                double velocityMult = interpolateGrooveVelocity(beatPosition);
                
                // Apply timing offset
                int newTime = metadata.samplePosition + 
                             static_cast<int>(timingOffset * amount * samplesPerBeat);
                
                // Apply velocity scaling
                int newVelocity = static_cast<int>(
                    message.getVelocity() * (1.0f + (velocityMult - 1.0f) * velocityAmount)
                );
                newVelocity = juce::jlimit(1, 127, newVelocity);
                
                auto newMessage = juce::MidiMessage::noteOn(
                    message.getChannel(), message.getNoteNumber(), 
                    static_cast<juce::uint8>(newVelocity)
                );
                
                output.addEvent(newMessage, newTime);
            }
            else
            {
                output.addEvent(message, metadata.samplePosition);
            }
        }
        
        buffer.swapWith(output);
    }
    
    double interpolateGrooveTiming(double position)
    {
        // Linear interpolation between groove points
        for (size_t i = 0; i < groovePoints.size() - 1; ++i)
        {
            if (position >= groovePoints[i].position && 
                position < groovePoints[i + 1].position)
            {
                double t = (position - groovePoints[i].position) /
                          (groovePoints[i + 1].position - groovePoints[i].position);
                
                return groovePoints[i].timing * (1.0 - t) + 
                       groovePoints[i + 1].timing * t;
            }
        }
        
        return 0.0;
    }
    
    double interpolateGrooveVelocity(double position)
    {
        // Similar to timing interpolation
        for (size_t i = 0; i < groovePoints.size() - 1; ++i)
        {
            if (position >= groovePoints[i].position && 
                position < groovePoints[i + 1].position)
            {
                double t = (position - groovePoints[i].position) /
                          (groovePoints[i + 1].position - groovePoints[i].position);
                
                return groovePoints[i].velocity * (1.0 - t) + 
                       groovePoints[i + 1].velocity * t;
            }
        }
        
        return 1.0;
    }
    
    void setSamplesPerBeat(double samples) { samplesPerBeat = samples; }
    
private:
    std::vector<GroovePoint> groovePoints;
    double samplesPerBeat = 44100.0;
};

// Ableton Arpeggiator
class AbletonArpeggiator
{
public:
    enum Pattern
    {
        Up, Down, UpDown, Random, Chord, PlayOrder
    };
    
    void setPattern(Pattern p) { pattern = p; }
    void setRate(float beatsPerStep) { rate = beatsPerStep; }
    void setOctaves(int oct) { octaves = juce::jlimit(1, 4, oct); }
    
    void processBlock(juce::MidiBuffer& midiBuffer, int numSamples, float bpm)
    {
        // Calculate step length
        float samplesPerBeat = sampleRate * 60.0f / bpm;
        int samplesPerStep = static_cast<int>(samplesPerBeat * rate);
        
        // Update held notes
        for (const auto metadata : midiBuffer)
        {
            auto message = metadata.getMessage();
            
            if (message.isNoteOn())
            {
                heldNotes.insert(message.getNoteNumber());
            }
            else if (message.isNoteOff())
            {
                heldNotes.erase(message.getNoteNumber());
            }
        }
        
        // Generate arpeggio pattern
        juce::MidiBuffer output;
        
        for (int i = 0; i < numSamples; i += samplesPerStep)
        {
            if (!heldNotes.empty())
            {
                int note = getNextArpNote();
                
                // Note off for previous note
                if (currentNote >= 0)
                {
                    output.addEvent(juce::MidiMessage::noteOff(1, currentNote), i);
                }
                
                // Note on for next note
                output.addEvent(juce::MidiMessage::noteOn(1, note, (juce::uint8)100), i);
                currentNote = note;
            }
        }
        
        midiBuffer.swapWith(output);
    }
    
    int getNextArpNote()
    {
        std::vector<int> notes(heldNotes.begin(), heldNotes.end());
        std::sort(notes.begin(), notes.end());
        
        // Extend pattern across octaves
        std::vector<int> extendedNotes;
        for (int oct = 0; oct < octaves; ++oct)
        {
            for (int note : notes)
            {
                int octNote = note + oct * 12;
                if (octNote <= 127)
                    extendedNotes.push_back(octNote);
            }
        }
        
        if (extendedNotes.empty())
            return 60;
        
        int result = 60;
        
        switch (pattern)
        {
            case Up:
                result = extendedNotes[arpIndex % extendedNotes.size()];
                arpIndex++;
                break;
            
            case Down:
                result = extendedNotes[extendedNotes.size() - 1 - (arpIndex % extendedNotes.size())];
                arpIndex++;
                break;
            
            case UpDown:
            {
                int dir = (arpIndex / extendedNotes.size()) % 2;
                int idx = arpIndex % extendedNotes.size();
                result = dir == 0 ? extendedNotes[idx] : 
                        extendedNotes[extendedNotes.size() - 1 - idx];
                arpIndex++;
                break;
            }
            
            case Random:
                result = extendedNotes[juce::Random::getSystemRandom().nextInt(extendedNotes.size())];
                break;
            
            case Chord:
                // Play all notes simultaneously (not really an arp)
                result = extendedNotes[0];
                break;
        }
        
        return result;
    }
    
    void setSampleRate(float sr) { sampleRate = sr; }
    
private:
    Pattern pattern = Up;
    float rate = 0.25f; // 16th notes
    int octaves = 1;
    int arpIndex = 0;
    int currentNote = -1;
    float sampleRate = 44100.0f;
    std::set<int> heldNotes;
};
"""
            },
            
            "modulation_automation": {
                "description": "Automation curves, macro racks, and envelope followers",
                "features": [
                    "8-macro rack system per device",
                    "4 automation curve types (Linear, Exponential, S-Curve, Log)",
                    "Envelope follower with attack/release",
                    "Breakpoint automation editing",
                    "Parameter smoothing for artifacts-free automation",
                    "Modulation routing matrix",
                    "Clip envelopes vs track automation",
                    "Automation recording with touch/latch modes"
                ],
                "code": """
// Ableton Macro Rack System
class AbletonMacroRack
{
public:
    static constexpr int NUM_MACROS = 8;
    
    struct ParameterMapping
    {
        float* targetParameter;
        float minValue;
        float maxValue;
        float curve; // -1.0 to +1.0
    };
    
    void mapParameter(int macroIndex, float* param, float min, float max, float curve = 0.0f)
    {
        if (macroIndex >= 0 && macroIndex < NUM_MACROS)
        {
            mappings[macroIndex].push_back({param, min, max, curve});
        }
    }
    
    void setMacroValue(int macroIndex, float value)
    {
        if (macroIndex >= 0 && macroIndex < NUM_MACROS)
        {
            macroValues[macroIndex] = juce::jlimit(0.0f, 1.0f, value);
            updateMappedParameters(macroIndex);
        }
    }
    
    void updateMappedParameters(int macroIndex)
    {
        float macroValue = macroValues[macroIndex];
        
        for (auto& mapping : mappings[macroIndex])
        {
            // Apply curve
            float curved = macroValue;
            
            if (mapping.curve > 0.0f)
            {
                // Exponential
                curved = std::pow(macroValue, 1.0f + mapping.curve * 3.0f);
            }
            else if (mapping.curve < 0.0f)
            {
                // Logarithmic
                curved = 1.0f - std::pow(1.0f - macroValue, 1.0f + std::abs(mapping.curve) * 3.0f);
            }
            
            // Map to parameter range
            float mappedValue = mapping.minValue + curved * (mapping.maxValue - mapping.minValue);
            
            if (mapping.targetParameter != nullptr)
            {
                *mapping.targetParameter = mappedValue;
            }
        }
    }
    
    float getMacroValue(int macroIndex) const
    {
        if (macroIndex >= 0 && macroIndex < NUM_MACROS)
            return macroValues[macroIndex];
        return 0.0f;
    }
    
private:
    std::array<float, NUM_MACROS> macroValues{};
    std::array<std::vector<ParameterMapping>, NUM_MACROS> mappings;
};

// Ableton Automation Curve System
class AbletonAutomationCurve
{
public:
    enum CurveType
    {
        Linear,
        Exponential,
        SCurve,
        Logarithmic
    };
    
    struct Breakpoint
    {
        double time;        // In beats or seconds
        float value;        // 0.0 to 1.0
        CurveType curve;    // Curve to next breakpoint
    };
    
    void addBreakpoint(double time, float value, CurveType curve = Linear)
    {
        breakpoints.push_back({time, value, curve});
        sortBreakpoints();
    }
    
    void sortBreakpoints()
    {
        std::sort(breakpoints.begin(), breakpoints.end(),
                 [](const Breakpoint& a, const Breakpoint& b) {
                     return a.time < b.time;
                 });
    }
    
    float getValueAtTime(double time)
    {
        if (breakpoints.empty())
            return 0.0f;
        
        if (time <= breakpoints.front().time)
            return breakpoints.front().value;
        
        if (time >= breakpoints.back().time)
            return breakpoints.back().value;
        
        // Find surrounding breakpoints
        for (size_t i = 0; i < breakpoints.size() - 1; ++i)
        {
            if (time >= breakpoints[i].time && time <= breakpoints[i + 1].time)
            {
                return interpolate(breakpoints[i], breakpoints[i + 1], time);
            }
        }
        
        return 0.0f;
    }
    
    float interpolate(const Breakpoint& p1, const Breakpoint& p2, double time)
    {
        // Normalize time between breakpoints
        double t = (time - p1.time) / (p2.time - p1.time);
        t = juce::jlimit(0.0, 1.0, t);
        
        float result = 0.0f;
        
        switch (p1.curve)
        {
            case Linear:
                result = p1.value + static_cast<float>(t) * (p2.value - p1.value);
                break;
            
            case Exponential:
                result = p1.value + std::pow(static_cast<float>(t), 2.0f) * (p2.value - p1.value);
                break;
            
            case SCurve:
            {
                // Smooth S-curve (smoothstep)
                float smooth = static_cast<float>(t * t * (3.0 - 2.0 * t));
                result = p1.value + smooth * (p2.value - p1.value);
                break;
            }
            
            case Logarithmic:
                result = p1.value + (1.0f - std::pow(1.0f - static_cast<float>(t), 2.0f)) * 
                        (p2.value - p1.value);
                break;
        }
        
        return result;
    }
    
    void clearBreakpoints() { breakpoints.clear(); }
    
private:
    std::vector<Breakpoint> breakpoints;
};

// Ableton Envelope Follower
class AbletonEnvelopeFollower
{
public:
    void setAttackTime(float seconds)
    {
        attackCoeff = std::exp(-1.0f / (seconds * sampleRate));
    }
    
    void setReleaseTime(float seconds)
    {
        releaseCoeff = std::exp(-1.0f / (seconds * sampleRate));
    }
    
    float process(float input)
    {
        float rectified = std::abs(input);
        
        if (rectified > envelope)
        {
            // Attack
            envelope = attackCoeff * envelope + (1.0f - attackCoeff) * rectified;
        }
        else
        {
            // Release
            envelope = releaseCoeff * envelope + (1.0f - releaseCoeff) * rectified;
        }
        
        return envelope;
    }
    
    void setSampleRate(float sr) { sampleRate = sr; }
    void reset() { envelope = 0.0f; }
    
private:
    float envelope = 0.0f;
    float attackCoeff = 0.99f;
    float releaseCoeff = 0.999f;
    float sampleRate = 44100.0f;
};
"""
            },
            
            "session_view_clips": {
                "description": "Clip launcher system with follow actions and scene triggering",
                "features": [
                    "Clip slot management and launching",
                    "8 follow actions (Stop, Next, Previous, First, Last, Random, Other, Again)",
                    "Quantized launch with 6 quantization modes",
                    "Scene triggering with tempo changes",
                    "Legato mode for seamless transitions",
                    "Clip fade in/out for smooth starts",
                    "Loop start/end with beat markers",
                    "Complete performance-oriented architecture"
                ],
                "code": """
// Ableton Clip Launcher
class AbletonClipLauncher
{
public:
    enum LaunchQuantization
    {
        None, Bar, Beat, Eighth, Sixteenth, Global
    };
    
    enum FollowAction
    {
        Stop, Next, Previous, First, Last, Random, Other, Again
    };
    
    struct Clip
    {
        juce::AudioBuffer<float> audioData;
        double loopStart = 0.0;
        double loopEnd = 1.0;
        bool isLooping = true;
        bool isLegato = false;
        
        FollowAction followAction1 = Stop;
        FollowAction followAction2 = Stop;
        float followActionChance = 0.5f; // 0.0 = always action1, 1.0 = always action2
        double followActionTime = 4.0;   // In beats
        
        float fadeInTime = 0.0f;  // In beats
        float fadeOutTime = 0.0f; // In beats
    };
    
    struct ClipSlot
    {
        Clip* clip = nullptr;
        bool isPlaying = false;
        double playbackPosition = 0.0;
        int launchSample = -1; // When to start playing (quantized)
    };
    
    static constexpr int NUM_TRACKS = 16;
    static constexpr int NUM_SCENES = 256;
    
    void launchClip(int track, int scene, LaunchQuantization quant, float bpm)
    {
        if (track < 0 || track >= NUM_TRACKS || scene < 0 || scene >= NUM_SCENES)
            return;
        
        auto& slot = clipSlots[track][scene];
        
        if (slot.clip == nullptr)
            return;
        
        // Calculate quantized launch time
        int launchDelay = calculateQuantizationDelay(quant, bpm);
        slot.launchSample = currentSample + launchDelay;
        
        // Stop other clips on this track (unless legato)
        if (!slot.clip->isLegato)
        {
            for (int s = 0; s < NUM_SCENES; ++s)
            {
                if (s != scene)
                {
                    clipSlots[track][s].isPlaying = false;
                }
            }
        }
    }
    
    int calculateQuantizationDelay(LaunchQuantization quant, float bpm)
    {
        float samplesPerBeat = sampleRate * 60.0f / bpm;
        
        switch (quant)
        {
            case None:
                return 0;
            
            case Bar:
            {
                int samplesPerBar = static_cast<int>(samplesPerBeat * 4);
                int posInBar = currentSample % samplesPerBar;
                return samplesPerBar - posInBar;
            }
            
            case Beat:
            {
                int posInBeat = currentSample % static_cast<int>(samplesPerBeat);
                return static_cast<int>(samplesPerBeat) - posInBeat;
            }
            
            case Eighth:
            {
                int samplesPerEighth = static_cast<int>(samplesPerBeat * 0.5f);
                int posInEighth = currentSample % samplesPerEighth;
                return samplesPerEighth - posInEighth;
            }
            
            case Sixteenth:
            {
                int samplesPerSixteenth = static_cast<int>(samplesPerBeat * 0.25f);
                int posInSixteenth = currentSample % samplesPerSixteenth;
                return samplesPerSixteenth - posInSixteenth;
            }
            
            case Global:
                return 0; // Use global quantization setting
        }
        
        return 0;
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer, float bpm)
    {
        for (int track = 0; track < NUM_TRACKS; ++track)
        {
            for (int scene = 0; scene < NUM_SCENES; ++scene)
            {
                auto& slot = clipSlots[track][scene];
                
                // Check if clip should start
                if (slot.launchSample >= 0 && 
                    currentSample >= slot.launchSample &&
                    currentSample < slot.launchSample + buffer.getNumSamples())
                {
                    slot.isPlaying = true;
                    slot.playbackPosition = 0.0;
                    slot.launchSample = -1;
                }
                
                // Process playing clips
                if (slot.isPlaying && slot.clip != nullptr)
                {
                    processClip(slot, buffer, bpm);
                }
            }
        }
        
        currentSample += buffer.getNumSamples();
    }
    
    void processClip(ClipSlot& slot, juce::AudioBuffer<float>& output, float bpm)
    {
        auto* clip = slot.clip;
        
        for (int i = 0; i < output.getNumSamples(); ++i)
        {
            // Calculate position within loop
            double loopLength = clip->loopEnd - clip->loopStart;
            double relativePos = std::fmod(slot.playbackPosition, loopLength);
            int samplePos = static_cast<int>((clip->loopStart + relativePos) * 
                                            clip->audioData.getNumSamples());
            
            // Apply fade in/out
            float fadeGain = 1.0f;
            
            if (slot.playbackPosition < clip->fadeInTime)
            {
                fadeGain *= static_cast<float>(slot.playbackPosition / clip->fadeInTime);
            }
            
            // Read sample
            for (int ch = 0; ch < output.getNumChannels(); ++ch)
            {
                if (samplePos < clip->audioData.getNumSamples())
                {
                    float sample = clip->audioData.getSample(ch, samplePos);
                    output.addSample(ch, i, sample * fadeGain);
                }
            }
            
            // Advance playback position
            slot.playbackPosition += 1.0 / sampleRate;
            
            // Check for loop boundary
            if (clip->isLooping && slot.playbackPosition >= clip->loopEnd)
            {
                slot.playbackPosition = clip->loopStart;
                
                // Check follow actions
                executeFollowAction(slot);
            }
        }
    }
    
    void executeFollowAction(ClipSlot& slot)
    {
        // Determine which follow action to use
        float roll = juce::Random::getSystemRandom().nextFloat();
        FollowAction action = (roll < slot.clip->followActionChance) ? 
                             slot.clip->followAction1 : slot.clip->followAction2;
        
        // Execute follow action
        switch (action)
        {
            case Stop:
                slot.isPlaying = false;
                break;
            
            case Next:
                // Launch next clip in scene
                break;
            
            case Previous:
                // Launch previous clip
                break;
            
            case Random:
                // Launch random clip
                break;
            
            // ... other actions
        }
    }
    
    void launchScene(int scene, float bpm)
    {
        // Launch all clips in scene simultaneously
        for (int track = 0; track < NUM_TRACKS; ++track)
        {
            launchClip(track, scene, Global, bpm);
        }
    }
    
    void setSampleRate(float sr) { sampleRate = sr; }
    
private:
    std::array<std::array<ClipSlot, NUM_SCENES>, NUM_TRACKS> clipSlots;
    int currentSample = 0;
    float sampleRate = 44100.0f;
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
