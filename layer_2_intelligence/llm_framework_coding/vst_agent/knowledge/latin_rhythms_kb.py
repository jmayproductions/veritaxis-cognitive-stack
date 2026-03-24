"""
Latin Rhythms Knowledge Base
Contains Latin percussion patterns, clave structures, and Afro-Cuban rhythms
"""

class LatinRhythmsKnowledgeBase:
    """Knowledge base for Latin and Afro-Cuban rhythm patterns"""
    
    def __init__(self):
        self.knowledge = {
            "clave_patterns": {
                "description": "Fundamental clave patterns underlying all Latin music",
                "features": [
                    "Son clave (3-2 and 2-3)",
                    "Rumba clave (3-2 and 2-3)",
                    "Bossa nova clave",
                    "Afro-Cuban 6/8 clave",
                    "Pattern recognition",
                    "Directional changes",
                    "Phrase alignment",
                    "Polyrhythmic foundation"
                ],
                "code": """
// Clave Pattern Engine
class ClavePatterns
{
public:
    enum ClaveType
    {
        Son_3_2,
        Son_2_3,
        Rumba_3_2,
        Rumba_2_3,
        BossaNova,
        AfroCuban6_8
    };
    
    struct ClavePattern
    {
        ClaveType type;
        std::vector<float> onsets;  // Normalized 0.0 to 2.0 (two bars)
        int beatsPerBar;
        std::string direction;      // "3-2" or "2-3"
    };
    
    class ClaveEngine
    {
    public:
        ClaveEngine()
        {
            // Son Clave 3-2 (most common)
            // Hits at: beat 1, beat 2.5, beat 4, beat 6, beat 7
            // In 16th notes: 0, 5, 12, 16, 22
            sonClave32.type = Son_3_2;
            sonClave32.beatsPerBar = 4;
            sonClave32.direction = "3-2";
            sonClave32.onsets = {0.0f, 0.3125f, 0.75f, 1.0f, 1.375f};  // Normalized to 2 bars
            
            // Son Clave 2-3 (reverse)
            sonClave23.type = Son_2_3;
            sonClave23.beatsPerBar = 4;
            sonClave23.direction = "2-3";
            sonClave23.onsets = {0.0f, 0.125f, 1.0f, 1.3125f, 1.75f};
            
            // Rumba Clave 3-2 (slightly different timing)
            rumbaClave32.type = Rumba_3_2;
            rumbaClave32.beatsPerBar = 4;
            rumbaClave32.direction = "3-2";
            rumbaClave32.onsets = {0.0f, 0.375f, 0.75f, 1.0f, 1.375f};
            
            // Bossa Nova Clave
            bossaClave.type = BossaNova;
            bossaClave.beatsPerBar = 4;
            bossaClave.direction = "3-2";
            bossaClave.onsets = {0.0f, 0.1875f, 0.375f, 1.0f, 1.125f};
        }
        
        bool isClaveHit(ClaveType type, float position, float tolerance = 0.05f)
        {
            // Position is normalized 0.0 to 2.0 (two bars)
            const ClavePattern& pattern = getPattern(type);
            
            // Normalize position to 0-2 range
            float normalizedPos = std::fmod(position, 2.0f);
            
            for (float onset : pattern.onsets)
            {
                if (std::abs(normalizedPos - onset) < tolerance)
                    return true;
            }
            
            return false;
        }
        
        std::vector<float> getClaveHitsInRange(ClaveType type, float startPos, 
                                               float endPos)
        {
            std::vector<float> hits;
            const ClavePattern& pattern = getPattern(type);
            
            // Calculate how many two-bar cycles
            int startCycle = static_cast<int>(startPos / 2.0f);
            int endCycle = static_cast<int>(endPos / 2.0f) + 1;
            
            for (int cycle = startCycle; cycle <= endCycle; ++cycle)
            {
                float cycleOffset = cycle * 2.0f;
                
                for (float onset : pattern.onsets)
                {
                    float absolutePos = cycleOffset + onset;
                    if (absolutePos >= startPos && absolutePos < endPos)
                        hits.push_back(absolutePos);
                }
            }
            
            return hits;
        }
        
        // Detect if melody/phrase aligns with clave
        bool checkClaveAlignment(const std::vector<float>& noteOnsets, 
                                ClaveType type, float tolerance = 0.1f)
        {
            int alignedNotes = 0;
            
            for (float notePos : noteOnsets)
            {
                if (isClaveHit(type, notePos, tolerance))
                    alignedNotes++;
            }
            
            // Consider aligned if >50% of notes hit clave
            return (alignedNotes > noteOnsets.size() / 2);
        }
        
        // Determine if pattern creates clave direction change
        bool detectDirectionChange(int numBars)
        {
            // Odd number of bars changes clave direction
            // Even number maintains direction
            return (numBars % 2 == 1);
        }
        
    private:
        const ClavePattern& getPattern(ClaveType type)
        {
            switch (type)
            {
                case Son_3_2: return sonClave32;
                case Son_2_3: return sonClave23;
                case Rumba_3_2: return rumbaClave32;
                case Rumba_2_3: return rumbaClave23;
                case BossaNova: return bossaClave;
                default: return sonClave32;
            }
        }
        
        ClavePattern sonClave32;
        ClavePattern sonClave23;
        ClavePattern rumbaClave32;
        ClavePattern rumbaClave23;
        ClavePattern bossaClave;
    };
};
"""
            },
            
            "percussion_patterns": {
                "description": "Core Latin percussion patterns for multiple instruments",
                "features": [
                    "Tumbao (bass/conga pattern)",
                    "Cascara (timbale shell)",
                    "Montuno (repeating vamp)",
                    "Guaguancó patterns",
                    "Bongo patterns",
                    "Cowbell (cencerro)",
                    "Maracas timing",
                    "Güiro/scraper patterns"
                ],
                "code": """
// Latin Percussion Pattern Library
class PercussionPatterns
{
public:
    class TumbaoEngine
    {
    public:
        // Tumbao: Repeated bass/conga pattern providing foundation
        
        struct TumbaoPattern
        {
            std::vector<int> steps;      // 16th note grid (0-15)
            std::vector<float> accents;  // Velocity 0.0-1.0
            std::string note;            // "slap", "open", "bass", "root", "fifth"
        };
        
        TumbaoPattern createBasicTumbao()
        {
            // Classic bass tumbao: anticipates downbeat
            // Pattern: 1 & 2 & 3 & 4 &
            //          X   .   X . X
            TumbaoPattern pattern;
            pattern.steps = {0, 7, 13};  // Beat 1, beat 2.75, beat 4.25
            pattern.accents = {1.0f, 0.6f, 0.8f};
            pattern.note = "root";
            
            return pattern;
        }
        
        void processTumbao(const TumbaoPattern& pattern, float position,
                          float bpm, float sampleRate,
                          std::function<void(float)> noteCallback)
        {
            // Convert position to 16th note grid
            float beatsPerSecond = bpm / 60.0f;
            float sixteenthsPerSecond = beatsPerSecond * 4.0f;
            
            int currentSixteenth = static_cast<int>(position * sixteenthsPerSecond) % 16;
            
            // Check if this 16th note should trigger
            for (size_t i = 0; i < pattern.steps.size(); ++i)
            {
                if (pattern.steps[i] == currentSixteenth)
                {
                    noteCallback(pattern.accents[i]);
                }
            }
        }
    };
    
    class CascaraEngine
    {
    public:
        // Cascara: Shell pattern on timbales
        
        std::vector<float> createSonCascara()
        {
            // Son cascara pattern (two bars)
            // X..x.X.x..x..X.x (16th notes bar 1)
            // X..x.X.x..x.XX.. (16th notes bar 2)
            
            std::vector<float> pattern(32, 0.0f);  // Two bars of 16ths
            
            // Bar 1
            pattern[0] = 1.0f;    // Beat 1
            pattern[3] = 0.7f;    // &
            pattern[5] = 0.9f;    // Beat 2 e
            pattern[7] = 0.7f;    // &
            pattern[10] = 0.7f;   // Beat 3 &
            pattern[13] = 0.9f;   // Beat 4 e
            pattern[15] = 0.7f;   // &
            
            // Bar 2
            pattern[16] = 1.0f;   // Beat 1
            pattern[19] = 0.7f;   // &
            pattern[21] = 0.9f;   // Beat 2 e
            pattern[23] = 0.7f;   // &
            pattern[26] = 0.7f;   // Beat 3 &
            pattern[29] = 0.9f;   // Beat 4 e
            pattern[30] = 0.8f;   // Beat 4 &
            
            return pattern;
        }
        
        std::vector<float> createMamboCascara()
        {
            // Mambo cascara pattern
            std::vector<float> pattern(16, 0.0f);  // One bar
            
            pattern[0] = 1.0f;    // Beat 1
            pattern[2] = 0.7f;    // e
            pattern[4] = 0.8f;    // Beat 2
            pattern[6] = 0.7f;    // e
            pattern[8] = 0.8f;    // Beat 3
            pattern[10] = 0.7f;   // e
            pattern[12] = 0.9f;   // Beat 4
            pattern[14] = 0.7f;   // e
            
            return pattern;
        }
    };
    
    class BongoEngine
    {
    public:
        // Bongo: Played in verses, switches to cowbell in montuno
        
        struct BongoHit
        {
            enum Drum { Macho, Hembra };  // Small, Large
            Drum drum;
            float velocity;
            bool openTone;  // vs muted
        };
        
        std::vector<BongoHit> createMartilloPattern()
        {
            // Martillo: "Hammer" pattern
            std::vector<BongoHit> pattern;
            
            // Continuous 8th note pattern with variations
            for (int i = 0; i < 8; ++i)
            {
                BongoHit hit;
                
                if (i % 2 == 0)
                {
                    hit.drum = BongoHit::Hembra;
                    hit.velocity = 0.9f;
                    hit.openTone = true;
                }
                else
                {
                    hit.drum = BongoHit::Macho;
                    hit.velocity = 0.7f;
                    hit.openTone = (i == 3 || i == 7);
                }
                
                pattern.push_back(hit);
            }
            
            return pattern;
        }
    };
    
    class CowbellEngine
    {
    public:
        // Cencerro: Large hand-held cowbell (two tones)
        
        enum Tone { High, Low };
        
        std::vector<Tone> createMamboBell()
        {
            // Mambo cowbell pattern
            // Drives the band with increasing excitement
            std::vector<Tone> pattern(16, Low);
            
            pattern[0] = Low;     // Beat 1
            pattern[4] = High;    // Beat 2
            pattern[6] = High;    // e
            pattern[8] = Low;     // Beat 3
            pattern[12] = High;   // Beat 4
            pattern[14] = High;   // e
            
            return pattern;
        }
        
        std::vector<Tone> createChaChaChaBell()
        {
            // Cha-cha-cha cowbell
            std::vector<Tone> pattern(16, Low);
            
            pattern[0] = Low;     // 1
            pattern[2] = High;    // e
            pattern[4] = Low;     // 2
            pattern[8] = Low;     // 3
            pattern[12] = High;   // 4
            pattern[13] = High;   // e
            pattern[14] = High;   // &
            
            return pattern;
        }
    };
};
"""
            },
            
            "style_patterns": {
                "description": "Style-specific rhythm patterns for different Latin genres",
                "features": [
                    "Salsa (fast, 4/4)",
                    "Mambo (brass riffs)",
                    "Cha-cha-cha (slower mambo)",
                    "Bolero (ballad, slow)",
                    "Guaguancó (6/8 feel)",
                    "Son/Son Montuno",
                    "Songo (funk fusion)",
                    "Merengue (2/4, brisk)"
                ],
                "code": """
// Latin Style Pattern Templates
class StylePatterns
{
public:
    struct StyleTemplate
    {
        std::string name;
        int timeSignature;      // 4/4, 2/4, 6/8
        float tempoMin;
        float tempoMax;
        ClavePatterns::ClaveType claveType;
        std::string feel;       // "straight", "swing", "6/8 feel"
        std::vector<std::string> instruments;
    };
    
    class StyleLibrary
    {
    public:
        StyleLibrary()
        {
            initializeStyles();
        }
        
        StyleTemplate getSalsa()
        {
            StyleTemplate style;
            style.name = "Salsa";
            style.timeSignature = 4;
            style.tempoMin = 160.0f;
            style.tempoMax = 220.0f;
            style.claveType = ClavePatterns::Son_3_2;
            style.feel = "straight";
            style.instruments = {"piano", "bass", "congas", "bongos", 
                               "timbales", "cowbell", "maracas", "güiro"};
            return style;
        }
        
        StyleTemplate getSonMontuno()
        {
            StyleTemplate style;
            style.name = "Son Montuno";
            style.timeSignature = 4;
            style.tempoMin = 90.0f;
            style.tempoMax = 140.0f;
            style.claveType = ClavePatterns::Son_2_3;  // Reverse clave
            style.feel = "CHUNG-chicka";  // Pronounced feel
            style.instruments = {"tres", "guitar", "bass", "congas", 
                               "bongos", "claves", "maracas"};
            return style;
        }
        
        StyleTemplate getMambo()
        {
            StyleTemplate style;
            style.name = "Mambo";
            style.timeSignature = 4;
            style.tempoMin = 180.0f;
            style.tempoMax = 240.0f;
            style.claveType = ClavePatterns::Son_3_2;
            style.feel = "straight";
            style.instruments = {"brass", "piano", "bass", "congas", 
                               "timbales", "cowbell", "bongos"};
            return style;
        }
        
        StyleTemplate getChaChaChar()
        {
            StyleTemplate style;
            style.name = "Cha-Cha-Cha";
            style.timeSignature = 4;
            style.tempoMin = 120.0f;
            style.tempoMax = 140.0f;
            style.claveType = ClavePatterns::Son_3_2;
            style.feel = "double mambo";  // MAMBO with double step
            style.instruments = {"flute", "violins", "piano", "bass", 
                               "timbales", "güiro"};
            return style;
        }
        
        StyleTemplate getGuaguanco()
        {
            StyleTemplate style;
            style.name = "Guaguancó";
            style.timeSignature = 4;  // Written 4/4
            style.tempoMin = 100.0f;
            style.tempoMax = 140.0f;
            style.claveType = ClavePatterns::Rumba_2_3;  // Reverse
            style.feel = "6/8 feel";  // Strong 6/8 underlying
            style.instruments = {"quinto", "conga", "tumbadora", 
                               "palitos", "shekere"};
            return style;
        }
        
        StyleTemplate getSongo()
        {
            StyleTemplate style;
            style.name = "Songo";
            style.timeSignature = 4;
            style.tempoMin = 100.0f;
            style.tempoMax = 130.0f;
            style.claveType = ClavePatterns::Son_3_2;
            style.feel = "funk/fusion";  // Syncopated, less repetitive
            style.instruments = {"drum_set", "congas", "timbales", 
                               "bass", "piano", "horns"};
            return style;
        }
        
        StyleTemplate getMerengue()
        {
            StyleTemplate style;
            style.name = "Merengue";
            style.timeSignature = 2;  // 2/4
            style.tempoMin = 120.0f;
            style.tempoMax = 170.0f;
            style.claveType = ClavePatterns::Son_3_2;  // Not strict clave
            style.feel = "brisk, snappy";
            style.instruments = {"accordion", "saxophone", "tambora", 
                               "guira", "bass"};
            return style;
        }
        
        StyleTemplate getBolero()
        {
            StyleTemplate style;
            style.name = "Bolero";
            style.timeSignature = 4;
            style.tempoMin = 60.0f;
            style.tempoMax = 80.0f;
            style.claveType = ClavePatterns::Son_3_2;
            style.feel = "ballad";
            style.instruments = {"guitar", "bass", "bongos", "maracas", 
                               "congas"};
            return style;
        }
        
    private:
        void initializeStyles()
        {
            // Pre-load all style templates
        }
    };
    
    class MontunoSection
    {
    public:
        // Montuno: Vehicle for improvisation
        
        struct MontunoVamp
        {
            std::vector<int> chordProgression;  // e.g., {0, 4, 7} for major
            int numBars;
            bool repeat;
            float energy;  // 0.0 to 1.0
        };
        
        MontunoVamp createTwoChordMontuno()
        {
            // Classic 2-chord vamp (Dm7 - G7)
            MontunoVamp vamp;
            vamp.chordProgression = {0, 5};  // ii-V
            vamp.numBars = 2;
            vamp.repeat = true;
            vamp.energy = 0.8f;
            
            return vamp;
        }
        
        MontunoVamp createThreeChordMontuno()
        {
            // 3-chord progression
            MontunoVamp vamp;
            vamp.chordProgression = {0, 5, 7};  // I-IV-V
            vamp.numBars = 4;
            vamp.repeat = true;
            vamp.energy = 0.9f;
            
            return vamp;
        }
    };
};
"""
            },
            
            "implementation": {
                "description": "Pattern sequencing and real-time performance",
                "features": [
                    "16th note grid quantization",
                    "Swing/feel application",
                    "Velocity accents",
                    "Ghost notes",
                    "Pattern layering",
                    "Tempo synchronization",
                    "Phrase structure",
                    "Call-and-response"
                ],
                "code": """
// Latin Pattern Sequencer Implementation
class LatinSequencer
{
public:
    class PatternSequencer
    {
    public:
        void prepare(float sampleRate, float bpm)
        {
            this->sampleRate = sampleRate;
            this->bpm = bpm;
            
            samplesPerBeat = (60.0f / bpm) * sampleRate;
            samplesPerSixteenth = samplesPerBeat / 4.0f;
        }
        
        // Convert time position to 16th note grid
        int positionToSixteenth(float position)
        {
            return static_cast<int>(position / samplesPerSixteenth) % 16;
        }
        
        // Apply swing to timing
        float applySwing(float position, float swingAmount)
        {
            // Swing amount: 0.0 = straight, 0.5 = triplet, 1.0 = max swing
            
            int sixteenth = positionToSixteenth(position);
            
            // Apply swing to offbeats (odd 16ths)
            if (sixteenth % 2 == 1)
            {
                float delay = samplesPerSixteenth * swingAmount * 0.5f;
                return position + delay;
            }
            
            return position;
        }
        
        // Quantize to nearest 16th
        float quantizeToGrid(float position, int gridDivision = 16)
        {
            float samplesPerDiv = (samplesPerBeat * 4.0f) / gridDivision;
            return std::round(position / samplesPerDiv) * samplesPerDiv;
        }
        
    private:
        float sampleRate = 48000.0f;
        float bpm = 120.0f;
        float samplesPerBeat;
        float samplesPerSixteenth;
    };
    
    class AccentEngine
    {
    public:
        // Calculate velocity based on pattern position
        
        float getVelocity(int sixteenth, bool isClaveHit)
        {
            float baseVelocity = 0.7f;
            
            // Downbeats stronger
            if (sixteenth % 4 == 0)
                baseVelocity = 0.9f;
            
            // Clave hits emphasized
            if (isClaveHit)
                baseVelocity = juce::jmin(1.0f, baseVelocity + 0.15f);
            
            // Ghost notes on weak positions
            if (sixteenth % 2 == 1 && sixteenth % 4 != 3)
                baseVelocity *= 0.5f;  // Ghost note
            
            return baseVelocity;
        }
        
        // Progressive energy curve for builds
        float getEnergyMultiplier(int currentBar, int totalBars)
        {
            float progress = static_cast<float>(currentBar) / totalBars;
            
            // Exponential build
            return 0.6f + 0.4f * (progress * progress);
        }
    };
    
    class PolyrhythmEngine
    {
    public:
        // Manage interlocking parts
        
        struct RhythmLayer
        {
            std::string instrument;
            std::vector<float> pattern;  // Normalized 0-1 per bar
            int subdivision;             // 8, 16, 12 (triplets)
            float velocity;
        };
        
        void addLayer(const RhythmLayer& layer)
        {
            layers.push_back(layer);
        }
        
        std::vector<std::pair<std::string, float>> getHitsAtPosition(float position)
        {
            std::vector<std::pair<std::string, float>> hits;
            
            for (const auto& layer : layers)
            {
                // Check if this layer triggers at current position
                float normalizedPos = std::fmod(position, 1.0f);  // Per bar
                int step = static_cast<int>(normalizedPos * layer.subdivision);
                
                if (step < layer.pattern.size() && layer.pattern[step] > 0.0f)
                {
                    float velocity = layer.pattern[step] * layer.velocity;
                    hits.push_back({layer.instrument, velocity});
                }
            }
            
            return hits;
        }
        
    private:
        std::vector<RhythmLayer> layers;
    };
    
    class CallAndResponse
    {
    public:
        // Structure call-response phrases
        
        struct Phrase
        {
            std::vector<float> notePositions;
            int lengthBars;
            bool isCall;  // vs response
        };
        
        Phrase createCall(int bars)
        {
            Phrase phrase;
            phrase.lengthBars = bars;
            phrase.isCall = true;
            
            // Call: rises in pitch, open-ended
            phrase.notePositions = {0.0f, 0.25f, 0.5f, 0.75f};
            
            return phrase;
        }
        
        Phrase createResponse(int bars)
        {
            Phrase phrase;
            phrase.lengthBars = bars;
            phrase.isCall = false;
            
            // Response: resolves, ends on downbeat
            phrase.notePositions = {0.0f, 0.5f, 0.875f, 1.0f};
            
            return phrase;
        }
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
