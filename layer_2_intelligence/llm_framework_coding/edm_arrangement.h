/*
    EDM Arrangement Structures
    Based on Berklee Electronic Music Production curriculum
    Implements: Genre-specific arrangement patterns for House, Techno, Dubstep, Trance
    
    Author: Generated from Berklee EDM Handbook
    License: MIT
*/

#pragma once

#include <JuceHeader.h>
#include <vector>
#include <string>
#include <map>

namespace BerkleeEDM {

//==============================================================================
/**
    Arrangement Section - Defines a section of a track with parameters
*/
struct ArrangementSection
{
    enum class SectionType
    {
        Intro,
        Buildup,
        Drop,
        Breakdown,
        Bridge,
        Outro,
        Verse,
        PreDrop,
        PostDrop
    };
    
    SectionType type;
    std::string name;
    int startBar;           // Bar number (1-based)
    int lengthBars;         // Length in bars
    float energy;           // 0.0 to 1.0
    bool hasKick;
    bool hasSnare;
    bool hasHiHats;
    bool hasClaps;
    bool hasBass;
    bool hasLeads;
    bool hasPads;
    bool hasRiser;
    bool hasDownlifter;
    float filterSweep;      // 0.0 to 1.0 (for buildup sweeps)
    float reverbAmount;     // 0.0 to 1.0
    
    ArrangementSection(SectionType t, const std::string& n, int start, int length)
        : type(t), name(n), startBar(start), lengthBars(length),
          energy(0.5f), hasKick(false), hasSnare(false), hasHiHats(false),
          hasClaps(false), hasBass(false), hasLeads(false), hasPads(false),
          hasRiser(false), hasDownlifter(false), filterSweep(0.0f), reverbAmount(0.3f)
    {}
    
    int getEndBar() const { return startBar + lengthBars; }
    float getDurationSeconds(float bpm) const
    {
        return (lengthBars * 4.0f * 60.0f) / bpm; // 4 beats per bar
    }
};

//==============================================================================
/**
    House Arrangement Generator
    Berklee technique: Classic 4/4 house structure with breakdown and build
    Typical: Intro (16) -> Verse (32) -> Buildup (16) -> Drop (32) -> Breakdown (16) -> Drop (32) -> Outro (16)
*/
class HouseArrangement
{
public:
    static std::vector<ArrangementSection> createProgressive()
    {
        std::vector<ArrangementSection> sections;
        
        // Intro - 16 bars (minimal, establish groove)
        {
            auto intro = ArrangementSection(ArrangementSection::SectionType::Intro, "Intro", 1, 16);
            intro.hasKick = true;
            intro.hasHiHats = true;
            intro.hasPads = true;
            intro.energy = 0.3f;
            intro.reverbAmount = 0.5f;
            sections.push_back(intro);
        }
        
        // Verse 1 - 32 bars (add elements)
        {
            auto verse = ArrangementSection(ArrangementSection::SectionType::Verse, "Verse 1", 17, 32);
            verse.hasKick = true;
            verse.hasSnare = true;
            verse.hasHiHats = true;
            verse.hasBass = true;
            verse.hasPads = true;
            verse.energy = 0.6f;
            verse.reverbAmount = 0.4f;
            sections.push_back(verse);
        }
        
        // Buildup - 16 bars (tension building)
        {
            auto buildup = ArrangementSection(ArrangementSection::SectionType::Buildup, "Buildup 1", 49, 16);
            buildup.hasKick = true;
            buildup.hasSnare = true;
            buildup.hasHiHats = true;
            buildup.hasClaps = true;
            buildup.hasPads = true;
            buildup.hasRiser = true;
            buildup.filterSweep = 1.0f;
            buildup.energy = 0.8f;
            buildup.reverbAmount = 0.6f;
            sections.push_back(buildup);
        }
        
        // Drop 1 - 32 bars (peak energy)
        {
            auto drop = ArrangementSection(ArrangementSection::SectionType::Drop, "Drop 1", 65, 32);
            drop.hasKick = true;
            drop.hasSnare = true;
            drop.hasHiHats = true;
            drop.hasClaps = true;
            drop.hasBass = true;
            drop.hasLeads = true;
            drop.energy = 1.0f;
            drop.reverbAmount = 0.3f;
            sections.push_back(drop);
        }
        
        // Breakdown - 16 bars (energy drop, melodic focus)
        {
            auto breakdown = ArrangementSection(ArrangementSection::SectionType::Breakdown, "Breakdown", 97, 16);
            breakdown.hasKick = false;
            breakdown.hasPads = true;
            breakdown.hasLeads = true;
            breakdown.energy = 0.4f;
            breakdown.reverbAmount = 0.7f;
            sections.push_back(breakdown);
        }
        
        // Buildup 2 - 8 bars (quick re-build)
        {
            auto buildup2 = ArrangementSection(ArrangementSection::SectionType::Buildup, "Buildup 2", 113, 8);
            buildup2.hasKick = true;
            buildup2.hasSnare = true;
            buildup2.hasClaps = true;
            buildup2.hasRiser = true;
            buildup2.filterSweep = 1.0f;
            buildup2.energy = 0.9f;
            buildup2.reverbAmount = 0.5f;
            sections.push_back(buildup2);
        }
        
        // Drop 2 - 32 bars (final climax)
        {
            auto drop2 = ArrangementSection(ArrangementSection::SectionType::Drop, "Drop 2", 121, 32);
            drop2.hasKick = true;
            drop2.hasSnare = true;
            drop2.hasHiHats = true;
            drop2.hasClaps = true;
            drop2.hasBass = true;
            drop2.hasLeads = true;
            drop2.energy = 1.0f;
            drop2.reverbAmount = 0.3f;
            sections.push_back(drop2);
        }
        
        // Outro - 16 bars (gradual fadeout)
        {
            auto outro = ArrangementSection(ArrangementSection::SectionType::Outro, "Outro", 153, 16);
            outro.hasKick = true;
            outro.hasHiHats = true;
            outro.hasPads = true;
            outro.energy = 0.3f;
            outro.reverbAmount = 0.6f;
            sections.push_back(outro);
        }
        
        return sections;
    }
    
    static std::vector<ArrangementSection> createTech()
    {
        std::vector<ArrangementSection> sections;
        
        // Tech house - more minimal, groove-focused
        
        // Intro - 32 bars (long minimal intro)
        {
            auto intro = ArrangementSection(ArrangementSection::SectionType::Intro, "Intro", 1, 32);
            intro.hasKick = true;
            intro.hasHiHats = true;
            intro.energy = 0.4f;
            intro.reverbAmount = 0.4f;
            sections.push_back(intro);
        }
        
        // Main Section 1 - 32 bars
        {
            auto main = ArrangementSection(ArrangementSection::SectionType::Drop, "Main 1", 33, 32);
            main.hasKick = true;
            main.hasSnare = true;
            main.hasHiHats = true;
            main.hasBass = true;
            main.energy = 0.8f;
            main.reverbAmount = 0.3f;
            sections.push_back(main);
        }
        
        // Bridge - 16 bars
        {
            auto bridge = ArrangementSection(ArrangementSection::SectionType::Bridge, "Bridge", 65, 16);
            bridge.hasKick = true;
            bridge.hasHiHats = true;
            bridge.hasPads = true;
            bridge.energy = 0.5f;
            bridge.reverbAmount = 0.5f;
            sections.push_back(bridge);
        }
        
        // Main Section 2 - 32 bars
        {
            auto main2 = ArrangementSection(ArrangementSection::SectionType::Drop, "Main 2", 81, 32);
            main2.hasKick = true;
            main2.hasSnare = true;
            main2.hasHiHats = true;
            main2.hasBass = true;
            main2.hasLeads = true;
            main2.energy = 0.9f;
            main2.reverbAmount = 0.3f;
            sections.push_back(main2);
        }
        
        // Outro - 32 bars
        {
            auto outro = ArrangementSection(ArrangementSection::SectionType::Outro, "Outro", 113, 32);
            outro.hasKick = true;
            outro.hasHiHats = true;
            outro.energy = 0.4f;
            outro.reverbAmount = 0.5f;
            sections.push_back(outro);
        }
        
        return sections;
    }
};

//==============================================================================
/**
    Techno Arrangement Generator
    Berklee technique: Hypnotic, repetitive structure with gradual evolution
    Minimal changes, long sections, focus on groove and subtle variations
*/
class TechnoArrangement
{
public:
    static std::vector<ArrangementSection> createMinimal()
    {
        std::vector<ArrangementSection> sections;
        
        // Intro - 32 bars (very gradual intro)
        {
            auto intro = ArrangementSection(ArrangementSection::SectionType::Intro, "Intro", 1, 32);
            intro.hasKick = true;
            intro.hasHiHats = true;
            intro.energy = 0.5f;
            intro.reverbAmount = 0.4f;
            sections.push_back(intro);
        }
        
        // Main Groove 1 - 64 bars (establish hypnotic groove)
        {
            auto main1 = ArrangementSection(ArrangementSection::SectionType::Drop, "Main Groove 1", 33, 64);
            main1.hasKick = true;
            main1.hasSnare = true;
            main1.hasHiHats = true;
            main1.hasBass = true;
            main1.energy = 0.8f;
            main1.reverbAmount = 0.3f;
            sections.push_back(main1);
        }
        
        // Breakdown - 16 bars (brief respite)
        {
            auto breakdown = ArrangementSection(ArrangementSection::SectionType::Breakdown, "Breakdown", 97, 16);
            breakdown.hasKick = false;
            breakdown.hasHiHats = true;
            breakdown.hasPads = true;
            breakdown.energy = 0.4f;
            breakdown.reverbAmount = 0.6f;
            sections.push_back(breakdown);
        }
        
        // Main Groove 2 - 64 bars (return with added elements)
        {
            auto main2 = ArrangementSection(ArrangementSection::SectionType::Drop, "Main Groove 2", 113, 64);
            main2.hasKick = true;
            main2.hasSnare = true;
            main2.hasHiHats = true;
            main2.hasBass = true;
            main2.hasLeads = true;
            main2.energy = 0.9f;
            main2.reverbAmount = 0.3f;
            sections.push_back(main2);
        }
        
        // Outro - 32 bars
        {
            auto outro = ArrangementSection(ArrangementSection::SectionType::Outro, "Outro", 177, 32);
            outro.hasKick = true;
            outro.hasHiHats = true;
            outro.energy = 0.5f;
            outro.reverbAmount = 0.4f;
            sections.push_back(outro);
        }
        
        return sections;
    }
    
    static std::vector<ArrangementSection> createPeak()
    {
        // Peak-time techno - higher energy, more intense
        std::vector<ArrangementSection> sections;
        
        // Intro - 16 bars
        {
            auto intro = ArrangementSection(ArrangementSection::SectionType::Intro, "Intro", 1, 16);
            intro.hasKick = true;
            intro.hasHiHats = true;
            intro.energy = 0.6f;
            intro.reverbAmount = 0.3f;
            sections.push_back(intro);
        }
        
        // Build - 8 bars
        {
            auto build = ArrangementSection(ArrangementSection::SectionType::Buildup, "Build", 17, 8);
            build.hasKick = true;
            build.hasSnare = true;
            build.hasHiHats = true;
            build.hasRiser = true;
            build.energy = 0.8f;
            build.reverbAmount = 0.4f;
            sections.push_back(build);
        }
        
        // Drop 1 - 32 bars
        {
            auto drop = ArrangementSection(ArrangementSection::SectionType::Drop, "Drop 1", 25, 32);
            drop.hasKick = true;
            drop.hasSnare = true;
            drop.hasHiHats = true;
            drop.hasBass = true;
            drop.hasLeads = true;
            drop.energy = 1.0f;
            drop.reverbAmount = 0.2f;
            sections.push_back(drop);
        }
        
        // Break - 8 bars
        {
            auto breakSection = ArrangementSection(ArrangementSection::SectionType::Breakdown, "Break", 57, 8);
            breakSection.hasHiHats = true;
            breakSection.energy = 0.3f;
            breakSection.reverbAmount = 0.7f;
            sections.push_back(breakSection);
        }
        
        // Drop 2 - 32 bars
        {
            auto drop2 = ArrangementSection(ArrangementSection::SectionType::Drop, "Drop 2", 65, 32);
            drop2.hasKick = true;
            drop2.hasSnare = true;
            drop2.hasHiHats = true;
            drop2.hasBass = true;
            drop2.hasLeads = true;
            drop2.energy = 1.0f;
            drop2.reverbAmount = 0.2f;
            sections.push_back(drop2);
        }
        
        // Outro - 16 bars
        {
            auto outro = ArrangementSection(ArrangementSection::SectionType::Outro, "Outro", 97, 16);
            outro.hasKick = true;
            outro.hasHiHats = true;
            outro.energy = 0.6f;
            outro.reverbAmount = 0.4f;
            sections.push_back(outro);
        }
        
        return sections;
    }
};

//==============================================================================
/**
    Dubstep Arrangement Generator
    Berklee technique: Intro -> Buildup -> Drop (wobble bass) -> Breakdown -> Second Drop
    Heavy emphasis on the "drop" with intense bass and rhythm changes
*/
class DubstepArrangement
{
public:
    static std::vector<ArrangementSection> create140()
    {
        std::vector<ArrangementSection> sections;
        
        // Intro - 8 bars (atmospheric, minimal drums)
        {
            auto intro = ArrangementSection(ArrangementSection::SectionType::Intro, "Intro", 1, 8);
            intro.hasPads = true;
            intro.energy = 0.2f;
            intro.reverbAmount = 0.7f;
            sections.push_back(intro);
        }
        
        // Buildup - 8 bars (snare rolls, risers, building tension)
        {
            auto buildup = ArrangementSection(ArrangementSection::SectionType::Buildup, "Buildup 1", 9, 8);
            buildup.hasSnare = true;
            buildup.hasClaps = true;
            buildup.hasPads = true;
            buildup.hasRiser = true;
            buildup.filterSweep = 1.0f;
            buildup.energy = 0.7f;
            buildup.reverbAmount = 0.6f;
            sections.push_back(buildup);
        }
        
        // Drop 1 - 16 bars (heavy wobble bass, half-time drums)
        {
            auto drop = ArrangementSection(ArrangementSection::SectionType::Drop, "Drop 1", 17, 16);
            drop.hasKick = true;
            drop.hasSnare = true;
            drop.hasHiHats = true;
            drop.hasBass = true; // Wobble bass
            drop.energy = 1.0f;
            drop.reverbAmount = 0.3f;
            sections.push_back(drop);
        }
        
        // Post-Drop - 8 bars (continuation with variation)
        {
            auto postDrop = ArrangementSection(ArrangementSection::SectionType::PostDrop, "Post-Drop 1", 33, 8);
            postDrop.hasKick = true;
            postDrop.hasSnare = true;
            postDrop.hasHiHats = true;
            postDrop.hasBass = true;
            postDrop.energy = 0.9f;
            postDrop.reverbAmount = 0.3f;
            sections.push_back(postDrop);
        }
        
        // Breakdown - 8 bars (melodic, atmospheric)
        {
            auto breakdown = ArrangementSection(ArrangementSection::SectionType::Breakdown, "Breakdown", 41, 8);
            breakdown.hasPads = true;
            breakdown.hasLeads = true;
            breakdown.energy = 0.4f;
            breakdown.reverbAmount = 0.8f;
            sections.push_back(breakdown);
        }
        
        // Buildup 2 - 8 bars
        {
            auto buildup2 = ArrangementSection(ArrangementSection::SectionType::Buildup, "Buildup 2", 49, 8);
            buildup2.hasSnare = true;
            buildup2.hasClaps = true;
            buildup2.hasPads = true;
            buildup2.hasRiser = true;
            buildup2.filterSweep = 1.0f;
            buildup2.energy = 0.8f;
            buildup2.reverbAmount = 0.6f;
            sections.push_back(buildup2);
        }
        
        // Drop 2 - 16 bars (return with full energy)
        {
            auto drop2 = ArrangementSection(ArrangementSection::SectionType::Drop, "Drop 2", 57, 16);
            drop2.hasKick = true;
            drop2.hasSnare = true;
            drop2.hasHiHats = true;
            drop2.hasBass = true;
            drop2.hasLeads = true;
            drop2.energy = 1.0f;
            drop2.reverbAmount = 0.2f;
            sections.push_back(drop2);
        }
        
        // Outro - 8 bars
        {
            auto outro = ArrangementSection(ArrangementSection::SectionType::Outro, "Outro", 73, 8);
            outro.hasPads = true;
            outro.energy = 0.3f;
            outro.reverbAmount = 0.8f;
            sections.push_back(outro);
        }
        
        return sections;
    }
    
    static std::vector<ArrangementSection> createBrostep()
    {
        // Brostep - more aggressive, multiple drops
        std::vector<ArrangementSection> sections;
        
        // Intro - 4 bars
        {
            auto intro = ArrangementSection(ArrangementSection::SectionType::Intro, "Intro", 1, 4);
            intro.hasPads = true;
            intro.energy = 0.3f;
            intro.reverbAmount = 0.6f;
            sections.push_back(intro);
        }
        
        // Buildup - 4 bars (fast, intense)
        {
            auto buildup = ArrangementSection(ArrangementSection::SectionType::Buildup, "Buildup 1", 5, 4);
            buildup.hasSnare = true;
            buildup.hasRiser = true;
            buildup.filterSweep = 1.0f;
            buildup.energy = 0.9f;
            buildup.reverbAmount = 0.5f;
            sections.push_back(buildup);
        }
        
        // Drop 1 - 8 bars (aggressive)
        {
            auto drop = ArrangementSection(ArrangementSection::SectionType::Drop, "Drop 1", 9, 8);
            drop.hasKick = true;
            drop.hasSnare = true;
            drop.hasBass = true;
            drop.energy = 1.0f;
            drop.reverbAmount = 0.2f;
            sections.push_back(drop);
        }
        
        // Buildup - 4 bars
        {
            auto buildup2 = ArrangementSection(ArrangementSection::SectionType::Buildup, "Buildup 2", 17, 4);
            buildup2.hasSnare = true;
            buildup2.hasRiser = true;
            buildup2.energy = 0.9f;
            buildup2.reverbAmount = 0.5f;
            sections.push_back(buildup2);
        }
        
        // Drop 2 - 8 bars (variation)
        {
            auto drop2 = ArrangementSection(ArrangementSection::SectionType::Drop, "Drop 2", 21, 8);
            drop2.hasKick = true;
            drop2.hasSnare = true;
            drop2.hasBass = true;
            drop2.hasLeads = true;
            drop2.energy = 1.0f;
            drop2.reverbAmount = 0.2f;
            sections.push_back(drop2);
        }
        
        // Breakdown - 8 bars
        {
            auto breakdown = ArrangementSection(ArrangementSection::SectionType::Breakdown, "Breakdown", 29, 8);
            breakdown.hasPads = true;
            breakdown.hasLeads = true;
            breakdown.energy = 0.4f;
            breakdown.reverbAmount = 0.7f;
            sections.push_back(breakdown);
        }
        
        // Final Drop - 8 bars
        {
            auto finalDrop = ArrangementSection(ArrangementSection::SectionType::Drop, "Final Drop", 37, 8);
            finalDrop.hasKick = true;
            finalDrop.hasSnare = true;
            finalDrop.hasBass = true;
            finalDrop.hasLeads = true;
            finalDrop.energy = 1.0f;
            finalDrop.reverbAmount = 0.2f;
            sections.push_back(finalDrop);
        }
        
        // Outro - 4 bars
        {
            auto outro = ArrangementSection(ArrangementSection::SectionType::Outro, "Outro", 45, 4);
            outro.energy = 0.2f;
            outro.reverbAmount = 0.8f;
            sections.push_back(outro);
        }
        
        return sections;
    }
};

//==============================================================================
/**
    Trance Arrangement Generator
    Berklee technique: Long buildups, euphoric drops with melody focus
    Classic 138 BPM trance structure
*/
class TranceArrangement
{
public:
    static std::vector<ArrangementSection> createUplifting()
    {
        std::vector<ArrangementSection> sections;
        
        // Intro - 32 bars (atmospheric, establish mood)
        {
            auto intro = ArrangementSection(ArrangementSection::SectionType::Intro, "Intro", 1, 32);
            intro.hasKick = true;
            intro.hasHiHats = true;
            intro.hasPads = true;
            intro.energy = 0.4f;
            intro.reverbAmount = 0.5f;
            sections.push_back(intro);
        }
        
        // Verse - 32 bars (add bass and melody)
        {
            auto verse = ArrangementSection(ArrangementSection::SectionType::Verse, "Verse", 33, 32);
            verse.hasKick = true;
            verse.hasSnare = true;
            verse.hasHiHats = true;
            verse.hasBass = true;
            verse.hasPads = true;
            verse.hasLeads = true;
            verse.energy = 0.6f;
            verse.reverbAmount = 0.4f;
            sections.push_back(verse);
        }
        
        // Buildup - 32 bars (long trance buildup with filter sweeps)
        {
            auto buildup = ArrangementSection(ArrangementSection::SectionType::Buildup, "Buildup", 65, 32);
            buildup.hasKick = true;
            buildup.hasSnare = true;
            buildup.hasHiHats = true;
            buildup.hasClaps = true;
            buildup.hasPads = true;
            buildup.hasRiser = true;
            buildup.filterSweep = 1.0f;
            buildup.energy = 0.9f;
            buildup.reverbAmount = 0.6f;
            sections.push_back(buildup);
        }
        
        // Drop/Climax - 32 bars (euphoric peak)
        {
            auto drop = ArrangementSection(ArrangementSection::SectionType::Drop, "Main Drop", 97, 32);
            drop.hasKick = true;
            drop.hasSnare = true;
            drop.hasHiHats = true;
            drop.hasBass = true;
            drop.hasLeads = true;
            drop.energy = 1.0f;
            drop.reverbAmount = 0.3f;
            sections.push_back(drop);
        }
        
        // Breakdown - 32 bars (melodic, emotional)
        {
            auto breakdown = ArrangementSection(ArrangementSection::SectionType::Breakdown, "Breakdown", 129, 32);
            breakdown.hasPads = true;
            breakdown.hasLeads = true;
            breakdown.energy = 0.3f;
            breakdown.reverbAmount = 0.8f;
            sections.push_back(breakdown);
        }
        
        // Buildup 2 - 16 bars (shorter second buildup)
        {
            auto buildup2 = ArrangementSection(ArrangementSection::SectionType::Buildup, "Buildup 2", 161, 16);
            buildup2.hasKick = true;
            buildup2.hasSnare = true;
            buildup2.hasClaps = true;
            buildup2.hasRiser = true;
            buildup2.filterSweep = 1.0f;
            buildup2.energy = 0.95f;
            buildup2.reverbAmount = 0.5f;
            sections.push_back(buildup2);
        }
        
        // Final Drop - 32 bars
        {
            auto finalDrop = ArrangementSection(ArrangementSection::SectionType::Drop, "Final Drop", 177, 32);
            finalDrop.hasKick = true;
            finalDrop.hasSnare = true;
            finalDrop.hasHiHats = true;
            finalDrop.hasBass = true;
            finalDrop.hasLeads = true;
            finalDrop.energy = 1.0f;
            finalDrop.reverbAmount = 0.3f;
            sections.push_back(finalDrop);
        }
        
        // Outro - 32 bars
        {
            auto outro = ArrangementSection(ArrangementSection::SectionType::Outro, "Outro", 209, 32);
            outro.hasKick = true;
            outro.hasHiHats = true;
            outro.hasPads = true;
            outro.energy = 0.4f;
            outro.reverbAmount = 0.6f;
            sections.push_back(outro);
        }
        
        return sections;
    }
    
    static std::vector<ArrangementSection> createPsytrance()
    {
        // Psytrance - more intense, faster paced
        std::vector<ArrangementSection> sections;
        
        // Intro - 16 bars
        {
            auto intro = ArrangementSection(ArrangementSection::SectionType::Intro, "Intro", 1, 16);
            intro.hasKick = true;
            intro.hasBass = true;
            intro.energy = 0.6f;
            intro.reverbAmount = 0.4f;
            sections.push_back(intro);
        }
        
        // Main Section 1 - 32 bars (establish driving groove)
        {
            auto main1 = ArrangementSection(ArrangementSection::SectionType::Drop, "Main 1", 17, 32);
            main1.hasKick = true;
            main1.hasHiHats = true;
            main1.hasBass = true;
            main1.hasLeads = true;
            main1.energy = 0.9f;
            main1.reverbAmount = 0.3f;
            sections.push_back(main1);
        }
        
        // Break - 8 bars (brief respite)
        {
            auto breakSection = ArrangementSection(ArrangementSection::SectionType::Breakdown, "Break", 49, 8);
            breakSection.hasKick = true;
            breakSection.hasBass = true;
            breakSection.energy = 0.5f;
            breakSection.reverbAmount = 0.6f;
            sections.push_back(breakSection);
        }
        
        // Main Section 2 - 32 bars (peak intensity)
        {
            auto main2 = ArrangementSection(ArrangementSection::SectionType::Drop, "Main 2", 57, 32);
            main2.hasKick = true;
            main2.hasHiHats = true;
            main2.hasBass = true;
            main2.hasLeads = true;
            main2.energy = 1.0f;
            main2.reverbAmount = 0.2f;
            sections.push_back(main2);
        }
        
        // Outro - 16 bars
        {
            auto outro = ArrangementSection(ArrangementSection::SectionType::Outro, "Outro", 89, 16);
            outro.hasKick = true;
            outro.hasBass = true;
            outro.energy = 0.6f;
            outro.reverbAmount = 0.5f;
            sections.push_back(outro);
        }
        
        return sections;
    }
};

//==============================================================================
/**
    Arrangement Manager - Provides unified interface and timeline control
*/
class ArrangementManager
{
public:
    enum class Genre
    {
        HouseProgressive,
        HouseTech,
        TechnoMinimal,
        TechnoPeak,
        Dubstep140,
        DubstepBrostep,
        TranceUplifting,
        TrancePsy
    };
    
    ArrangementManager() = default;
    
    void loadArrangement(Genre genre)
    {
        currentGenre = genre;
        
        switch (genre)
        {
            case Genre::HouseProgressive:
                sections = HouseArrangement::createProgressive();
                break;
            case Genre::HouseTech:
                sections = HouseArrangement::createTech();
                break;
            case Genre::TechnoMinimal:
                sections = TechnoArrangement::createMinimal();
                break;
            case Genre::TechnoPeak:
                sections = TechnoArrangement::createPeak();
                break;
            case Genre::Dubstep140:
                sections = DubstepArrangement::create140();
                break;
            case Genre::DubstepBrostep:
                sections = DubstepArrangement::createBrostep();
                break;
            case Genre::TranceUplifting:
                sections = TranceArrangement::createUplifting();
                break;
            case Genre::TrancePsy:
                sections = TranceArrangement::createPsytrance();
                break;
        }
    }
    
    const ArrangementSection* getSectionAtBar(int bar) const
    {
        for (const auto& section : sections)
        {
            if (bar >= section.startBar && bar < section.getEndBar())
            {
                return &section;
            }
        }
        return nullptr;
    }
    
    int getTotalBars() const
    {
        if (sections.empty()) return 0;
        return sections.back().getEndBar();
    }
    
    float getTotalDuration(float bpm) const
    {
        float total = 0.0f;
        for (const auto& section : sections)
        {
            total += section.getDurationSeconds(bpm);
        }
        return total;
    }
    
    const std::vector<ArrangementSection>& getSections() const
    {
        return sections;
    }
    
    std::string getGenreName() const
    {
        switch (currentGenre)
        {
            case Genre::HouseProgressive: return "Progressive House";
            case Genre::HouseTech: return "Tech House";
            case Genre::TechnoMinimal: return "Minimal Techno";
            case Genre::TechnoPeak: return "Peak-Time Techno";
            case Genre::Dubstep140: return "Dubstep (140 BPM)";
            case Genre::DubstepBrostep: return "Brostep";
            case Genre::TranceUplifting: return "Uplifting Trance";
            case Genre::TrancePsy: return "Psytrance";
            default: return "Unknown";
        }
    }
    
private:
    std::vector<ArrangementSection> sections;
    Genre currentGenre = Genre::HouseProgressive;
};

} // namespace BerkleeEDM
