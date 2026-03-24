"""
MIDI Fundamentals Knowledge Base
Contains MIDI protocol, General MIDI standard, and message handling
"""

class MIDIFundamentalsKnowledgeBase:
    """Knowledge base for MIDI protocol and implementation"""
    
    def __init__(self):
        self.knowledge = {
            "midi_messages": {
                "description": "Core MIDI message types and data structure",
                "features": [
                    "Note On/Off messages",
                    "Control Change (CC)",
                    "Program Change",
                    "Pitch Bend",
                    "Channel Pressure (Aftertouch)",
                    "Poly Aftertouch",
                    "System messages",
                    "Running status"
                ],
                "code": """
// MIDI Message Handler
class MIDIMessageHandler
{
public:
    enum MessageType
    {
        NoteOff = 0x80,
        NoteOn = 0x90,
        PolyAftertouch = 0xA0,
        ControlChange = 0xB0,
        ProgramChange = 0xC0,
        ChannelPressure = 0xD0,
        PitchBend = 0xE0,
        SystemMessage = 0xF0
    };
    
    struct MIDIMessage
    {
        uint8_t status;
        uint8_t data1;
        uint8_t data2;
        uint8_t channel;  // 0-15
        MessageType type;
    };
    
    class MessageParser
    {
    public:
        MIDIMessage parse(const uint8_t* data, int length)
        {
            MIDIMessage msg;
            
            // Extract status byte
            msg.status = data[0];
            msg.channel = msg.status & 0x0F;
            msg.type = static_cast<MessageType>(msg.status & 0xF0);
            
            // Parse data bytes based on message type
            switch (msg.type)
            {
                case NoteOff:
                case NoteOn:
                case PolyAftertouch:
                case ControlChange:
                case PitchBend:
                    // 3-byte messages
                    msg.data1 = data[1] & 0x7F;  // Note/CC number
                    msg.data2 = data[2] & 0x7F;  // Velocity/Value
                    break;
                
                case ProgramChange:
                case ChannelPressure:
                    // 2-byte messages
                    msg.data1 = data[1] & 0x7F;
                    msg.data2 = 0;
                    break;
                
                default:
                    msg.data1 = 0;
                    msg.data2 = 0;
                    break;
            }
            
            return msg;
        }
        
        // Handle Note On with velocity 0 as Note Off
        bool isNoteOff(const MIDIMessage& msg)
        {
            return (msg.type == NoteOff) || 
                   (msg.type == NoteOn && msg.data2 == 0);
        }
    };
    
    class NoteHandler
    {
    public:
        void handleNoteOn(uint8_t note, uint8_t velocity, uint8_t channel)
        {
            // note: 0-127 (middle C = 60)
            // velocity: 0-127 (0 = note off)
            
            if (velocity == 0)
            {
                handleNoteOff(note, channel);
                return;
            }
            
            // Convert MIDI note to frequency
            float frequency = 440.0f * std::pow(2.0f, (note - 69) / 12.0f);
            
            // Normalize velocity to 0.0-1.0
            float normalizedVelocity = velocity / 127.0f;
            
            // Trigger note with frequency and velocity
            triggerNote(note, frequency, normalizedVelocity, channel);
        }
        
        void handleNoteOff(uint8_t note, uint8_t channel)
        {
            // Release note
            releaseNote(note, channel);
        }
        
    private:
        void triggerNote(uint8_t note, float frequency, 
                        float velocity, uint8_t channel)
        {
            // Implementation: start voice with given parameters
        }
        
        void releaseNote(uint8_t note, uint8_t channel)
        {
            // Implementation: release voice
        }
    };
    
    class ControlChangeHandler
    {
    public:
        // Standard CC numbers
        enum CCNumber
        {
            BankSelect = 0,
            ModWheel = 1,
            BreathController = 2,
            FootController = 4,
            PortamentoTime = 5,
            Volume = 7,
            Balance = 8,
            Pan = 10,
            Expression = 11,
            Sustain = 64,
            Portamento = 65,
            Sostenuto = 66,
            SoftPedal = 67,
            LegatoFootswitch = 68,
            Hold2 = 69,
            FilterResonance = 71,
            ReleaseTime = 72,
            AttackTime = 73,
            FilterCutoff = 74,
            AllSoundOff = 120,
            ResetAllControllers = 121,
            AllNotesOff = 123
        };
        
        void handleCC(uint8_t ccNumber, uint8_t value, uint8_t channel)
        {
            // Normalize value to 0.0-1.0
            float normalizedValue = value / 127.0f;
            
            switch (ccNumber)
            {
                case ModWheel:
                    setModulation(normalizedValue);
                    break;
                
                case Volume:
                    setVolume(normalizedValue);
                    break;
                
                case Pan:
                    setPan(normalizedValue * 2.0f - 1.0f);  // -1.0 to 1.0
                    break;
                
                case Expression:
                    setExpression(normalizedValue);
                    break;
                
                case Sustain:
                    setSustain(value >= 64);  // On if >= 64
                    break;
                
                case FilterCutoff:
                    setFilterCutoff(normalizedValue);
                    break;
                
                case FilterResonance:
                    setFilterResonance(normalizedValue);
                    break;
                
                case AllNotesOff:
                    allNotesOff(channel);
                    break;
                
                default:
                    // Handle other CCs
                    break;
            }
        }
        
    private:
        void setModulation(float amount) {}
        void setVolume(float level) {}
        void setPan(float position) {}
        void setExpression(float amount) {}
        void setSustain(bool on) {}
        void setFilterCutoff(float cutoff) {}
        void setFilterResonance(float resonance) {}
        void allNotesOff(uint8_t channel) {}
    };
    
    class PitchBendHandler
    {
    public:
        void handlePitchBend(uint8_t lsb, uint8_t msb, uint8_t channel)
        {
            // Combine LSB and MSB into 14-bit value
            int16_t pitchBend = (msb << 7) | lsb;
            
            // Center is 8192, range is 0-16383
            float normalized = (pitchBend - 8192) / 8192.0f;  // -1.0 to 1.0
            
            // Apply pitch bend range (typically ±2 semitones)
            float semitones = normalized * pitchBendRange;
            
            applyPitchBend(semitones, channel);
        }
        
        void setPitchBendRange(float semitones)
        {
            pitchBendRange = semitones;
        }
        
    private:
        float pitchBendRange = 2.0f;  // Default ±2 semitones
        
        void applyPitchBend(float semitones, uint8_t channel)
        {
            // Implementation: adjust pitch of all active notes
        }
    };
};
"""
            },
            
            "general_midi": {
                "description": "General MIDI standard instrument and drum mapping",
                "features": [
                    "GM instrument map (128 programs)",
                    "GM drum map (percussion on channel 10)",
                    "Bank Select MSB/LSB",
                    "Program families",
                    "Standard controller assignments",
                    "GM system messages",
                    "GM reset",
                    "GS/XG extensions"
                ],
                "code": """
// General MIDI Standard Implementation
class GeneralMIDI
{
public:
    class InstrumentMap
    {
    public:
        // GM Program Numbers (0-127)
        enum GMInstrument
        {
            // Piano (1-8)
            AcousticGrandPiano = 0,
            BrightAcousticPiano = 1,
            ElectricGrandPiano = 2,
            HonkyTonkPiano = 3,
            ElectricPiano1 = 4,
            ElectricPiano2 = 5,
            Harpsichord = 6,
            Clavinet = 7,
            
            // Chromatic Percussion (9-16)
            Celesta = 8,
            Glockenspiel = 9,
            MusicBox = 10,
            Vibraphone = 11,
            Marimba = 12,
            Xylophone = 13,
            TubularBells = 14,
            Dulcimer = 15,
            
            // Organ (17-24)
            DrawbarOrgan = 16,
            PercussiveOrgan = 17,
            RockOrgan = 18,
            ChurchOrgan = 19,
            ReedOrgan = 20,
            Accordion = 21,
            Harmonica = 22,
            TangoAccordion = 23,
            
            // Guitar (25-32)
            AcousticGuitarNylon = 24,
            AcousticGuitarSteel = 25,
            ElectricGuitarJazz = 26,
            ElectricGuitarClean = 27,
            ElectricGuitarMuted = 28,
            OverdrivenGuitar = 29,
            DistortionGuitar = 30,
            GuitarHarmonics = 31,
            
            // Bass (33-40)
            AcousticBass = 32,
            ElectricBassFinger = 33,
            ElectricBassPick = 34,
            FretlessBass = 35,
            SlapBass1 = 36,
            SlapBass2 = 37,
            SynthBass1 = 38,
            SynthBass2 = 39,
            
            // Strings (41-48)
            Violin = 40,
            Viola = 41,
            Cello = 42,
            Contrabass = 43,
            TremoloStrings = 44,
            PizzicatoStrings = 45,
            OrchestralHarp = 46,
            Timpani = 47,
            
            // Ensemble (49-56)
            StringEnsemble1 = 48,
            StringEnsemble2 = 49,
            SynthStrings1 = 50,
            SynthStrings2 = 51,
            ChoirAahs = 52,
            VoiceOohs = 53,
            SynthVoice = 54,
            OrchestraHit = 55,
            
            // Brass (57-64)
            Trumpet = 56,
            Trombone = 57,
            Tuba = 58,
            MutedTrumpet = 59,
            FrenchHorn = 60,
            BrassSection = 61,
            SynthBrass1 = 62,
            SynthBrass2 = 63,
            
            // Reed (65-72)
            SopranoSax = 64,
            AltoSax = 65,
            TenorSax = 66,
            BaritoneSax = 67,
            Oboe = 68,
            EnglishHorn = 69,
            Bassoon = 70,
            Clarinet = 71,
            
            // Lead Synths (81-88)
            Lead1Square = 80,
            Lead2Sawtooth = 81,
            Lead3Calliope = 82,
            Lead4Chiff = 83,
            Lead5Charang = 84,
            Lead6Voice = 85,
            Lead7Fifths = 86,
            Lead8BassLead = 87,
            
            // Pad Synths (89-96)
            Pad1NewAge = 88,
            Pad2Warm = 89,
            Pad3Polysynth = 90,
            Pad4Choir = 91,
            Pad5Bowed = 92,
            Pad6Metallic = 93,
            Pad7Halo = 94,
            Pad8Sweep = 95
        };
        
        std::string getInstrumentName(int program)
        {
            static const std::string names[128] = {
                "Acoustic Grand Piano", "Bright Acoustic Piano", 
                "Electric Grand Piano", "Honky-tonk Piano",
                "Electric Piano 1", "Electric Piano 2",
                "Harpsichord", "Clavinet",
                // ... (all 128 names)
            };
            
            if (program >= 0 && program < 128)
                return names[program];
            
            return "Unknown";
        }
        
        int getInstrumentFamily(int program)
        {
            // Return family index (0-15)
            return program / 8;
        }
    };
    
    class DrumMap
    {
    public:
        // GM Percussion (Channel 10, notes 35-81)
        enum GMDrum
        {
            AcousticBassDrum = 35,
            BassDrum1 = 36,
            SideStick = 37,
            AcousticSnare = 38,
            HandClap = 39,
            ElectricSnare = 40,
            LowFloorTom = 41,
            ClosedHiHat = 42,
            HighFloorTom = 43,
            PedalHiHat = 44,
            LowTom = 45,
            OpenHiHat = 46,
            LowMidTom = 47,
            HiMidTom = 48,
            CrashCymbal1 = 49,
            HighTom = 50,
            RideCymbal1 = 51,
            ChineseCymbal = 52,
            RideBell = 53,
            Tambourine = 54,
            SplashCymbal = 55,
            Cowbell = 56,
            CrashCymbal2 = 57,
            Vibraslap = 58,
            RideCymbal2 = 59,
            HiBongo = 60,
            LowBongo = 61,
            MuteHiConga = 62,
            OpenHiConga = 63,
            LowConga = 64,
            HighTimbale = 65,
            LowTimbale = 66,
            HighAgogo = 67,
            LowAgogo = 68,
            Cabasa = 69,
            Maracas = 70,
            ShortWhistle = 71,
            LongWhistle = 72,
            ShortGuiro = 73,
            LongGuiro = 74,
            Claves = 75,
            HiWoodBlock = 76,
            LowWoodBlock = 77,
            MuteCuica = 78,
            OpenCuica = 79,
            MuteTriangle = 80,
            OpenTriangle = 81
        };
        
        std::string getDrumName(int note)
        {
            static const std::map<int, std::string> names = {
                {35, "Acoustic Bass Drum"},
                {36, "Bass Drum 1"},
                {37, "Side Stick"},
                {38, "Acoustic Snare"},
                {39, "Hand Clap"},
                {40, "Electric Snare"},
                {42, "Closed Hi-Hat"},
                {44, "Pedal Hi-Hat"},
                {46, "Open Hi-Hat"},
                {49, "Crash Cymbal 1"},
                {51, "Ride Cymbal 1"},
                {56, "Cowbell"}
                // ... etc
            };
            
            auto it = names.find(note);
            return (it != names.end()) ? it->second : "Unknown";
        }
        
        bool isDrumNote(uint8_t channel, uint8_t note)
        {
            // Channel 10 (index 9) is drums in GM
            return (channel == 9 && note >= 35 && note <= 81);
        }
    };
    
    class GMSystemMessages
    {
    public:
        // GM System On: F0 7E 7F 09 01 F7
        void sendGMSystemOn()
        {
            uint8_t sysex[] = {0xF0, 0x7E, 0x7F, 0x09, 0x01, 0xF7};
            sendSysEx(sysex, 6);
        }
        
        // GM System Off: F0 7E 7F 09 02 F7
        void sendGMSystemOff()
        {
            uint8_t sysex[] = {0xF0, 0x7E, 0x7F, 0x09, 0x02, 0xF7};
            sendSysEx(sysex, 6);
        }
        
        // Reset all controllers
        void resetAllControllers(uint8_t channel)
        {
            // CC 121, value 0
            sendCC(channel, 121, 0);
        }
        
    private:
        void sendSysEx(const uint8_t* data, int length) {}
        void sendCC(uint8_t channel, uint8_t cc, uint8_t value) {}
    };
};
"""
            },
            
            "midi_timing": {
                "description": "MIDI clock, synchronization, and timing messages",
                "features": [
                    "MIDI Clock (24 ppqn)",
                    "Start/Stop/Continue",
                    "Song Position Pointer",
                    "MIDI Time Code (MTC)",
                    "Tempo calculation",
                    "Clock synchronization",
                    "Frame rates (24/25/30)",
                    "Quarter frame messages"
                ],
                "code": """
// MIDI Timing and Synchronization
class MIDITiming
{
public:
    class MIDIClock
    {
    public:
        // MIDI Clock: 24 pulses per quarter note (PPQN)
        
        void prepare(float sampleRate, float bpm)
        {
            this->sampleRate = sampleRate;
            this->bpm = bpm;
            
            // Calculate samples per clock tick
            float secondsPerBeat = 60.0f / bpm;
            float secondsPerClock = secondsPerBeat / 24.0f;
            samplesPerClock = secondsPerClock * sampleRate;
        }
        
        void process(int numSamples)
        {
            sampleCounter += numSamples;
            
            while (sampleCounter >= samplesPerClock)
            {
                sampleCounter -= samplesPerClock;
                clockTick++;
                
                // Send MIDI Clock message (0xF8)
                sendClockPulse();
                
                // Every 24 clocks = 1 quarter note
                if (clockTick % 24 == 0)
                {
                    quarterNoteCount++;
                    onQuarterNote();
                }
            }
        }
        
        void start()
        {
            // Send MIDI Start (0xFA)
            clockTick = 0;
            quarterNoteCount = 0;
            sampleCounter = 0;
            sendMIDIStart();
        }
        
        void stop()
        {
            // Send MIDI Stop (0xFC)
            sendMIDIStop();
        }
        
        void continue_()
        {
            // Send MIDI Continue (0xFB)
            sendMIDIContinue();
        }
        
        int getCurrentBeat()
        {
            return quarterNoteCount;
        }
        
        float getCurrentPosition()
        {
            // Position in beats
            return quarterNoteCount + (sampleCounter / samplesPerClock) / 24.0f;
        }
        
    private:
        float sampleRate = 48000.0f;
        float bpm = 120.0f;
        float samplesPerClock = 0.0f;
        float sampleCounter = 0.0f;
        int clockTick = 0;
        int quarterNoteCount = 0;
        
        void sendClockPulse() {}
        void sendMIDIStart() {}
        void sendMIDIStop() {}
        void sendMIDIContinue() {}
        void onQuarterNote() {}
    };
    
    class SongPositionPointer
    {
    public:
        // SPP: Position in 16th notes (MIDI beats)
        
        void setSongPosition(int sixteenthNotes)
        {
            // SPP value is in MIDI beats (1 MIDI beat = 6 MIDI clocks)
            int midiBeats = sixteenthNotes / 4;  // Convert 16ths to quarter notes
            midiBeats *= 4;  // Quarter note = 4 MIDI beats
            
            // Send SPP message: F2 LSB MSB
            uint8_t lsb = midiBeats & 0x7F;
            uint8_t msb = (midiBeats >> 7) & 0x7F;
            
            sendSPP(lsb, msb);
        }
        
        int getSongPosition(uint8_t lsb, uint8_t msb)
        {
            // Reconstruct 14-bit value
            int midiBeats = lsb | (msb << 7);
            
            // Convert to 16th notes
            return (midiBeats / 4) * 4;
        }
        
    private:
        void sendSPP(uint8_t lsb, uint8_t msb) {}
    };
    
    class MIDITimeCode
    {
    public:
        // MTC: SMPTE time code over MIDI
        
        enum FrameRate
        {
            FPS24 = 0,    // 24 fps (film)
            FPS25 = 1,    // 25 fps (PAL)
            FPS30Drop = 2, // 29.97 fps (NTSC drop-frame)
            FPS30 = 3      // 30 fps (NTSC)
        };
        
        struct TimeCode
        {
            int hours;
            int minutes;
            int seconds;
            int frames;
            FrameRate frameRate;
        };
        
        // MTC Quarter Frame: 8 messages per frame
        void sendQuarterFrame(const TimeCode& tc, int pieceNumber)
        {
            // pieceNumber: 0-7 (cycles through frame components)
            
            uint8_t data = 0;
            
            switch (pieceNumber)
            {
                case 0: data = tc.frames & 0x0F; break;         // Frame LSB
                case 1: data = (tc.frames >> 4) & 0x01; break;  // Frame MSB
                case 2: data = tc.seconds & 0x0F; break;        // Seconds LSB
                case 3: data = (tc.seconds >> 4) & 0x03; break; // Seconds MSB
                case 4: data = tc.minutes & 0x0F; break;        // Minutes LSB
                case 5: data = (tc.minutes >> 4) & 0x03; break; // Minutes MSB
                case 6: data = tc.hours & 0x0F; break;          // Hours LSB
                case 7: 
                    data = ((tc.hours >> 4) & 0x01) | 
                           ((tc.frameRate & 0x03) << 1); 
                    break;  // Hours MSB + frame rate
            }
            
            // Send Quarter Frame message: F1 0nnn dddd
            uint8_t message = 0xF1;
            uint8_t dataByte = (pieceNumber << 4) | (data & 0x0F);
            
            sendMTC(message, dataByte);
        }
        
        float getFrameRateValue(FrameRate rate)
        {
            switch (rate)
            {
                case FPS24: return 24.0f;
                case FPS25: return 25.0f;
                case FPS30Drop: return 29.97f;
                case FPS30: return 30.0f;
            }
            return 30.0f;
        }
        
    private:
        void sendMTC(uint8_t status, uint8_t data) {}
    };
};
"""
            },
            
            "sysex_handling": {
                "description": "System Exclusive messages for manufacturer-specific data",
                "features": [
                    "SysEx message structure",
                    "Manufacturer IDs",
                    "Device inquiry",
                    "Bulk dump",
                    "Parameter changes",
                    "Checksum calculation",
                    "Universal SysEx",
                    "Sample dump standard"
                ],
                "code": """
// System Exclusive (SysEx) Message Handling
class SysExHandler
{
public:
    class SysExParser
    {
    public:
        // SysEx format: F0 [manufacturer ID] [data...] F7
        
        struct SysExMessage
        {
            std::vector<uint8_t> manufacturerID;
            std::vector<uint8_t> data;
            bool isUniversal;
        };
        
        SysExMessage parse(const uint8_t* bytes, int length)
        {
            SysExMessage msg;
            
            if (length < 3 || bytes[0] != 0xF0 || bytes[length-1] != 0xF7)
                return msg;  // Invalid SysEx
            
            int index = 1;
            
            // Check for Universal SysEx (0x7E or 0x7F)
            if (bytes[index] == 0x7E || bytes[index] == 0x7F)
            {
                msg.isUniversal = true;
                msg.manufacturerID.push_back(bytes[index++]);
            }
            else
            {
                msg.isUniversal = false;
                
                // 1-byte or 3-byte manufacturer ID
                if (bytes[index] != 0x00)
                {
                    // 1-byte ID
                    msg.manufacturerID.push_back(bytes[index++]);
                }
                else
                {
                    // 3-byte ID (00 xx xx)
                    msg.manufacturerID.push_back(bytes[index++]);
                    msg.manufacturerID.push_back(bytes[index++]);
                    msg.manufacturerID.push_back(bytes[index++]);
                }
            }
            
            // Extract data (until F7)
            while (index < length - 1)
            {
                msg.data.push_back(bytes[index++]);
            }
            
            return msg;
        }
    };
    
    class ManufacturerIDs
    {
    public:
        // Common manufacturer IDs
        enum Manufacturer
        {
            Sequential = 0x01,
            Moog = 0x04,
            Roland = 0x41,
            Korg = 0x42,
            Yamaha = 0x43,
            Casio = 0x44,
            Akai = 0x47,
            Ensoniq = 0x0F,
            Oberheim = 0x10,
            Kurzweil = 0x07,
            // Extended IDs (00 xx xx)
            Elektron = 0x0013,
            Arturia = 0x006B,
            NativeInstruments = 0x0021
        };
        
        std::string getManufacturerName(const std::vector<uint8_t>& id)
        {
            if (id.size() == 1)
            {
                switch (id[0])
                {
                    case 0x41: return "Roland";
                    case 0x42: return "Korg";
                    case 0x43: return "Yamaha";
                    case 0x47: return "Akai";
                    default: return "Unknown";
                }
            }
            else if (id.size() == 3 && id[0] == 0x00)
            {
                uint16_t extID = (id[1] << 8) | id[2];
                switch (extID)
                {
                    case 0x0013: return "Elektron";
                    case 0x006B: return "Arturia";
                    case 0x0021: return "Native Instruments";
                    default: return "Unknown";
                }
            }
            
            return "Unknown";
        }
    };
    
    class UniversalSysEx
    {
    public:
        // Universal SysEx messages
        
        // Device Inquiry: F0 7E [device ID] 06 01 F7
        void sendDeviceInquiry(uint8_t deviceID = 0x7F)
        {
            std::vector<uint8_t> msg = {
                0xF0,       // SysEx start
                0x7E,       // Universal non-realtime
                deviceID,   // Device ID (7F = all devices)
                0x06,       // General Information
                0x01,       // Identity Request
                0xF7        // SysEx end
            };
            
            sendSysEx(msg);
        }
        
        // Master Volume: F0 7F [device ID] 04 01 [LSB] [MSB] F7
        void sendMasterVolume(uint8_t lsb, uint8_t msb, uint8_t deviceID = 0x7F)
        {
            std::vector<uint8_t> msg = {
                0xF0,       // SysEx start
                0x7F,       // Universal realtime
                deviceID,   // Device ID
                0x04,       // Device Control
                0x01,       // Master Volume
                lsb,        // Volume LSB
                msb,        // Volume MSB
                0xF7        // SysEx end
            };
            
            sendSysEx(msg);
        }
        
        // Sample Dump Header
        void sendSampleDumpHeader(uint16_t sampleNumber, uint32_t sampleLength,
                                 uint32_t sampleRate)
        {
            std::vector<uint8_t> msg = {
                0xF0, 0x7E, 0x7F,  // Universal non-realtime
                0x01,              // Sample Dump
                0x01,              // Header
                static_cast<uint8_t>(sampleNumber & 0x7F),
                static_cast<uint8_t>((sampleNumber >> 7) & 0x7F),
                // ... encode length and rate
                0xF7
            };
            
            sendSysEx(msg);
        }
    };
    
    class ChecksumCalculator
    {
    public:
        // Roland-style checksum (used by many manufacturers)
        uint8_t calculateRolandChecksum(const uint8_t* data, int length)
        {
            uint8_t sum = 0;
            
            for (int i = 0; i < length; ++i)
                sum += data[i];
            
            return (128 - (sum & 0x7F)) & 0x7F;
        }
        
        // XOR checksum
        uint8_t calculateXORChecksum(const uint8_t* data, int length)
        {
            uint8_t checksum = 0;
            
            for (int i = 0; i < length; ++i)
                checksum ^= data[i];
            
            return checksum & 0x7F;
        }
    };
    
private:
    void sendSysEx(const std::vector<uint8_t>& data) {}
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
