"""VST-specific knowledge base.

Sources:
- VST SDK documentation
- VST_Live_3_Version_History.pdf
- VST3 specification
"""

from typing import Dict, List


# VST3 plugin categories
VST_CATEGORIES = {
    "fx": {
        "name": "Effect",
        "description": "Audio effect processor",
        "needs_midi": False,
        "is_synth": False,
        "categories": ["Fx"],
        "examples": ["EQ", "Compressor", "Reverb", "Delay"],
    },
    "instrument": {
        "name": "Instrument",
        "description": "MIDI synthesizer/sampler",
        "needs_midi": True,
        "is_synth": True,
        "categories": ["Instrument", "Synth"],
        "examples": ["Piano", "Synth", "Sampler"],
    },
    "spatial": {
        "name": "Spatial",
        "description": "Spatial/3D audio processor",
        "needs_midi": False,
        "is_synth": False,
        "categories": ["Fx", "Spatial"],
        "examples": ["Panner", "Spatializer"],
    },
    "analyzer": {
        "name": "Analyzer",
        "description": "Analysis tool (spectrum, meter)",
        "needs_midi": False,
        "is_synth": False,
        "categories": ["Analyzer"],
        "examples": ["Spectrum Analyzer", "VU Meter", "Oscilloscope"],
    },
    "restoration": {
        "name": "Restoration",
        "description": "Audio restoration/repair",
        "needs_midi": False,
        "is_synth": False,
        "categories": ["Fx", "Restoration"],
        "examples": ["Denoiser", "Declicker", "Deesser"],
    },
    "mastering": {
        "name": "Mastering",
        "description": "Mastering processor",
        "needs_midi": False,
        "is_synth": False,
        "categories": ["Fx", "Mastering"],
        "examples": ["Limiter", "Multiband Compressor", "Stereo Enhancer"],
    },
}


# VST3 bus configurations
VST_BUS_CONFIGS = {
    "mono": {"inputs": 1, "outputs": 1, "description": "Mono in/out"},
    "stereo": {"inputs": 2, "outputs": 2, "description": "Stereo in/out"},
    "mono_to_stereo": {"inputs": 1, "outputs": 2, "description": "Mono to stereo"},
    "stereo_to_mono": {"inputs": 2, "outputs": 1, "description": "Stereo to mono"},
    "surround_51": {"inputs": 6, "outputs": 6, "description": "5.1 surround"},
    "surround_71": {"inputs": 8, "outputs": 8, "description": "7.1 surround"},
    "sidechain_stereo": {
        "inputs": [2, 2],  # Main + sidechain
        "outputs": 2,
        "description": "Stereo with stereo sidechain",
    },
}


# VST automation capabilities
VST_AUTOMATION = {
    "parameter_flags": {
        "can_automate": "Parameter can be automated",
        "is_readonly": "Parameter is read-only (display only)",
        "is_wrap_around": "Parameter wraps (e.g., phase)",
        "is_list": "Parameter is a list/enum",
        "is_hidden": "Parameter hidden from generic UI",
        "is_program_change": "Parameter is program change",
        "is_bypass": "Parameter is bypass switch",
    },
    "automation_states": {
        "no_automation": "Not automated",
        "reading": "Reading automation",
        "writing": "Writing automation",
        "touch": "Touch mode active",
        "latch": "Latch mode active",
    },
}


# VST3 hosting requirements
VST_HOST_REQUIREMENTS = {
    "sample_rates": [
        44100,
        48000,
        88200,
        96000,
        176400,
        192000,
    ],
    "buffer_sizes": [
        32,
        64,
        128,
        256,
        512,
        1024,
        2048,
    ],
    "latency": {
        "report_method": "getLatencySamples()",
        "update_method": "updateLatency()",
        "description": "Report processing latency to host",
    },
    "state_saving": {
        "methods": ["getState()", "setState()"],
        "format": "Binary or XML",
        "description": "Save/restore plugin state",
    },
    "thread_safety": {
        "ui_thread": "Parameter changes, state management",
        "audio_thread": "processBlock() only",
        "description": "Thread-safe parameter access required",
    },
}


# VST plugin best practices
VST_BEST_PRACTICES = {
    "initialization": [
        "Implement proper prepareToPlay() initialization",
        "Validate sample rate and buffer size",
        "Pre-allocate all DSP buffers in prepareToPlay()",
        "Reset state in releaseResources()",
        "Handle sample rate changes gracefully",
    ],
    "parameter_handling": [
        "Use AudioProcessorValueTreeState (APVTS) for thread-safe parameters",
        "Smooth parameter changes to prevent clicks",
        "Report parameter ranges accurately",
        "Use normalized values (0.0 to 1.0) internally",
        "Provide text-to-value and value-to-text conversions",
        "Support parameter automation correctly",
    ],
    "audio_processing": [
        "Never allocate memory in processBlock()",
        "Handle variable buffer sizes (32-2048 samples)",
        "Support mono, stereo, and multi-channel configurations",
        "Report latency accurately if applicable",
        "Implement bypass correctly (true bypass, not just gain=0)",
        "Handle denormals (use ScopedNoDenormals)",
    ],
    "midi_handling": [
        "Process MIDI sample-accurately",
        "Handle all-notes-off (CC 123)",
        "Support sustain pedal correctly",
        "Implement proper voice management",
        "Clear MIDI buffer after processing if not passing through",
    ],
    "state_management": [
        "Save complete plugin state (parameters + internal state)",
        "Restore state correctly across versions",
        "Use version numbers in state data",
        "Handle backward compatibility",
        "Validate loaded state data",
    ],
    "ui_development": [
        "Decouple UI from audio processing",
        "Use thread-safe communication (listeners, atomic)",
        "Implement proper editor resizing",
        "Support high-DPI displays",
        "Follow host UI guidelines (colors, fonts)",
        "Minimize CPU usage in editor",
    ],
    "compatibility": [
        "Test with major DAWs (Ableton, Logic, Cubase, FL Studio)",
        "Support VST3, AU, and standalone formats",
        "Handle host-specific quirks",
        "Validate with Plugin Doctor or similar",
        "Test automation recording/playback",
    ],
    "performance": [
        "Profile CPU usage (aim for <5% at 44.1kHz, 512 samples)",
        "Use SIMD when possible (juce::FloatVectorOperations)",
        "Minimize branching in inner loops",
        "Use lookup tables for expensive functions",
        "Avoid division in audio thread (use multiplication)",
        "Cache frequently accessed values",
    ],
}


# Common VST processing patterns
VST_CODE_PATTERNS = {
    "basic_effect": """
void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midi)
{
    juce::ScopedNoDenormals noDenormals;
    
    // Get parameter values (smoothed)
    const float gain = gainParam->get();
    
    // Process each channel
    for (int channel = 0; channel < buffer.getNumChannels(); ++channel)
    {
        auto* channelData = buffer.getWritePointer(channel);
        
        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            channelData[sample] = processSample(channelData[sample], gain);
        }
    }
}
""",
    
    "sidechain_effect": """
void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midi)
{
    juce::ScopedNoDenormals noDenormals;
    
    // Get main and sidechain buses
    auto mainBuffer = getBusBuffer(buffer, true, 0);  // Main input
    auto sidechainBuffer = getBusBuffer(buffer, true, 1);  // Sidechain input
    
    // Analyze sidechain signal
    float sidechainLevel = calculateRMS(sidechainBuffer);
    
    // Apply processing based on sidechain
    for (int channel = 0; channel < mainBuffer.getNumChannels(); ++channel)
    {
        auto* data = mainBuffer.getWritePointer(channel);
        
        for (int sample = 0; sample < mainBuffer.getNumSamples(); ++sample)
        {
            float gain = computeGainReduction(sidechainLevel);
            data[sample] *= gain;
        }
    }
}
""",
    
    "parameter_smoothing": """
class SmoothedParameter
{
public:
    void prepare(double sampleRate, int maxBlockSize)
    {
        value.reset(sampleRate, 0.05);  // 50ms ramp time
    }
    
    void setTarget(float newValue)
    {
        value.setTargetValue(newValue);
    }
    
    float getNext()
    {
        return value.getNextValue();
    }
    
private:
    juce::LinearSmoothedValue<float> value;
};
""",
    
    "preset_management": """
void getStateInformation(juce::MemoryBlock& destData)
{
    // Save all parameters
    auto state = parameters.copyState();
    
    // Add custom data
    state.setProperty("customData", myCustomValue, nullptr);
    
    // Convert to XML and store
    std::unique_ptr<juce::XmlElement> xml(state.createXml());
    copyXmlToBinary(*xml, destData);
}

void setStateInformation(const void* data, int sizeInBytes)
{
    // Load XML
    std::unique_ptr<juce::XmlElement> xml(getXmlFromBinary(data, sizeInBytes));
    
    if (xml && xml->hasTagName(parameters.state.getType()))
    {
        // Restore parameters
        parameters.replaceState(juce::ValueTree::fromXml(*xml));
        
        // Restore custom data
        myCustomValue = xml->getIntAttribute("customData", 0);
    }
}
""",
}


class VSTKnowledgeBase:
    """Knowledge base for VST plugin development."""
    
    def __init__(self):
        """Initialize VST knowledge base."""
        self.categories = VST_CATEGORIES
        self.bus_configs = VST_BUS_CONFIGS
        self.automation = VST_AUTOMATION
        self.host_requirements = VST_HOST_REQUIREMENTS
        self.best_practices = VST_BEST_PRACTICES
        self.code_patterns = VST_CODE_PATTERNS
    
    def get_category_info(self, category: str) -> Dict:
        """Get information about a VST category."""
        return self.categories.get(category, {})
    
    def get_bus_config(self, config_name: str) -> Dict:
        """Get bus configuration details."""
        return self.bus_configs.get(config_name, {})
    
    def get_code_pattern(self, pattern_name: str) -> str:
        """Get a VST code pattern."""
        return self.code_patterns.get(pattern_name, "")
    
    def get_best_practices(self, category: str) -> List[str]:
        """Get best practices for a category."""
        return self.best_practices.get(category, [])
    
    def is_synth_category(self, category: str) -> bool:
        """Check if category is a synthesizer."""
        info = self.get_category_info(category)
        return info.get("is_synth", False)
    
    def needs_midi_input(self, category: str) -> bool:
        """Check if category needs MIDI input."""
        info = self.get_category_info(category)
        return info.get("needs_midi", False)
