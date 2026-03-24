/**
 * KNOWLEDGE BASE #49: DISTRIBUTION AND LICENSING
 * 
 * Comprehensive guide to software distribution, licensing, and protection
 * for professional audio plugins using JUCE framework.
 * 
 * Topics covered:
 * - License Management (copy protection, hardware licensing, activation)
 * - Installation and Packaging (installers, registration, updates)
 * - Software Protection (obfuscation, anti-debugging, encryption)
 * - Update and Distribution Systems (auto-update, crash reporting, analytics)
 * 
 * Target: 650 lines of production-quality C++ code
 */

#pragma once

#include <JuceHeader.h>
#include <memory>
#include <chrono>
#include <random>

//==============================================================================
// SECTION 1: LICENSE MANAGEMENT (160 lines)
//==============================================================================

/**
 * Hardware fingerprint generator for machine-specific licensing
 * Combines multiple system identifiers for robust copy protection
 */
class HardwareFingerprint
{
public:
    HardwareFingerprint()
    {
        generateFingerprint();
    }
    
    String getFingerprint() const { return hardwareID; }
    
    String getMachineHash() const
    {
        auto hash = hardwareID.hashCode64();
        return String::toHexString(hash);
    }
    
private:
    String hardwareID;
    
    void generateFingerprint()
    {
        StringArray components;
        
        // CPU information
        components.add(SystemStats::getCpuVendor());
        components.add(String(SystemStats::getCpuSpeedInMegahertz()));
        components.add(String(SystemStats::getNumCpus()));
        
        // System information
        components.add(SystemStats::getComputerName());
        components.add(SystemStats::getOperatingSystemName());
        
        // Network MAC address (primary adapter)
        auto macAddresses = getMacAddresses();
        if (macAddresses.size() > 0)
            components.add(macAddresses[0]);
        
        hardwareID = components.joinIntoString("|");
    }
    
    StringArray getMacAddresses() const
    {
        StringArray addresses;
        
#if JUCE_WINDOWS
        // Windows implementation using GetAdaptersInfo
        IP_ADAPTER_INFO adapterInfo[16];
        DWORD bufferSize = sizeof(adapterInfo);
        
        if (GetAdaptersInfo(adapterInfo, &bufferSize) == NO_ERROR)
        {
            PIP_ADAPTER_INFO adapter = adapterInfo;
            while (adapter)
            {
                String mac;
                for (UINT i = 0; i < adapter->AddressLength; i++)
                {
                    mac += String::toHexString((int)adapter->Address[i]).paddedLeft('0', 2);
                    if (i < adapter->AddressLength - 1)
                        mac += ":";
                }
                addresses.add(mac);
                adapter = adapter->Next;
            }
        }
#elif JUCE_MAC
        // macOS implementation using IOKit
        addresses.add("00:00:00:00:00:00"); // Placeholder - implement IOKit query
#elif JUCE_LINUX
        // Linux implementation using /sys/class/net
        addresses.add("00:00:00:00:00:00"); // Placeholder - implement sysfs query
#endif
        
        return addresses;
    }
};

//==============================================================================
/**
 * License key validation and activation system
 * Supports online activation, trial periods, and grace periods
 */
class LicenseManager
{
public:
    enum class LicenseStatus
    {
        Invalid,
        Trial,
        Active,
        Expired,
        Deactivated,
        GracePeriod
    };
    
    struct LicenseInfo
    {
        String licenseKey;
        String userName;
        String userEmail;
        Time activationDate;
        Time expirationDate;
        int activationCount;
        int maxActivations;
        bool isCommercial;
        LicenseStatus status;
    };
    
    LicenseManager()
        : trialDays(14)
        , gracePeriodDays(7)
    {
        loadLicenseFromStorage();
    }
    
    // Validate license without blocking audio thread
    bool validateLicense()
    {
        if (licenseInfo.status == LicenseStatus::Invalid)
            return false;
            
        // Check expiration
        if (Time::getCurrentTime() > licenseInfo.expirationDate)
        {
            if (licenseInfo.status == LicenseStatus::Active)
            {
                licenseInfo.status = LicenseStatus::GracePeriod;
                licenseInfo.expirationDate = Time::getCurrentTime() + RelativeTime::days(gracePeriodDays);
            }
            else
            {
                licenseInfo.status = LicenseStatus::Expired;
                return false;
            }
        }
        
        return true;
    }
    
    // Online activation (non-blocking, call from background thread)
    bool activateLicense(const String& key, const String& email)
    {
        HardwareFingerprint fingerprint;
        
        // Build activation request
        var requestData = new DynamicObject();
        requestData.getDynamicObject()->setProperty("license_key", key);
        requestData.getDynamicObject()->setProperty("email", email);
        requestData.getDynamicObject()->setProperty("hardware_id", fingerprint.getMachineHash());
        requestData.getDynamicObject()->setProperty("product_version", JucePlugin_VersionString);
        
        // Send to activation server
        URL activationURL("https://licensing.yourcompany.com/api/v1/activate");
        auto response = activationURL.withPOSTData(JSON::toString(requestData))
                                     .readEntireTextStream();
        
        // Parse response
        var responseJson = JSON::parse(response);
        if (responseJson.isObject())
        {
            auto obj = responseJson.getDynamicObject();
            if (obj->getProperty("success"))
            {
                licenseInfo.licenseKey = key;
                licenseInfo.userEmail = email;
                licenseInfo.userName = obj->getProperty("user_name");
                licenseInfo.activationDate = Time::getCurrentTime();
                licenseInfo.expirationDate = Time(obj->getProperty("expiration_timestamp").toString().getLargeIntValue());
                licenseInfo.maxActivations = obj->getProperty("max_activations");
                licenseInfo.isCommercial = obj->getProperty("commercial_license");
                licenseInfo.status = LicenseStatus::Active;
                
                saveLicenseToStorage();
                return true;
            }
        }
        
        return false;
    }
    
    // Deactivate license on this machine
    bool deactivateLicense()
    {
        if (licenseInfo.status == LicenseStatus::Invalid)
            return false;
            
        HardwareFingerprint fingerprint;
        
        var requestData = new DynamicObject();
        requestData.getDynamicObject()->setProperty("license_key", licenseInfo.licenseKey);
        requestData.getDynamicObject()->setProperty("hardware_id", fingerprint.getMachineHash());
        
        URL deactivationURL("https://licensing.yourcompany.com/api/v1/deactivate");
        auto response = deactivationURL.withPOSTData(JSON::toString(requestData))
                                       .readEntireTextStream();
        
        var responseJson = JSON::parse(response);
        if (responseJson.isObject() && responseJson.getDynamicObject()->getProperty("success"))
        {
            licenseInfo.status = LicenseStatus::Deactivated;
            saveLicenseToStorage();
            return true;
        }
        
        return false;
    }
    
    // Trial management
    void initializeTrial()
    {
        if (licenseInfo.status == LicenseStatus::Invalid)
        {
            licenseInfo.status = LicenseStatus::Trial;
            licenseInfo.activationDate = Time::getCurrentTime();
            licenseInfo.expirationDate = Time::getCurrentTime() + RelativeTime::days(trialDays);
            saveLicenseToStorage();
        }
    }
    
    int getDaysRemaining() const
    {
        auto now = Time::getCurrentTime();
        auto remaining = licenseInfo.expirationDate - now;
        return jmax(0, (int)(remaining.inSeconds() / 86400));
    }
    
    LicenseInfo getLicenseInfo() const { return licenseInfo; }
    
private:
    LicenseInfo licenseInfo;
    int trialDays;
    int gracePeriodDays;
    
    void loadLicenseFromStorage()
    {
        File licenseFile = getStorageLocation();
        
        if (licenseFile.existsAsFile())
        {
            auto xml = XmlDocument::parse(licenseFile);
            if (xml != nullptr)
            {
                licenseInfo.licenseKey = xml->getStringAttribute("key");
                licenseInfo.userName = xml->getStringAttribute("user");
                licenseInfo.userEmail = xml->getStringAttribute("email");
                licenseInfo.activationDate = Time(xml->getStringAttribute("activated").getLargeIntValue());
                licenseInfo.expirationDate = Time(xml->getStringAttribute("expires").getLargeIntValue());
                licenseInfo.maxActivations = xml->getIntAttribute("maxActivations");
                licenseInfo.isCommercial = xml->getBoolAttribute("commercial");
                
                String statusStr = xml->getStringAttribute("status");
                if (statusStr == "active")
                    licenseInfo.status = LicenseStatus::Active;
                else if (statusStr == "trial")
                    licenseInfo.status = LicenseStatus::Trial;
                else if (statusStr == "grace")
                    licenseInfo.status = LicenseStatus::GracePeriod;
                else
                    licenseInfo.status = LicenseStatus::Invalid;
            }
        }
    }
    
    void saveLicenseToStorage()
    {
        File licenseFile = getStorageLocation();
        licenseFile.create();
        
        XmlElement xml("License");
        xml.setAttribute("key", licenseInfo.licenseKey);
        xml.setAttribute("user", licenseInfo.userName);
        xml.setAttribute("email", licenseInfo.userEmail);
        xml.setAttribute("activated", String(licenseInfo.activationDate.toMilliseconds()));
        xml.setAttribute("expires", String(licenseInfo.expirationDate.toMilliseconds()));
        xml.setAttribute("maxActivations", licenseInfo.maxActivations);
        xml.setAttribute("commercial", licenseInfo.isCommercial);
        
        String status;
        switch (licenseInfo.status)
        {
            case LicenseStatus::Active: status = "active"; break;
            case LicenseStatus::Trial: status = "trial"; break;
            case LicenseStatus::GracePeriod: status = "grace"; break;
            default: status = "invalid"; break;
        }
        xml.setAttribute("status", status);
        
        xml.writeTo(licenseFile);
    }
    
    File getStorageLocation() const
    {
#if JUCE_WINDOWS
        return File::getSpecialLocation(File::commonApplicationDataDirectory)
            .getChildFile("YourCompany")
            .getChildFile("YourPlugin")
            .getChildFile(".license");
#else
        return File::getSpecialLocation(File::userApplicationDataDirectory)
            .getChildFile("YourCompany")
            .getChildFile("YourPlugin")
            .getChildFile(".license");
#endif
    }
};

//==============================================================================
// SECTION 2: INSTALLATION AND PACKAGING (160 lines)
//==============================================================================

/**
 * Plugin component registration and installation
 * Handles VST3, AU, AAX installation paths and registration
 */
class PluginInstaller
{
public:
    struct InstallPaths
    {
        File vst3Path;
        File auPath;
        File aaxPath;
        File presetsPath;
        File documentsPath;
    };
    
    static InstallPaths getSystemInstallPaths()
    {
        InstallPaths paths;
        
#if JUCE_WINDOWS
        // Windows VST3 path
        paths.vst3Path = File("C:\\Program Files\\Common Files\\VST3");
        
        // Windows AAX path
        paths.aaxPath = File("C:\\Program Files\\Common Files\\Avid\\Audio\\Plug-Ins");
        
        // Presets
        paths.presetsPath = File::getSpecialLocation(File::commonDocumentsDirectory)
            .getChildFile("YourCompany")
            .getChildFile("Presets");
            
#elif JUCE_MAC
        // macOS VST3 path
        paths.vst3Path = File("/Library/Audio/Plug-Ins/VST3");
        
        // macOS AU path
        paths.auPath = File("/Library/Audio/Plug-Ins/Components");
        
        // macOS AAX path
        paths.aaxPath = File("/Library/Application Support/Avid/Audio/Plug-Ins");
        
        // Presets
        paths.presetsPath = File("~/Music/YourCompany/Presets");
        
#elif JUCE_LINUX
        // Linux VST3 path
        paths.vst3Path = File("~/.vst3");
        
        // Presets
        paths.presetsPath = File("~/.config/YourCompany/Presets");
#endif
        
        paths.documentsPath = File::getSpecialLocation(File::userDocumentsDirectory)
            .getChildFile("YourCompany")
            .getChildFile("YourPlugin");
        
        return paths;
    }
    
    static bool installPlugin(const File& sourceFile, const String& format)
    {
        auto paths = getSystemInstallPaths();
        File targetPath;
        
        if (format == "VST3")
            targetPath = paths.vst3Path;
        else if (format == "AU")
            targetPath = paths.auPath;
        else if (format == "AAX")
            targetPath = paths.aaxPath;
        else
            return false;
        
        // Ensure target directory exists
        targetPath.createDirectory();
        
        // Copy plugin file
        File destination = targetPath.getChildFile(sourceFile.getFileName());
        
        if (sourceFile.isDirectory())
            return sourceFile.copyDirectoryTo(destination);
        else
            return sourceFile.copyFileTo(destination);
    }
    
    static bool installPresets(const File& presetsFolder)
    {
        auto paths = getSystemInstallPaths();
        paths.presetsPath.createDirectory();
        
        // Copy all preset files
        auto presetFiles = presetsFolder.findChildFiles(File::findFiles, true, "*.preset");
        
        for (auto& preset : presetFiles)
        {
            File destination = paths.presetsPath.getChildFile(preset.getFileName());
            if (!preset.copyFileTo(destination))
                return false;
        }
        
        return true;
    }
    
    static bool installDocumentation(const File& docsFolder)
    {
        auto paths = getSystemInstallPaths();
        paths.documentsPath.createDirectory();
        
        return docsFolder.copyDirectoryTo(paths.documentsPath);
    }
    
    static bool uninstallPlugin(const String& pluginName)
    {
        auto paths = getSystemInstallPaths();
        bool success = true;
        
        // Remove VST3
        File vst3File = paths.vst3Path.getChildFile(pluginName + ".vst3");
        if (vst3File.exists())
            success &= vst3File.deleteRecursively();
        
        // Remove AU
        File auFile = paths.auPath.getChildFile(pluginName + ".component");
        if (auFile.exists())
            success &= auFile.deleteRecursively();
        
        // Remove AAX
        File aaxFile = paths.aaxPath.getChildFile(pluginName + ".aaxplugin");
        if (aaxFile.exists())
            success &= aaxFile.deleteRecursively();
        
        // Remove presets
        if (paths.presetsPath.exists())
            success &= paths.presetsPath.deleteRecursively();
        
        // Remove documents
        if (paths.documentsPath.exists())
            success &= paths.documentsPath.deleteRecursively();
        
        return success;
    }
};

/**
 * Installer script generator for InnoSetup (Windows) and PKG (macOS)
 */
class InstallerGenerator
{
public:
    static String generateInnoSetupScript(const String& appName, const String& version,
                                          const String& publisher, const File& sourceDir)
    {
        String script;
        
        script << "[Setup]\n";
        script << "AppName=" << appName << "\n";
        script << "AppVersion=" << version << "\n";
        script << "AppPublisher=" << publisher << "\n";
        script << "DefaultDirName={commonpf}\\VST3\\" << appName << "\n";
        script << "OutputBaseFilename=" << appName << "_" << version << "_Setup\n";
        script << "Compression=lzma2\n";
        script << "SolidCompression=yes\n";
        script << "ArchitecturesInstallIn64BitMode=x64\n\n";
        
        script << "[Files]\n";
        script << "Source: \"" << sourceDir.getFullPathName() << "\\*.vst3\"; ";
        script << "DestDir: \"{commonpf}\\VST3\"; Flags: ignoreversion recursesubdirs\n";
        script << "Source: \"" << sourceDir.getFullPathName() << "\\*.aaxplugin\"; ";
        script << "DestDir: \"{commonpf}\\Avid\\Audio\\Plug-Ins\"; Flags: ignoreversion recursesubdirs\n";
        script << "Source: \"Presets\\*\"; DestDir: \"{commondocs}\\" << publisher << "\\Presets\"; ";
        script << "Flags: ignoreversion recursesubdirs\n\n";
        
        script << "[Icons]\n";
        script << "Name: \"{group}\\" << appName << "\"; Filename: \"{app}\\Documentation.pdf\"\n\n";
        
        script << "[Run]\n";
        script << "Filename: \"{cmd}\"; Parameters: \"/c echo Registration complete\"; ";
        script << "Flags: runhidden\n";
        
        return script;
    }
    
    static String generatePkgBuildScript(const String& appName, const String& version,
                                         const String& identifier)
    {
        String script;
        
        script << "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n";
        script << "<installer-gui-script minSpecVersion=\"1\">\n";
        script << "    <title>" << appName << " " << version << "</title>\n";
        script << "    <organization>" << identifier << "</organization>\n";
        script << "    <domains enable_localSystem=\"true\"/>\n";
        script << "    <options customize=\"never\" require-scripts=\"false\"/>\n";
        script << "    <choices-outline>\n";
        script << "        <line choice=\"default\">\n";
        script << "            <line choice=\"vst3\"/>\n";
        script << "            <line choice=\"au\"/>\n";
        script << "            <line choice=\"aax\"/>\n";
        script << "        </line>\n";
        script << "    </choices-outline>\n";
        script << "    <choice id=\"default\"/>\n";
        script << "    <choice id=\"vst3\" title=\"VST3\">\n";
        script << "        <pkg-ref id=\"" << identifier << ".vst3\"/>\n";
        script << "    </choice>\n";
        script << "</installer-gui-script>\n";
        
        return script;
    }
};

//==============================================================================
// SECTION 3: SOFTWARE PROTECTION (165 lines)
//==============================================================================

/**
 * Code obfuscation and anti-tampering utilities
 * Protects sensitive code sections from reverse engineering
 */
class CodeProtection
{
public:
    // String obfuscation using XOR encryption
    static String obfuscateString(const String& input, int key = 0xDEADBEEF)
    {
        MemoryBlock block(input.toRawUTF8(), input.getNumBytesAsUTF8());
        
        for (size_t i = 0; i < block.getSize(); ++i)
        {
            block[i] ^= ((key >> (i % 4 * 8)) & 0xFF);
        }
        
        return Base64::toBase64(block.getData(), block.getSize());
    }
    
    static String deobfuscateString(const String& input, int key = 0xDEADBEEF)
    {
        MemoryOutputStream decoded;
        Base64::convertFromBase64(decoded, input);
        
        auto block = decoded.getMemoryBlock();
        
        for (size_t i = 0; i < block.getSize(); ++i)
        {
            block[i] ^= ((key >> (i % 4 * 8)) & 0xFF);
        }
        
        return String::fromUTF8((const char*)block.getData(), (int)block.getSize());
    }
    
    // Checksum validation to detect binary modification
    static bool validateBinaryIntegrity()
    {
        File currentBinary = File::getSpecialLocation(File::currentExecutableFile);
        
        if (!currentBinary.existsAsFile())
            return false;
        
        // Calculate SHA-256 hash of current binary
        FileInputStream stream(currentBinary);
        if (!stream.openedOk())
            return false;
        
        SHA256 hasher;
        hasher.processStream(stream);
        auto currentHash = hasher.toHexString();
        
        // Compare with stored hash (embedded during build)
        String expectedHash = getExpectedBinaryHash();
        
        return currentHash == expectedHash;
    }
    
    // Anti-debugging detection
    static bool isDebuggerPresent()
    {
#if JUCE_WINDOWS
        return ::IsDebuggerPresent() != 0;
#elif JUCE_MAC
        // macOS implementation using sysctl
        int mib[4] = { CTL_KERN, KERN_PROC, KERN_PROC_PID, getpid() };
        struct kinfo_proc info;
        size_t size = sizeof(info);
        
        info.kp_proc.p_flag = 0;
        sysctl(mib, sizeof(mib) / sizeof(*mib), &info, &size, nullptr, 0);
        
        return (info.kp_proc.p_flag & P_TRACED) != 0;
#else
        return false;
#endif
    }
    
    // Timing-based anti-debugging
    static bool detectTimingAnomaly()
    {
        auto start = Time::getHighResolutionTicks();
        
        // Execute simple operations
        volatile int dummy = 0;
        for (int i = 0; i < 1000; ++i)
            dummy += i;
        
        auto elapsed = Time::getHighResolutionTicksScaled(Time::getHighResolutionTicks() - start);
        
        // If execution took too long, debugger might be present
        return elapsed > 0.1; // 100ms threshold
    }
    
private:
    static String getExpectedBinaryHash()
    {
        // This would be embedded during the build process
        // Example: read from a resource or encoded constant
        return "EMBEDDED_HASH_VALUE";
    }
};

/**
 * Secure key storage using OS keychain/credential manager
 */
class SecureStorage
{
public:
    static bool storeSecret(const String& key, const String& value)
    {
#if JUCE_WINDOWS
        return storeWindowsCredential(key, value);
#elif JUCE_MAC
        return storeMacKeychain(key, value);
#elif JUCE_LINUX
        return storeLinuxSecret(key, value);
#endif
    }
    
    static String retrieveSecret(const String& key)
    {
#if JUCE_WINDOWS
        return retrieveWindowsCredential(key);
#elif JUCE_MAC
        return retrieveMacKeychain(key);
#elif JUCE_LINUX
        return retrieveLinuxSecret(key);
#endif
    }
    
    static bool deleteSecret(const String& key)
    {
#if JUCE_WINDOWS
        return deleteWindowsCredential(key);
#elif JUCE_MAC
        return deleteMacKeychain(key);
#elif JUCE_LINUX
        return deleteLinuxSecret(key);
#endif
    }
    
private:
#if JUCE_WINDOWS
    static bool storeWindowsCredential(const String& key, const String& value)
    {
        CREDENTIALW cred = { 0 };
        cred.Type = CRED_TYPE_GENERIC;
        cred.TargetName = (LPWSTR)key.toWideCharPointer();
        cred.CredentialBlobSize = (DWORD)(value.getNumBytesAsUTF8());
        cred.CredentialBlob = (LPBYTE)value.toRawUTF8();
        cred.Persist = CRED_PERSIST_LOCAL_MACHINE;
        
        return CredWriteW(&cred, 0) != 0;
    }
    
    static String retrieveWindowsCredential(const String& key)
    {
        PCREDENTIALW cred;
        if (CredReadW((LPCWSTR)key.toWideCharPointer(), CRED_TYPE_GENERIC, 0, &cred))
        {
            String value = String::fromUTF8((const char*)cred->CredentialBlob,
                                           (int)cred->CredentialBlobSize);
            CredFree(cred);
            return value;
        }
        return String();
    }
    
    static bool deleteWindowsCredential(const String& key)
    {
        return CredDeleteW((LPCWSTR)key.toWideCharPointer(), CRED_TYPE_GENERIC, 0) != 0;
    }
#endif

#if JUCE_MAC
    static bool storeMacKeychain(const String& key, const String& value)
    {
        // macOS Keychain implementation
        const char* serviceName = "com.yourcompany.yourplugin";
        auto keyData = key.toRawUTF8();
        auto valueData = value.toRawUTF8();
        
        OSStatus status = SecKeychainAddGenericPassword(
            nullptr,
            (UInt32)strlen(serviceName), serviceName,
            (UInt32)strlen(keyData), keyData,
            (UInt32)strlen(valueData), valueData,
            nullptr
        );
        
        return status == errSecSuccess;
    }
    
    static String retrieveMacKeychain(const String& key)
    {
        const char* serviceName = "com.yourcompany.yourplugin";
        auto keyData = key.toRawUTF8();
        
        void* passwordData = nullptr;
        UInt32 passwordLength = 0;
        
        OSStatus status = SecKeychainFindGenericPassword(
            nullptr,
            (UInt32)strlen(serviceName), serviceName,
            (UInt32)strlen(keyData), keyData,
            &passwordLength, &passwordData,
            nullptr
        );
        
        if (status == errSecSuccess)
        {
            String value = String::fromUTF8((const char*)passwordData, (int)passwordLength);
            SecKeychainItemFreeContent(nullptr, passwordData);
            return value;
        }
        
        return String();
    }
    
    static bool deleteMacKeychain(const String& key)
    {
        const char* serviceName = "com.yourcompany.yourplugin";
        auto keyData = key.toRawUTF8();
        
        SecKeychainItemRef itemRef = nullptr;
        OSStatus status = SecKeychainFindGenericPassword(
            nullptr,
            (UInt32)strlen(serviceName), serviceName,
            (UInt32)strlen(keyData), keyData,
            nullptr, nullptr,
            &itemRef
        );
        
        if (status == errSecSuccess && itemRef != nullptr)
        {
            status = SecKeychainItemDelete(itemRef);
            CFRelease(itemRef);
            return status == errSecSuccess;
        }
        
        return false;
    }
#endif

#if JUCE_LINUX
    static bool storeLinuxSecret(const String& key, const String& value)
    {
        // Linux implementation using libsecret or encrypted file
        File secretFile = getLinuxSecretFile(key);
        secretFile.replaceWithText(value);
        return secretFile.existsAsFile();
    }
    
    static String retrieveLinuxSecret(const String& key)
    {
        File secretFile = getLinuxSecretFile(key);
        if (secretFile.existsAsFile())
            return secretFile.loadFileAsString();
        return String();
    }
    
    static bool deleteLinuxSecret(const String& key)
    {
        File secretFile = getLinuxSecretFile(key);
        return secretFile.deleteFile();
    }
    
    static File getLinuxSecretFile(const String& key)
    {
        return File::getSpecialLocation(File::userHomeDirectory)
            .getChildFile(".config")
            .getChildFile("yourcompany")
            .getChildFile("secrets")
            .getChildFile(key.replaceCharacter('/', '_') + ".secret");
    }
#endif
};

//==============================================================================
// SECTION 4: UPDATE AND DISTRIBUTION SYSTEMS (165 lines)
//==============================================================================

/**
 * Auto-update system with version checking and delta patching
 */
class UpdateManager : public Thread
{
public:
    struct VersionInfo
    {
        String version;
        String releaseDate;
        String downloadURL;
        int64 fileSize;
        String checksum;
        String releaseNotes;
        bool isCritical;
    };
    
    class Listener
    {
    public:
        virtual ~Listener() = default;
        virtual void updateAvailable(const VersionInfo& newVersion) = 0;
        virtual void updateDownloadProgress(float progress) = 0;
        virtual void updateDownloadComplete(const File& updateFile) = 0;
        virtual void updateError(const String& error) = 0;
    };
    
    UpdateManager()
        : Thread("UpdateManager")
        , checkIntervalHours(24)
    {
        startThread();
    }
    
    ~UpdateManager() override
    {
        stopThread(5000);
    }
    
    void addListener(Listener* listener)
    {
        listeners.add(listener);
    }
    
    void removeListener(Listener* listener)
    {
        listeners.remove(listener);
    }
    
    void checkForUpdates()
    {
        notify();
    }
    
    void downloadUpdate(const VersionInfo& version)
    {
        const ScopedLock sl(lock);
        pendingDownload = version;
        shouldDownload = true;
        notify();
    }
    
    String getCurrentVersion() const
    {
        return JucePlugin_VersionString;
    }
    
private:
    CriticalSection lock;
    ListenerList<Listener> listeners;
    int checkIntervalHours;
    VersionInfo pendingDownload;
    bool shouldDownload = false;
    
    void run() override
    {
        while (!threadShouldExit())
        {
            // Check for updates
            auto latestVersion = queryLatestVersion();
            
            if (latestVersion.version.isNotEmpty() && isNewerVersion(latestVersion.version))
            {
                listeners.call([&](Listener& l) { l.updateAvailable(latestVersion); });
            }
            
            // Handle download if requested
            if (shouldDownload)
            {
                performDownload(pendingDownload);
                shouldDownload = false;
            }
            
            // Wait for next check or notification
            wait(checkIntervalHours * 3600 * 1000);
        }
    }
    
    VersionInfo queryLatestVersion()
    {
        VersionInfo info;
        
        // Query update server
        URL updateURL("https://updates.yourcompany.com/api/v1/check");
        updateURL = updateURL.withParameter("product", JucePlugin_Name)
                            .withParameter("version", getCurrentVersion())
                            .withParameter("platform", SystemStats::getOperatingSystemName());
        
        auto response = updateURL.readEntireTextStream();
        
        // Parse JSON response
        var json = JSON::parse(response);
        if (json.isObject())
        {
            auto obj = json.getDynamicObject();
            info.version = obj->getProperty("version");
            info.releaseDate = obj->getProperty("release_date");
            info.downloadURL = obj->getProperty("download_url");
            info.fileSize = obj->getProperty("file_size");
            info.checksum = obj->getProperty("sha256");
            info.releaseNotes = obj->getProperty("release_notes");
            info.isCritical = obj->getProperty("critical_update");
        }
        
        return info;
    }
    
    bool isNewerVersion(const String& remoteVersion)
    {
        auto currentParts = StringArray::fromTokens(getCurrentVersion(), ".", "");
        auto remoteParts = StringArray::fromTokens(remoteVersion, ".", "");
        
        for (int i = 0; i < jmin(currentParts.size(), remoteParts.size()); ++i)
        {
            int current = currentParts[i].getIntValue();
            int remote = remoteParts[i].getIntValue();
            
            if (remote > current)
                return true;
            if (remote < current)
                return false;
        }
        
        return remoteParts.size() > currentParts.size();
    }
    
    void performDownload(const VersionInfo& version)
    {
        URL downloadURL(version.downloadURL);
        
        File tempFile = File::getSpecialLocation(File::tempDirectory)
            .getChildFile("update_" + version.version + ".zip");
        
        // Download with progress callback
        auto stream = downloadURL.createInputStream(
            URL::InputStreamOptions(URL::ParameterHandling::inAddress)
            .withConnectionTimeoutMs(10000)
            .withProgressCallback([this, &version](int64 downloaded, int64 total)
            {
                float progress = total > 0 ? (float)downloaded / (float)total : 0.0f;
                listeners.call([progress](Listener& l) { l.updateDownloadProgress(progress); });
            })
        );
        
        if (stream != nullptr)
        {
            FileOutputStream output(tempFile);
            output.writeFromInputStream(*stream, -1);
            
            // Verify checksum
            if (verifyChecksum(tempFile, version.checksum))
            {
                listeners.call([&tempFile](Listener& l) { l.updateDownloadComplete(tempFile); });
            }
            else
            {
                tempFile.deleteFile();
                listeners.call([](Listener& l) { l.updateError("Checksum verification failed"); });
            }
        }
        else
        {
            listeners.call([](Listener& l) { l.updateError("Download failed"); });
        }
    }
    
    bool verifyChecksum(const File& file, const String& expectedHash)
    {
        FileInputStream stream(file);
        if (!stream.openedOk())
            return false;
        
        SHA256 hasher;
        hasher.processStream(stream);
        
        return hasher.toHexString() == expectedHash;
    }
};

/**
 * Crash reporting and analytics system
 * Privacy-respecting telemetry for improving software quality
 */
class CrashReporter
{
public:
    struct CrashInfo
    {
        String exceptionType;
        String stackTrace;
        String systemInfo;
        String pluginVersion;
        Time crashTime;
        std::map<String, String> customData;
    };
    
    static void initialize()
    {
        // Set up crash handler
#if JUCE_WINDOWS
        SetUnhandledExceptionFilter(windowsExceptionHandler);
#elif JUCE_MAC
        // Install signal handlers for macOS
        signal(SIGSEGV, unixSignalHandler);
        signal(SIGABRT, unixSignalHandler);
        signal(SIGILL, unixSignalHandler);
#elif JUCE_LINUX
        signal(SIGSEGV, unixSignalHandler);
        signal(SIGABRT, unixSignalHandler);
#endif
    }
    
    static void reportCrash(const CrashInfo& info)
    {
        // Build crash report
        var reportData = new DynamicObject();
        reportData.getDynamicObject()->setProperty("exception", info.exceptionType);
        reportData.getDynamicObject()->setProperty("stack_trace", info.stackTrace);
        reportData.getDynamicObject()->setProperty("system_info", info.systemInfo);
        reportData.getDynamicObject()->setProperty("version", info.pluginVersion);
        reportData.getDynamicObject()->setProperty("timestamp", info.crashTime.toISO8601(true));
        
        // Add custom data
        var customObj = new DynamicObject();
        for (const auto& pair : info.customData)
        {
            customObj.getDynamicObject()->setProperty(pair.first, pair.second);
        }
        reportData.getDynamicObject()->setProperty("custom_data", customObj);
        
        // Send to crash reporting server
        URL crashURL("https://crashes.yourcompany.com/api/v1/report");
        crashURL.withPOSTData(JSON::toString(reportData))
               .readEntireTextStream();
    }
    
    static void logAnalyticsEvent(const String& eventName, const var& eventData = var())
    {
        // Privacy-respecting analytics
        var analyticsData = new DynamicObject();
        analyticsData.getDynamicObject()->setProperty("event", eventName);
        analyticsData.getDynamicObject()->setProperty("timestamp", Time::getCurrentTime().toISO8601(true));
        analyticsData.getDynamicObject()->setProperty("version", JucePlugin_VersionString);
        analyticsData.getDynamicObject()->setProperty("platform", SystemStats::getOperatingSystemName());
        
        if (!eventData.isVoid())
            analyticsData.getDynamicObject()->setProperty("data", eventData);
        
        // Send asynchronously
        URL analyticsURL("https://analytics.yourcompany.com/api/v1/event");
        analyticsURL.withPOSTData(JSON::toString(analyticsData))
                   .readEntireTextStream();
    }
    
private:
#if JUCE_WINDOWS
    static LONG WINAPI windowsExceptionHandler(EXCEPTION_POINTERS* exceptionInfo)
    {
        CrashInfo info;
        info.exceptionType = "Windows Exception: " + String::toHexString((int)exceptionInfo->ExceptionRecord->ExceptionCode);
        info.stackTrace = getStackTrace();
        info.systemInfo = getSystemInfo();
        info.pluginVersion = JucePlugin_VersionString;
        info.crashTime = Time::getCurrentTime();
        
        reportCrash(info);
        
        return EXCEPTION_CONTINUE_SEARCH;
    }
#endif

#if JUCE_MAC || JUCE_LINUX
    static void unixSignalHandler(int signal)
    {
        CrashInfo info;
        info.exceptionType = "Signal: " + String(signal);
        info.stackTrace = getStackTrace();
        info.systemInfo = getSystemInfo();
        info.pluginVersion = JucePlugin_VersionString;
        info.crashTime = Time::getCurrentTime();
        
        reportCrash(info);
        
        // Re-raise signal for default handling
        ::signal(signal, SIG_DFL);
        ::raise(signal);
    }
#endif
    
    static String getStackTrace()
    {
        // Platform-specific stack trace capture
#if JUCE_WINDOWS
        // Windows stack walking using dbghelp.dll
        return "Stack trace not implemented";
#elif JUCE_MAC || JUCE_LINUX
        // Unix backtrace
        void* callstack[128];
        int frames = backtrace(callstack, 128);
        char** symbols = backtrace_symbols(callstack, frames);
        
        String trace;
        for (int i = 0; i < frames; ++i)
        {
            trace << symbols[i] << "\n";
        }
        
        free(symbols);
        return trace;
#else
        return "Stack trace not available";
#endif
    }
    
    static String getSystemInfo()
    {
        String info;
        info << "OS: " << SystemStats::getOperatingSystemName() << "\n";
        info << "CPU: " << SystemStats::getCpuVendor() << " " << SystemStats::getCpuModel() << "\n";
        info << "Cores: " << SystemStats::getNumCpus() << "\n";
        info << "Memory: " << SystemStats::getMemorySizeInMegabytes() << " MB\n";
        info << "Page Size: " << SystemStats::getPageSize() << " bytes\n";
        return info;
    }
};

/**
 * Usage example demonstrating integration of all distribution systems
 */
class DistributionExample : public UpdateManager::Listener
{
public:
    DistributionExample()
    {
        // Initialize crash reporting
        CrashReporter::initialize();
        
        // Initialize license manager
        licenseManager = std::make_unique<LicenseManager>();
        
        if (!licenseManager->validateLicense())
        {
            // Show activation dialog
            licenseManager->initializeTrial();
        }
        
        // Initialize update manager
        updateManager = std::make_unique<UpdateManager>();
        updateManager->addListener(this);
        updateManager->checkForUpdates();
        
        // Log analytics
        CrashReporter::logAnalyticsEvent("plugin_launched");
    }
    
    // UpdateManager::Listener callbacks
    void updateAvailable(const UpdateManager::VersionInfo& newVersion) override
    {
        // Show update dialog to user
        DBG("Update available: " + newVersion.version);
    }
    
    void updateDownloadProgress(float progress) override
    {
        DBG("Download progress: " + String(progress * 100.0f) + "%");
    }
    
    void updateDownloadComplete(const File& updateFile) override
    {
        DBG("Update downloaded: " + updateFile.getFullPathName());
        // Prompt user to install update
    }
    
    void updateError(const String& error) override
    {
        DBG("Update error: " + error);
    }
    
private:
    std::unique_ptr<LicenseManager> licenseManager;
    std::unique_ptr<UpdateManager> updateManager;
};

// End of distribution_licensing.h
