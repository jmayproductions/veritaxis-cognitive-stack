"""
Akai MPC Sampling and Sequencing Knowledge Base
Contains sampling, sequencing, pad performance, and beat production
"""

class AkaiMPCKnowledgeBase:
    """Knowledge base for Akai MPC standalone sampling workstation"""
    
    def __init__(self):
        self.knowledge = {
            "sampling_engine": {
                "description": "Audio sampling and sample manipulation",
                "features": [
                    "Real-time sampling",
                    "Sample slicing",
                    "Time-stretching",
                    "Pitch-shifting",
                    "Looping and trimming",
                    "Sample layering",
                    "Velocity layers",
                    "Round-robin sampling"
                ],
                "code": """
// MPC-Style Sampling Engine
class MPCSamplingEngine
{
public:
    struct Sample
    {
        std::string name;
        juce::AudioBuffer<float> audioData;
        float sampleRate;
        
        // Sample parameters
        float startPoint;     // 0.0 to 1.0
        float endPoint;       // 0.0 to 1.0
        float loopStart;
        float loopEnd;
        bool loopEnabled;
        
        // Playback parameters
        float pitch;          // Semitones
        float tune;           // Cents
        float level;
        float pan;
        
        // Envelope
        float attack;
        float decay;
        float sustain;
        float release;
        
        // Filter
        float filterCutoff;
        float filterResonance;
        int filterType;       // 0=LP, 1=HP, 2=BP
    };
    
    class SamplePlayer
    {
    public:
        void trigger(int midiNote, float velocity)
        {
            if (currentSample == nullptr)
                return;
            
            isPlaying = true;
            playPosition = currentSample->startPoint * currentSample->audioData.getNumSamples();
            currentVelocity = velocity;
            
            // Calculate pitch shift based on MIDI note
            int rootNote = 60;  // Middle C
            float semitones = (midiNote - rootNote) + currentSample->pitch;
            pitchRatio = std::pow(2.0f, semitones / 12.0f);
            
            // Trigger envelope
            envelope.trigger();
        }
        
        void stop()
        {
            envelope.release();
        }
        
        float getNextSample()
        {
            if (!isPlaying || currentSample == nullptr)
                return 0.0f;
            
            // Get sample with interpolation
            float sample = getInterpolatedSample(playPosition);
            
            // Apply envelope
            float envValue = envelope.getNextSample();
            sample *= envValue * currentSample->level * currentVelocity;
            
            // Apply filter
            sample = processFilter(sample);
            
            // Advance play position with pitch shift
            playPosition += pitchRatio;
            
            // Handle looping
            if (currentSample->loopEnabled)
            {
                float loopStartSample = currentSample->loopStart * currentSample->audioData.getNumSamples();
                float loopEndSample = currentSample->loopEnd * currentSample->audioData.getNumSamples();
                
                if (playPosition >= loopEndSample)
                {
                    playPosition = loopStartSample + (playPosition - loopEndSample);
                }
            }
            else
            {
                // One-shot playback
                float endSample = currentSample->endPoint * currentSample->audioData.getNumSamples();
                
                if (playPosition >= endSample)
                {
                    isPlaying = false;
                    return 0.0f;
                }
            }
            
            return sample;
        }
        
        float getInterpolatedSample(float position)
        {
            int index = static_cast<int>(position);
            float frac = position - index;
            
            if (index >= currentSample->audioData.getNumSamples() - 1)
                return 0.0f;
            
            // Linear interpolation
            float s1 = currentSample->audioData.getSample(0, index);
            float s2 = currentSample->audioData.getSample(0, index + 1);
            
            return s1 + (s2 - s1) * frac;
        }
        
        float processFilter(float input)
        {
            // Simple one-pole filter
            float cutoff = currentSample->filterCutoff;
            float coeff = 1.0f - std::exp(-2.0f * juce::MathConstants<float>::pi * cutoff / 48000.0f);
            
            filterState += coeff * (input - filterState);
            
            return filterState;
        }
        
        void setSample(Sample* sample)
        {
            currentSample = sample;
        }
        
    private:
        Sample* currentSample = nullptr;
        bool isPlaying = false;
        float playPosition = 0.0f;
        float pitchRatio = 1.0f;
        float currentVelocity = 1.0f;
        float filterState = 0.0f;
        
        struct Envelope
        {
            void trigger() { stage = Attack; value = 0.0f; }
            void release() { stage = Release; }
            
            float getNextSample()
            {
                switch (stage)
                {
                    case Attack:
                        value += 0.01f;  // Simplified
                        if (value >= 1.0f) { value = 1.0f; stage = Decay; }
                        break;
                    
                    case Decay:
                        value -= 0.005f;
                        if (value <= 0.7f) { value = 0.7f; stage = Sustain; }
                        break;
                    
                    case Sustain:
                        value = 0.7f;
                        break;
                    
                    case Release:
                        value -= 0.002f;
                        if (value <= 0.0f) value = 0.0f;
                        break;
                }
                return value;
            }
            
            enum Stage { Attack, Decay, Sustain, Release } stage = Attack;
            float value = 0.0f;
        } envelope;
    };
    
    class SampleSlicer
    {
    public:
        // Slice sample into multiple segments (for chopping breaks)
        
        std::vector<Sample> sliceByTransients(const Sample& source)
        {
            std::vector<Sample> slices;
            std::vector<int> transientPositions = detectTransients(source.audioData);
            
            for (size_t i = 0; i < transientPositions.size() - 1; ++i)
            {
                Sample slice;
                slice.name = source.name + "_slice_" + std::to_string(i);
                slice.sampleRate = source.sampleRate;
                
                int startSample = transientPositions[i];
                int endSample = transientPositions[i + 1];
                int length = endSample - startSample;
                
                // Extract slice
                slice.audioData.setSize(1, length);
                for (int j = 0; j < length; ++j)
                {
                    slice.audioData.setSample(0, j, source.audioData.getSample(0, startSample + j));
                }
                
                slice.startPoint = 0.0f;
                slice.endPoint = 1.0f;
                
                slices.push_back(slice);
            }
            
            return slices;
        }
        
        std::vector<Sample> sliceEqually(const Sample& source, int numSlices)
        {
            std::vector<Sample> slices;
            int totalSamples = source.audioData.getNumSamples();
            int sliceLength = totalSamples / numSlices;
            
            for (int i = 0; i < numSlices; ++i)
            {
                Sample slice;
                slice.name = source.name + "_slice_" + std::to_string(i);
                slice.sampleRate = source.sampleRate;
                
                int startSample = i * sliceLength;
                int length = (i == numSlices - 1) ? totalSamples - startSample : sliceLength;
                
                slice.audioData.setSize(1, length);
                for (int j = 0; j < length; ++j)
                {
                    slice.audioData.setSample(0, j, source.audioData.getSample(0, startSample + j));
                }
                
                slice.startPoint = 0.0f;
                slice.endPoint = 1.0f;
                
                slices.push_back(slice);
            }
            
            return slices;
        }
        
    private:
        std::vector<int> detectTransients(const juce::AudioBuffer<float>& buffer)
        {
            std::vector<int> transients;
            transients.push_back(0);  // Start
            
            float threshold = 0.1f;
            
            for (int i = 1; i < buffer.getNumSamples(); ++i)
            {
                float current = std::abs(buffer.getSample(0, i));
                float previous = std::abs(buffer.getSample(0, i - 1));
                
                if (current - previous > threshold)
                {
                    transients.push_back(i);
                }
            }
            
            transients.push_back(buffer.getNumSamples() - 1);  // End
            
            return transients;
        }
    };
};
"""
            },
            
            "pad_controller": {
                "description": "16-pad velocity-sensitive controller",
                "features": [
                    "Velocity sensitivity",
                    "Pressure sensitivity",
                    "Pad banks",
                    "Note repeat",
                    "Full level triggering",
                    "Pad colors/groups",
                    "Pad mute groups",
                    "Pad link modes"
                ],
                "code": """
// MPC Pad Controller
class MPCPadController
{
public:
    static constexpr int numPads = 16;
    
    struct Pad
    {
        int padNumber;        // 0-15
        int midiNote;         // MIDI note assigned
        int bank;             // Pad bank (A, B, C, D)
        
        // Sample assignment
        int programNumber;
        int layerNumber;
        
        // Sensitivity
        float velocityCurve;  // 1.0 = linear, <1 = soft, >1 = hard
        float threshold;      // Minimum velocity to trigger
        
        // Visual
        int color;            // RGB color for LED
        bool isLit;
        
        // Mute group
        int muteGroup;        // 0 = no group, 1-8 = group number
    };
    
    class NoteRepeat
    {
    public:
        // Rhythmic note repeat (like hold and retrigger)
        
        void enable(float rate, bool swing)
        {
            enabled = true;
            repeatRate = rate;
            swingEnabled = swing;
            swingAmount = 0.66f;  // 66% swing
        }
        
        void disable()
        {
            enabled = false;
        }
        
        void process(juce::MidiBuffer& midiMessages, int numSamples, float tempo)
        {
            if (!enabled || heldPads.empty())
                return;
            
            // Calculate samples per repeat
            float beatsPerSecond = tempo / 60.0f;
            float repeatsPerSecond = beatsPerSecond * repeatRate;
            int samplesPerRepeat = static_cast<int>(sampleRate / repeatsPerSecond);
            
            sampleCounter += numSamples;
            
            while (sampleCounter >= samplesPerRepeat)
            {
                sampleCounter -= samplesPerRepeat;
                
                // Apply swing on odd beats
                int swingDelay = 0;
                if (swingEnabled && (repeatCounter % 2 == 1))
                {
                    swingDelay = static_cast<int>(samplesPerRepeat * (swingAmount - 0.5f));
                }
                
                // Trigger all held pads
                for (int padNumber : heldPads)
                {
                    int midiNote = padMidiNotes[padNumber];
                    midiMessages.addEvent(
                        juce::MidiMessage::noteOn(1, midiNote, (juce::uint8)100),
                        swingDelay
                    );
                }
                
                repeatCounter++;
            }
        }
        
        void addHeldPad(int padNumber, int midiNote)
        {
            heldPads.insert(padNumber);
            padMidiNotes[padNumber] = midiNote;
        }
        
        void removeHeldPad(int padNumber)
        {
            heldPads.erase(padNumber);
        }
        
    private:
        bool enabled = false;
        float repeatRate = 4.0f;  // 16th notes (4 per beat)
        bool swingEnabled = false;
        float swingAmount = 0.66f;
        std::set<int> heldPads;
        std::map<int, int> padMidiNotes;
        int sampleCounter = 0;
        int repeatCounter = 0;
        float sampleRate = 48000.0f;
    };
    
    class MuteGroup
    {
    public:
        // Mute groups for exclusive playback (like hi-hat open/close)
        
        void trigger(int padNumber, int muteGroup)
        {
            if (muteGroup > 0)
            {
                // Mute all other pads in this group
                for (auto& [pad, group] : padMuteGroups)
                {
                    if (group == muteGroup && pad != padNumber)
                    {
                        mutePad(pad);
                    }
                }
            }
        }
        
        void setMuteGroup(int padNumber, int group)
        {
            padMuteGroups[padNumber] = group;
        }
        
    private:
        std::map<int, int> padMuteGroups;
        
        void mutePad(int padNumber)
        {
            // Send note-off for this pad
        }
    };
    
    void handlePadHit(int padNumber, float velocity)
    {
        if (padNumber < 0 || padNumber >= numPads)
            return;
        
        Pad& pad = pads[padNumber];
        
        // Apply velocity curve
        float adjustedVelocity = std::pow(velocity, pad.velocityCurve);
        
        // Check threshold
        if (adjustedVelocity < pad.threshold)
            return;
        
        // Check mute group
        muteGroup.trigger(padNumber, pad.muteGroup);
        
        // Light up pad
        pad.isLit = true;
        
        // Trigger sample or MIDI note
        if (noteRepeat.enabled)
        {
            noteRepeat.addHeldPad(padNumber, pad.midiNote);
        }
        else
        {
            triggerPad(padNumber, adjustedVelocity);
        }
    }
    
    void handlePadRelease(int padNumber)
    {
        if (padNumber < 0 || padNumber >= numPads)
            return;
        
        Pad& pad = pads[padNumber];
        pad.isLit = false;
        
        if (noteRepeat.enabled)
        {
            noteRepeat.removeHeldPad(padNumber);
        }
        else
        {
            releasePad(padNumber);
        }
    }
    
    void setPadBank(int bank)
    {
        currentBank = bank;
        
        // Update pad assignments for new bank
        for (int i = 0; i < numPads; ++i)
        {
            pads[i].bank = bank;
            pads[i].midiNote = 36 + (bank * numPads) + i;  // C1, C#1, D1, etc.
        }
    }
    
private:
    std::array<Pad, numPads> pads;
    int currentBank = 0;
    NoteRepeat noteRepeat;
    MuteGroup muteGroup;
    
    void triggerPad(int padNumber, float velocity) {}
    void releasePad(int padNumber) {}
};
"""
            },
            
            "step_sequencer": {
                "description": "Classic MPC step sequencing",
                "features": [
                    "16-track sequencing",
                    "Step recording",
                    "Real-time recording",
                    "Quantization",
                    "Swing/timing",
                    "Note editing",
                    "Pattern chaining",
                    "Song mode"
                ],
                "code": """
// MPC Step Sequencer
class MPCStepSequencer
{
public:
    struct Note
    {
        int midiNote;
        float velocity;
        float startTime;      // In beats
        float duration;       // In beats
        int track;
    };
    
    struct Track
    {
        std::string name;
        std::vector<Note> notes;
        int midiChannel;
        bool muted;
        bool solo;
        int programNumber;    // Assigned pad/sample
    };
    
    struct Pattern
    {
        std::string name;
        float lengthInBars;   // Pattern length (1, 2, 4, 8 bars)
        int timeSignatureNum;
        int timeSignatureDen;
        std::array<Track, 16> tracks;
    };
    
    class StepRecorder
    {
    public:
        // Classic 16-step recording
        
        void startRecording(int trackNumber)
        {
            recording = true;
            currentTrack = trackNumber;
            currentStep = 0;
        }
        
        void recordStep(int midiNote, float velocity)
        {
            if (!recording)
                return;
            
            Note note;
            note.midiNote = midiNote;
            note.velocity = velocity;
            note.startTime = currentStep * stepDuration;
            note.duration = stepDuration;
            note.track = currentTrack;
            
            recordedNotes.push_back(note);
            
            currentStep++;
            if (currentStep >= 16)
            {
                currentStep = 0;  // Loop
            }
        }
        
        void stopRecording()
        {
            recording = false;
        }
        
    private:
        bool recording = false;
        int currentTrack = 0;
        int currentStep = 0;
        float stepDuration = 0.25f;  // 16th notes
        std::vector<Note> recordedNotes;
    };
    
    class Quantizer
    {
    public:
        enum QuantizeAmount
        {
            Off, Eighth, Sixteenth, ThirtySecond, EighthTriplet, SixteenthTriplet
        };
        
        float quantizeTime(float time, QuantizeAmount amount, float swing)
        {
            if (amount == Off)
                return time;
            
            float grid = getGridSize(amount);
            
            // Quantize to nearest grid point
            float quantized = std::round(time / grid) * grid;
            
            // Apply swing to odd beats
            int beatNumber = static_cast<int>(quantized / grid);
            if (swing > 0.0f && (beatNumber % 2 == 1))
            {
                quantized += grid * (swing * 0.5f);
            }
            
            return quantized;
        }
        
        float getGridSize(QuantizeAmount amount)
        {
            switch (amount)
            {
                case Eighth: return 0.5f;          // 1/8 note
                case Sixteenth: return 0.25f;      // 1/16 note
                case ThirtySecond: return 0.125f;  // 1/32 note
                case EighthTriplet: return 1.0f / 3.0f;     // 1/8 triplet
                case SixteenthTriplet: return 1.0f / 6.0f;  // 1/16 triplet
                default: return 0.25f;
            }
        }
        
        void quantizeTrack(Track& track, QuantizeAmount amount, float swing)
        {
            for (auto& note : track.notes)
            {
                note.startTime = quantizeTime(note.startTime, amount, swing);
            }
        }
    };
    
    class PatternPlayer
    {
    public:
        void play(Pattern& pattern, float tempo, int startSample, int numSamples,
                 juce::MidiBuffer& midiMessages)
        {
            float beatsPerSecond = tempo / 60.0f;
            float samplesPerBeat = sampleRate / beatsPerSecond;
            
            for (int i = 0; i < numSamples; ++i)
            {
                float currentBeat = playPosition;
                
                // Check each track for notes at current beat
                for (auto& track : pattern.tracks)
                {
                    if (track.muted || (hasAnySolo(pattern) && !track.solo))
                        continue;
                    
                    for (const auto& note : track.notes)
                    {
                        // Check if note starts at current beat
                        if (std::abs(note.startTime - currentBeat) < 0.001f)
                        {
                            // Trigger note
                            midiMessages.addEvent(
                                juce::MidiMessage::noteOn(track.midiChannel, note.midiNote,
                                                        (juce::uint8)(note.velocity * 127)),
                                startSample + i
                            );
                        }
                        
                        // Check if note ends at current beat
                        float noteEnd = note.startTime + note.duration;
                        if (std::abs(noteEnd - currentBeat) < 0.001f)
                        {
                            // Release note
                            midiMessages.addEvent(
                                juce::MidiMessage::noteOff(track.midiChannel, note.midiNote),
                                startSample + i
                            );
                        }
                    }
                }
                
                // Advance playhead
                playPosition += 1.0f / samplesPerBeat;
                
                // Loop pattern
                float patternLengthBeats = pattern.lengthInBars * pattern.timeSignatureNum;
                if (playPosition >= patternLengthBeats)
                {
                    playPosition -= patternLengthBeats;
                }
            }
        }
        
    private:
        float playPosition = 0.0f;
        float sampleRate = 48000.0f;
        
        bool hasAnySolo(const Pattern& pattern)
        {
            for (const auto& track : pattern.tracks)
            {
                if (track.solo)
                    return true;
            }
            return false;
        }
    };
    
    void addNote(int trackNumber, const Note& note)
    {
        if (trackNumber >= 0 && trackNumber < 16)
        {
            currentPattern.tracks[trackNumber].notes.push_back(note);
        }
    }
    
    void deleteNote(int trackNumber, int noteIndex)
    {
        if (trackNumber >= 0 && trackNumber < 16)
        {
            auto& notes = currentPattern.tracks[trackNumber].notes;
            if (noteIndex >= 0 && noteIndex < static_cast<int>(notes.size()))
            {
                notes.erase(notes.begin() + noteIndex);
            }
        }
    }
    
private:
    Pattern currentPattern;
    StepRecorder stepRecorder;
    Quantizer quantizer;
    PatternPlayer patternPlayer;
};
"""
            },
            
            "time_correction": {
                "description": "Time-stretching and beat matching",
                "features": [
                    "Master tempo control",
                    "Time-stretch algorithms",
                    "Beat detection",
                    "Auto-warping",
                    "Tempo matching",
                    "Beat sync",
                    "Grid snapping",
                    "Elastic audio"
                ],
                "code": """
// MPC Time Correction
class MPCTimeCorrection
{
public:
    class BeatDetector
    {
    public:
        // Detect tempo and beat positions
        
        struct BeatGrid
        {
            float tempo;
            std::vector<float> beatPositions;  // In seconds
        };
        
        BeatGrid detectBeats(const juce::AudioBuffer<float>& audio, float sampleRate)
        {
            BeatGrid grid;
            
            // Calculate onset detection function
            std::vector<float> onsetStrength = calculateOnsetStrength(audio);
            
            // Find peaks in onset function
            std::vector<float> peaks = findPeaks(onsetStrength);
            
            // Estimate tempo from peak intervals
            grid.tempo = estimateTempo(peaks, sampleRate);
            
            // Refine beat positions
            grid.beatPositions = refineBeatGrid(peaks, grid.tempo, sampleRate);
            
            return grid;
        }
        
    private:
        std::vector<float> calculateOnsetStrength(const juce::AudioBuffer<float>& audio)
        {
            std::vector<float> strength;
            int hopSize = 512;
            
            for (int i = 0; i < audio.getNumSamples() - hopSize; i += hopSize)
            {
                float energy = 0.0f;
                for (int j = 0; j < hopSize; ++j)
                {
                    float sample = audio.getSample(0, i + j);
                    energy += sample * sample;
                }
                strength.push_back(std::sqrt(energy));
            }
            
            return strength;
        }
        
        std::vector<float> findPeaks(const std::vector<float>& signal)
        {
            std::vector<float> peaks;
            float threshold = 0.3f;
            
            for (size_t i = 1; i < signal.size() - 1; ++i)
            {
                if (signal[i] > signal[i - 1] && signal[i] > signal[i + 1] &&
                    signal[i] > threshold)
                {
                    peaks.push_back(static_cast<float>(i));
                }
            }
            
            return peaks;
        }
        
        float estimateTempo(const std::vector<float>& peaks, float sampleRate)
        {
            if (peaks.size() < 2)
                return 120.0f;
            
            // Calculate average interval between peaks
            float totalInterval = 0.0f;
            for (size_t i = 1; i < peaks.size(); ++i)
            {
                totalInterval += peaks[i] - peaks[i - 1];
            }
            float avgInterval = totalInterval / (peaks.size() - 1);
            
            // Convert to BPM
            float hopSize = 512.0f;
            float secondsPerBeat = (avgInterval * hopSize) / sampleRate;
            float tempo = 60.0f / secondsPerBeat;
            
            // Adjust to reasonable range (80-160 BPM)
            while (tempo < 80.0f) tempo *= 2.0f;
            while (tempo > 160.0f) tempo /= 2.0f;
            
            return tempo;
        }
        
        std::vector<float> refineBeatGrid(const std::vector<float>& peaks, float tempo,
                                         float sampleRate)
        {
            // Create regular beat grid based on tempo
            std::vector<float> grid;
            float secondsPerBeat = 60.0f / tempo;
            float hopSize = 512.0f;
            
            for (size_t i = 0; i < peaks.size(); ++i)
            {
                float time = (peaks[i] * hopSize) / sampleRate;
                grid.push_back(time);
            }
            
            return grid;
        }
    };
    
    class TimeStretcher
    {
    public:
        // Time-stretch audio to match target tempo
        
        juce::AudioBuffer<float> stretchToTempo(const juce::AudioBuffer<float>& input,
                                                float originalTempo,
                                                float targetTempo)
        {
            float ratio = originalTempo / targetTempo;
            
            // Create output buffer with new length
            int newLength = static_cast<int>(input.getNumSamples() * ratio);
            juce::AudioBuffer<float> output;
            output.setSize(input.getNumChannels(), newLength);
            output.clear();
            
            // Simple resampling (would use phase vocoder for quality)
            for (int ch = 0; ch < input.getNumChannels(); ++ch)
            {
                for (int i = 0; i < newLength; ++i)
                {
                    float sourcePos = i / ratio;
                    int index = static_cast<int>(sourcePos);
                    
                    if (index < input.getNumSamples() - 1)
                    {
                        float frac = sourcePos - index;
                        float s1 = input.getSample(ch, index);
                        float s2 = input.getSample(ch, index + 1);
                        output.setSample(ch, i, s1 + (s2 - s1) * frac);
                    }
                }
            }
            
            return output;
        }
    };
    
    void enableMasterTempo(bool enable)
    {
        masterTempoEnabled = enable;
    }
    
    void setMasterTempo(float bpm)
    {
        masterTempo = bpm;
        
        if (masterTempoEnabled)
        {
            // Adjust all samples to match master tempo
            adjustAllSamplesToTempo();
        }
    }
    
private:
    bool masterTempoEnabled = false;
    float masterTempo = 120.0f;
    BeatDetector beatDetector;
    TimeStretcher timeStretcher;
    
    void adjustAllSamplesToTempo() {}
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
