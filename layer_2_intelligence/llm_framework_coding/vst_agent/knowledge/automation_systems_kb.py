"""Automation Systems Knowledge Base.

Automation and modulation systems:
- Parameter automation (Curves, breakpoints, recording, playback)
- Gesture recording (Real-time capture, quantization, modes)
- Envelope followers (Audio-to-modulation, attack/release, scaling)
- Modulation matrix (Source routing, depth, visualization)

Production-ready automation implementations.
"""

from typing import Dict, List, Optional

# Parameter Automation
PARAMETER_AUTOMATION = {
    "automation_curves": {
        "description": "Parameter automation with curves",
        "features": ["Automation curves", "Breakpoints", "Interpolation", "Recording"],
        "code": """
class AutomationCurve
{
public:
    enum CurveType { Linear, Exponential, Logarithmic, Bezier, SCurve, Hold };
    
    struct Breakpoint
    {
        double time;
        float value;
        CurveType curveType;
        float bezierControl1;
        float bezierControl2;
    };
    
    void addBreakpoint(double time, float value, CurveType type = Linear)
    {
        Breakpoint bp{time, value, type, 0.5f, 0.5f};
        
        // Insert in sorted order
        auto it = std::lower_bound(breakpoints.begin(), breakpoints.end(), bp,
            [](const Breakpoint& a, const Breakpoint& b) { return a.time < b.time; });
        
        breakpoints.insert(it, bp);
    }
    
    void removeBreakpoint(int index)
    {
        if (index >= 0 && index < static_cast<int>(breakpoints.size()))
            breakpoints.erase(breakpoints.begin() + index);
    }
    
    float getValueAtTime(double time) const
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
            if (time >= breakpoints[i].time && time <= breakpoints[i+1].time)
            {
                return interpolate(breakpoints[i], breakpoints[i+1], time);
            }
        }
        
        return 0.0f;
    }
    
    void clearBreakpoints()
    {
        breakpoints.clear();
    }
    
    int getNumBreakpoints() const { return static_cast<int>(breakpoints.size()); }
    const Breakpoint& getBreakpoint(int index) const { return breakpoints[index]; }
    
private:
    float interpolate(const Breakpoint& start, const Breakpoint& end, double time) const
    {
        double normalizedTime = (time - start.time) / (end.time - start.time);
        
        switch (start.curveType)
        {
            case Linear:
                return start.value + (end.value - start.value) * static_cast<float>(normalizedTime);
                
            case Exponential:
            {
                float t = static_cast<float>(std::pow(normalizedTime, 2.0));
                return start.value + (end.value - start.value) * t;
            }
            
            case Logarithmic:
            {
                float t = static_cast<float>(std::sqrt(normalizedTime));
                return start.value + (end.value - start.value) * t;
            }
            
            case Bezier:
            {
                float t = static_cast<float>(normalizedTime);
                float t2 = t * t;
                float t3 = t2 * t;
                float mt = 1.0f - t;
                float mt2 = mt * mt;
                float mt3 = mt2 * mt;
                
                return mt3 * start.value +
                       3.0f * mt2 * t * (start.value + start.bezierControl1 * (end.value - start.value)) +
                       3.0f * mt * t2 * (end.value - end.bezierControl2 * (end.value - start.value)) +
                       t3 * end.value;
            }
            
            case SCurve:
            {
                float t = static_cast<float>(normalizedTime);
                float smooth = t * t * (3.0f - 2.0f * t);
                return start.value + (end.value - start.value) * smooth;
            }
            
            case Hold:
                return start.value;
        }
        
        return start.value;
    }
    
    std::vector<Breakpoint> breakpoints;
};

class AutomationRecorder
{
public:
    void startRecording()
    {
        recording = true;
        recordedData.clear();
        startTime = juce::Time::getMillisecondCounterHiRes();
    }
    
    void stopRecording()
    {
        recording = false;
    }
    
    void recordValue(float value)
    {
        if (!recording)
            return;
        
        double currentTime = juce::Time::getMillisecondCounterHiRes() - startTime;
        recordedData.push_back({currentTime / 1000.0, value});
    }
    
    void commitToAutomation(AutomationCurve& curve, AutomationCurve::CurveType curveType)
    {
        curve.clearBreakpoints();
        
        // Thin out recorded data to reduce breakpoint count
        auto thinnedData = thinData(recordedData, 0.001f);
        
        for (const auto& point : thinnedData)
        {
            curve.addBreakpoint(point.time, point.value, curveType);
        }
    }
    
private:
    struct DataPoint
    {
        double time;
        float value;
    };
    
    std::vector<DataPoint> thinData(const std::vector<DataPoint>& data, float threshold)
    {
        if (data.size() <= 2)
            return data;
        
        std::vector<DataPoint> thinned;
        thinned.push_back(data.front());
        
        for (size_t i = 1; i < data.size() - 1; ++i)
        {
            float prevDelta = std::abs(data[i].value - data[i-1].value);
            float nextDelta = std::abs(data[i+1].value - data[i].value);
            
            if (prevDelta > threshold || nextDelta > threshold)
                thinned.push_back(data[i]);
        }
        
        thinned.push_back(data.back());
        return thinned;
    }
    
    bool recording = false;
    double startTime = 0.0;
    std::vector<DataPoint> recordedData;
};
"""
    }
}

# Gesture Recording
GESTURE_RECORDING = {
    "gesture_capture": {
        "description": "Real-time gesture recording",
        "features": ["Gesture capture", "Quantization", "Smoothing", "Overdub modes"],
        "code": """
class GestureRecorder
{
public:
    enum RecordingMode { Replace, Overlay, Touch, Latch, Trim, Write };
    
    void setMode(RecordingMode mode)
    {
        recordingMode = mode;
    }
    
    void startGesture(float initialValue)
    {
        switch (recordingMode)
        {
            case Touch:
                touching = true;
                recording = true;
                break;
                
            case Latch:
                recording = true;
                latched = true;
                break;
                
            case Replace:
            case Write:
                recording = true;
                gestureData.clear();
                break;
                
            case Overlay:
            case Trim:
                recording = true;
                break;
        }
        
        lastValue = initialValue;
        gestureStartTime = juce::Time::getMillisecondCounterHiRes();
    }
    
    void recordGesturePoint(float value)
    {
        if (!recording)
            return;
        
        double currentTime = juce::Time::getMillisecondCounterHiRes() - gestureStartTime;
        
        // Apply smoothing
        float smoothedValue = value * (1.0f - smoothingAmount) + lastValue * smoothingAmount;
        lastValue = smoothedValue;
        
        // Quantize if enabled
        if (quantizeEnabled)
            smoothedValue = quantizeValue(smoothedValue, currentTime);
        
        gestureData.push_back({currentTime / 1000.0, smoothedValue});
    }
    
    void endGesture()
    {
        switch (recordingMode)
        {
            case Touch:
                touching = false;
                recording = false;
                break;
                
            case Latch:
                // Stay recording until explicitly stopped
                break;
                
            default:
                recording = false;
                break;
        }
    }
    
    void stopRecording()
    {
        recording = false;
        latched = false;
        touching = false;
    }
    
    void setSmoothingAmount(float amount)
    {
        smoothingAmount = juce::jlimit(0.0f, 0.99f, amount);
    }
    
    void setQuantization(bool enabled, double gridSize)
    {
        quantizeEnabled = enabled;
        quantizeGridSize = gridSize;
    }
    
    const auto& getGestureData() const { return gestureData; }
    bool isRecording() const { return recording; }
    
private:
    float quantizeValue(float value, double time)
    {
        // Snap time to grid
        double quantizedTime = std::round(time / quantizeGridSize) * quantizeGridSize;
        
        // For now, just return value (could implement value quantization too)
        return value;
    }
    
    struct GesturePoint
    {
        double time;
        float value;
    };
    
    RecordingMode recordingMode = Replace;
    bool recording = false;
    bool touching = false;
    bool latched = false;
    float lastValue = 0.0f;
    float smoothingAmount = 0.5f;
    bool quantizeEnabled = false;
    double quantizeGridSize = 0.25; // Quarter note
    double gestureStartTime = 0.0;
    std::vector<GesturePoint> gestureData;
};

class AutomationLaneManager
{
public:
    struct AutomationLane
    {
        juce::String parameterID;
        AutomationCurve curve;
        bool armed = false;
        bool visible = true;
        juce::Colour color = juce::Colours::blue;
    };
    
    int addLane(const juce::String& parameterID)
    {
        AutomationLane lane;
        lane.parameterID = parameterID;
        lanes.push_back(lane);
        return static_cast<int>(lanes.size()) - 1;
    }
    
    void removeLane(int laneIndex)
    {
        if (laneIndex >= 0 && laneIndex < static_cast<int>(lanes.size()))
            lanes.erase(lanes.begin() + laneIndex);
    }
    
    AutomationLane* getLane(int laneIndex)
    {
        if (laneIndex >= 0 && laneIndex < static_cast<int>(lanes.size()))
            return &lanes[laneIndex];
        return nullptr;
    }
    
    AutomationLane* findLaneByParameter(const juce::String& parameterID)
    {
        for (auto& lane : lanes)
        {
            if (lane.parameterID == parameterID)
                return &lane;
        }
        return nullptr;
    }
    
    void armLane(int laneIndex, bool armed)
    {
        if (auto* lane = getLane(laneIndex))
            lane->armed = armed;
    }
    
    int getNumLanes() const { return static_cast<int>(lanes.size()); }
    
private:
    std::vector<AutomationLane> lanes;
};
"""
    }
}

# Envelope Followers
ENVELOPE_FOLLOWERS = {
    "envelope_follower": {
        "description": "Audio-to-modulation conversion",
        "features": ["Envelope following", "Attack/release", "Range scaling", "Modes"],
        "code": """
class EnvelopeFollower
{
public:
    enum DetectionMode { Peak, RMS, PeakAndRMS, MultiBand };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = sampleRate;
        updateCoefficients();
    }
    
    void setAttackTime(float ms)
    {
        attackTime = ms;
        updateCoefficients();
    }
    
    void setReleaseTime(float ms)
    {
        releaseTime = ms;
        updateCoefficients();
    }
    
    void setDetectionMode(DetectionMode mode)
    {
        detectionMode = mode;
    }
    
    void setRange(float min, float max)
    {
        rangeMin = min;
        rangeMax = max;
    }
    
    float process(float input)
    {
        // Apply input gain
        input *= inputGain;
        
        float detected = 0.0f;
        
        switch (detectionMode)
        {
            case Peak:
                detected = processPeak(input);
                break;
                
            case RMS:
                detected = processRMS(input);
                break;
                
            case PeakAndRMS:
                detected = 0.5f * (processPeak(input) + processRMS(input));
                break;
                
            case MultiBand:
                detected = processMultiBand(input);
                break;
        }
        
        // Map to range
        float mapped = rangeMin + detected * (rangeMax - rangeMin);
        
        // Apply output gain
        return mapped * outputGain;
    }
    
    void processBuffer(const float* input, float* output, int numSamples)
    {
        for (int i = 0; i < numSamples; ++i)
        {
            output[i] = process(input[i]);
        }
    }
    
    float getCurrentEnvelope() const { return envelope; }
    
private:
    void updateCoefficients()
    {
        attackCoeff = std::exp(-1.0f / (attackTime * 0.001f * sampleRate));
        releaseCoeff = std::exp(-1.0f / (releaseTime * 0.001f * sampleRate));
    }
    
    float processPeak(float input)
    {
        float rectified = std::abs(input);
        
        if (rectified > envelope)
            envelope += (rectified - envelope) * (1.0f - attackCoeff);
        else
            envelope += (rectified - envelope) * (1.0f - releaseCoeff);
        
        return envelope;
    }
    
    float processRMS(float input)
    {
        // Add to RMS buffer
        rmsBuffer[rmsBufferIndex] = input * input;
        rmsBufferIndex = (rmsBufferIndex + 1) % rmsBufferSize;
        
        // Calculate RMS
        float sum = 0.0f;
        for (int i = 0; i < rmsBufferSize; ++i)
            sum += rmsBuffer[i];
        
        float rms = std::sqrt(sum / rmsBufferSize);
        
        // Apply envelope smoothing
        if (rms > rmsEnvelope)
            rmsEnvelope += (rms - rmsEnvelope) * (1.0f - attackCoeff);
        else
            rmsEnvelope += (rms - rmsEnvelope) * (1.0f - releaseCoeff);
        
        return rmsEnvelope;
    }
    
    float processMultiBand(float input)
    {
        // Simplified multi-band detection
        // In practice, use proper bandpass filters
        
        float low = input * 0.3f;
        float mid = input * 0.5f;
        float high = input * 0.2f;
        
        return processPeak(low + mid + high);
    }
    
    double sampleRate = 44100.0;
    float attackTime = 10.0f;
    float releaseTime = 100.0f;
    float attackCoeff = 0.99f;
    float releaseCoeff = 0.999f;
    
    DetectionMode detectionMode = Peak;
    float envelope = 0.0f;
    float rmsEnvelope = 0.0f;
    
    static constexpr int rmsBufferSize = 256;
    std::array<float, rmsBufferSize> rmsBuffer{};
    int rmsBufferIndex = 0;
    
    float rangeMin = 0.0f;
    float rangeMax = 1.0f;
    float inputGain = 1.0f;
    float outputGain = 1.0f;
};
"""
    }
}

# Modulation Matrix
MODULATION_MATRIX = {
    "modulation_routing": {
        "description": "Modulation matrix routing",
        "features": ["Source routing", "Depth control", "Bipolar/unipolar", "Visualization"],
        "code": """
class ModulationMatrix
{
public:
    enum ModSource
    {
        LFO1, LFO2, LFO3, LFO4,
        Envelope1, Envelope2, Envelope3, Envelope4,
        EnvelopeFollower,
        ModWheel, Velocity, Aftertouch, KeyTracking,
        Random1, Random2,
        ExternalCV1, ExternalCV2,
        NumSources
    };
    
    enum ModDestination
    {
        OscPitch, OscPWM, OscLevel, OscWaveform,
        FilterCutoff, FilterResonance, FilterDrive,
        Amplitude, Pan, StereoWidth,
        LFORate, LFODepth,
        EnvAttack, EnvDecay, EnvSustain, EnvRelease,
        Effect1Mix, Effect2Mix,
        NumDestinations
    };
    
    struct ModulationSlot
    {
        ModSource source = LFO1;
        ModDestination destination = FilterCutoff;
        float depth = 0.0f; // -1.0 to +1.0
        bool bipolar = true;
        bool enabled = true;
    };
    
    void setModulation(int slotIndex, ModSource source, ModDestination dest, 
                      float depth, bool bipolar = true)
    {
        if (slotIndex >= 0 && slotIndex < maxSlots)
        {
            slots[slotIndex].source = source;
            slots[slotIndex].destination = dest;
            slots[slotIndex].depth = juce::jlimit(-1.0f, 1.0f, depth);
            slots[slotIndex].bipolar = bipolar;
            slots[slotIndex].enabled = true;
        }
    }
    
    void setSourceValue(ModSource source, float value)
    {
        sourceValues[source] = value;
    }
    
    float getModulationAmount(ModDestination destination)
    {
        float total = 0.0f;
        
        for (int i = 0; i < maxSlots; ++i)
        {
            if (!slots[i].enabled)
                continue;
            
            if (slots[i].destination == destination)
            {
                float sourceValue = sourceValues[slots[i].source];
                
                // Convert unipolar to bipolar if needed
                if (!slots[i].bipolar && sourceValue >= 0.0f)
                    sourceValue = sourceValue * 2.0f - 1.0f;
                
                total += sourceValue * slots[i].depth;
            }
        }
        
        return juce::jlimit(-1.0f, 1.0f, total);
    }
    
    void clearSlot(int slotIndex)
    {
        if (slotIndex >= 0 && slotIndex < maxSlots)
        {
            slots[slotIndex].enabled = false;
            slots[slotIndex].depth = 0.0f;
        }
    }
    
    const ModulationSlot& getSlot(int index) const { return slots[index]; }
    int getMaxSlots() const { return maxSlots; }
    
    // Helper for UI
    juce::String getSourceName(ModSource source) const
    {
        const char* names[] = {
            "LFO 1", "LFO 2", "LFO 3", "LFO 4",
            "Env 1", "Env 2", "Env 3", "Env 4",
            "Env Follower",
            "Mod Wheel", "Velocity", "Aftertouch", "Key Track",
            "Random 1", "Random 2",
            "Ext CV 1", "Ext CV 2"
        };
        return names[source];
    }
    
    juce::String getDestinationName(ModDestination dest) const
    {
        const char* names[] = {
            "Osc Pitch", "Osc PWM", "Osc Level", "Osc Wave",
            "Filter Cutoff", "Filter Res", "Filter Drive",
            "Amplitude", "Pan", "Stereo Width",
            "LFO Rate", "LFO Depth",
            "Env Attack", "Env Decay", "Env Sustain", "Env Release",
            "Effect 1 Mix", "Effect 2 Mix"
        };
        return names[dest];
    }
    
private:
    static constexpr int maxSlots = 32;
    std::array<ModulationSlot, maxSlots> slots;
    std::array<float, NumSources> sourceValues{};
};
"""
    }
}


class AutomationSystemsKnowledgeBase:
    """Knowledge base for automation systems."""
    
    def __init__(self):
        self.automation = PARAMETER_AUTOMATION
        self.gestures = GESTURE_RECORDING
        self.followers = ENVELOPE_FOLLOWERS
        self.matrix = MODULATION_MATRIX
    
    def get_automation_curves(self) -> Optional[Dict]:
        """Get automation curves."""
        return self.automation.get("automation_curves")
    
    def get_gesture_capture(self) -> Optional[Dict]:
        """Get gesture recording."""
        return self.gestures.get("gesture_capture")
    
    def get_envelope_follower(self) -> Optional[Dict]:
        """Get envelope follower."""
        return self.followers.get("envelope_follower")
    
    def get_modulation_routing(self) -> Optional[Dict]:
        """Get modulation matrix."""
        return self.matrix.get("modulation_routing")
    
    def list_curve_types(self) -> List[str]:
        """List automation curve types."""
        return ["Linear", "Exponential", "Logarithmic", "Bezier", "S-Curve", "Hold"]
    
    def list_recording_modes(self) -> List[str]:
        """List gesture recording modes."""
        return ["Replace", "Overlay", "Touch", "Latch", "Trim", "Write"]
    
    def list_modulation_sources(self) -> List[str]:
        """List modulation sources."""
        return ["LFO", "Envelope", "Envelope Follower", "MIDI CC", 
                "Velocity", "Aftertouch", "Key Tracking", "Random", "External CV"]


__all__ = [
    'PARAMETER_AUTOMATION',
    'GESTURE_RECORDING',
    'ENVELOPE_FOLLOWERS',
    'MODULATION_MATRIX',
    'AutomationSystemsKnowledgeBase'
]
