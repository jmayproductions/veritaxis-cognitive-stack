"""Latin Music Theory Knowledge Base.

Latin rhythm patterns and music theory:
- Clave patterns (Son, rumba, cascara variations)
- Latin percussion (Conga, bongo, timbales, cowbell)
- Rhythmic cells (Tresillo, cinquillo, habanera, polyrhythms)
- Latin styles (Salsa, mambo, cha-cha, samba, bossa nova)

Production-ready Latin rhythm implementations for JUCE VST.
"""

from typing import Dict, List, Optional

# Clave Patterns
CLAVE_PATTERNS = {
    "son_clave": {
        "description": "Son clave 2-3 and 3-2 patterns",
        "features": ["2-3 pattern", "3-2 pattern", "16th timing", "Authentic groove"],
        "code": """
class SonClave
{
public:
    enum Pattern { TwoThree, ThreeTwo };
    
    void setPattern(Pattern p) { pattern = p; }
    
    juce::Array<float> getPattern()
    {
        if (pattern == TwoThree)
            return {0.0f, 0.375f, 0.75f, 1.25f, 1.5f}; // {0, 6, 12, 20, 24}/16
        else
            return {0.125f, 0.5f, 1.0f, 1.375f, 1.75f}; // {2, 8, 16, 22, 28}/16
    }
    
    void generateMIDI(juce::MidiBuffer& buffer, double bpm, int numBars, double sampleRate)
    {
        float beatsPerBar = 4.0f;
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        juce::Array<float> pattern = getPattern();
        
        for (int bar = 0; bar < numBars; ++bar)
        {
            for (float beat : pattern)
            {
                int timestamp = static_cast<int>((bar * beatsPerBar + beat) * samplesPerBeat);
                buffer.addEvent(juce::MidiMessage::noteOn(10, 75, 0.9f), timestamp); // High wood block
                buffer.addEvent(juce::MidiMessage::noteOff(10, 75), timestamp + 100);
            }
        }
    }
    
private:
    Pattern pattern = TwoThree;
};

class RumbaClave
{
public:
    juce::Array<float> getPattern()
    {
        // Rumba clave: slightly different timing than son
        return {0.0f, 0.4375f, 0.75f, 1.25f, 1.5f}; // {0, 7, 12, 20, 24}/16
    }
};

class CascaraPattern
{
public:
    enum Style { Basic, Son, Triplet };
    
    void setStyle(Style s) { style = s; }
    
    juce::Array<float> getPattern()
    {
        switch (style)
        {
            case Basic:
                return {0.0f, 0.25f, 0.5f, 0.625f, 0.75f, 1.0f, 1.25f, 1.5f, 1.625f, 1.75f};
            case Son:
                return {0.0f, 0.375f, 0.75f, 1.0f, 1.25f, 1.5f, 1.625f};
            case Triplet:
                return {0.0f, 0.333f, 0.667f, 1.0f, 1.333f, 1.667f};
        }
        return {};
    }
    
private:
    Style style = Basic;
};
"""
    },
    
    "bossa_clave": {
        "description": "Bossa nova clave pattern",
        "features": ["Brazilian rhythm", "Syncopated pattern", "Rim clicks"],
        "code": """
class BossaClave
{
public:
    juce::Array<float> getPattern()
    {
        // Bossa nova distinctive pattern
        return {0.0f, 0.5f, 0.75f, 1.25f, 1.75f}; // {0, 8, 12, 20, 28}/16
    }
    
    void generateMIDI(juce::MidiBuffer& buffer, double bpm, int numBars, double sampleRate)
    {
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        juce::Array<float> pattern = getPattern();
        
        for (int bar = 0; bar < numBars; ++bar)
        {
            for (float beat : pattern)
            {
                int timestamp = static_cast<int>((bar * 4.0f + beat) * samplesPerBeat);
                buffer.addEvent(juce::MidiMessage::noteOn(10, 37, 0.7f), timestamp); // Side stick
                buffer.addEvent(juce::MidiMessage::noteOff(10, 37), timestamp + 80);
            }
        }
    }
};
"""
    }
}

# Latin Percussion
LATIN_PERCUSSION = {
    "conga_patterns": {
        "description": "Conga tumbao and marcha patterns",
        "features": ["Tumbao basic", "Marcha pattern", "Open/slap/bass techniques"],
        "code": """
class CongaPattern
{
public:
    enum Technique { Open, Slap, Bass, Mute, Heel, Tip, HeelTip };
    enum Pattern { Tumbao, Marcha };
    
    struct Hit
    {
        float position;      // 0-2 (two bars)
        Technique technique;
        float velocity;
    };
    
    juce::Array<Hit> getTumbao()
    {
        return {
            {0.0f, Open, 0.8f},
            {0.5f, Bass, 0.6f},
            {0.75f, Open, 0.7f},
            {1.0f, Slap, 0.9f},
            {1.5f, Bass, 0.6f}
        };
    }
    
    juce::Array<Hit> getMarcha()
    {
        return {
            {0.0f, Heel, 0.7f},
            {0.125f, Tip, 0.5f},
            {0.25f, Slap, 0.9f},
            {0.5f, Open, 0.7f},
            {0.75f, Bass, 0.6f},
            {1.0f, Heel, 0.7f},
            {1.125f, Tip, 0.5f},
            {1.25f, Open, 0.8f}
        };
    }
    
    int getMIDINote(Technique tech)
    {
        switch (tech)
        {
            case Open:    return 63; // Conga open
            case Slap:    return 64; // Conga slap
            case Bass:    return 62; // Conga bass
            case Mute:    return 61; // Conga mute
            case Heel:    return 62; // Bass tone
            case Tip:     return 63; // Open tone
            case HeelTip: return 64; // Slap
        }
        return 63;
    }
    
    void generateMIDI(juce::MidiBuffer& buffer, Pattern pattern, double bpm, 
                     int numBars, double sampleRate)
    {
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        juce::Array<Hit> hits = (pattern == Tumbao) ? getTumbao() : getMarcha();
        
        for (int bar = 0; bar < numBars; bar += 2)
        {
            for (const Hit& hit : hits)
            {
                int timestamp = static_cast<int>((bar * 4.0f + hit.position) * samplesPerBeat);
                int note = getMIDINote(hit.technique);
                buffer.addEvent(juce::MidiMessage::noteOn(10, note, hit.velocity), timestamp);
                buffer.addEvent(juce::MidiMessage::noteOff(10, note), timestamp + 100);
            }
        }
    }
};
"""
    },
    
    "bongo_pattern": {
        "description": "Bongo martillo pattern",
        "features": ["Martillo basic", "Bell transitions", "Macho/hembra"],
        "code": """
class BongoPattern
{
public:
    enum Drum { Macho, Hembra }; // High, Low
    
    struct Hit
    {
        float position;
        Drum drum;
        float velocity;
    };
    
    juce::Array<Hit> getMartillo()
    {
        // Classic martillo pattern
        return {
            {0.0f, Macho, 0.8f},
            {0.25f, Hembra, 0.7f},
            {0.5f, Macho, 0.9f},
            {0.625f, Macho, 0.6f},
            {0.75f, Hembra, 0.7f},
            {1.0f, Macho, 0.8f},
            {1.25f, Hembra, 0.7f},
            {1.5f, Macho, 0.9f},
            {1.75f, Hembra, 0.7f}
        };
    }
    
    void generateMIDI(juce::MidiBuffer& buffer, double bpm, int numBars, double sampleRate)
    {
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        juce::Array<Hit> pattern = getMartillo();
        
        for (int bar = 0; bar < numBars; bar += 2)
        {
            for (const Hit& hit : pattern)
            {
                int timestamp = static_cast<int>((bar * 4.0f + hit.position) * samplesPerBeat);
                int note = (hit.drum == Macho) ? 61 : 60; // High/Low bongo
                buffer.addEvent(juce::MidiMessage::noteOn(10, note, hit.velocity), timestamp);
                buffer.addEvent(juce::MidiMessage::noteOff(10, note), timestamp + 80);
            }
        }
    }
};
"""
    }
}

# Rhythmic Cells
RHYTHMIC_CELLS = {
    "tresillo": {
        "description": "Tresillo 3+3+2 pattern",
        "features": ["Cuban foundation", "3+3+2 divisions", "Polyrhythmic feel"],
        "code": """
class Tresillo
{
public:
    juce::Array<float> getPattern()
    {
        // 3+3+2 division of 8 eighth notes
        return {0.0f, 0.375f, 0.75f}; // {0, 3, 6}/8
    }
    
    void generateMIDI(juce::MidiBuffer& buffer, int note, double bpm, 
                     int numBars, double sampleRate)
    {
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        juce::Array<float> pattern = getPattern();
        
        for (int bar = 0; bar < numBars; ++bar)
        {
            for (float beat : pattern)
            {
                int timestamp = static_cast<int>((bar * 4.0f + beat * 2.0f) * samplesPerBeat);
                buffer.addEvent(juce::MidiMessage::noteOn(10, note, 0.8f), timestamp);
                buffer.addEvent(juce::MidiMessage::noteOff(10, note), timestamp + 100);
            }
        }
    }
};

class Cinquillo
{
public:
    juce::Array<float> getPattern()
    {
        // 3+2+2+3+2 division
        return {0.0f, 0.375f, 0.625f, 0.875f, 1.25f}; // {0, 3, 5, 7, 10}/8
    }
};

class Habanera
{
public:
    juce::Array<float> getPattern()
    {
        // Classic habanera rhythm
        return {0.0f, 0.5f, 0.75f, 1.0f}; // Dotted eighth pattern
    }
    
    void generateMIDI(juce::MidiBuffer& buffer, double bpm, int numBars, double sampleRate)
    {
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        juce::Array<float> pattern = getPattern();
        
        for (int bar = 0; bar < numBars; bar += 2)
        {
            for (float beat : pattern)
            {
                int timestamp = static_cast<int>((bar * 4.0f + beat * 2.0f) * samplesPerBeat);
                buffer.addEvent(juce::MidiMessage::noteOn(10, 36, 0.8f), timestamp); // Bass drum
                buffer.addEvent(juce::MidiMessage::noteOff(10, 36), timestamp + 100);
            }
        }
    }
};
"""
    },
    
    "polyrhythms": {
        "description": "Polyrhythmic structures",
        "features": ["3:2 polyrhythm", "Layered patterns", "African roots"],
        "code": """
class PolyrhythmGenerator
{
public:
    juce::Array<float> generate3Over2()
    {
        // 3 beats over 2 beats
        return {0.0f, 0.667f, 1.333f};
    }
    
    juce::Array<float> generate2Over3()
    {
        // 2 beats over 3 beats
        return {0.0f, 1.5f};
    }
    
    juce::Array<float> generate4Over3()
    {
        // 4 beats over 3 beats
        return {0.0f, 0.75f, 1.5f, 2.25f};
    }
    
    void generateLayered(juce::MidiBuffer& buffer, double bpm, int numBars, double sampleRate)
    {
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        
        // Layer 1: 3 over 2
        juce::Array<float> layer1 = generate3Over2();
        for (int bar = 0; bar < numBars; ++bar)
        {
            for (float beat : layer1)
            {
                int timestamp = static_cast<int>((bar * 4.0f + beat) * samplesPerBeat);
                buffer.addEvent(juce::MidiMessage::noteOn(10, 76, 0.7f), timestamp); // High conga
            }
        }
        
        // Layer 2: 2 over 3
        juce::Array<float> layer2 = generate2Over3();
        for (int bar = 0; bar < numBars; ++bar)
        {
            for (float beat : layer2)
            {
                int timestamp = static_cast<int>((bar * 4.0f + beat) * samplesPerBeat);
                buffer.addEvent(juce::MidiMessage::noteOn(10, 77, 0.8f), timestamp); // Low conga
            }
        }
    }
};
"""
    }
}

# Latin Styles
LATIN_STYLES = {
    "salsa": {
        "description": "Salsa montuno pattern",
        "features": ["Piano montuno", "Conga tumbao", "Cowbell", "Clave aligned"],
        "code": """
class SalsaPattern
{
public:
    void generateComplete(juce::MidiBuffer& buffer, double bpm, int numBars, double sampleRate)
    {
        generateClave(buffer, bpm, numBars, sampleRate);
        generateConga(buffer, bpm, numBars, sampleRate);
        generatePiano(buffer, bpm, numBars, sampleRate);
        generateCowbell(buffer, bpm, numBars, sampleRate);
    }
    
private:
    void generateClave(juce::MidiBuffer& buffer, double bpm, int numBars, double sampleRate)
    {
        SonClave clave;
        clave.setPattern(SonClave::TwoThree);
        clave.generateMIDI(buffer, bpm, numBars, sampleRate);
    }
    
    void generateConga(juce::MidiBuffer& buffer, double bpm, int numBars, double sampleRate)
    {
        CongaPattern conga;
        conga.generateMIDI(buffer, CongaPattern::Tumbao, bpm, numBars, sampleRate);
    }
    
    void generatePiano(juce::MidiBuffer& buffer, double bpm, int numBars, double sampleRate)
    {
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        juce::Array<float> pattern = {0.0f, 0.5f, 0.75f, 1.25f, 1.5f, 1.75f};
        
        for (int bar = 0; bar < numBars; bar += 2)
        {
            for (float beat : pattern)
            {
                int timestamp = static_cast<int>((bar * 4.0f + beat) * samplesPerBeat);
                buffer.addEvent(juce::MidiMessage::noteOn(1, 60, 0.7f), timestamp); // Piano
                buffer.addEvent(juce::MidiMessage::noteOn(1, 64, 0.7f), timestamp);
                buffer.addEvent(juce::MidiMessage::noteOn(1, 67, 0.7f), timestamp);
            }
        }
    }
    
    void generateCowbell(juce::MidiBuffer& buffer, double bpm, int numBars, double sampleRate)
    {
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        juce::Array<float> pattern = {0.0f, 0.25f, 0.5f, 0.75f, 1.0f, 1.25f, 1.5f, 1.75f};
        
        for (int bar = 0; bar < numBars; ++bar)
        {
            for (int i = 0; i < pattern.size(); ++i)
            {
                int timestamp = static_cast<int>((bar * 4.0f + pattern[i]) * samplesPerBeat);
                float velocity = (i % 2 == 0) ? 0.9f : 0.6f; // Accent downbeats
                buffer.addEvent(juce::MidiMessage::noteOn(10, 56, velocity), timestamp);
            }
        }
    }
};
"""
    },
    
    "samba": {
        "description": "Samba batucada and partido alto",
        "features": ["Surdo pattern", "Caixa pattern", "Agogô bells"],
        "code": """
class SambaPattern
{
public:
    enum Style { Batucada, PartidoAlto };
    
    void generate(juce::MidiBuffer& buffer, Style style, double bpm, 
                 int numBars, double sampleRate)
    {
        if (style == Batucada)
            generateBatucada(buffer, bpm, numBars, sampleRate);
        else
            generatePartidoAlto(buffer, bpm, numBars, sampleRate);
    }
    
private:
    void generateBatucada(juce::MidiBuffer& buffer, double bpm, int numBars, double sampleRate)
    {
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        
        // Surdo (bass drum)
        juce::Array<float> surdo = {0.0f, 0.5f, 1.0f, 1.5f};
        for (int bar = 0; bar < numBars; bar += 2)
        {
            for (float beat : surdo)
            {
                int timestamp = static_cast<int>((bar * 4.0f + beat) * samplesPerBeat);
                buffer.addEvent(juce::MidiMessage::noteOn(10, 35, 0.9f), timestamp);
            }
        }
        
        // Caixa (snare)
        juce::Array<float> caixa = {0.25f, 0.5f, 0.75f, 1.0f, 1.25f, 1.5f, 1.75f};
        for (int bar = 0; bar < numBars; bar += 2)
        {
            for (float beat : caixa)
            {
                int timestamp = static_cast<int>((bar * 4.0f + beat) * samplesPerBeat);
                buffer.addEvent(juce::MidiMessage::noteOn(10, 38, 0.7f), timestamp);
            }
        }
        
        // Agogô (bells)
        juce::Array<float> agogo = {0.0f, 0.375f, 0.75f, 1.125f, 1.5f};
        for (int bar = 0; bar < numBars; bar += 2)
        {
            for (float beat : agogo)
            {
                int timestamp = static_cast<int>((bar * 4.0f + beat) * samplesPerBeat);
                buffer.addEvent(juce::MidiMessage::noteOn(10, 67, 0.8f), timestamp);
            }
        }
    }
    
    void generatePartidoAlto(juce::MidiBuffer& buffer, double bpm, int numBars, double sampleRate)
    {
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        juce::Array<float> pattern = {0.0f, 0.375f, 0.5f, 0.875f, 1.25f, 1.5f};
        
        for (int bar = 0; bar < numBars; bar += 2)
        {
            for (float beat : pattern)
            {
                int timestamp = static_cast<int>((bar * 4.0f + beat) * samplesPerBeat);
                buffer.addEvent(juce::MidiMessage::noteOn(10, 38, 0.8f), timestamp);
            }
        }
    }
};
"""
    },
    
    "bossa_nova": {
        "description": "Bossa nova pattern",
        "features": ["Rim pattern", "Soft kick", "16th shakers"],
        "code": """
class BossaNovaPattern
{
public:
    void generateComplete(juce::MidiBuffer& buffer, double bpm, int numBars, double sampleRate)
    {
        float samplesPerBeat = static_cast<float>(60.0 / bpm * sampleRate);
        
        // Rim clicks
        BossaClave clave;
        clave.generateMIDI(buffer, bpm, numBars, sampleRate);
        
        // Soft kick
        juce::Array<float> kick = {0.0f, 1.0f};
        for (int bar = 0; bar < numBars; bar += 2)
        {
            for (float beat : kick)
            {
                int timestamp = static_cast<int>((bar * 4.0f + beat) * samplesPerBeat);
                buffer.addEvent(juce::MidiMessage::noteOn(10, 36, 0.6f), timestamp);
            }
        }
        
        // 16th note shakers
        for (int bar = 0; bar < numBars; ++bar)
        {
            for (int i = 0; i < 16; ++i)
            {
                float beat = i * 0.25f;
                int timestamp = static_cast<int>((bar * 4.0f + beat) * samplesPerBeat);
                float velocity = (i % 2 == 0) ? 0.5f : 0.3f;
                buffer.addEvent(juce::MidiMessage::noteOn(10, 70, velocity), timestamp);
            }
        }
    }
};
"""
    }
}


class LatinMusicTheoryKnowledgeBase:
    """Knowledge base for Latin music theory."""
    
    def __init__(self):
        self.clave = CLAVE_PATTERNS
        self.percussion = LATIN_PERCUSSION
        self.cells = RHYTHMIC_CELLS
        self.styles = LATIN_STYLES
    
    def get_son_clave(self) -> Optional[Dict]:
        """Get son clave patterns."""
        return self.clave.get("son_clave")
    
    def get_bossa_clave(self) -> Optional[Dict]:
        """Get bossa nova clave."""
        return self.clave.get("bossa_clave")
    
    def get_conga_patterns(self) -> Optional[Dict]:
        """Get conga patterns."""
        return self.percussion.get("conga_patterns")
    
    def get_bongo_pattern(self) -> Optional[Dict]:
        """Get bongo martillo."""
        return self.percussion.get("bongo_pattern")
    
    def get_tresillo(self) -> Optional[Dict]:
        """Get tresillo pattern."""
        return self.cells.get("tresillo")
    
    def get_polyrhythms(self) -> Optional[Dict]:
        """Get polyrhythm generators."""
        return self.cells.get("polyrhythms")
    
    def get_salsa(self) -> Optional[Dict]:
        """Get salsa patterns."""
        return self.styles.get("salsa")
    
    def get_samba(self) -> Optional[Dict]:
        """Get samba patterns."""
        return self.styles.get("samba")
    
    def get_bossa_nova(self) -> Optional[Dict]:
        """Get bossa nova patterns."""
        return self.styles.get("bossa_nova")
    
    def list_clave_types(self) -> List[str]:
        """List clave types."""
        return ["Son 2-3", "Son 3-2", "Rumba", "Bossa", "6/8"]
    
    def list_rhythmic_cells(self) -> List[str]:
        """List rhythmic cells."""
        return ["Tresillo", "Cinquillo", "Habanera", "Bembé", "Partido Alto"]


__all__ = [
    'CLAVE_PATTERNS',
    'LATIN_PERCUSSION',
    'RHYTHMIC_CELLS',
    'LATIN_STYLES',
    'LatinMusicTheoryKnowledgeBase'
]
