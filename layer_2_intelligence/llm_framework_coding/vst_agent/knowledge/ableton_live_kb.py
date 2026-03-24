"""
Ableton Live 12 DAW Knowledge Base
Contains session/arrangement workflow, warping, Max for Live, and creative tools
"""

class AbletonLive12KnowledgeBase:
    """Knowledge base for Ableton Live 12 DAW features and workflow"""
    
    def __init__(self):
        self.knowledge = {
            "session_arrangement_workflow": {
                "description": "Session view vs arrangement view workflow",
                "features": [
                    "Clip launching and scenes",
                    "Session to arrangement recording",
                    "Automation recording modes",
                    "Follow actions for clips",
                    "Crossfader assignment",
                    "Return track routing",
                    "Group track nesting",
                    "Freeze and flatten"
                ],
                "code": """
// Ableton Live-Style Session Engine
class SessionArrangementEngine
{
public:
    struct Clip
    {
        std::string name;
        juce::AudioBuffer<float> audioData;
        std::vector<juce::MidiMessage> midiData;
        
        float startTime;      // In beats
        float loopLength;     // In beats
        float loopStart;
        float loopEnd;
        
        bool isLooping;
        bool isLaunched;
        
        enum LaunchMode
        {
            Trigger,          // Start immediately
            Gate,             // Play while held
            Toggle,           // Start/stop on press
            Repeat           // Repeat while held
        } launchMode;
        
        enum LaunchQuantization
        {
            None,
            EighthNote,
            QuarterNote,
            Bar,
            TwoBars,
            FourBars
        } quantization;
        
        // Follow Actions (automation)
        struct FollowAction
        {
            bool enabled;
            float time;       // Bars before action triggers
            
            enum Action
            {
                Stop,
                PlayNextClip,
                PlayPreviousClip,
                PlayFirstClip,
                PlayLastClip,
                PlayRandomClip,
                PlayOtherClip
            } action;
            
            float probability;  // 0.0 to 1.0
        } followAction;
    };
    
    struct Track
    {
        std::string name;
        std::vector<Clip> clips;  // Clip slots
        float volume;
        float pan;
        bool armed;
        bool muted;
        bool solo;
        
        enum CrossfaderAssignment
        {
            None, A, B
        } crossfaderAssign;
    };
    
    struct Scene
    {
        std::string name;
        int sceneIndex;
        
        // Launching a scene triggers all clips in that row
        void launch()
        {
            // Trigger all clips at this scene index across all tracks
        }
    };
    
    void launchClip(int trackIndex, int clipIndex)
    {
        if (trackIndex < 0 || trackIndex >= static_cast<int>(tracks.size()))
            return;
        
        Track& track = tracks[trackIndex];
        
        if (clipIndex < 0 || clipIndex >= static_cast<int>(track.clips.size()))
            return;
        
        Clip& clip = track.clips[clipIndex];
        
        // Calculate launch time based on quantization
        float launchTime = calculateQuantizedLaunchTime(clip.quantization);
        
        // Schedule clip launch
        scheduledLaunches.push_back({trackIndex, clipIndex, launchTime});
        
        // Stop other clips on this track (unless in legato mode)
        stopOtherClips(trackIndex, clipIndex);
    }
    
    float calculateQuantizedLaunchTime(Clip::LaunchQuantization quant)
    {
        float currentBeat = getCurrentBeat();
        float quantizeAmount = 0.0f;
        
        switch (quant)
        {
            case Clip::LaunchQuantization::None:
                return currentBeat;
            
            case Clip::LaunchQuantization::EighthNote:
                quantizeAmount = 0.5f;
                break;
            
            case Clip::LaunchQuantization::QuarterNote:
                quantizeAmount = 1.0f;
                break;
            
            case Clip::LaunchQuantization::Bar:
                quantizeAmount = 4.0f;  // Assuming 4/4 time
                break;
            
            case Clip::LaunchQuantization::TwoBars:
                quantizeAmount = 8.0f;
                break;
            
            case Clip::LaunchQuantization::FourBars:
                quantizeAmount = 16.0f;
                break;
        }
        
        // Round up to next quantize boundary
        float nextBoundary = std::ceil(currentBeat / quantizeAmount) * quantizeAmount;
        return nextBoundary;
    }
    
    void processFollowActions()
    {
        // Check if any clips should trigger follow actions
        
        for (auto& track : tracks)
        {
            for (auto& clip : track.clips)
            {
                if (clip.isLaunched && clip.followAction.enabled)
                {
                    float clipPosition = getClipPosition(clip);
                    float triggerPoint = clip.followAction.time * 4.0f;  // Convert bars to beats
                    
                    if (clipPosition >= triggerPoint)
                    {
                        // Check probability
                        float random = rand() / float(RAND_MAX);
                        
                        if (random <= clip.followAction.probability)
                        {
                            executeFollowAction(clip);
                        }
                    }
                }
            }
        }
    }
    
    void executeFollowAction(Clip& clip)
    {
        switch (clip.followAction.action)
        {
            case Clip::FollowAction::Stop:
                clip.isLaunched = false;
                break;
            
            case Clip::FollowAction::PlayNextClip:
                // Launch next clip in track
                break;
            
            case Clip::FollowAction::PlayRandomClip:
                // Launch random clip in track
                break;
            
            // ... other actions
        }
    }
    
    void recordSessionToArrangement()
    {
        // Capture session view performance into arrangement timeline
        isRecordingArrangement = true;
        arrangementRecordStartTime = getCurrentBeat();
    }
    
private:
    std::vector<Track> tracks;
    std::vector<Scene> scenes;
    
    struct ScheduledLaunch
    {
        int trackIndex;
        int clipIndex;
        float launchTime;
    };
    std::vector<ScheduledLaunch> scheduledLaunches;
    
    bool isRecordingArrangement = false;
    float arrangementRecordStartTime = 0.0f;
    
    float getCurrentBeat() { return 0.0f; }
    float getClipPosition(const Clip& clip) { return 0.0f; }
    void stopOtherClips(int trackIndex, int exceptClipIndex) {}
};
"""
            },
            
            "warping_time_stretching": {
                "description": "Audio warping and time-stretching algorithms",
                "features": [
                    "Beats warp mode",
                    "Tones warp mode",
                    "Texture warp mode",
                    "Re-Pitch mode",
                    "Complex/Complex Pro",
                    "Warp marker editing",
                    "Auto-warp detection",
                    "Tempo following"
                ],
                "code": """
// Warping Engine (Time-Stretching)
class WarpingEngine
{
public:
    enum WarpMode
    {
        Beats,        // Best for drums/percussion (transient-preserving)
        Tones,        // Best for melodic content (pitch-preserving)
        Texture,      // Best for pads/ambient (smooth stretching)
        RePitch,      // No stretching, just pitch shift
        Complex,      // General purpose (phase vocoder)
        ComplexPro    // Highest quality (formant-preserving)
    };
    
    struct WarpMarker
    {
        float samplePosition;   // Position in original audio
        float beatPosition;     // Position in musical time (beats)
    };
    
    class BeatsMode
    {
    public:
        // Transient-preserving stretching
        // Good for drums and rhythmic material
        
        void process(juce::AudioBuffer<float>& input, juce::AudioBuffer<float>& output,
                    float stretchRatio)
        {
            // 1. Detect transients
            detectTransients(input);
            
            // 2. Segment audio at transients
            std::vector<AudioSegment> segments = segmentByTransients(input);
            
            // 3. Time-stretch each segment independently
            for (auto& segment : segments)
            {
                // Preserve transient timing exactly
                if (segment.isTransient)
                {
                    // Copy transient without stretching
                    copySegment(segment, output);
                }
                else
                {
                    // Stretch sustain portions
                    stretchSegment(segment, output, stretchRatio);
                }
            }
        }
        
        void detectTransients(const juce::AudioBuffer<float>& buffer)
        {
            // High-frequency content detector
            for (int i = 1; i < buffer.getNumSamples(); ++i)
            {
                float diff = std::abs(buffer.getSample(0, i) - buffer.getSample(0, i - 1));
                
                if (diff > transientThreshold)
                {
                    transientPositions.push_back(i);
                }
            }
        }
        
    private:
        struct AudioSegment
        {
            int startSample;
            int endSample;
            bool isTransient;
        };
        
        float transientThreshold = 0.1f;
        std::vector<int> transientPositions;
        
        std::vector<AudioSegment> segmentByTransients(const juce::AudioBuffer<float>& buffer)
        {
            return std::vector<AudioSegment>();
        }
        
        void copySegment(const AudioSegment& segment, juce::AudioBuffer<float>& output) {}
        void stretchSegment(const AudioSegment& segment, juce::AudioBuffer<float>& output, float ratio) {}
    };
    
    class TonesMode
    {
    public:
        // Pitch-preserving stretching
        // Good for melodic instruments and vocals
        
        void process(juce::AudioBuffer<float>& input, juce::AudioBuffer<float>& output,
                    float stretchRatio)
        {
            // Phase vocoder with pitch correction
            
            int fftSize = 2048;
            int hopSize = fftSize / 4;
            
            for (int pos = 0; pos < input.getNumSamples(); pos += hopSize)
            {
                // 1. Extract FFT frame
                std::vector<std::complex<float>> spectrum = performFFT(input, pos, fftSize);
                
                // 2. Phase vocoder processing
                for (size_t bin = 0; bin < spectrum.size(); ++bin)
                {
                    // Calculate phase difference
                    float phaseDiff = std::arg(spectrum[bin]) - previousPhase[bin];
                    
                    // Unwrap phase
                    phaseDiff = wrapPhase(phaseDiff);
                    
                    // Calculate true frequency
                    float trueFreq = (bin * sampleRate / fftSize) + 
                                   (phaseDiff * sampleRate / (2.0f * juce::MathConstants<float>::pi * hopSize));
                    
                    // Time-stretch by modifying phase advancement
                    float newPhase = previousOutputPhase[bin] + 
                                   (trueFreq * 2.0f * juce::MathConstants<float>::pi * hopSize * stretchRatio / sampleRate);
                    
                    // Update spectrum with new phase
                    float magnitude = std::abs(spectrum[bin]);
                    spectrum[bin] = std::polar(magnitude, newPhase);
                    
                    previousOutputPhase[bin] = newPhase;
                }
                
                previousPhase = getCurrentPhases(spectrum);
                
                // 3. Inverse FFT
                addToOutput(spectrum, output, pos * stretchRatio, fftSize);
            }
        }
        
    private:
        float sampleRate = 48000.0f;
        std::vector<float> previousPhase;
        std::vector<float> previousOutputPhase;
        
        float wrapPhase(float phase)
        {
            while (phase > juce::MathConstants<float>::pi)
                phase -= 2.0f * juce::MathConstants<float>::pi;
            while (phase < -juce::MathConstants<float>::pi)
                phase += 2.0f * juce::MathConstants<float>::pi;
            return phase;
        }
        
        std::vector<std::complex<float>> performFFT(const juce::AudioBuffer<float>& buffer, 
                                                    int position, int size)
        {
            return std::vector<std::complex<float>>(size);
        }
        
        std::vector<float> getCurrentPhases(const std::vector<std::complex<float>>& spectrum)
        {
            std::vector<float> phases;
            for (const auto& bin : spectrum)
            {
                phases.push_back(std::arg(bin));
            }
            return phases;
        }
        
        void addToOutput(const std::vector<std::complex<float>>& spectrum,
                        juce::AudioBuffer<float>& output, int position, int size) {}
    };
    
    class ComplexProMode
    {
    public:
        // Formant-preserving high-quality stretching
        // Good for vocals and pitched instruments
        
        void process(juce::AudioBuffer<float>& input, juce::AudioBuffer<float>& output,
                    float stretchRatio)
        {
            // 1. Separate transients from tonal content
            juce::AudioBuffer<float> transients, tonal;
            separateTransientsAndTonal(input, transients, tonal);
            
            // 2. Stretch tonal content with formant preservation
            juce::AudioBuffer<float> stretchedTonal;
            stretchWithFormantPreservation(tonal, stretchedTonal, stretchRatio);
            
            // 3. Re-position transients without stretching
            repositionTransients(transients, stretchRatio);
            
            // 4. Mix back together
            output = mixTransientsAndTonal(transients, stretchedTonal);
        }
        
        void stretchWithFormantPreservation(const juce::AudioBuffer<float>& input,
                                          juce::AudioBuffer<float>& output,
                                          float stretchRatio)
        {
            // Phase vocoder with formant envelope extraction
            // Formants = resonant peaks in spectrum (vocal tract characteristics)
            
            // Extract spectral envelope (formants)
            std::vector<float> formantEnvelope = extractFormantEnvelope(input);
            
            // Time-stretch using phase vocoder
            phaseVocoderStretch(input, output, stretchRatio);
            
            // Re-apply formant envelope to maintain vocal character
            applyFormantEnvelope(output, formantEnvelope);
        }
        
    private:
        void separateTransientsAndTonal(const juce::AudioBuffer<float>& input,
                                       juce::AudioBuffer<float>& transients,
                                       juce::AudioBuffer<float>& tonal) {}
        
        std::vector<float> extractFormantEnvelope(const juce::AudioBuffer<float>& buffer)
        {
            return std::vector<float>();
        }
        
        void phaseVocoderStretch(const juce::AudioBuffer<float>& input,
                                juce::AudioBuffer<float>& output,
                                float ratio) {}
        
        void applyFormantEnvelope(juce::AudioBuffer<float>& buffer,
                                 const std::vector<float>& envelope) {}
        
        void repositionTransients(juce::AudioBuffer<float>& transients, float ratio) {}
        
        juce::AudioBuffer<float> mixTransientsAndTonal(const juce::AudioBuffer<float>& transients,
                                                      const juce::AudioBuffer<float>& tonal)
        {
            return juce::AudioBuffer<float>();
        }
    };
    
    void addWarpMarker(float samplePos, float beatPos)
    {
        WarpMarker marker;
        marker.samplePosition = samplePos;
        marker.beatPosition = beatPos;
        
        warpMarkers.push_back(marker);
        
        // Sort by sample position
        std::sort(warpMarkers.begin(), warpMarkers.end(),
            [](const WarpMarker& a, const WarpMarker& b) {
                return a.samplePosition < b.samplePosition;
            });
    }
    
private:
    WarpMode currentMode = WarpMode::Complex;
    std::vector<WarpMarker> warpMarkers;
};
"""
            },
            
            "max_for_live": {
                "description": "Max for Live device integration",
                "features": [
                    "Custom MIDI/audio effects",
                    "Modulation routing",
                    "Live API access",
                    "Gen~ DSP",
                    "M4L device parameters",
                    "Preset management",
                    "Device chaining",
                    "Live Object Model"
                ],
                "code": """
// Max for Live Device Framework
class MaxForLiveDevice
{
public:
    struct Parameter
    {
        std::string name;
        float value;
        float min;
        float max;
        float defaultValue;
        
        enum Type
        {
            Float,
            Integer,
            Boolean,
            Enum
        } type;
        
        std::vector<std::string> enumValues;  // For enum parameters
        
        bool automated;
        bool visible;
    };
    
    class LiveAPI
    {
    public:
        // Access Live's object model
        
        void setTrackVolume(int trackIndex, float volume)
        {
            // Call: live_set tracks [trackIndex] mixer_device volume value [volume]
            sendCommand("live_set tracks " + std::to_string(trackIndex) + 
                       " mixer_device volume value " + std::to_string(volume));
        }
        
        void setClipName(int trackIndex, int clipIndex, const std::string& name)
        {
            sendCommand("live_set tracks " + std::to_string(trackIndex) + 
                       " clip_slots " + std::to_string(clipIndex) + 
                       " clip name " + name);
        }
        
        float getTempo()
        {
            // Query Live's current tempo
            auto response = queryCommand("live_set tempo");
            return std::stof(response);
        }
        
        void launchClip(int trackIndex, int clipIndex)
        {
            sendCommand("live_set tracks " + std::to_string(trackIndex) + 
                       " clip_slots " + std::to_string(clipIndex) + " fire");
        }
        
        void addObserver(const std::string& path, std::function<void(const std::string&)> callback)
        {
            // Observe Live parameter changes
            observers[path] = callback;
            sendCommand("live_set " + path + " add_value_listener");
        }
        
    private:
        std::map<std::string, std::function<void(const std::string&)>> observers;
        
        void sendCommand(const std::string& command) {}
        std::string queryCommand(const std::string& query) { return "120.0"; }
    };
    
    class GenDSP
    {
    public:
        // Gen~ code generation for efficient DSP
        
        std::string generateSimpleOscillator()
        {
            return R"(
                // Gen~ code for oscillator
                Param frequency(440, min=20, max=20000);
                Param phase(0);
                
                History phase_accum(0);
                
                phase_accum = wrap(phase_accum + frequency / samplerate);
                
                out1 = sin(phase_accum * twopi);
            )";
        }
        
        std::string generateWaveshaper()
        {
            return R"(
                // Gen~ waveshaping distortion
                Param drive(1, min=0.1, max=10);
                Param mix(0.5, min=0, max=1);
                
                in1_driven = in1 * drive;
                distorted = tanh(in1_driven);
                
                out1 = in1 * (1 - mix) + distorted * mix;
            )";
        }
    };
    
    struct DeviceChain
    {
        std::vector<MaxForLiveDevice*> devices;
        
        void process(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midi)
        {
            // Process through device chain
            for (auto* device : devices)
            {
                if (device != nullptr)
                {
                    device->processAudio(buffer);
                    device->processMidi(midi);
                }
            }
        }
    };
    
    virtual void processAudio(juce::AudioBuffer<float>& buffer) = 0;
    virtual void processMidi(juce::MidiBuffer& midi) = 0;
    
    void addParameter(const std::string& name, float min, float max, float defaultVal)
    {
        Parameter param;
        param.name = name;
        param.min = min;
        param.max = max;
        param.defaultValue = defaultVal;
        param.value = defaultVal;
        param.type = Parameter::Float;
        param.automated = true;
        param.visible = true;
        
        parameters.push_back(param);
    }
    
    float getParameterValue(const std::string& name)
    {
        for (const auto& param : parameters)
        {
            if (param.name == name)
                return param.value;
        }
        return 0.0f;
    }
    
protected:
    std::vector<Parameter> parameters;
    LiveAPI liveAPI;
};
"""
            },
            
            "creative_tools": {
                "description": "Creative composition and performance tools",
                "features": [
                    "MIDI arpeggiator",
                    "Note length/velocity",
                    "Scale mode (key lock)",
                    "Chord generator",
                    "Random MIDI effects",
                    "Groove pool swing",
                    "Audio to MIDI conversion",
                    "Capture MIDI/audio"
                ],
                "code": """
// Creative MIDI Tools
class CreativeMIDITools
{
public:
    class Arpeggiator
    {
    public:
        enum Pattern
        {
            Up, Down, UpDown, Random, OrderPlayed, Chord
        };
        
        void processBlock(juce::MidiBuffer& midiMessages, int numSamples)
        {
            // Hold incoming notes
            for (const auto metadata : midiMessages)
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
            
            // Clear output
            midiMessages.clear();
            
            // Generate arpeggiated pattern
            if (!heldNotes.empty())
            {
                std::vector<int> noteList(heldNotes.begin(), heldNotes.end());
                std::sort(noteList.begin(), noteList.end());
                
                // Apply pattern
                int currentNote = selectNoteFromPattern(noteList);
                
                // Add note at sample-accurate timing
                midiMessages.addEvent(juce::MidiMessage::noteOn(1, currentNote, (juce::uint8)100),
                                     arpPosition);
                
                // Advance arp position
                arpPosition += samplesPerStep;
                if (arpPosition >= numSamples)
                {
                    arpPosition -= numSamples;
                    stepIndex++;
                }
            }
        }
        
        int selectNoteFromPattern(const std::vector<int>& notes)
        {
            switch (pattern)
            {
                case Up:
                    return notes[stepIndex % notes.size()];
                
                case Down:
                    return notes[(notes.size() - 1) - (stepIndex % notes.size())];
                
                case UpDown:
                {
                    int fullCycle = (notes.size() - 1) * 2;
                    int pos = stepIndex % fullCycle;
                    if (pos < static_cast<int>(notes.size()))
                        return notes[pos];
                    else
                        return notes[fullCycle - pos];
                }
                
                case Random:
                    return notes[rand() % notes.size()];
                
                default:
                    return notes[0];
            }
        }
        
        void setRate(float stepsPerBeat)
        {
            this->stepsPerBeat = stepsPerBeat;
            samplesPerStep = static_cast<int>((60.0f / tempo) * (sampleRate / stepsPerBeat));
        }
        
    private:
        Pattern pattern = Up;
        std::set<int> heldNotes;
        int stepIndex = 0;
        int arpPosition = 0;
        int samplesPerStep = 1000;
        float stepsPerBeat = 4.0f;
        float tempo = 120.0f;
        float sampleRate = 48000.0f;
    };
    
    class ScaleMode
    {
    public:
        // Constrain notes to scale (key lock)
        
        void setScale(const std::string& scaleName, int rootNote)
        {
            this->rootNote = rootNote;
            scaleNotes.clear();
            
            if (scaleName == "Major")
            {
                scaleNotes = {0, 2, 4, 5, 7, 9, 11};  // W-W-H-W-W-W-H
            }
            else if (scaleName == "Minor")
            {
                scaleNotes = {0, 2, 3, 5, 7, 8, 10};  // W-H-W-W-H-W-W
            }
            else if (scaleName == "Dorian")
            {
                scaleNotes = {0, 2, 3, 5, 7, 9, 10};
            }
            else if (scaleName == "Pentatonic Minor")
            {
                scaleNotes = {0, 3, 5, 7, 10};
            }
            // ... more scales
        }
        
        int quantizeNoteToScale(int inputNote)
        {
            // Map any MIDI note to nearest scale note
            
            int octave = inputNote / 12;
            int noteInOctave = inputNote % 12;
            int relativeNote = noteInOctave - rootNote;
            
            // Find nearest scale degree
            int nearestScaleNote = scaleNotes[0];
            int minDistance = 12;
            
            for (int scaleNote : scaleNotes)
            {
                int distance = std::abs(relativeNote - scaleNote);
                if (distance < minDistance)
                {
                    minDistance = distance;
                    nearestScaleNote = scaleNote;
                }
            }
            
            return (octave * 12) + rootNote + nearestScaleNote;
        }
        
        void processBlock(juce::MidiBuffer& midiMessages)
        {
            juce::MidiBuffer quantized;
            
            for (const auto metadata : midiMessages)
            {
                auto message = metadata.getMessage();
                
                if (message.isNoteOnOrOff())
                {
                    int originalNote = message.getNoteNumber();
                    int quantizedNote = quantizeNoteToScale(originalNote);
                    
                    auto newMessage = message;
                    newMessage.setNoteNumber(quantizedNote);
                    quantized.addEvent(newMessage, metadata.samplePosition);
                }
                else
                {
                    quantized.addEvent(message, metadata.samplePosition);
                }
            }
            
            midiMessages.swapWith(quantized);
        }
        
    private:
        int rootNote = 60;  // C
        std::vector<int> scaleNotes;
    };
    
    class ChordGenerator
    {
    public:
        enum ChordType
        {
            Major, Minor, Dominant7, Major7, Minor7, Diminished, Augmented, Sus2, Sus4
        };
        
        std::vector<int> generateChord(int rootNote, ChordType type)
        {
            std::vector<int> chord;
            chord.push_back(rootNote);
            
            switch (type)
            {
                case Major:
                    chord.push_back(rootNote + 4);  // Major 3rd
                    chord.push_back(rootNote + 7);  // Perfect 5th
                    break;
                
                case Minor:
                    chord.push_back(rootNote + 3);  // Minor 3rd
                    chord.push_back(rootNote + 7);  // Perfect 5th
                    break;
                
                case Dominant7:
                    chord.push_back(rootNote + 4);  // Major 3rd
                    chord.push_back(rootNote + 7);  // Perfect 5th
                    chord.push_back(rootNote + 10); // Minor 7th
                    break;
                
                case Major7:
                    chord.push_back(rootNote + 4);  // Major 3rd
                    chord.push_back(rootNote + 7);  // Perfect 5th
                    chord.push_back(rootNote + 11); // Major 7th
                    break;
                
                // ... more chord types
            }
            
            return chord;
        }
        
        void processBlock(juce::MidiBuffer& midiMessages)
        {
            juce::MidiBuffer chorded;
            
            for (const auto metadata : midiMessages)
            {
                auto message = metadata.getMessage();
                
                if (message.isNoteOn())
                {
                    int rootNote = message.getNoteNumber();
                    auto chord = generateChord(rootNote, currentChordType);
                    
                    // Add all notes in chord
                    for (int note : chord)
                    {
                        chorded.addEvent(juce::MidiMessage::noteOn(1, note, message.getVelocity()),
                                       metadata.samplePosition);
                    }
                }
                else if (message.isNoteOff())
                {
                    int rootNote = message.getNoteNumber();
                    auto chord = generateChord(rootNote, currentChordType);
                    
                    // Release all notes in chord
                    for (int note : chord)
                    {
                        chorded.addEvent(juce::MidiMessage::noteOff(1, note, message.getVelocity()),
                                       metadata.samplePosition);
                    }
                }
                else
                {
                    chorded.addEvent(message, metadata.samplePosition);
                }
            }
            
            midiMessages.swapWith(chorded);
        }
        
    private:
        ChordType currentChordType = Major;
    };
    
    class GrooveEngine
    {
    public:
        // Apply swing and timing variations
        
        void setSwing(float amount)
        {
            // Amount: 0.0 = no swing, 1.0 = maximum swing
            swingAmount = amount;
        }
        
        void processBlock(juce::MidiBuffer& midiMessages, int numSamples)
        {
            juce::MidiBuffer grooved;
            
            for (const auto metadata : midiMessages)
            {
                auto message = metadata.getMessage();
                int samplePos = metadata.samplePosition;
                
                // Apply swing by delaying odd 16th notes
                float beatPosition = samplePos / (sampleRate / (tempo / 60.0f));
                float sixteenthPos = std::fmod(beatPosition * 4.0f, 2.0f);
                
                if (sixteenthPos >= 1.0f && sixteenthPos < 2.0f)
                {
                    // Odd 16th note - apply swing delay
                    int swingDelay = static_cast<int>(swingAmount * sampleRate * 0.05f);
                    samplePos += swingDelay;
                }
                
                grooved.addEvent(message, samplePos);
            }
            
            midiMessages.swapWith(grooved);
        }
        
    private:
        float swingAmount = 0.5f;
        float tempo = 120.0f;
        float sampleRate = 48000.0f;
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
