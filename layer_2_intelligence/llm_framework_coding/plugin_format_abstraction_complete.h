/*******************************************************************************
 * PLUGIN FORMAT ABSTRACTION LAYER
 * 
 * Unified API for VST3, AU, and AAX plugin formats:
 * - Plugin wrapper base class
 * - Format detection and capabilities
 * - Parameter translation and mapping
 * - Unified processing interface
 * - Cross-format preset compatibility
 * 
 * ~165 lines of production C++ implementation
 ******************************************************************************/

#pragma once

#include <string>
#include <vector>
#include <map>
#include <memory>
#include <functional>
#include <cstdint>

/*******************************************************************************
 * PLUGIN FORMAT ENUMERATION
 ******************************************************************************/

enum class PluginFormat
{
    Unknown,
    VST3,
    AudioUnit,
    AAX,
    Standalone
};

enum class ParameterType
{
    Float,
    Integer,
    Boolean,
    Choice,
    String
};

/*******************************************************************************
 * UNIFIED PARAMETER DESCRIPTOR
 * Format-agnostic parameter representation
 ******************************************************************************/

struct UnifiedParameter
{
    std::string id;
    std::string name;
    std::string label;
    ParameterType type;
    
    double minValue;
    double maxValue;
    double defaultValue;
    double currentValue;
    
    bool isAutomatable;
    bool isReadOnly;
    bool isBypass;
    
    // Discrete values for choice parameters
    std::vector<std::string> choiceValues;
    
    // Display formatting
    int numDecimalPlaces;
    std::string units;
    
    // Value conversion
    bool useLogarithmicScale;
    double logarithmicBase;
    
    // Normalize to [0,1] range
    double normalize() const
    {
        if (maxValue == minValue) return 0.0;
        
        double normalized = (currentValue - minValue) / (maxValue - minValue);
        
        if (useLogarithmicScale && logarithmicBase > 1.0)
        {
            // Convert from logarithmic to linear
            double logMin = log(minValue) / log(logarithmicBase);
            double logMax = log(maxValue) / log(logarithmicBase);
            double logVal = log(currentValue) / log(logarithmicBase);
            normalized = (logVal - logMin) / (logMax - logMin);
        }
        
        return std::max(0.0, std::min(1.0, normalized));
    }
    
    // Denormalize from [0,1] range
    void setNormalized(double normalizedValue)
    {
        normalizedValue = std::max(0.0, std::min(1.0, normalizedValue));
        
        if (useLogarithmicScale && logarithmicBase > 1.0)
        {
            // Convert from linear to logarithmic
            double logMin = log(minValue) / log(logarithmicBase);
            double logMax = log(maxValue) / log(logarithmicBase);
            double logVal = logMin + normalizedValue * (logMax - logMin);
            currentValue = pow(logarithmicBase, logVal);
        }
        else
        {
            currentValue = minValue + normalizedValue * (maxValue - minValue);
        }
        
        // Clamp to range
        currentValue = std::max(minValue, std::min(maxValue, currentValue));
    }
    
    // Format value for display
    std::string getDisplayString() const
    {
        char buffer[64];
        
        if (type == ParameterType::Boolean)
        {
            return currentValue > 0.5 ? "On" : "Off";
        }
        else if (type == ParameterType::Choice)
        {
            int index = static_cast<int>(currentValue);
            if (index >= 0 && index < choiceValues.size())
                return choiceValues[index];
        }
        else if (type == ParameterType::Integer)
        {
            snprintf(buffer, sizeof(buffer), "%d", 
                    static_cast<int>(currentValue));
        }
        else
        {
            snprintf(buffer, sizeof(buffer), "%.*f", 
                    numDecimalPlaces, currentValue);
        }
        
        std::string result = buffer;
        if (!units.empty())
            result += " " + units;
        
        return result;
    }
};

/*******************************************************************************
 * PLUGIN WRAPPER BASE CLASS
 * Abstract interface for all plugin formats
 ******************************************************************************/

class PluginWrapperBase
{
public:
    virtual ~PluginWrapperBase() = default;
    
    // Format identification
    virtual PluginFormat getFormat() const = 0;
    virtual std::string getFormatName() const = 0;
    virtual std::string getFormatVersion() const = 0;
    
    // Plugin information
    virtual std::string getName() const = 0;
    virtual std::string getVendor() const = 0;
    virtual std::string getVersion() const = 0;
    virtual std::string getUniqueID() const = 0;
    
    // Capabilities
    virtual bool acceptsMidi() const = 0;
    virtual bool producesMidi() const = 0;
    virtual bool isSynth() const = 0;
    virtual double getTailLengthSeconds() const = 0;
    
    // Channel configuration
    virtual int getNumInputChannels() const = 0;
    virtual int getNumOutputChannels() const = 0;
    virtual bool canAddBus() const { return false; }
    virtual bool canRemoveBus() const { return false; }
    
    // Parameter management
    virtual int getParameterCount() const = 0;
    virtual UnifiedParameter getParameter(int index) const = 0;
    virtual UnifiedParameter* getParameterByID(const std::string& id) = 0;
    
    virtual void setParameter(const std::string& id, double value) = 0;
    virtual double getParameterValue(const std::string& id) const = 0;
    
    // Parameter automation notifications
    virtual void beginParameterEdit(const std::string& id) = 0;
    virtual void endParameterEdit(const std::string& id) = 0;
    
    // Preset management
    virtual int getNumPresets() const = 0;
    virtual std::string getPresetName(int index) const = 0;
    virtual void loadPreset(int index) = 0;
    virtual void savePreset(const std::string& name) = 0;
    
    // State management
    virtual bool getState(std::vector<uint8_t>& data) const = 0;
    virtual bool setState(const std::vector<uint8_t>& data) = 0;
    
    // Processing
    virtual void prepareToPlay(double sampleRate, int maxBlockSize) = 0;
    virtual void releaseResources() = 0;
    virtual void processBlock(float** inputs, float** outputs, 
                             int numSamples) = 0;
    
    // MIDI processing
    virtual void processMidiEvent(uint8_t status, uint8_t data1, 
                                  uint8_t data2, uint32_t timestamp) = 0;
    
    // Host callbacks
    using ParameterChangedCallback = 
        std::function<void(const std::string&, double)>;
    using LatencyChangedCallback = std::function<void(int)>;
    
    void setParameterChangedCallback(ParameterChangedCallback callback)
    {
        parameterChangedCallback = callback;
    }
    
    void setLatencyChangedCallback(LatencyChangedCallback callback)
    {
        latencyChangedCallback = callback;
    }
    
protected:
    ParameterChangedCallback parameterChangedCallback;
    LatencyChangedCallback latencyChangedCallback;
    
    // Notify host of parameter change
    void notifyParameterChanged(const std::string& id, double value)
    {
        if (parameterChangedCallback)
            parameterChangedCallback(id, value);
    }
    
    void notifyLatencyChanged(int latencySamples)
    {
        if (latencyChangedCallback)
            latencyChangedCallback(latencySamples);
    }
};

/*******************************************************************************
 * FORMAT DETECTOR
 * Identify plugin format at runtime
 ******************************************************************************/

class PluginFormatDetector
{
public:
    static PluginFormat detectCurrentFormat()
    {
#if defined(JucePlugin_Build_VST3)
        return PluginFormat::VST3;
#elif defined(JucePlugin_Build_AU)
        return PluginFormat::AudioUnit;
#elif defined(JucePlugin_Build_AAX)
        return PluginFormat::AAX;
#elif defined(JucePlugin_Build_Standalone)
        return PluginFormat::Standalone;
#else
        return PluginFormat::Unknown;
#endif
    }
    
    static std::string getFormatString(PluginFormat format)
    {
        switch (format)
        {
            case PluginFormat::VST3:       return "VST3";
            case PluginFormat::AudioUnit:  return "Audio Unit";
            case PluginFormat::AAX:        return "AAX";
            case PluginFormat::Standalone: return "Standalone";
            default:                       return "Unknown";
        }
    }
    
    static bool supportsFeature(PluginFormat format, const std::string& feature)
    {
        // Feature support matrix
        static const std::map<PluginFormat, std::vector<std::string>> features =
        {
            { PluginFormat::VST3, 
              { "parameter_automation", "midi", "sidechain", "multi_bus",
                "sample_accurate_automation", "program_change" } },
            
            { PluginFormat::AudioUnit,
              { "parameter_automation", "midi", "factory_presets",
                "auv3_extensions", "inter_app_audio" } },
            
            { PluginFormat::AAX,
              { "parameter_automation", "midi", "chunk_data",
                "pro_tools_automation", "native_dsp" } },
            
            { PluginFormat::Standalone,
              { "midi", "audio_file_io", "external_hardware" } }
        };
        
        auto it = features.find(format);
        if (it == features.end()) return false;
        
        const auto& formatFeatures = it->second;
        return std::find(formatFeatures.begin(), formatFeatures.end(), 
                        feature) != formatFeatures.end();
    }
};

/*******************************************************************************
 * CROSS-FORMAT PRESET CONVERTER
 * Convert presets between plugin formats
 ******************************************************************************/

class PresetConverter
{
public:
    struct PresetData
    {
        std::string name;
        std::string author;
        std::string category;
        std::map<std::string, double> parameters;
        std::vector<uint8_t> binaryData;
    };
    
    // Convert from format-specific preset to unified format
    static PresetData convertToUnified(PluginFormat sourceFormat,
                                       const std::vector<uint8_t>& data)
    {
        PresetData preset;
        
        switch (sourceFormat)
        {
            case PluginFormat::VST3:
                return parseVST3Preset(data);
            case PluginFormat::AudioUnit:
                return parseAUPreset(data);
            case PluginFormat::AAX:
                return parseAAXPreset(data);
            default:
                return preset;
        }
    }
    
    // Convert from unified format to format-specific preset
    static std::vector<uint8_t> convertFromUnified(PluginFormat targetFormat,
                                                   const PresetData& preset)
    {
        switch (targetFormat)
        {
            case PluginFormat::VST3:
                return createVST3Preset(preset);
            case PluginFormat::AudioUnit:
                return createAUPreset(preset);
            case PluginFormat::AAX:
                return createAAXPreset(preset);
            default:
                return {};
        }
    }
    
private:
    static PresetData parseVST3Preset(const std::vector<uint8_t>& data);
    static PresetData parseAUPreset(const std::vector<uint8_t>& data);
    static PresetData parseAAXPreset(const std::vector<uint8_t>& data);
    
    static std::vector<uint8_t> createVST3Preset(const PresetData& preset);
    static std::vector<uint8_t> createAUPreset(const PresetData& preset);
    static std::vector<uint8_t> createAAXPreset(const PresetData& preset);
};

// End of plugin_format_abstraction_complete.h
