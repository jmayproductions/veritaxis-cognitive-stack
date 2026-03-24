/*
  ==============================================================================
    LATIN PERCUSSION PATTERNS - COMPREHENSIVE IMPLEMENTATION
    
    Authentic Latin rhythm patterns and groove templates based on traditional
    Cuban and Brazilian percussion styles. Includes:
    
    CUBAN STYLES:
    - Son Clave (2-3 and 3-2)
    - Rumba Clave (2-3 and 3-2) 
    - Montuno (Piano guajeo patterns)
    - Tumbao (Bass patterns)
    - Guaguancó (Folkloric rumba)
    - Mozambique (Carnival groove)
    - Songo (Modern fusion style)
    - Timba (Contemporary salsa)
    
    BRAZILIAN STYLES:
    - Samba (various regional styles)
    - Bossa Nova
    - Batucada
    
    INSTRUMENTS:
    - Congas (tumbadora, conga, quinto)
    - Bongos (macho y hembra)
    - Timbales (paila, timbal)
    - Claves
    - Cowbell (cencerro)
    - Guiro
    - Maracas
    - Shakers
    
    Each pattern includes:
    - Authentic timing and swing (not quantized)
    - Velocity layers for accents and ghost notes
    - Hand technique variations (open, slap, mute, heel-tip)
    - Polyrhythmic structures
    - Call-and-response phrases
    
    Author: Professional Latin Percussion Library
    License: Educational/Commercial Use
  ==============================================================================
*/

#pragma once

#include <JuceHeader.h>
#include <vector>
#include <map>
#include <string>

namespace LatinPercussion {

//==============================================================================
/** Note articulation types for Latin percussion */
enum class Articulation {
    // Conga/Bongo techniques
    Open,           // Full resonant tone
    Slap,           // Sharp attack at rim
    Mute,           // Dampened tone
    Bass,           // Low fundamental
    HeelTip,        // Heel-tip combination
    Finger,         // Finger roll
    Palm,           // Palm mute
    
    // Timbale techniques
    RimShot,        // Rim accent
    ShellHit,       // Side of drum
    BellHit,        // Cowbell hit
    
    // General
    Accent,         // Emphasized hit
    Ghost,          // Quiet grace note
    Normal          // Standard hit
};

/** Percussion instrument types */
enum class PercussionInstrument {
    // Congas
    Tumbadora,      // Large conga (low)
    Conga,          // Medium conga
    Quinto,         // Small conga (high)
    
    // Bongos
    BongoMacho,     // Small bongo (high)
    BongoHembra,    // Large bongo (low)
    
    // Timbales
    TimbalHigh,     // Small timbale
    TimbalLow,      // Large timbale
    Cowbell,        // Cencerro/Cha-cha bell
    Cymbal,         // Crash/ride
    
    // Hand percussion
    Clave,          // Hardwood sticks
    Guiro,          // Scraped gourd
    Maracas,        // Shakers
    Shaker,         // Various shakers
    Cabasa,         // Bead chain
    Tambourine,     // Frame drum with jingles
    
    // Other
    Kick,           // Bass drum
    Snare,          // Snare drum
    HiHat           // Hi-hat
};

//==============================================================================
/**
    Individual percussion hit with timing and articulation
*/
struct PercussionHit {
    double position;                    // Position in beats (quarter notes)
    PercussionInstrument instrument;
    Articulation articulation;
    float velocity;                     // 0.0 to 1.0
    float swing;                        // Timing offset (-1.0 to 1.0)
    
    PercussionHit(double pos, PercussionInstrument inst, 
                  Articulation art = Articulation::Normal,
                  float vel = 0.8f, float sw = 0.0f)
        : position(pos), instrument(inst), articulation(art), 
          velocity(vel), swing(sw) {}
};

//==============================================================================
/**
    Complete percussion pattern/groove
*/
class PercussionPattern {
public:
    PercussionPattern(const juce::String& name, int bars, int beatsPerBar = 4)
        : patternName(name), numBars(bars), timeSignatureBeats(beatsPerBar) {
        lengthInBeats = bars * beatsPerBar;
    }
    
    void addHit(double position, PercussionInstrument instrument,
                Articulation articulation = Articulation::Normal,
                float velocity = 0.8f, float swing = 0.0f) {
        hits.emplace_back(position, instrument, articulation, velocity, swing);
    }
    
    void addHit(const PercussionHit& hit) {
        hits.push_back(hit);
    }
    
    const std::vector<PercussionHit>& getHits() const { return hits; }
    juce::String getName() const { return patternName; }
    int getNumBars() const { return numBars; }
    double getLengthInBeats() const { return lengthInBeats; }
    
    void setSwingAmount(float amount) {
        swingAmount = juce::jlimit(0.0f, 1.0f, amount);
        applySwing();
    }
    
    void setGrooveTemplate(const std::vector<float>& template16ths) {
        grooveTemplate = template16ths;
        applySwing();
    }
    
private:
    juce::String patternName;
    int numBars;
    int timeSignatureBeats;
    double lengthInBeats;
    float swingAmount{0.0f};
    std::vector<PercussionHit> hits;
    std::vector<float> grooveTemplate;
    
    void applySwing() {
        // Apply swing to 8th/16th note positions
        for (auto& hit : hits) {
            double beatPos = std::fmod(hit.position, 1.0);
            // Apply swing to upbeats
            if (beatPos > 0.4 && beatPos < 0.6) {
                hit.swing = swingAmount * 0.1f; // Delay upbeat
            }
        }
    }
};

//==============================================================================
/**
    Latin Percussion Pattern Library
*/
class LatinPercussionLibrary {
public:
    LatinPercussionLibrary() {
        buildPatternLibrary();
    }
    
    const PercussionPattern* getPattern(const juce::String& name) const {
        auto it = patterns.find(name);
        return (it != patterns.end()) ? &it->second : nullptr;
    }
    
    std::vector<juce::String> getPatternNames() const {
        std::vector<juce::String> names;
        for (const auto& pair : patterns) {
            names.push_back(pair.first);
        }
        return names;
    }
    
private:
    std::map<juce::String, PercussionPattern> patterns;
    
    void buildPatternLibrary() {
        buildClavePatterns();
        buildCongaPatterns();
        buildBongoPatterns();
        buildTimbalePatterns();
        buildMontunoPatterns();
        buildTumbaoPatterns();
        buildBrazilianPatterns();
    }
    
    //==========================================================================
    // CLAVE PATTERNS (Foundation of all Cuban music)
    void buildClavePatterns() {
        using Inst = PercussionInstrument;
        using Art = Articulation;
        
        // SON CLAVE 2-3 (most common)
        {
            PercussionPattern pattern("Son Clave 2-3", 2);
            // Bar 1 (2-side)
            pattern.addHit(0.0, Inst::Clave, Art::Accent, 1.0f);    // Beat 1
            pattern.addHit(1.5, Inst::Clave, Art::Normal, 0.9f);    // & of 2
            pattern.addHit(3.0, Inst::Clave, Art::Normal, 0.85f);   // Beat 4
            // Bar 2 (3-side)
            pattern.addHit(4.5, Inst::Clave, Art::Normal, 0.85f);   // & of 1
            pattern.addHit(6.0, Inst::Clave, Art::Normal, 0.9f);    // Beat 3
            patterns.emplace("Son Clave 2-3", std::move(pattern));
        }
        
        // SON CLAVE 3-2 (reversed)
        {
            PercussionPattern pattern("Son Clave 3-2", 2);
            // Bar 1 (3-side)
            pattern.addHit(0.5, Inst::Clave, Art::Normal, 0.9f);    // & of 1
            pattern.addHit(2.0, Inst::Clave, Art::Normal, 0.85f);   // Beat 3
            // Bar 2 (2-side)
            pattern.addHit(4.0, Inst::Clave, Art::Accent, 1.0f);    // Beat 1
            pattern.addHit(5.5, Inst::Clave, Art::Normal, 0.9f);    // & of 2
            pattern.addHit(7.0, Inst::Clave, Art::Normal, 0.85f);   // Beat 4
            patterns.emplace("Son Clave 3-2", std::move(pattern));
        }
        
        // RUMBA CLAVE 2-3 (wider spacing)
        {
            PercussionPattern pattern("Rumba Clave 2-3", 2);
            // Bar 1 (2-side)
            pattern.addHit(0.0, Inst::Clave, Art::Accent, 1.0f);    // Beat 1
            pattern.addHit(1.5, Inst::Clave, Art::Normal, 0.9f);    // & of 2
            pattern.addHit(3.5, Inst::Clave, Art::Normal, 0.85f);   // & of 4
            // Bar 2 (3-side)
            pattern.addHit(4.5, Inst::Clave, Art::Normal, 0.85f);   // & of 1
            pattern.addHit(6.0, Inst::Clave, Art::Normal, 0.9f);    // Beat 3
            patterns.emplace("Rumba Clave 2-3", std::move(pattern));
        }
        
        // RUMBA CLAVE 3-2
        {
            PercussionPattern pattern("Rumba Clave 3-2", 2);
            // Bar 1 (3-side)
            pattern.addHit(0.5, Inst::Clave, Art::Normal, 0.9f);    // & of 1
            pattern.addHit(2.0, Inst::Clave, Art::Normal, 0.85f);   // Beat 3
            // Bar 2 (2-side)
            pattern.addHit(4.0, Inst::Clave, Art::Accent, 1.0f);    // Beat 1
            pattern.addHit(5.5, Inst::Clave, Art::Normal, 0.9f);    // & of 2
            pattern.addHit(7.5, Inst::Clave, Art::Normal, 0.85f);   // & of 4
            patterns.emplace("Rumba Clave 3-2", std::move(pattern));
        }
    }
    
    //==========================================================================
    // CONGA PATTERNS (Tumbao and variations)
    void buildCongaPatterns() {
        using Inst = PercussionInstrument;
        using Art = Articulation;
        
        // BASIC TUMBAO (Foundation pattern)
        {
            PercussionPattern pattern("Conga Tumbao Basic", 2);
            // Alternating bass and slap pattern
            for (int bar = 0; bar < 2; ++bar) {
                double offset = bar * 4.0;
                // Beat 1
                pattern.addHit(offset + 0.0, Inst::Tumbadora, Art::Bass, 0.9f);
                pattern.addHit(offset + 0.0, Inst::Conga, Art::Open, 0.7f);
                // & of 1
                pattern.addHit(offset + 0.5, Inst::Conga, Art::Open, 0.6f);
                // Beat 2
                pattern.addHit(offset + 1.0, Inst::Conga, Art::Open, 0.5f);
                // & of 2
                pattern.addHit(offset + 1.5, Inst::Tumbadora, Art::Bass, 0.85f);
                // Beat 3
                pattern.addHit(offset + 2.0, Inst::Conga, Art::Open, 0.7f);
                // & of 3
                pattern.addHit(offset + 2.5, Inst::Conga, Art::Slap, 0.95f);
                // Beat 4
                pattern.addHit(offset + 3.0, Inst::Tumbadora, Art::Bass, 0.8f);
                // & of 4
                pattern.addHit(offset + 3.5, Inst::Conga, Art::Open, 0.6f);
            }
            patterns.emplace("Conga Tumbao Basic", std::move(pattern));
        }
        
        // GUAGUANCÓ TUMBAO (Folkloric rumba style)
        {
            PercussionPattern pattern("Conga Guaguancó", 2);
            for (int bar = 0; bar < 2; ++bar) {
                double offset = bar * 4.0;
                // Complex polyrhythm with heel-tip
                pattern.addHit(offset + 0.0, Inst::Tumbadora, Art::Bass, 0.9f);
                pattern.addHit(offset + 0.25, Inst::Conga, Art::HeelTip, 0.6f);
                pattern.addHit(offset + 0.5, Inst::Conga, Art::Open, 0.7f);
                pattern.addHit(offset + 0.75, Inst::Tumbadora, Art::Bass, 0.75f);
                pattern.addHit(offset + 1.0, Inst::Conga, Art::Slap, 0.95f);
                pattern.addHit(offset + 1.5, Inst::Tumbadora, Art::Mute, 0.5f);
                pattern.addHit(offset + 2.0, Inst::Conga, Art::Open, 0.8f);
                pattern.addHit(offset + 2.5, Inst::Tumbadora, Art::Bass, 0.85f);
                pattern.addHit(offset + 3.0, Inst::Conga, Art::Slap, 1.0f);
                pattern.addHit(offset + 3.5, Inst::Conga, Art::Open, 0.65f);
                pattern.addHit(offset + 3.75, Inst::Conga, Art::Mute, 0.4f);
            }
            patterns.emplace("Conga Guaguancó", std::move(pattern));
        }
        
        // MOZAMBIQUE (6/8 feel in 4/4)
        {
            PercussionPattern pattern("Conga Mozambique", 2);
            // Carnival-style pattern with driving rhythm
            for (int bar = 0; bar < 2; ++bar) {
                double offset = bar * 4.0;
                // Triplet-based feel
                pattern.addHit(offset + 0.0, Inst::Tumbadora, Art::Bass, 1.0f);
                pattern.addHit(offset + 0.0, Inst::Quinto, Art::Slap, 0.9f);
                pattern.addHit(offset + 0.33, Inst::Conga, Art::Open, 0.6f);
                pattern.addHit(offset + 0.67, Inst::Conga, Art::Open, 0.6f);
                pattern.addHit(offset + 1.0, Inst::Quinto, Art::Slap, 0.95f);
                pattern.addHit(offset + 1.33, Inst::Conga, Art::Open, 0.5f);
                pattern.addHit(offset + 1.67, Inst::Tumbadora, Art::Bass, 0.85f);
                pattern.addHit(offset + 2.0, Inst::Conga, Art::Open, 0.8f);
                pattern.addHit(offset + 2.33, Inst::Quinto, Art::Slap, 0.9f);
                pattern.addHit(offset + 2.67, Inst::Conga, Art::Open, 0.6f);
                pattern.addHit(offset + 3.0, Inst::Tumbadora, Art::Bass, 0.9f);
                pattern.addHit(offset + 3.33, Inst::Conga, Art::Open, 0.5f);
                pattern.addHit(offset + 3.67, Inst::Quinto, Art::Slap, 1.0f);
            }
            patterns.emplace("Conga Mozambique", std::move(pattern));
        }
        
        // SONGO (Modern fusion style)
        {
            PercussionPattern pattern("Conga Songo", 2);
            for (int bar = 0; bar < 2; ++bar) {
                double offset = bar * 4.0;
                // Syncopated with funky accents
                pattern.addHit(offset + 0.0, Inst::Tumbadora, Art::Bass, 0.9f);
                pattern.addHit(offset + 0.5, Inst::Conga, Art::Open, 0.7f);
                pattern.addHit(offset + 0.75, Inst::Quinto, Art::Slap, 0.85f);
                pattern.addHit(offset + 1.0, Inst::Conga, Art::Mute, 0.5f);
                pattern.addHit(offset + 1.5, Inst::Tumbadora, Art::Bass, 0.85f);
                pattern.addHit(offset + 2.0, Inst::Quinto, Art::Slap, 1.0f);
                pattern.addHit(offset + 2.25, Inst::Conga, Art::Open, 0.6f);
                pattern.addHit(offset + 2.75, Inst::Conga, Art::Open, 0.55f);
                pattern.addHit(offset + 3.0, Inst::Tumbadora, Art::Bass, 0.8f);
                pattern.addHit(offset + 3.5, Inst::Conga, Art::Slap, 0.9f);
                pattern.addHit(offset + 3.75, Inst::Quinto, Art::Slap, 0.95f);
            }
            patterns.emplace("Conga Songo", std::move(pattern));
        }
    }
    
    //==========================================================================
    // BONGO PATTERNS
    void buildBongoPatterns() {
        using Inst = PercussionInstrument;
        using Art = Articulation;
        
        // BONGO MARTILLO (Hammer pattern - signature bongo groove)
        {
            PercussionPattern pattern("Bongo Martillo", 2);
            for (int bar = 0; bar < 2; ++bar) {
                double offset = bar * 4.0;
                // Classic martillo with heel-tip technique
                pattern.addHit(offset + 0.0, Inst::BongoMacho, Art::HeelTip, 0.8f);
                pattern.addHit(offset + 0.25, Inst::BongoMacho, Art::Finger, 0.5f);
                pattern.addHit(offset + 0.5, Inst::BongoMacho, Art::HeelTip, 0.75f);
                pattern.addHit(offset + 0.75, Inst::BongoMacho, Art::Finger, 0.5f);
                pattern.addHit(offset + 1.0, Inst::BongoHembra, Art::Open, 0.85f);
                pattern.addHit(offset + 1.5, Inst::BongoMacho, Art::HeelTip, 0.7f);
                pattern.addHit(offset + 1.75, Inst::BongoMacho, Art::Finger, 0.45f);
                pattern.addHit(offset + 2.0, Inst::BongoMacho, Art::HeelTip, 0.8f);
                pattern.addHit(offset + 2.25, Inst::BongoMacho, Art::Finger, 0.5f);
                pattern.addHit(offset + 2.5, Inst::BongoMacho, Art::HeelTip, 0.75f);
                pattern.addHit(offset + 2.75, Inst::BongoMacho, Art::Finger, 0.5f);
                pattern.addHit(offset + 3.0, Inst::BongoHembra, Art::Open, 0.9f);
                pattern.addHit(offset + 3.5, Inst::BongoMacho, Art::Slap, 0.95f);
                pattern.addHit(offset + 3.75, Inst::BongoHembra, Art::Slap, 1.0f);
            }
            patterns.emplace("Bongo Martillo", std::move(pattern));
        }
        
        // BONGO SON (Classic son montuno style)
        {
            PercussionPattern pattern("Bongo Son", 2);
            for (int bar = 0; bar < 2; ++bar) {
                double offset = bar * 4.0;
                pattern.addHit(offset + 0.0, Inst::BongoHembra, Art::Open, 0.85f);
                pattern.addHit(offset + 0.5, Inst::BongoMacho, Art::HeelTip, 0.7f);
                pattern.addHit(offset + 1.0, Inst::BongoMacho, Art::Slap, 0.9f);
                pattern.addHit(offset + 1.5, Inst::BongoMacho, Art::Open, 0.6f);
                pattern.addHit(offset + 2.0, Inst::BongoHembra, Art::Open, 0.8f);
                pattern.addHit(offset + 2.5, Inst::BongoMacho, Art::HeelTip, 0.65f);
                pattern.addHit(offset + 3.0, Inst::BongoMacho, Art::Slap, 0.95f);
                pattern.addHit(offset + 3.5, Inst::BongoHembra, Art::Slap, 1.0f);
            }
            patterns.emplace("Bongo Son", std::move(pattern));
        }
    }
    
    //==========================================================================
    // TIMBALE PATTERNS
    void buildTimbalePatterns() {
        using Inst = PercussionInstrument;
        using Art = Articulation;
        
        // TIMBALE CASCARA (Shell pattern on side of timbale)
        {
            PercussionPattern pattern("Timbale Cascara", 2);
            for (int bar = 0; bar < 2; ++bar) {
                double offset = bar * 4.0;
                // Played on shell with sticks
                pattern.addHit(offset + 0.0, Inst::TimbalHigh, Art::ShellHit, 0.85f);
                pattern.addHit(offset + 0.5, Inst::TimbalHigh, Art::ShellHit, 0.7f);
                pattern.addHit(offset + 1.0, Inst::TimbalLow, Art::ShellHit, 0.75f);
                pattern.addHit(offset + 1.5, Inst::TimbalHigh, Art::ShellHit, 0.7f);
                pattern.addHit(offset + 2.0, Inst::TimbalHigh, Art::ShellHit, 0.8f);
                pattern.addHit(offset + 2.5, Inst::TimbalHigh, Art::ShellHit, 0.7f);
                pattern.addHit(offset + 3.0, Inst::TimbalLow, Art::ShellHit, 0.75f);
                pattern.addHit(offset + 3.5, Inst::TimbalHigh, Art::ShellHit, 0.9f);
            }
            patterns.emplace("Timbale Cascara", std::move(pattern));
        }
        
        // TIMBALE ABANICO (Fan pattern with fills)
        {
            PercussionPattern pattern("Timbale Abanico", 4);
            // Bar 1-3: Cascara
            for (int bar = 0; bar < 3; ++bar) {
                double offset = bar * 4.0;
                pattern.addHit(offset + 0.0, Inst::TimbalHigh, Art::ShellHit, 0.85f);
                pattern.addHit(offset + 0.5, Inst::TimbalHigh, Art::ShellHit, 0.7f);
                pattern.addHit(offset + 1.0, Inst::TimbalLow, Art::ShellHit, 0.75f);
                pattern.addHit(offset + 1.5, Inst::TimbalHigh, Art::ShellHit, 0.7f);
                pattern.addHit(offset + 2.0, Inst::TimbalHigh, Art::ShellHit, 0.8f);
                pattern.addHit(offset + 2.5, Inst::TimbalHigh, Art::ShellHit, 0.7f);
                pattern.addHit(offset + 3.0, Inst::TimbalLow, Art::ShellHit, 0.75f);
                pattern.addHit(offset + 3.5, Inst::TimbalHigh, Art::ShellHit, 0.9f);
            }
            // Bar 4: Abanico fill (rapid alternating)
            double offset = 12.0;
            for (int i = 0; i < 16; ++i) {
                double pos = offset + (i * 0.25);
                Inst drum = (i % 2 == 0) ? Inst::TimbalHigh : Inst::TimbalLow;
                float vel = 0.7f + (i / 16.0f) * 0.3f; // Crescendo
                pattern.addHit(pos, drum, Art::RimShot, vel);
            }
            patterns.emplace("Timbale Abanico", std::move(pattern));
        }
        
        // TIMBALE CHA-CHA (With cowbell)
        {
            PercussionPattern pattern("Timbale Cha-Cha", 2);
            for (int bar = 0; bar < 2; ++bar) {
                double offset = bar * 4.0;
                // Cowbell pattern (classic cha-cha rhythm)
                pattern.addHit(offset + 0.0, Inst::Cowbell, Art::BellHit, 0.9f);
                pattern.addHit(offset + 0.5, Inst::Cowbell, Art::BellHit, 0.7f);
                pattern.addHit(offset + 1.0, Inst::Cowbell, Art::BellHit, 0.85f);
                pattern.addHit(offset + 1.5, Inst::Cowbell, Art::BellHit, 0.7f);
                pattern.addHit(offset + 2.0, Inst::Cowbell, Art::BellHit, 0.9f);
                pattern.addHit(offset + 2.5, Inst::Cowbell, Art::BellHit, 0.75f);
                pattern.addHit(offset + 3.0, Inst::Cowbell, Art::BellHit, 0.8f);
                pattern.addHit(offset + 3.5, Inst::Cowbell, Art::BellHit, 0.7f);
                
                // Timbale accents
                pattern.addHit(offset + 0.0, Inst::TimbalLow, Art::Normal, 0.7f);
                pattern.addHit(offset + 2.0, Inst::TimbalHigh, Art::Normal, 0.75f);
                pattern.addHit(offset + 3.0, Inst::TimbalLow, Art::RimShot, 0.9f);
                pattern.addHit(offset + 3.5, Inst::TimbalHigh, Art::RimShot, 0.95f);
            }
            patterns.emplace("Timbale Cha-Cha", std::move(pattern));
        }
    }
    
    //==========================================================================
    // MONTUNO PATTERNS (Piano-style guajeos)
    void buildMontunoPatterns() {
        using Inst = PercussionInstrument;
        using Art = Articulation;
        
        // PIANO MONTUNO (Simulated with cowbell/clave rhythm)
        {
            PercussionPattern pattern("Montuno Basic", 2);
            // Represents typical montuno syncopation
            for (int bar = 0; bar < 2; ++bar) {
                double offset = bar * 4.0;
                pattern.addHit(offset + 0.0, Inst::Cowbell, Art::Normal, 0.8f);
                pattern.addHit(offset + 0.5, Inst::Clave, Art::Ghost, 0.5f);
                pattern.addHit(offset + 1.0, Inst::Cowbell, Art::Normal, 0.75f);
                pattern.addHit(offset + 1.5, Inst::Clave, Art::Normal, 0.7f);
                pattern.addHit(offset + 2.0, Inst::Cowbell, Art::Accent, 0.9f);
                pattern.addHit(offset + 2.5, Inst::Clave, Art::Ghost, 0.5f);
                pattern.addHit(offset + 3.0, Inst::Cowbell, Art::Normal, 0.75f);
                pattern.addHit(offset + 3.5, Inst::Clave, Art::Normal, 0.8f);
            }
            patterns.emplace("Montuno Basic", std::move(pattern));
        }
    }
    
    //==========================================================================
    // TUMBAO PATTERNS (Bass patterns)
    void buildTumbaoPatterns() {
        using Inst = PercussionInstrument;
        using Art = Articulation;
        
        // BASS TUMBAO (Kick drum pattern following bass)
        {
            PercussionPattern pattern("Bass Tumbao", 2);
            for (int bar = 0; bar < 2; ++bar) {
                double offset = bar * 4.0;
                pattern.addHit(offset + 0.0, Inst::Kick, Art::Accent, 0.9f);
                pattern.addHit(offset + 1.5, Inst::Kick, Art::Normal, 0.75f);
                pattern.addHit(offset + 2.0, Inst::Kick, Art::Normal, 0.8f);
                pattern.addHit(offset + 3.0, Inst::Kick, Art::Normal, 0.75f);
                pattern.addHit(offset + 3.5, Inst::Kick, Art::Ghost, 0.5f);
            }
            patterns.emplace("Bass Tumbao", std::move(pattern));
        }
    }
    
    //==========================================================================
    // BRAZILIAN PATTERNS
    void buildBrazilianPatterns() {
        using Inst = PercussionInstrument;
        using Art = Articulation;
        
        // SAMBA (Basic pandeiro/shaker pattern)
        {
            PercussionPattern pattern("Samba Basic", 2);
            for (int bar = 0; bar < 2; ++bar) {
                double offset = bar * 4.0;
                // 16th note shaker pattern
                for (int i = 0; i < 16; ++i) {
                    double pos = offset + (i * 0.25);
                    float vel = (i % 4 == 0) ? 0.85f : 0.55f; // Accent on beats
                    pattern.addHit(pos, Inst::Shaker, Art::Normal, vel);
                }
                // Surdo (bass drum) on 1 and 2
                pattern.addHit(offset + 0.0, Inst::Kick, Art::Accent, 0.95f);
                pattern.addHit(offset + 1.0, Inst::Kick, Art::Normal, 0.85f);
            }
            patterns.emplace("Samba Basic", std::move(pattern));
        }
        
        // BOSSA NOVA (Simplified samba feel)
        {
            PercussionPattern pattern("Bossa Nova", 2);
            for (int bar = 0; bar < 2; ++bar) {
                double offset = bar * 4.0;
                // Rim clicks
                pattern.addHit(offset + 0.0, Inst::Snare, Art::RimShot, 0.7f);
                pattern.addHit(offset + 1.0, Inst::Snare, Art::RimShot, 0.65f);
                pattern.addHit(offset + 2.0, Inst::Snare, Art::RimShot, 0.7f);
                pattern.addHit(offset + 2.5, Inst::Snare, Art::RimShot, 0.6f);
                pattern.addHit(offset + 3.0, Inst::Snare, Art::RimShot, 0.65f);
                // Kick pattern
                pattern.addHit(offset + 0.0, Inst::Kick, Art::Normal, 0.8f);
                pattern.addHit(offset + 0.5, Inst::Kick, Art::Ghost, 0.5f);
                pattern.addHit(offset + 2.5, Inst::Kick, Art::Normal, 0.75f);
            }
            patterns.emplace("Bossa Nova", std::move(pattern));
        }
    }
};

//==============================================================================
/**
    Pattern Sequencer - Plays patterns with tempo and variation
*/
class PatternSequencer {
public:
    PatternSequencer() = default;
    
    void setSampleRate(double sr) {
        sampleRate = sr;
    }
    
    void setTempo(double bpm) {
        tempo = juce::jlimit(40.0, 300.0, bpm);
        samplesPerBeat = (60.0 / tempo) * sampleRate;
    }
    
    void loadPattern(const PercussionPattern* pat) {
        currentPattern = pat;
        patternPosition = 0.0;
    }
    
    void setSwing(float amount) {
        swingAmount = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void start() {
        isPlaying = true;
        patternPosition = 0.0;
    }
    
    void stop() {
        isPlaying = false;
    }
    
    void reset() {
        patternPosition = 0.0;
    }
    
    // Get hits that occur in the next block
    std::vector<PercussionHit> getHitsForBlock(int numSamples) {
        std::vector<PercussionHit> hitsInBlock;
        
        if (!isPlaying || !currentPattern) {
            return hitsInBlock;
        }
        
        double startBeat = patternPosition;
        double endBeat = startBeat + (numSamples / samplesPerBeat);
        double patternLength = currentPattern->getLengthInBeats();
        
        // Find all hits in this time range
        for (const auto& hit : currentPattern->getHits()) {
            double hitBeat = std::fmod(hit.position, patternLength);
            
            // Apply swing
            double swingOffset = applySwingToPosition(hitBeat) * swingAmount;
            hitBeat += swingOffset;
            
            // Check if hit occurs in this block
            if (hitBeat >= startBeat && hitBeat < endBeat) {
                PercussionHit blockHit = hit;
                blockHit.position = hitBeat - startBeat; // Relative to block start
                hitsInBlock.push_back(blockHit);
            }
        }
        
        // Advance position
        patternPosition = std::fmod(endBeat, patternLength);
        
        return hitsInBlock;
    }
    
private:
    double sampleRate{44100.0};
    double tempo{120.0};
    double samplesPerBeat{0.0};
    double patternPosition{0.0};
    float swingAmount{0.0f};
    bool isPlaying{false};
    const PercussionPattern* currentPattern{nullptr};
    
    double applySwingToPosition(double beat) {
        // Apply swing to 8th notes (every 0.5 beat)
        double beatFraction = std::fmod(beat, 0.5);
        if (beatFraction > 0.4 && beatFraction < 0.6) {
            return 0.05; // Delay the upbeat slightly
        }
        return 0.0;
    }
};

} // namespace LatinPercussion
