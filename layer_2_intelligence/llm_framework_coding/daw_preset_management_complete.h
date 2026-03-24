/**
 * DAW Preset Management - Complete Implementation
 * 
 * Comprehensive preset system for VST plugins:
 * - Preset save/load with validation
 * - State serialization (XML and JSON)
 * - Preset banks and categorization
 * - Default/factory preset management
 * - Preset browsing and metadata
 * - Preset comparison and A/B switching
 * 
 * Based on JUCE ValueTree and JSON/XML systems
 */

#pragma once
#include <JuceHeader.h>

//==============================================================================
/**
 * Preset Metadata
 * Stores additional information about presets for browsing and organization
 */
struct PresetMetadata
{
    juce::String name;
    juce::String author;
    juce::String category;
    juce::StringArray tags;
    juce::String description;
    juce::Time dateCreated;
    juce::Time dateModified;
    int version = 1;
    
    /** Convert to ValueTree for serialization */
    juce::ValueTree toValueTree() const
    {
        juce::ValueTree tree("Metadata");
        tree.setProperty("name", name, nullptr);
        tree.setProperty("author", author, nullptr);
        tree.setProperty("category", category, nullptr);
        tree.setProperty("description", description, nullptr);
        tree.setProperty("dateCreated", dateCreated.toISO8601(true), nullptr);
        tree.setProperty("dateModified", dateModified.toISO8601(true), nullptr);
        tree.setProperty("version", version, nullptr);
        
        for (const auto& tag : tags)
        {
            juce::ValueTree tagTree("Tag");
            tagTree.setProperty("value", tag, nullptr);
            tree.appendChild(tagTree, nullptr);
        }
        
        return tree;
    }
    
    /** Load from ValueTree */
    static PresetMetadata fromValueTree(const juce::ValueTree& tree)
    {
        PresetMetadata metadata;
        
        if (tree.hasType("Metadata"))
        {
            metadata.name = tree.getProperty("name", "Untitled");
            metadata.author = tree.getProperty("author", "");
            metadata.category = tree.getProperty("category", "Uncategorized");
            metadata.description = tree.getProperty("description", "");
            metadata.version = tree.getProperty("version", 1);
            
            juce::String dateCreatedStr = tree.getProperty("dateCreated", "");
            if (dateCreatedStr.isNotEmpty())
                metadata.dateCreated = juce::Time::fromISO8601(dateCreatedStr);
            
            juce::String dateModifiedStr = tree.getProperty("dateModified", "");
            if (dateModifiedStr.isNotEmpty())
                metadata.dateModified = juce::Time::fromISO8601(dateModifiedStr);
            
            for (int i = 0; i < tree.getNumChildren(); ++i)
            {
                auto tagTree = tree.getChild(i);
                if (tagTree.hasType("Tag"))
                    metadata.tags.add(tagTree.getProperty("value", ""));
            }
        }
        
        return metadata;
    }
};

//==============================================================================
/**
 * Single Preset
 * Represents one complete plugin state with metadata
 */
class Preset
{
public:
    Preset() = default;
    
    Preset(const juce::String& name)
    {
        metadata.name = name;
        metadata.dateCreated = juce::Time::getCurrentTime();
        metadata.dateModified = metadata.dateCreated;
    }
    
    /** Set parameter values from AudioProcessor */
    void captureState(juce::AudioProcessor& processor)
    {
        state = juce::ValueTree("PluginState");
        
        // Capture all parameters
        for (auto* param : processor.getParameters())
        {
            if (auto* paramWithID = dynamic_cast<juce::AudioProcessorParameterWithID*>(param))
            {
                juce::ValueTree paramTree("Parameter");
                paramTree.setProperty("id", paramWithID->paramID, nullptr);
                paramTree.setProperty("value", param->getValue(), nullptr);
                state.appendChild(paramTree, nullptr);
            }
        }
        
        // Capture custom state (e.g., wavetables, samples)
        juce::MemoryBlock customData;
        processor.getStateInformation(customData);
        if (customData.getSize() > 0)
        {
            state.setProperty("customData", customData.toBase64Encoding(), nullptr);
        }
        
        metadata.dateModified = juce::Time::getCurrentTime();
    }
    
    /** Restore parameter values to AudioProcessor */
    void restoreState(juce::AudioProcessor& processor)
    {
        if (!state.isValid())
            return;
        
        // Restore parameters
        for (int i = 0; i < state.getNumChildren(); ++i)
        {
            auto paramTree = state.getChild(i);
            if (paramTree.hasType("Parameter"))
            {
                juce::String paramID = paramTree.getProperty("id");
                float value = paramTree.getProperty("value");
                
                if (auto* param = processor.getParameters().getParameter(paramID))
                    param->setValueNotifyingHost(value);
            }
        }
        
        // Restore custom state
        if (state.hasProperty("customData"))
        {
            juce::String base64 = state.getProperty("customData");
            juce::MemoryBlock customData;
            customData.fromBase64Encoding(base64);
            processor.setStateInformation(customData.getData(), 
                                         static_cast<int>(customData.getSize()));
        }
    }
    
    /** Save to XML file */
    bool saveToXML(const juce::File& file)
    {
        auto rootTree = createFullTree();
        auto xml = rootTree.createXml();
        
        if (xml != nullptr)
            return xml->writeTo(file, {});
        
        return false;
    }
    
    /** Load from XML file */
    static std::unique_ptr<Preset> loadFromXML(const juce::File& file)
    {
        if (!file.existsAsFile())
            return nullptr;
        
        auto xml = juce::parseXML(file);
        if (xml == nullptr)
            return nullptr;
        
        auto rootTree = juce::ValueTree::fromXml(*xml);
        return createFromTree(rootTree);
    }
    
    /** Save to JSON file */
    bool saveToJSON(const juce::File& file)
    {
        auto rootTree = createFullTree();
        juce::var jsonVar = rootTree.toVar();
        juce::String jsonString = juce::JSON::toString(jsonVar, true);
        
        return file.replaceWithText(jsonString);
    }
    
    /** Load from JSON file */
    static std::unique_ptr<Preset> loadFromJSON(const juce::File& file)
    {
        if (!file.existsAsFile())
            return nullptr;
        
        juce::String jsonString = file.loadFileAsString();
        auto jsonVar = juce::JSON::parse(jsonString);
        
        if (jsonVar.isVoid())
            return nullptr;
        
        auto rootTree = juce::ValueTree::fromVar(jsonVar);
        return createFromTree(rootTree);
    }
    
    /** Get metadata */
    PresetMetadata& getMetadata() { return metadata; }
    const PresetMetadata& getMetadata() const { return metadata; }
    
    /** Get state tree */
    const juce::ValueTree& getState() const { return state; }
    
private:
    PresetMetadata metadata;
    juce::ValueTree state;
    
    juce::ValueTree createFullTree() const
    {
        juce::ValueTree rootTree("Preset");
        rootTree.appendChild(metadata.toValueTree(), nullptr);
        rootTree.appendChild(state.createCopy(), nullptr);
        return rootTree;
    }
    
    static std::unique_ptr<Preset> createFromTree(const juce::ValueTree& rootTree)
    {
        if (!rootTree.hasType("Preset"))
            return nullptr;
        
        auto preset = std::make_unique<Preset>();
        
        for (int i = 0; i < rootTree.getNumChildren(); ++i)
        {
            auto child = rootTree.getChild(i);
            if (child.hasType("Metadata"))
                preset->metadata = PresetMetadata::fromValueTree(child);
            else if (child.hasType("PluginState"))
                preset->state = child.createCopy();
        }
        
        return preset;
    }
};

//==============================================================================
/**
 * Preset Bank Manager
 * Manages collection of presets with browsing and categorization
 */
class PresetBankManager
{
public:
    PresetBankManager() = default;
    
    /** Add preset to bank */
    void addPreset(std::unique_ptr<Preset> preset)
    {
        if (preset != nullptr)
            presets.push_back(std::move(preset));
    }
    
    /** Get preset by index */
    Preset* getPreset(int index)
    {
        if (index >= 0 && index < presets.size())
            return presets[index].get();
        return nullptr;
    }
    
    /** Get number of presets */
    int getNumPresets() const { return static_cast<int>(presets.size()); }
    
    /** Find presets by category */
    std::vector<int> findPresetsByCategory(const juce::String& category) const
    {
        std::vector<int> indices;
        
        for (int i = 0; i < presets.size(); ++i)
        {
            if (presets[i]->getMetadata().category == category)
                indices.push_back(i);
        }
        
        return indices;
    }
    
    /** Find presets by tag */
    std::vector<int> findPresetsByTag(const juce::String& tag) const
    {
        std::vector<int> indices;
        
        for (int i = 0; i < presets.size(); ++i)
        {
            if (presets[i]->getMetadata().tags.contains(tag))
                indices.push_back(i);
        }
        
        return indices;
    }
    
    /** Search presets by name */
    std::vector<int> searchPresets(const juce::String& searchTerm) const
    {
        std::vector<int> indices;
        juce::String lowerSearch = searchTerm.toLowerCase();
        
        for (int i = 0; i < presets.size(); ++i)
        {
            juce::String name = presets[i]->getMetadata().name.toLowerCase();
            if (name.contains(lowerSearch))
                indices.push_back(i);
        }
        
        return indices;
    }
    
    /** Get all unique categories */
    juce::StringArray getAllCategories() const
    {
        juce::StringArray categories;
        
        for (const auto& preset : presets)
        {
            juce::String category = preset->getMetadata().category;
            if (!categories.contains(category))
                categories.add(category);
        }
        
        categories.sort(true);
        return categories;
    }
    
    /** Save entire bank to directory */
    bool saveBankToDirectory(const juce::File& directory, bool useJSON = false)
    {
        if (!directory.exists())
            directory.createDirectory();
        
        for (const auto& preset : presets)
        {
            juce::String filename = preset->getMetadata().name + (useJSON ? ".json" : ".xml");
            juce::File file = directory.getChildFile(filename);
            
            bool success = useJSON ? preset->saveToJSON(file) : preset->saveToXML(file);
            if (!success)
                return false;
        }
        
        return true;
    }
    
    /** Load entire bank from directory */
    bool loadBankFromDirectory(const juce::File& directory, bool useJSON = false)
    {
        if (!directory.exists())
            return false;
        
        presets.clear();
        
        juce::Array<juce::File> files;
        directory.findChildFiles(files, juce::File::findFiles, false, 
                                useJSON ? "*.json" : "*.xml");
        
        for (const auto& file : files)
        {
            auto preset = useJSON ? Preset::loadFromJSON(file) : Preset::loadFromXML(file);
            if (preset != nullptr)
                presets.push_back(std::move(preset));
        }
        
        return true;
    }
    
    /** Clear all presets */
    void clear()
    {
        presets.clear();
    }
    
private:
    std::vector<std::unique_ptr<Preset>> presets;
};

//==============================================================================
/**
 * Preset Browser with A/B Comparison
 * Provides UI-ready preset management with comparison feature
 */
class PresetBrowser
{
public:
    PresetBrowser(juce::AudioProcessor& proc) : processor(proc) {}
    
    /** Load preset by index */
    void loadPreset(int index)
    {
        if (auto* preset = presetBank.getPreset(index))
        {
            preset->restoreState(processor);
            currentPresetIndex = index;
        }
    }
    
    /** Save current state as new preset */
    void saveCurrentAsPreset(const juce::String& name, 
                            const juce::String& category = "User")
    {
        auto preset = std::make_unique<Preset>(name);
        preset->captureState(processor);
        preset->getMetadata().category = category;
        preset->getMetadata().author = juce::SystemStats::getFullUserName();
        
        presetBank.addPreset(std::move(preset));
        currentPresetIndex = presetBank.getNumPresets() - 1;
    }
    
    /** Store current state in slot A for comparison */
    void storeSlotA()
    {
        slotA = std::make_unique<Preset>("Slot A");
        slotA->captureState(processor);
    }
    
    /** Store current state in slot B for comparison */
    void storeSlotB()
    {
        slotB = std::make_unique<Preset>("Slot B");
        slotB->captureState(processor);
    }
    
    /** Switch to slot A */
    void recallSlotA()
    {
        if (slotA != nullptr)
            slotA->restoreState(processor);
    }
    
    /** Switch to slot B */
    void recallSlotB()
    {
        if (slotB != nullptr)
            slotB->restoreState(processor);
    }
    
    /** Navigate to next preset */
    void nextPreset()
    {
        if (currentPresetIndex < presetBank.getNumPresets() - 1)
            loadPreset(currentPresetIndex + 1);
    }
    
    /** Navigate to previous preset */
    void previousPreset()
    {
        if (currentPresetIndex > 0)
            loadPreset(currentPresetIndex - 1);
    }
    
    /** Get current preset index */
    int getCurrentPresetIndex() const { return currentPresetIndex; }
    
    /** Get preset bank */
    PresetBankManager& getPresetBank() { return presetBank; }
    
    /** Initialize default/factory presets */
    void initializeFactoryPresets()
    {
        // Example: Create some default presets
        auto preset1 = std::make_unique<Preset>("Init");
        preset1->captureState(processor);
        preset1->getMetadata().category = "Factory";
        preset1->getMetadata().author = "Built-in";
        presetBank.addPreset(std::move(preset1));
        
        // Add more factory presets as needed
    }
    
private:
    juce::AudioProcessor& processor;
    PresetBankManager presetBank;
    int currentPresetIndex = -1;
    
    // A/B comparison slots
    std::unique_ptr<Preset> slotA;
    std::unique_ptr<Preset> slotB;
};

//==============================================================================
/**
 * Complete VST Processor with Preset Management
 * Production-ready example with full preset integration
 */
class PresetEnabledVSTProcessor : public juce::AudioProcessor
{
public:
    PresetEnabledVSTProcessor()
        : AudioProcessor(BusesProperties()
                        .withInput("Input", juce::AudioChannelSet::stereo())
                        .withOutput("Output", juce::AudioChannelSet::stereo())),
          presetBrowser(*this)
    {
        // Add parameters
        addParameter(gainParam = new juce::AudioParameterFloat("gain", "Gain", 0.0f, 2.0f, 1.0f));
        addParameter(filterParam = new juce::AudioParameterFloat("filter", "Filter", 20.0f, 20000.0f, 1000.0f));
        
        // Initialize factory presets
        initializeFactoryPresets();
    }
    
    //==============================================================================
    void prepareToPlay(double sampleRate, int samplesPerBlock) override
    {
        juce::ignoreUnused(sampleRate, samplesPerBlock);
    }
    
    void releaseResources() override {}
    
    void processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages) override
    {
        juce::ignoreUnused(midiMessages);
        juce::ScopedNoDenormals noDenormals;
        
        // Simple gain processing
        float gain = gainParam->get();
        buffer.applyGain(gain);
    }
    
    //==============================================================================
    // Preset management interface
    
    void savePreset(const juce::String& name, const juce::File& file)
    {
        auto preset = std::make_unique<Preset>(name);
        preset->captureState(*this);
        preset->saveToJSON(file);
    }
    
    void loadPreset(const juce::File& file)
    {
        auto preset = Preset::loadFromJSON(file);
        if (preset != nullptr)
            preset->restoreState(*this);
    }
    
    PresetBrowser& getPresetBrowser() { return presetBrowser; }
    
    //==============================================================================
    const juce::String getName() const override { return "Preset VST"; }
    bool acceptsMidi() const override { return false; }
    bool producesMidi() const override { return false; }
    double getTailLengthSeconds() const override { return 0.0; }
    
    int getNumPrograms() override { return presetBrowser.getPresetBank().getNumPresets(); }
    
    int getCurrentProgram() override 
    { 
        return presetBrowser.getCurrentPresetIndex(); 
    }
    
    void setCurrentProgram(int index) override 
    { 
        presetBrowser.loadPreset(index); 
    }
    
    const juce::String getProgramName(int index) override 
    { 
        if (auto* preset = presetBrowser.getPresetBank().getPreset(index))
            return preset->getMetadata().name;
        return {};
    }
    
    void changeProgramName(int index, const juce::String& newName) override 
    { 
        if (auto* preset = presetBrowser.getPresetBank().getPreset(index))
            preset->getMetadata().name = newName;
    }
    
    //==============================================================================
    void getStateInformation(juce::MemoryBlock& destData) override
    {
        // Save current preset state
        juce::ValueTree state("PluginState");
        state.setProperty("gain", gainParam->get(), nullptr);
        state.setProperty("filter", filterParam->get(), nullptr);
        state.setProperty("currentPreset", presetBrowser.getCurrentPresetIndex(), nullptr);
        
        juce::MemoryOutputStream stream(destData, false);
        state.writeToStream(stream);
    }
    
    void setStateInformation(const void* data, int sizeInBytes) override
    {
        auto tree = juce::ValueTree::readFromData(data, static_cast<size_t>(sizeInBytes));
        
        if (tree.isValid())
        {
            gainParam->setValueNotifyingHost(tree.getProperty("gain", 1.0f));
            filterParam->setValueNotifyingHost(tree.getProperty("filter", 1000.0f));
            
            int presetIndex = tree.getProperty("currentPreset", -1);
            if (presetIndex >= 0)
                presetBrowser.loadPreset(presetIndex);
        }
    }
    
    juce::AudioProcessorEditor* createEditor() override { return nullptr; }
    bool hasEditor() const override { return false; }
    
private:
    juce::AudioParameterFloat* gainParam = nullptr;
    juce::AudioParameterFloat* filterParam = nullptr;
    
    PresetBrowser presetBrowser;
    
    void initializeFactoryPresets()
    {
        presetBrowser.initializeFactoryPresets();
    }
};
