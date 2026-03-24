"""Preset Management Knowledge Base.

Preset and state management:
- Preset system (Loading/saving, bank management, factory/user presets)
- Parameter state (Snapshots, undo/redo, A/B comparison)
- Project state (DAW integration, chunk data, version compatibility)
- Preset browser (Categorization, search, favorites, preview)

Production-ready preset management for JUCE VST.
"""

from typing import Dict, List, Optional

# Preset System
PRESET_SYSTEM = {
    "preset_manager": {
        "description": "Complete preset management system",
        "features": ["Load/save presets", "Bank management", "Factory presets", "XML/JSON"],
        "code": """
struct PresetMetadata
{
    juce::String name;
    juce::String author;
    juce::String category;
    juce::StringArray tags;
    int version = 1;
    bool isFavorite = false;
    juce::Time dateCreated;
    juce::Time dateModified;
};

class Preset
{
public:
    Preset(const juce::String& name) : metadata{name} {}
    
    void captureState(juce::AudioProcessorValueTreeState& apvts)
    {
        state = apvts.copyState();
        metadata.dateModified = juce::Time::getCurrentTime();
    }
    
    void restoreState(juce::AudioProcessorValueTreeState& apvts)
    {
        apvts.replaceState(state);
    }
    
    bool saveToFile(const juce::File& file)
    {
        auto xml = state.createXml();
        if (xml != nullptr)
        {
            // Add metadata
            xml->setAttribute("name", metadata.name);
            xml->setAttribute("author", metadata.author);
            xml->setAttribute("category", metadata.category);
            xml->setAttribute("version", metadata.version);
            xml->setAttribute("favorite", metadata.isFavorite);
            
            return xml->writeTo(file);
        }
        return false;
    }
    
    bool loadFromFile(const juce::File& file)
    {
        auto xml = juce::parseXML(file);
        if (xml != nullptr)
        {
            metadata.name = xml->getStringAttribute("name");
            metadata.author = xml->getStringAttribute("author");
            metadata.category = xml->getStringAttribute("category");
            metadata.version = xml->getIntAttribute("version");
            metadata.isFavorite = xml->getBoolAttribute("favorite");
            
            state = juce::ValueTree::fromXml(*xml);
            return state.isValid();
        }
        return false;
    }
    
    PresetMetadata metadata;
    juce::ValueTree state;
};

class PresetManager
{
public:
    void setPresetDirectory(const juce::File& dir)
    {
        presetDirectory = dir;
        if (!presetDirectory.exists())
            presetDirectory.createDirectory();
    }
    
    void loadFactoryPresets()
    {
        // Load from embedded binary data or factory directory
        factoryPresets.clear();
        
        // Example: Load from resources
        // for each factory preset file...
    }
    
    void scanUserPresets()
    {
        userPresets.clear();
        
        auto files = presetDirectory.findChildFiles(
            juce::File::findFiles, false, "*.preset");
        
        for (const auto& file : files)
        {
            auto preset = std::make_unique<Preset>(file.getFileNameWithoutExtension());
            if (preset->loadFromFile(file))
                userPresets.add(preset.release());
        }
    }
    
    Preset* getCurrentPreset() { return currentPreset.get(); }
    
    void setCurrentPreset(Preset* preset)
    {
        currentPreset.reset(preset);
    }
    
    bool saveCurrentPreset(const juce::String& name)
    {
        if (currentPreset != nullptr)
        {
            currentPreset->metadata.name = name;
            auto file = presetDirectory.getChildFile(name + ".preset");
            return currentPreset->saveToFile(file);
        }
        return false;
    }
    
private:
    juce::File presetDirectory;
    juce::OwnedArray<Preset> factoryPresets;
    juce::OwnedArray<Preset> userPresets;
    std::unique_ptr<Preset> currentPreset;
};
"""
    }
}

# Parameter State
PARAMETER_STATE = {
    "state_snapshot": {
        "description": "Parameter snapshots and undo/redo",
        "features": ["State snapshots", "Undo/redo", "A/B comparison", "Parameter smoothing"],
        "code": """
class ParameterSnapshot
{
public:
    void capture(juce::AudioProcessorValueTreeState& apvts)
    {
        state = apvts.copyState();
        timestamp = juce::Time::getCurrentTime();
    }
    
    void restore(juce::AudioProcessorValueTreeState& apvts)
    {
        apvts.replaceState(state);
    }
    
    juce::ValueTree getState() const { return state; }
    juce::Time getTimestamp() const { return timestamp; }
    
private:
    juce::ValueTree state;
    juce::Time timestamp;
};

class ParameterUndoManager
{
public:
    void setMaxHistorySize(int size)
    {
        maxHistorySize = juce::jlimit(1, 100, size);
    }
    
    void pushState(const ParameterSnapshot& snapshot)
    {
        // Clear redo history when new state is pushed
        while (!redoHistory.isEmpty())
            redoHistory.removeLast();
        
        undoHistory.add(new ParameterSnapshot(snapshot));
        
        // Limit history size
        while (undoHistory.size() > maxHistorySize)
            undoHistory.remove(0);
    }
    
    bool canUndo() const { return !undoHistory.isEmpty(); }
    bool canRedo() const { return !redoHistory.isEmpty(); }
    
    ParameterSnapshot undo()
    {
        if (canUndo())
        {
            auto snapshot = undoHistory.removeLast();
            redoHistory.add(snapshot);
            
            if (!undoHistory.isEmpty())
                return *undoHistory.getLast();
        }
        return ParameterSnapshot();
    }
    
    ParameterSnapshot redo()
    {
        if (canRedo())
        {
            auto snapshot = redoHistory.removeLast();
            undoHistory.add(snapshot);
            return *snapshot;
        }
        return ParameterSnapshot();
    }
    
    void clear()
    {
        undoHistory.clear();
        redoHistory.clear();
    }
    
private:
    juce::OwnedArray<ParameterSnapshot> undoHistory;
    juce::OwnedArray<ParameterSnapshot> redoHistory;
    int maxHistorySize = 50;
};

class ABComparison
{
public:
    void captureSlotA(juce::AudioProcessorValueTreeState& apvts)
    {
        slotA.capture(apvts);
    }
    
    void captureSlotB(juce::AudioProcessorValueTreeState& apvts)
    {
        slotB.capture(apvts);
    }
    
    void restoreSlotA(juce::AudioProcessorValueTreeState& apvts)
    {
        slotA.restore(apvts);
        currentSlot = SlotA;
    }
    
    void restoreSlotB(juce::AudioProcessorValueTreeState& apvts)
    {
        slotB.restore(apvts);
        currentSlot = SlotB;
    }
    
    void copyAtoB()
    {
        slotB = slotA;
    }
    
    void copyBtoA()
    {
        slotA = slotB;
    }
    
    void swapAB()
    {
        std::swap(slotA, slotB);
    }
    
    enum Slot { SlotA, SlotB };
    Slot getCurrentSlot() const { return currentSlot; }
    
private:
    ParameterSnapshot slotA;
    ParameterSnapshot slotB;
    Slot currentSlot = SlotA;
};

class ParameterSmoother
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
    }
    
    void setTarget(float target, float rampTimeMs = 20.0f)
    {
        this->target = target;
        
        if (rampTimeMs > 0.0f)
        {
            int rampSamples = static_cast<int>(rampTimeMs * 0.001f * sampleRate);
            rampSamples = juce::jmax(1, rampSamples);
            step = (target - current) / rampSamples;
            samplesRemaining = rampSamples;
        }
        else
        {
            current = target;
            samplesRemaining = 0;
        }
    }
    
    float getNextValue()
    {
        if (samplesRemaining > 0)
        {
            current += step;
            samplesRemaining--;
        }
        else
        {
            current = target;
        }
        return current;
    }
    
    bool isSmoothing() const { return samplesRemaining > 0; }
    float getCurrentValue() const { return current; }
    
private:
    float sampleRate = 44100.0f;
    float current = 0.0f;
    float target = 0.0f;
    float step = 0.0f;
    int samplesRemaining = 0;
};
"""
    }
}

# Project State
PROJECT_STATE = {
    "daw_state": {
        "description": "DAW project state management",
        "features": ["State save/restore", "Chunk data", "Version compatibility", "Migration"],
        "code": """
struct VersionInfo
{
    int major = 1;
    int minor = 0;
    int patch = 0;
    
    bool isCompatibleWith(const VersionInfo& other) const
    {
        // Major version must match, minor can be different
        return major == other.major;
    }
    
    juce::String toString() const
    {
        return juce::String(major) + "." + juce::String(minor) + "." + juce::String(patch);
    }
    
    static VersionInfo fromString(const juce::String& str)
    {
        VersionInfo info;
        auto tokens = juce::StringArray::fromTokens(str, ".", "");
        if (tokens.size() >= 1) info.major = tokens[0].getIntValue();
        if (tokens.size() >= 2) info.minor = tokens[1].getIntValue();
        if (tokens.size() >= 3) info.patch = tokens[2].getIntValue();
        return info;
    }
};

class ProjectStateManager
{
public:
    void getStateInformation(juce::MemoryBlock& destData, 
                            juce::AudioProcessorValueTreeState& apvts)
    {
        auto state = apvts.copyState();
        
        // Add version info
        state.setProperty("pluginVersion", currentVersion.toString(), nullptr);
        
        // Add any binary data (samples, wavetables, etc.)
        if (binaryData.getSize() > 0)
        {
            state.setProperty("hasBinaryData", true, nullptr);
            state.setProperty("binaryDataSize", static_cast<int>(binaryData.getSize()), nullptr);
        }
        
        // Convert to XML
        auto xml = state.createXml();
        copyXmlToBinary(*xml, destData);
        
        // Append binary data
        if (binaryData.getSize() > 0)
        {
            destData.append(binaryData.getData(), binaryData.getSize());
        }
    }
    
    void setStateInformation(const void* data, int sizeInBytes,
                            juce::AudioProcessorValueTreeState& apvts)
    {
        auto xml = getXmlFromBinary(data, sizeInBytes);
        if (xml != nullptr)
        {
            auto state = juce::ValueTree::fromXml(*xml);
            
            // Check version compatibility
            auto versionStr = state.getProperty("pluginVersion").toString();
            auto loadedVersion = VersionInfo::fromString(versionStr);
            
            if (!currentVersion.isCompatibleWith(loadedVersion))
            {
                // Attempt migration
                state = migrateState(state, loadedVersion);
            }
            
            // Load binary data if present
            if (state.getProperty("hasBinaryData"))
            {
                int binarySize = state.getProperty("binaryDataSize");
                int xmlSize = sizeInBytes - binarySize;
                
                if (binarySize > 0 && xmlSize > 0)
                {
                    const char* binaryPtr = static_cast<const char*>(data) + xmlSize;
                    binaryData.setSize(0);
                    binaryData.append(binaryPtr, binarySize);
                }
            }
            
            apvts.replaceState(state);
        }
    }
    
    void setBinaryData(const void* data, size_t size)
    {
        binaryData.setSize(0);
        binaryData.append(data, size);
    }
    
    const juce::MemoryBlock& getBinaryData() const { return binaryData; }
    
private:
    juce::ValueTree migrateState(juce::ValueTree state, const VersionInfo& fromVersion)
    {
        // Implement version migration logic
        // Example: if fromVersion.major == 1 && currentVersion.major == 2...
        return state;
    }
    
    VersionInfo currentVersion{1, 0, 0};
    juce::MemoryBlock binaryData;
};

class AutoSaveManager
{
public:
    void startAutoSave(std::function<void()> saveCallback, int intervalSeconds = 60)
    {
        this->saveCallback = saveCallback;
        this->intervalMs = intervalSeconds * 1000;
        
        startTimer(intervalMs);
    }
    
    void stopAutoSave()
    {
        stopTimer();
    }
    
    void timerCallback() override
    {
        if (saveCallback)
        {
            saveCallback();
            lastSaveTime = juce::Time::getCurrentTime();
        }
    }
    
private:
    std::function<void()> saveCallback;
    int intervalMs = 60000;
    juce::Time lastSaveTime;
};
"""
    }
}

# Preset Browser
PRESET_BROWSER = {
    "browser_ui": {
        "description": "Preset browser interface",
        "features": ["Categorization", "Search/filter", "Favorites", "Preview"],
        "code": """
class PresetBank
{
public:
    void addPreset(Preset* preset)
    {
        presets.add(preset);
    }
    
    Preset* getPreset(int index)
    {
        return presets[index];
    }
    
    int getNumPresets() const { return presets.size(); }
    
    juce::Array<Preset*> getPresetsByCategory(const juce::String& category)
    {
        juce::Array<Preset*> filtered;
        for (auto* preset : presets)
        {
            if (preset->metadata.category == category)
                filtered.add(preset);
        }
        return filtered;
    }
    
    juce::Array<Preset*> getPresetsByTag(const juce::String& tag)
    {
        juce::Array<Preset*> filtered;
        for (auto* preset : presets)
        {
            if (preset->metadata.tags.contains(tag))
                filtered.add(preset);
        }
        return filtered;
    }
    
    juce::Array<Preset*> getFavorites()
    {
        juce::Array<Preset*> favorites;
        for (auto* preset : presets)
        {
            if (preset->metadata.isFavorite)
                favorites.add(preset);
        }
        return favorites;
    }
    
    juce::Array<Preset*> search(const juce::String& query)
    {
        juce::Array<Preset*> results;
        auto lowerQuery = query.toLowerCase();
        
        for (auto* preset : presets)
        {
            if (preset->metadata.name.toLowerCase().contains(lowerQuery) ||
                preset->metadata.author.toLowerCase().contains(lowerQuery) ||
                preset->metadata.category.toLowerCase().contains(lowerQuery))
            {
                results.add(preset);
            }
        }
        return results;
    }
    
private:
    juce::OwnedArray<Preset> presets;
};

class PresetBrowser
{
public:
    PresetBrowser(PresetManager& manager, juce::AudioProcessorValueTreeState& apvts)
        : presetManager(manager), apvts(apvts)
    {
    }
    
    void loadPreset(Preset* preset)
    {
        if (preset != nullptr)
        {
            // Save current state for undo
            ParameterSnapshot snapshot;
            snapshot.capture(apvts);
            undoManager.pushState(snapshot);
            
            // Load preset
            preset->restoreState(apvts);
            currentPreset = preset;
        }
    }
    
    void nextPreset()
    {
        int currentIndex = getCurrentPresetIndex();
        if (currentIndex >= 0 && currentIndex < bank.getNumPresets() - 1)
            loadPreset(bank.getPreset(currentIndex + 1));
    }
    
    void previousPreset()
    {
        int currentIndex = getCurrentPresetIndex();
        if (currentIndex > 0)
            loadPreset(bank.getPreset(currentIndex - 1));
    }
    
    void setFilter(const juce::String& category, const juce::String& tag)
    {
        filteredPresets.clear();
        
        if (category.isNotEmpty())
            filteredPresets = bank.getPresetsByCategory(category);
        else if (tag.isNotEmpty())
            filteredPresets = bank.getPresetsByTag(tag);
        else
            for (int i = 0; i < bank.getNumPresets(); ++i)
                filteredPresets.add(bank.getPreset(i));
    }
    
    void toggleFavorite(Preset* preset)
    {
        if (preset != nullptr)
            preset->metadata.isFavorite = !preset->metadata.isFavorite;
    }
    
    void previewPreset(Preset* preset)
    {
        if (preset != nullptr && !isPreviewing)
        {
            previewSnapshot.capture(apvts);
            preset->restoreState(apvts);
            isPreviewing = true;
        }
    }
    
    void cancelPreview()
    {
        if (isPreviewing)
        {
            previewSnapshot.restore(apvts);
            isPreviewing = false;
        }
    }
    
    void commitPreview()
    {
        isPreviewing = false;
    }
    
    ParameterUndoManager& getUndoManager() { return undoManager; }
    ABComparison& getABComparison() { return abComparison; }
    
private:
    int getCurrentPresetIndex()
    {
        for (int i = 0; i < bank.getNumPresets(); ++i)
        {
            if (bank.getPreset(i) == currentPreset)
                return i;
        }
        return -1;
    }
    
    PresetManager& presetManager;
    juce::AudioProcessorValueTreeState& apvts;
    PresetBank bank;
    juce::Array<Preset*> filteredPresets;
    Preset* currentPreset = nullptr;
    
    ParameterUndoManager undoManager;
    ABComparison abComparison;
    ParameterSnapshot previewSnapshot;
    bool isPreviewing = false;
};
"""
    }
}


class PresetManagementKnowledgeBase:
    """Knowledge base for preset management."""
    
    def __init__(self):
        self.presets = PRESET_SYSTEM
        self.state = PARAMETER_STATE
        self.project = PROJECT_STATE
        self.browser = PRESET_BROWSER
    
    def get_preset_manager(self) -> Optional[Dict]:
        """Get preset manager."""
        return self.presets.get("preset_manager")
    
    def get_state_snapshot(self) -> Optional[Dict]:
        """Get state snapshot system."""
        return self.state.get("state_snapshot")
    
    def get_daw_state(self) -> Optional[Dict]:
        """Get DAW state management."""
        return self.project.get("daw_state")
    
    def get_browser_ui(self) -> Optional[Dict]:
        """Get preset browser."""
        return self.browser.get("browser_ui")
    
    def list_preset_features(self) -> List[str]:
        """List preset features."""
        return ["Load/save", "Factory presets", "User presets", "Bank management", 
                "XML/JSON format", "Metadata", "Versioning"]
    
    def list_state_features(self) -> List[str]:
        """List state management features."""
        return ["Snapshots", "Undo/redo", "A/B comparison", "Parameter smoothing",
                "DAW integration", "Chunk data", "Version compatibility"]


__all__ = [
    'PRESET_SYSTEM',
    'PARAMETER_STATE',
    'PROJECT_STATE',
    'PRESET_BROWSER',
    'PresetManagementKnowledgeBase'
]
