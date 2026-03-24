#pragma once

#include <JuceHeader.h>
#include "mixing_eq_strategies.h"
#include "mixing_compression.h"
#include "mixing_channel_strip.h"
#include "mixing_bus_processing.h"
#include "mixing_frequency_analysis.h"
#include "mixing_phase_tools.h"

/**
 * MIXING_WORKFLOW - Professional Mixing System
 * Complete workflow based on Mike Senior's "Mixing Secrets"
 * and industry-standard practices
 * 
 * Key Principles:
 * 1. GAIN STAGING - Proper levels throughout signal chain
 * 2. PANNING LAWS - Professional stereo placement
 * 3. MONO COMPATIBILITY - Ensure mix translates
 * 4. REFERENCE MONITORING - Compare to professional mixes
 * 5. HEADROOM MANAGEMENT - Leave space for mastering
 */

namespace MixingFundamentals {

/**
 * Gain Staging Manager
 * Maintain optimal levels throughout the mix
 */
class GainStagingManager {
public:
    // Target levels based on mixing best practices
    struct TargetLevels {
        static constexpr float INPUT_PEAK_TARGET = -18.0f;    // dBFS peak at input
        static constexpr float CHANNEL_RMS_TARGET = -20.0f;   // dBFS RMS for channels
        static constexpr float BUS_RMS_TARGET = -12.0f;       // dBFS RMS for buses
        static constexpr float MASTER_PEAK_TARGET = -6.0f;    // dBFS peak at master
        static constexpr float HEADROOM_MINIMUM = 6.0f;       // Minimum headroom in dB
    };
    
    // Analyze buffer and recommend gain adjustment
    static float analyzeAndRecommendGain(const juce::AudioBuffer<float>& buffer, 
                                        float targetPeak_dB = TargetLevels::INPUT_PEAK_TARGET) {
        float maxPeak = 0.0f;
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch) {
            float channelPeak = buffer.getMagnitude(ch, 0, buffer.getNumSamples());
            maxPeak = juce::jmax(maxPeak, channelPeak);
        }
        
        float currentPeak_dB = maxPeak > 0.0001f ? 
            20.0f * std::log10f(maxPeak) : -100.0f;
        
        float gainAdjust_dB = targetPeak_dB - currentPeak_dB;
        
        return gainAdjust_dB;
    }
    
    // Check if buffer has proper headroom
    static bool checkHeadroom(const juce::AudioBuffer<float>& buffer, 
                             float minHeadroom_dB = TargetLevels::HEADROOM_MINIMUM) {
        float maxPeak = 0.0f;
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch) {
            float channelPeak = buffer.getMagnitude(ch, 0, buffer.getNumSamples());
            maxPeak = juce::jmax(maxPeak, channelPeak);
        }
        
        float currentPeak_dB = maxPeak > 0.0001f ? 
            20.0f * std::log10f(maxPeak) : -100.0f;
        
        float headroom = 0.0f - currentPeak_dB; // 0 dBFS - current peak
        
        return headroom >= minHeadroom_dB;
    }
    
    // Auto-trim buffer to target level
    static void autoTrim(juce::AudioBuffer<float>& buffer, 
                        float targetLevel_dB = TargetLevels::INPUT_PEAK_TARGET) {
        float gainAdjust_dB = analyzeAndRecommendGain(buffer, targetLevel_dB);
        float gainLinear = std::pow(10.0f, gainAdjust_dB / 20.0f);
        buffer.applyGain(gainLinear);
    }
};

/**
 * Panning Law Implementation
 * Professional stereo placement with various panning laws
 */
class PanningLaw {
public:
    enum class Law {
        LINEAR,         // -6dB center (equal power, sounds wider)
        CONSTANT_POWER, // -3dB center (most common)
        MINUS_4_5_DB,   // -4.5dB center (compromise)
        MINUS_6_DB,     // -6dB center (linear, wider)
    };
    
    struct PanGains {
        float left;
        float right;
    };
    
    // Pan value: -1.0 (full left) to +1.0 (full right), 0.0 = center
    static PanGains calculateGains(float pan, Law law = Law::CONSTANT_POWER) {
        pan = juce::jlimit(-1.0f, 1.0f, pan);
        
        // Convert pan to angle (0 to π/2)
        float angle = (pan + 1.0f) * 0.25f * juce::MathConstants<float>::pi;
        
        PanGains gains;
        
        switch (law) {
            case Law::CONSTANT_POWER:
                // -3dB at center, constant power
                gains.left = std::cos(angle);
                gains.right = std::sin(angle);
                break;
                
            case Law::LINEAR:
                // -6dB at center, linear
                gains.left = (1.0f - pan) * 0.5f;
                gains.right = (1.0f + pan) * 0.5f;
                break;
                
            case Law::MINUS_4_5_DB:
                // -4.5dB at center
                gains.left = std::sqrt(0.5f * (1.0f - pan));
                gains.right = std::sqrt(0.5f * (1.0f + pan));
                break;
                
            case Law::MINUS_6_DB:
                // -6dB at center
                gains.left = 1.0f - pan;
                gains.right = 1.0f + pan;
                if (pan < 0.0f) gains.right = 1.0f;
                if (pan > 0.0f) gains.left = 1.0f;
                break;
        }
        
        return gains;
    }
    
    // Apply panning to stereo buffer
    static void applyPanning(juce::AudioBuffer<float>& buffer, float pan, 
                           Law law = Law::CONSTANT_POWER) {
        if (buffer.getNumChannels() < 2) return;
        
        PanGains gains = calculateGains(pan, law);
        
        int numSamples = buffer.getNumSamples();
        float* left = buffer.getWritePointer(0);
        float* right = buffer.getWritePointer(1);
        
        for (int i = 0; i < numSamples; ++i) {
            float mono = (left[i] + right[i]) * 0.5f;
            left[i] = mono * gains.left;
            right[i] = mono * gains.right;
        }
    }
};

/**
 * Mono Compatibility Checker
 * Ensure mix translates to mono playback
 */
class MonoCompatibilityChecker {
public:
    void prepare(double sampleRate) {
        phaseCorrelation.prepare(sampleRate);
        levelMeterStereo.prepare(sampleRate);
        levelMeterMono.prepare(sampleRate);
    }
    
    void analyzeBlock(const juce::AudioBuffer<float>& stereoBuffer) {
        if (stereoBuffer.getNumChannels() < 2) return;
        
        // Analyze stereo
        phaseCorrelation.processBlock(stereoBuffer);
        levelMeterStereo.processBlock(stereoBuffer);
        
        // Create mono version
        juce::AudioBuffer<float> monoBuffer(1, stereoBuffer.getNumSamples());
        monoBuffer.clear();
        
        for (int ch = 0; ch < 2; ++ch) {
            monoBuffer.addFrom(0, 0, stereoBuffer, ch, 0, stereoBuffer.getNumSamples(), 0.5f);
        }
        
        // Analyze mono
        levelMeterMono.processBlock(monoBuffer);
    }
    
    struct CompatibilityReport {
        float stereoLevel_dB;
        float monoLevel_dB;
        float levelDifference_dB;
        float phaseCorrelation;
        bool isCompatible;
        std::string issues;
        
        std::string getReport() const {
            std::string report;
            report += "=== MONO COMPATIBILITY REPORT ===\n";
            report += "Stereo Level: " + std::to_string(stereoLevel_dB) + " dB\n";
            report += "Mono Level: " + std::to_string(monoLevel_dB) + " dB\n";
            report += "Level Change: " + std::to_string(levelDifference_dB) + " dB\n";
            report += "Phase Correlation: " + std::to_string(phaseCorrelation) + "\n";
            report += "Status: " + std::string(isCompatible ? "COMPATIBLE" : "ISSUES DETECTED") + "\n";
            if (!issues.empty()) {
                report += "Issues: " + issues + "\n";
            }
            return report;
        }
    };
    
    CompatibilityReport getReport() const {
        CompatibilityReport report;
        
        report.stereoLevel_dB = levelMeterStereo.getRMSLevel_dB(0);
        report.monoLevel_dB = levelMeterMono.getRMSLevel_dB(0);
        report.levelDifference_dB = report.monoLevel_dB - report.stereoLevel_dB;
        report.phaseCorrelation = phaseCorrelation.getCorrelation();
        
        // Check for issues
        report.isCompatible = true;
        report.issues = "";
        
        // Significant level loss in mono
        if (report.levelDifference_dB < -3.0f) {
            report.isCompatible = false;
            report.issues += "Significant level loss in mono (phase cancellation). ";
        }
        
        // Phase issues
        if (report.phaseCorrelation < 0.0f) {
            report.isCompatible = false;
            report.issues += "Phase problems detected (correlation < 0). ";
        }
        
        // Warning for wide stereo
        if (report.phaseCorrelation < 0.3f) {
            report.issues += "Very wide stereo may collapse in mono. ";
        }
        
        return report;
    }
    
    void reset() {
        phaseCorrelation.reset();
        levelMeterStereo.reset();
        levelMeterMono.reset();
    }

private:
    PhaseCorrelationMeter phaseCorrelation;
    LevelMeter levelMeterStereo;
    LevelMeter levelMeterMono;
};

/**
 * Complete Professional Mixing Session
 * Integrated workflow with all tools
 */
class ProfessionalMixSession {
public:
    ProfessionalMixSession() = default;
    
    void prepare(double sampleRate, int blockSize) {
        fs = sampleRate;
        
        // Prepare all subsystems
        meteringSystem.prepare(sampleRate);
        monoChecker.prepare(sampleRate);
        masterBus.prepare(sampleRate);
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer) {
        // 1. Analyze input levels
        meteringSystem.processBlock(buffer);
        
        // 2. Check and correct gain staging
        if (autoGainStaging) {
            if (!GainStagingManager::checkHeadroom(buffer)) {
                GainStagingManager::autoTrim(buffer, 
                    GainStagingManager::TargetLevels::INPUT_PEAK_TARGET);
            }
        }
        
        // 3. Process through master bus
        if (masterBusEnabled) {
            masterBus.processBlock(buffer);
        }
        
        // 4. Mono compatibility check
        if (checkMono) {
            monoChecker.analyzeBlock(buffer);
        }
        
        // 5. Final limiting (optional safety)
        if (safetyLimiter) {
            applySafetyLimiter(buffer);
        }
    }
    
    // Access subsystems
    CompleteMeteringSystem& getMetering() { return meteringSystem; }
    MonoCompatibilityChecker& getMonoChecker() { return monoChecker; }
    BusChannel& getMasterBus() { return masterBus; }
    
    // Workflow options
    void enableAutoGainStaging(bool enable) { autoGainStaging = enable; }
    void enableMasterBus(bool enable) { masterBusEnabled = enable; }
    void enableMonoCheck(bool enable) { checkMono = enable; }
    void enableSafetyLimiter(bool enable) { safetyLimiter = enable; }
    
    // Get comprehensive mix analysis
    struct MixAnalysis {
        CompleteMeteringSystem::MixDiagnostics diagnostics;
        MonoCompatibilityChecker::CompatibilityReport monoReport;
        FrequencyBandAnalyzer::BandEnergy bandEnergy;
        bool readyForMastering;
        std::string recommendations;
        
        std::string getFullReport() const {
            std::string report;
            report += "=== PROFESSIONAL MIX ANALYSIS ===\n\n";
            report += diagnostics.getReport() + "\n";
            report += monoReport.getReport() + "\n";
            report += "Ready for Mastering: " + std::string(readyForMastering ? "YES" : "NO") + "\n";
            if (!recommendations.empty()) {
                report += "\nRecommendations:\n" + recommendations;
            }
            return report;
        }
    };
    
    MixAnalysis analyzeMix() const {
        MixAnalysis analysis;
        
        analysis.diagnostics = meteringSystem.getDiagnostics(0);
        analysis.monoReport = monoChecker.getReport();
        
        // Determine if ready for mastering
        analysis.readyForMastering = true;
        analysis.recommendations = "";
        
        if (analysis.diagnostics.clipping) {
            analysis.readyForMastering = false;
            analysis.recommendations += "- Remove clipping before mastering\n";
        }
        
        if (!analysis.diagnostics.goodHeadroom) {
            analysis.readyForMastering = false;
            analysis.recommendations += "- Need at least 6dB headroom for mastering\n";
        }
        
        if (analysis.diagnostics.phaseIssues) {
            analysis.readyForMastering = false;
            analysis.recommendations += "- Fix phase issues\n";
        }
        
        if (!analysis.monoReport.isCompatible) {
            analysis.recommendations += "- Review mono compatibility\n";
        }
        
        // Check dynamic range
        if (analysis.diagnostics.crestFactor_dB < 6.0f) {
            analysis.recommendations += "- Consider reducing compression (low crest factor)\n";
        }
        
        return analysis;
    }

private:
    void applySafetyLimiter(juce::AudioBuffer<float>& buffer) {
        // Gentle brick-wall limiter at -0.3 dBFS
        constexpr float threshold = 0.97f; // ~-0.3 dBFS
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch) {
            float* data = buffer.getWritePointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i) {
                if (data[i] > threshold) {
                    data[i] = threshold;
                } else if (data[i] < -threshold) {
                    data[i] = -threshold;
                }
            }
        }
    }
    
    double fs = 44100.0;
    
    CompleteMeteringSystem meteringSystem;
    MonoCompatibilityChecker monoChecker;
    BusChannel masterBus;
    
    bool autoGainStaging = true;
    bool masterBusEnabled = true;
    bool checkMono = true;
    bool safetyLimiter = true;
};

/**
 * Reference Monitoring System
 * A/B comparison with reference tracks
 */
class ReferenceMonitor {
public:
    void loadReferenceTrack(const juce::AudioBuffer<float>& reference) {
        referenceBuffer.makeCopyOf(reference);
        hasReference = true;
    }
    
    void setMode(bool useReference) {
        monitoringReference = useReference && hasReference;
    }
    
    void processBlock(juce::AudioBuffer<float>& buffer) {
        if (monitoringReference && hasReference) {
            // Replace buffer with reference
            int numSamples = juce::jmin(buffer.getNumSamples(), 
                                       referenceBuffer.getNumSamples() - referencePosition);
            
            if (numSamples > 0) {
                for (int ch = 0; ch < buffer.getNumChannels() && 
                               ch < referenceBuffer.getNumChannels(); ++ch) {
                    buffer.copyFrom(ch, 0, referenceBuffer, ch, referencePosition, numSamples);
                }
                
                referencePosition += numSamples;
                
                // Loop reference
                if (referencePosition >= referenceBuffer.getNumSamples()) {
                    referencePosition = 0;
                }
            }
        }
    }
    
    bool isMonitoringReference() const { return monitoringReference; }

private:
    juce::AudioBuffer<float> referenceBuffer;
    int referencePosition = 0;
    bool hasReference = false;
    bool monitoringReference = false;
};

/**
 * Quick Mix Presets
 * Common mixing scenarios
 */
namespace MixingPresets {
    
    // Rock mix settings
    struct RockMix {
        static constexpr float DRUM_BUS_COMPRESSION = -8.0f;
        static constexpr float VOCAL_PRESENCE_BOOST = 3.0f;
        static constexpr float GUITAR_WIDTH = 1.2f;
        static constexpr float BASS_MONO = 0.0f;
    };
    
    // Pop mix settings
    struct PopMix {
        static constexpr float VOCAL_COMPRESSION_RATIO = 6.0f;
        static constexpr float SIDECHAIN_THRESHOLD = -15.0f;
        static constexpr float MASTER_BUS_COMPRESSION = -3.0f;
        static constexpr float STEREO_WIDTH = 1.3f;
    };
    
    // Classical mix settings
    struct ClassicalMix {
        static constexpr float MINIMAL_COMPRESSION = -20.0f;
        static constexpr float NATURAL_DYNAMICS = 1.5f;
        static constexpr float ROOM_AMBIENCE = 0.8f;
        static constexpr float K20_METERING = -20.0f;
    };
}

} // namespace MixingFundamentals
