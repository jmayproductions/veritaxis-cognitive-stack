#pragma once

#include <vector>
#include <array>
#include <cmath>
#include <complex>
#include <memory>
#include <algorithm>

//==============================================================================
// SPATIAL AUDIO AND 3D AUDIO PROCESSING - COMPLETE IMPLEMENTATION
// Covers: Surround Sound, Ambisonics, Binaural, and Spatial Effects
//==============================================================================

//==============================================================================
// 1. SURROUND SOUND PROCESSING (~160 lines)
//==============================================================================

// 5.1/7.1 Channel Layout Definitions
enum class SurroundFormat
{
    Stereo,
    Surround_5_1,    // L, R, C, LFE, Ls, Rs
    Surround_7_1,    // L, R, C, LFE, Ls, Rs, Lb, Rb
    Surround_7_1_4   // 7.1 + 4 height channels
};

// Channel indices for different formats
namespace ChannelIndex
{
    // 5.1 Channels
    constexpr int Left = 0;
    constexpr int Right = 1;
    constexpr int Center = 2;
    constexpr int LFE = 3;
    constexpr int LeftSurround = 4;
    constexpr int RightSurround = 5;
    
    // Additional 7.1 Channels
    constexpr int LeftBack = 6;
    constexpr int RightBack = 7;
    
    // Height channels (7.1.4)
    constexpr int TopFrontLeft = 8;
    constexpr int TopFrontRight = 9;
    constexpr int TopBackLeft = 10;
    constexpr int TopBackRight = 11;
}

class SurroundSoundProcessor
{
public:
    SurroundSoundProcessor(SurroundFormat format = SurroundFormat::Surround_5_1)
        : format(format)
        , sampleRate(44100.0)
    {
        channelCount = getChannelCount(format);
        initializeBassManagement();
    }
    
    void setSampleRate(double rate)
    {
        sampleRate = rate;
        initializeBassManagement();
    }
    
    // Bass Management - Route low frequencies to LFE
    void processBassManagement(std::vector<std::vector<float>>& channels, int numSamples)
    {
        if (format == SurroundFormat::Stereo) return;
        
        int lfeChannel = ChannelIndex::LFE;
        
        // Process each main channel
        for (int ch = 0; ch < channelCount; ++ch)
        {
            if (ch == lfeChannel) continue; // Skip LFE itself
            
            for (int i = 0; i < numSamples; ++i)
            {
                // Apply lowpass to extract bass
                float input = channels[ch][i];
                float lowpass = bassLowpass[ch].process(input);
                float highpass = input - lowpass;
                
                // Route bass to LFE, keep highs in original channel
                channels[ch][i] = highpass;
                channels[lfeChannel][i] += lowpass * 0.707f; // -3dB
            }
        }
    }
    
    // Downmix from surround to stereo
    void downmixToStereo(const std::vector<std::vector<float>>& surround,
                        std::vector<float>& left, std::vector<float>& right,
                        int numSamples)
    {
        // ITU-R BS.775 downmix coefficients
        const float centerGain = 0.707f;      // -3dB
        const float surroundGain = 0.707f;    // -3dB
        const float lfeGain = 0.5f;           // -6dB
        
        for (int i = 0; i < numSamples; ++i)
        {
            left[i] = surround[ChannelIndex::Left][i] +
                     centerGain * surround[ChannelIndex::Center][i] +
                     surroundGain * surround[ChannelIndex::LeftSurround][i] +
                     lfeGain * surround[ChannelIndex::LFE][i];
                     
            right[i] = surround[ChannelIndex::Right][i] +
                      centerGain * surround[ChannelIndex::Center][i] +
                      surroundGain * surround[ChannelIndex::RightSurround][i] +
                      lfeGain * surround[ChannelIndex::LFE][i];
        }
    }
    
    // Upmix stereo to 5.1
    void upmixStereoTo51(const std::vector<float>& left, const std::vector<float>& right,
                        std::vector<std::vector<float>>& surround, int numSamples)
    {
        // Allocate channels if needed
        if (surround.size() < 6)
            surround.resize(6, std::vector<float>(numSamples));
        
        for (int i = 0; i < numSamples; ++i)
        {
            float l = left[i];
            float r = right[i];
            float mono = (l + r) * 0.5f;
            float diff = (l - r) * 0.5f;
            
            // Front channels
            surround[ChannelIndex::Left][i] = l;
            surround[ChannelIndex::Right][i] = r;
            surround[ChannelIndex::Center][i] = mono * 0.707f;
            
            // Surround channels - decorrelated
            surround[ChannelIndex::LeftSurround][i] = decorrelateLeft.process(diff) * 0.5f;
            surround[ChannelIndex::RightSurround][i] = decorrelateRight.process(-diff) * 0.5f;
            
            // LFE - extract bass
            surround[ChannelIndex::LFE][i] = lfeExtractor.process(mono);
        }
    }
    
    // LFE Routing and Filtering
    void processLFE(std::vector<float>& lfeChannel, int numSamples)
    {
        // Typical LFE lowpass: 80-120 Hz
        for (int i = 0; i < numSamples; ++i)
        {
            lfeChannel[i] = lfeFilter.process(lfeChannel[i]);
        }
    }

private:
    SurroundFormat format;
    int channelCount;
    double sampleRate;
    
    int getChannelCount(SurroundFormat fmt)
    {
        switch (fmt)
        {
            case SurroundFormat::Stereo: return 2;
            case SurroundFormat::Surround_5_1: return 6;
            case SurroundFormat::Surround_7_1: return 8;
            case SurroundFormat::Surround_7_1_4: return 12;
            default: return 2;
        }
    }
    
    // Simple biquad filter for bass management
    struct BiquadFilter
    {
        float b0 = 1.0f, b1 = 0.0f, b2 = 0.0f;
        float a1 = 0.0f, a2 = 0.0f;
        float z1 = 0.0f, z2 = 0.0f;
        
        void setLowpass(double sampleRate, double frequency)
        {
            double omega = 2.0 * M_PI * frequency / sampleRate;
            double cosOmega = std::cos(omega);
            double sinOmega = std::sin(omega);
            double alpha = sinOmega / (2.0 * 0.707); // Q = 0.707
            
            double a0 = 1.0 + alpha;
            b0 = ((1.0 - cosOmega) / 2.0) / a0;
            b1 = (1.0 - cosOmega) / a0;
            b2 = b0;
            a1 = (-2.0 * cosOmega) / a0;
            a2 = (1.0 - alpha) / a0;
        }
        
        float process(float input)
        {
            float output = b0 * input + z1;
            z1 = b1 * input - a1 * output + z2;
            z2 = b2 * input - a2 * output;
            return output;
        }
    };
    
    std::vector<BiquadFilter> bassLowpass;
    BiquadFilter lfeFilter;
    BiquadFilter lfeExtractor;
    BiquadFilter decorrelateLeft;
    BiquadFilter decorrelateRight;
    
    void initializeBassManagement()
    {
        bassLowpass.resize(channelCount);
        for (auto& filter : bassLowpass)
            filter.setLowpass(sampleRate, 80.0); // 80 Hz crossover
            
        lfeFilter.setLowpass(sampleRate, 120.0); // LFE at 120 Hz
        lfeExtractor.setLowpass(sampleRate, 80.0);
    }
};

//==============================================================================
// 2. AMBISONICS PROCESSING (~160 lines)
//==============================================================================

// B-format Ambisonic Order
enum class AmbisonicOrder
{
    FirstOrder,   // 4 channels: W, X, Y, Z
    SecondOrder,  // 9 channels
    ThirdOrder    // 16 channels
};

// Spherical position
struct SphericalPosition
{
    float azimuth;    // Horizontal angle (radians)
    float elevation;  // Vertical angle (radians)
    float distance;   // Distance from origin
};

class AmbisonicsProcessor
{
public:
    AmbisonicsProcessor(AmbisonicOrder order = AmbisonicOrder::FirstOrder)
        : order(order)
    {
        channelCount = getChannelCount(order);
        bFormatChannels.resize(channelCount);
    }
    
    // Encode mono signal to B-format
    void encodeToBFormat(float monoSample, const SphericalPosition& pos,
                        std::vector<float>& bFormat)
    {
        if (bFormat.size() < channelCount)
            bFormat.resize(channelCount);
        
        // First order B-format encoding using spherical harmonics
        float az = pos.azimuth;
        float el = pos.elevation;
        
        // W channel - omnidirectional (0th order)
        bFormat[0] = monoSample * 0.707f; // sqrt(0.5)
        
        // X, Y, Z channels - directional (1st order)
        bFormat[1] = monoSample * std::cos(el) * std::cos(az); // X (front-back)
        bFormat[2] = monoSample * std::cos(el) * std::sin(az); // Y (left-right)
        bFormat[3] = monoSample * std::sin(el);                // Z (up-down)
        
        // Second order harmonics (if needed)
        if (order >= AmbisonicOrder::SecondOrder)
        {
            float cosEl = std::cos(el);
            float sinEl = std::sin(el);
            float cos2Az = std::cos(2.0f * az);
            float sin2Az = std::sin(2.0f * az);
            
            bFormat[4] = monoSample * (3.0f * sinEl * sinEl - 1.0f) * 0.5f;  // R
            bFormat[5] = monoSample * cosEl * sinEl * cos2Az;                 // S
            bFormat[6] = monoSample * cosEl * sinEl * sin2Az;                 // T
            bFormat[7] = monoSample * cosEl * cosEl * cos2Az;                 // U
            bFormat[8] = monoSample * cosEl * cosEl * sin2Az;                 // V
        }
        
        // Apply distance attenuation
        float distanceGain = 1.0f / std::max(pos.distance, 1.0f);
        for (int i = 0; i < channelCount; ++i)
            bFormat[i] *= distanceGain;
    }
    
    // Decode B-format to speaker array
    void decodeBFormat(const std::vector<float>& bFormat,
                      const std::vector<SphericalPosition>& speakerPositions,
                      std::vector<float>& speakerFeeds)
    {
        int numSpeakers = speakerPositions.size();
        speakerFeeds.resize(numSpeakers, 0.0f);
        
        for (int spk = 0; spk < numSpeakers; ++spk)
        {
            float az = speakerPositions[spk].azimuth;
            float el = speakerPositions[spk].elevation;
            
            // Basic decoder - can be optimized with pseudoinverse
            float output = 0.0f;
            
            // W contribution (omnidirectional)
            output += bFormat[0];
            
            // XYZ contributions (directional)
            output += bFormat[1] * std::cos(el) * std::cos(az);
            output += bFormat[2] * std::cos(el) * std::sin(az);
            output += bFormat[3] * std::sin(el);
            
            speakerFeeds[spk] = output * 0.707f; // Normalize
        }
    }
    
    // Rotate ambisonic field (yaw, pitch, roll)
    void rotateBFormat(std::vector<float>& bFormat,
                      float yaw, float pitch, float roll)
    {
        if (bFormat.size() < 4) return;
        
        // Extract current XYZ
        float X = bFormat[1];
        float Y = bFormat[2];
        float Z = bFormat[3];
        
        // Apply yaw rotation (around Z axis)
        float cosYaw = std::cos(yaw);
        float sinYaw = std::sin(yaw);
        float X1 = X * cosYaw - Y * sinYaw;
        float Y1 = X * sinYaw + Y * cosYaw;
        float Z1 = Z;
        
        // Apply pitch rotation (around Y axis)
        float cosPitch = std::cos(pitch);
        float sinPitch = std::sin(pitch);
        float X2 = X1 * cosPitch + Z1 * sinPitch;
        float Z2 = -X1 * sinPitch + Z1 * cosPitch;
        float Y2 = Y1;
        
        // Apply roll rotation (around X axis)
        float cosRoll = std::cos(roll);
        float sinRoll = std::sin(roll);
        float Y3 = Y2 * cosRoll - Z2 * sinRoll;
        float Z3 = Y2 * sinRoll + Z2 * cosRoll;
        
        // Write back rotated values
        bFormat[1] = X2;
        bFormat[2] = Y3;
        bFormat[3] = Z3;
        
        // W channel remains unchanged (omnidirectional)
    }
    
    // Ambisonic panning - virtual source positioning
    void panMonoSource(float input, const SphericalPosition& position,
                      std::vector<float>& output)
    {
        // Encode to B-format
        std::vector<float> bFormat(channelCount, 0.0f);
        encodeToBFormat(input, position, bFormat);
        
        // Output is the B-format for further processing
        output = bFormat;
    }
    
    // Distance encoding with near-field compensation
    void applyNearFieldCompensation(std::vector<float>& bFormat, float distance,
                                   double sampleRate)
    {
        // Near-field compensation boosts higher orders for close sources
        if (distance >= 1.0f) return; // Only apply for sources < 1m
        
        float compensationGain = 1.0f + (1.0f - distance) * 0.5f;
        
        // Apply to directional components (not W)
        for (int i = 1; i < channelCount; ++i)
            bFormat[i] *= compensationGain;
    }

private:
    AmbisonicOrder order;
    int channelCount;
    std::vector<float> bFormatChannels;
    
    int getChannelCount(AmbisonicOrder ord)
    {
        switch (ord)
        {
            case AmbisonicOrder::FirstOrder: return 4;
            case AmbisonicOrder::SecondOrder: return 9;
            case AmbisonicOrder::ThirdOrder: return 16;
            default: return 4;
        }
    }
};

//==============================================================================
// 3. BINAURAL PROCESSING (~165 lines)
//==============================================================================

// HRTF (Head-Related Transfer Function) data structure
struct HRTFData
{
    std::vector<float> leftIR;   // Left ear impulse response
    std::vector<float> rightIR;  // Right ear impulse response
    int length;
    
    HRTFData(int len = 128) : length(len)
    {
        leftIR.resize(length, 0.0f);
        rightIR.resize(length, 0.0f);
    }
};

// Head tracking data
struct HeadOrientation
{
    float yaw;     // Left-right rotation
    float pitch;   // Up-down rotation
    float roll;    // Tilt rotation
};

class BinauralProcessor
{
public:
    BinauralProcessor(int irLength = 128)
        : hrtfLength(irLength)
        , sampleRate(44100.0)
    {
        // Initialize convolution buffers
        leftBuffer.resize(irLength, 0.0f);
        rightBuffer.resize(irLength, 0.0f);
        bufferPosition = 0;
        
        // Generate default HRTF (simplified)
        generateDefaultHRTF();
    }
    
    void setSampleRate(double rate) { sampleRate = rate; }
    
    // Process mono input with HRTF for given direction
    void processBinaural(float monoInput, const SphericalPosition& sourcePos,
                        float& leftOutput, float& rightOutput)
    {
        // Get HRTF for source position
        HRTFData hrtf = getHRTFForPosition(sourcePos);
        
        // Store input in circular buffer
        leftBuffer[bufferPosition] = monoInput;
        rightBuffer[bufferPosition] = monoInput;
        
        // Convolve with HRTF
        leftOutput = 0.0f;
        rightOutput = 0.0f;
        
        for (int i = 0; i < hrtfLength; ++i)
        {
            int index = (bufferPosition - i + hrtfLength) % hrtfLength;
            leftOutput += leftBuffer[index] * hrtf.leftIR[i];
            rightOutput += rightBuffer[index] * hrtf.rightIR[i];
        }
        
        // Apply distance cues
        applyDistanceCues(leftOutput, rightOutput, sourcePos.distance);
        
        // Advance buffer position
        bufferPosition = (bufferPosition + 1) % hrtfLength;
    }
    
    // Head tracking integration
    void updateHeadOrientation(const HeadOrientation& orientation)
    {
        headOrientation = orientation;
        // Update HRTF cache based on new head position
    }
    
    SphericalPosition transformSourceWithHeadTracking(const SphericalPosition& worldPos)
    {
        // Transform world position to head-relative position
        SphericalPosition headRelative = worldPos;
        
        // Apply inverse head rotation
        headRelative.azimuth -= headOrientation.yaw;
        headRelative.elevation -= headOrientation.pitch;
        
        // Normalize angles
        while (headRelative.azimuth > M_PI) headRelative.azimuth -= 2.0f * M_PI;
        while (headRelative.azimuth < -M_PI) headRelative.azimuth += 2.0f * M_PI;
        
        return headRelative;
    }
    
    // Room simulation for externalization
    void processRoomSimulation(float& left, float& right,
                               const SphericalPosition& sourcePos)
    {
        // Early reflections - simulate first-order reflections
        float roomSize = 10.0f; // meters
        float absorption = 0.3f;
        
        // Calculate reflection delays
        float directDistance = sourcePos.distance;
        float floorReflectionDist = directDistance + 2.0f * 1.5f; // Assuming 1.5m height
        float wallReflectionDist = directDistance + 2.0f * (roomSize * 0.5f - sourcePos.distance);
        
        // Apply delayed reflections (simplified)
        int floorDelay = static_cast<int>(floorReflectionDist / 343.0 * sampleRate);
        int wallDelay = static_cast<int>(wallReflectionDist / 343.0 * sampleRate);
        
        // Add reflections with attenuation
        if (floorDelay < roomReflections.size())
        {
            left += roomReflections[floorDelay] * (1.0f - absorption);
            right += roomReflections[floorDelay] * (1.0f - absorption);
        }
        
        // Store current sample for future reflections
        roomReflections[roomReflectionPos] = (left + right) * 0.5f;
        roomReflectionPos = (roomReflectionPos + 1) % roomReflections.size();
    }
    
    // Externalization enhancement
    void enhanceExternalization(float& left, float& right, float amount = 0.5f)
    {
        // Add subtle decorrelation for externalization
        float decorrelatedLeft = left + decorrelationFilterL.process(right) * amount * 0.2f;
        float decorrelatedRight = right + decorrelationFilterR.process(left) * amount * 0.2f;
        
        left = decorrelatedLeft;
        right = decorrelatedRight;
    }
    
    // Distance cues implementation
    void applyDistanceCues(float& left, float& right, float distance)
    {
        // Amplitude attenuation (inverse distance law)
        float amplitudeAttenuation = 1.0f / std::max(distance, 0.5f);
        
        // Air absorption (high frequencies attenuate more with distance)
        float airAbsorption = std::exp(-distance * 0.01f);
        
        // Apply lowpass for distance (simplified)
        float cutoffFreq = 20000.0f * std::exp(-distance * 0.5f);
        cutoffFreq = std::max(cutoffFreq, 1000.0f);
        
        distanceFilter.setLowpass(sampleRate, cutoffFreq);
        
        left = distanceFilter.process(left * amplitudeAttenuation * airAbsorption);
        right = distanceFilter.process(right * amplitudeAttenuation * airAbsorption);
        
        // Add reverb for distance (more reverb = farther)
        float reverbAmount = std::min(distance * 0.1f, 0.5f);
        left += reverbAmount * reverbTap;
        right += reverbAmount * reverbTap;
        reverbTap = (left + right) * 0.5f * 0.3f;
    }

private:
    int hrtfLength;
    double sampleRate;
    std::vector<float> leftBuffer;
    std::vector<float> rightBuffer;
    int bufferPosition;
    HeadOrientation headOrientation;
    
    // Room simulation
    std::vector<float> roomReflections{std::vector<float>(8192, 0.0f)};
    int roomReflectionPos = 0;
    float reverbTap = 0.0f;
    
    // Simple filter for decorrelation and distance
    struct SimpleFilter
    {
        float b0 = 1.0f, b1 = 0.0f, b2 = 0.0f;
        float a1 = 0.0f, a2 = 0.0f;
        float z1 = 0.0f, z2 = 0.0f;
        
        void setLowpass(double sampleRate, double frequency)
        {
            double omega = 2.0 * M_PI * frequency / sampleRate;
            double cosOmega = std::cos(omega);
            double sinOmega = std::sin(omega);
            double alpha = sinOmega / 1.414; // Q = 0.707
            
            double a0 = 1.0 + alpha;
            b0 = ((1.0 - cosOmega) / 2.0) / a0;
            b1 = (1.0 - cosOmega) / a0;
            b2 = b0;
            a1 = (-2.0 * cosOmega) / a0;
            a2 = (1.0 - alpha) / a0;
        }
        
        float process(float input)
        {
            float output = b0 * input + z1;
            z1 = b1 * input - a1 * output + z2;
            z2 = b2 * input - a2 * output;
            return output;
        }
    };
    
    SimpleFilter distanceFilter;
    SimpleFilter decorrelationFilterL;
    SimpleFilter decorrelationFilterR;
    
    // Generate simplified HRTF (in real implementation, load from database)
    void generateDefaultHRTF()
    {
        defaultHRTF.leftIR.resize(hrtfLength);
        defaultHRTF.rightIR.resize(hrtfLength);
        
        // Generate basic HRTF impulse (simplified approximation)
        for (int i = 0; i < hrtfLength; ++i)
        {
            float t = static_cast<float>(i) / hrtfLength;
            defaultHRTF.leftIR[i] = std::exp(-t * 10.0f) * std::sin(t * 20.0f);
            defaultHRTF.rightIR[i] = std::exp(-t * 10.0f) * std::sin(t * 20.0f);
        }
    }
    
    HRTFData defaultHRTF;
    
    // Get HRTF for specific position (simplified - would use database in production)
    HRTFData getHRTFForPosition(const SphericalPosition& pos)
    {
        HRTFData hrtf = defaultHRTF;
        
        // Apply azimuth-dependent ITD (Interaural Time Difference)
        float itdSeconds = 0.0006f * std::sin(pos.azimuth); // Max ~0.6ms
        int itdSamples = static_cast<int>(std::abs(itdSeconds) * sampleRate);
        
        // Shift one ear's IR based on azimuth
        if (itdSeconds > 0) // Source on right
        {
            // Delay right ear
            std::rotate(hrtf.rightIR.rbegin(), hrtf.rightIR.rbegin() + itdSamples,
                       hrtf.rightIR.rend());
        }
        else // Source on left
        {
            // Delay left ear
            std::rotate(hrtf.leftIR.rbegin(), hrtf.leftIR.rbegin() + itdSamples,
                       hrtf.leftIR.rend());
        }
        
        // Apply ILD (Interaural Level Difference) based on azimuth
        float ildDb = 10.0f * std::abs(std::sin(pos.azimuth));
        float ildGain = std::pow(10.0f, -ildDb / 20.0f);
        
        if (pos.azimuth > 0) // Source on right
        {
            for (auto& sample : hrtf.leftIR)
                sample *= ildGain;
        }
        else // Source on left
        {
            for (auto& sample : hrtf.rightIR)
                sample *= ildGain;
        }
        
        return hrtf;
    }
};

//==============================================================================
// 4. SPATIAL EFFECTS PROCESSING (~165 lines)
//==============================================================================

// Audio object for object-based audio
struct AudioObject
{
    SphericalPosition position;
    float gain;
    int objectID;
    bool isActive;
};

class SpatialEffectsProcessor
{
public:
    SpatialEffectsProcessor(double sampleRate = 44100.0)
        : sampleRate(sampleRate)
    {
        // Initialize 3D reverb with multiple taps
        reverbTaps.resize(8);
        for (auto& tap : reverbTaps)
        {
            tap.delay.resize(8192, 0.0f);
            tap.position = 0;
            tap.gain = 0.3f;
        }
        
        elevationFilters.resize(4);
        for (auto& filt : elevationFilters)
        {
            filt.setHighShelf(sampleRate, 4000.0, 1.0, 3.0);
        }
    }
    
    void setSampleRate(double rate)
    {
        sampleRate = rate;
        for (auto& filt : elevationFilters)
            filt.setHighShelf(sampleRate, 4000.0, 1.0, 3.0);
    }
    
    // 3D Reverb processing
    void process3DReverb(float input, const SphericalPosition& sourcePos,
                        std::vector<float>& output, int numChannels)
    {
        if (output.size() < numChannels)
            output.resize(numChannels, 0.0f);
        
        // Early reflections based on source position
        float roomWidth = 10.0f;
        float roomHeight = 3.0f;
        float roomDepth = 12.0f;
        
        // Calculate reflection times for different walls
        std::vector<float> reflectionTimes = calculateReflectionTimes(
            sourcePos, roomWidth, roomHeight, roomDepth);
        
        // Process reflections
        for (int i = 0; i < reverbTaps.size(); ++i)
        {
            int delayTime = static_cast<int>(reflectionTimes[i] * sampleRate);
            delayTime = std::min(delayTime, 8191);
            
            // Write input to delay line
            reverbTaps[i].delay[reverbTaps[i].position] = input;
            
            // Read delayed signal
            int readPos = (reverbTaps[i].position - delayTime + 8192) % 8192;
            float reflection = reverbTaps[i].delay[readPos] * reverbTaps[i].gain;
            
            // Distribute to output channels based on reflection direction
            float angle = (2.0f * M_PI * i) / reverbTaps.size();
            distributeToChannels(reflection, angle, output);
            
            // Advance delay position
            reverbTaps[i].position = (reverbTaps[i].position + 1) % 8192;
        }
        
        // Add diffusion
        applyDiffusion(output);
    }
    
    // Elevation processing with spectral shaping
    void processElevation(float input, float elevation, float& output)
    {
        // Elevation affects spectral content
        // Higher = more high frequency energy
        // Lower = less high frequency energy
        
        float normalizedElevation = (elevation + M_PI / 2.0f) / M_PI; // 0 to 1
        
        // Apply frequency-dependent gain
        if (normalizedElevation > 0.5f)
        {
            // Above listener - boost highs
            output = elevationFilters[0].process(input);
            output *= 1.0f + (normalizedElevation - 0.5f) * 0.4f;
        }
        else
        {
            // Below listener - reduce highs
            output = elevationFilters[1].process(input);
            output *= 0.7f + normalizedElevation * 0.6f;
        }
    }
    
    // Spatialization engine
    void spatializeSource(float input, const SphericalPosition& position,
                         std::vector<float>& stereoOutput)
    {
        stereoOutput.resize(2, 0.0f);
        
        // VBAP (Vector Base Amplitude Panning) for stereo
        float azimuth = position.azimuth;
        
        // Normalize to 0-1 range (left to right)
        float pan = (azimuth + M_PI) / (2.0f * M_PI);
        pan = std::clamp(pan, 0.0f, 1.0f);
        
        // Constant power panning
        float leftGain = std::cos(pan * M_PI / 2.0f);
        float rightGain = std::sin(pan * M_PI / 2.0f);
        
        // Apply distance attenuation
        float distGain = 1.0f / std::max(position.distance, 0.5f);
        
        // Apply elevation
        float elevationGain = 1.0f;
        processElevation(input, position.elevation, input);
        
        stereoOutput[0] = input * leftGain * distGain;
        stereoOutput[1] = input * rightGain * distGain;
    }
    
    // Object-based audio processing
    void processAudioObjects(const std::vector<AudioObject>& objects,
                           const std::vector<float>& inputs,
                           std::vector<std::vector<float>>& outputs,
                           int numSamples)
    {
        // Clear output buffers
        for (auto& channel : outputs)
            std::fill(channel.begin(), channel.end(), 0.0f);
        
        // Process each audio object
        for (size_t i = 0; i < objects.size(); ++i)
        {
            if (!objects[i].isActive) continue;
            
            for (int sample = 0; sample < numSamples; ++sample)
            {
                float input = inputs[i * numSamples + sample] * objects[i].gain;
                
                // Spatialize to output channels
                std::vector<float> spatializedOutput;
                spatializeSource(input, objects[i].position, spatializedOutput);
                
                // Accumulate to output buffers
                for (size_t ch = 0; ch < outputs.size() && ch < spatializedOutput.size(); ++ch)
                {
                    outputs[ch][sample] += spatializedOutput[ch];
                }
            }
        }
    }
    
    // Dynamic object positioning with interpolation
    void updateObjectPosition(AudioObject& object, const SphericalPosition& newPosition,
                             float interpolationTime)
    {
        // Smooth position changes to avoid clicks
        float alpha = 1.0f / (interpolationTime * sampleRate);
        alpha = std::clamp(alpha, 0.0f, 1.0f);
        
        object.position.azimuth += (newPosition.azimuth - object.position.azimuth) * alpha;
        object.position.elevation += (newPosition.elevation - object.position.elevation) * alpha;
        object.position.distance += (newPosition.distance - object.position.distance) * alpha;
    }

private:
    double sampleRate;
    
    // 3D Reverb structures
    struct ReverbTap
    {
        std::vector<float> delay;
        int position;
        float gain;
    };
    std::vector<ReverbTap> reverbTaps;
    
    // Elevation filters
    struct BiquadFilter
    {
        float b0 = 1.0f, b1 = 0.0f, b2 = 0.0f;
        float a1 = 0.0f, a2 = 0.0f;
        float z1 = 0.0f, z2 = 0.0f;
        
        void setHighShelf(double sampleRate, double frequency, double Q, double gainDb)
        {
            float A = std::pow(10.0f, gainDb / 40.0f);
            float omega = 2.0f * M_PI * frequency / sampleRate;
            float cosOmega = std::cos(omega);
            float sinOmega = std::sin(omega);
            float alpha = sinOmega / (2.0f * Q);
            
            float a0 = (A + 1.0f) - (A - 1.0f) * cosOmega + 2.0f * std::sqrt(A) * alpha;
            b0 = (A * ((A + 1.0f) + (A - 1.0f) * cosOmega + 2.0f * std::sqrt(A) * alpha)) / a0;
            b1 = (-2.0f * A * ((A - 1.0f) + (A + 1.0f) * cosOmega)) / a0;
            b2 = (A * ((A + 1.0f) + (A - 1.0f) * cosOmega - 2.0f * std::sqrt(A) * alpha)) / a0;
            a1 = (2.0f * ((A - 1.0f) - (A + 1.0f) * cosOmega)) / a0;
            a2 = ((A + 1.0f) - (A - 1.0f) * cosOmega - 2.0f * std::sqrt(A) * alpha) / a0;
        }
        
        float process(float input)
        {
            float output = b0 * input + z1;
            z1 = b1 * input - a1 * output + z2;
            z2 = b2 * input - a2 * output;
            return output;
        }
    };
    
    std::vector<BiquadFilter> elevationFilters;
    
    // Calculate reflection times based on room geometry
    std::vector<float> calculateReflectionTimes(const SphericalPosition& source,
                                               float width, float height, float depth)
    {
        std::vector<float> times(8);
        float speedOfSound = 343.0f; // m/s
        
        // Convert spherical to cartesian
        float x = source.distance * std::cos(source.elevation) * std::cos(source.azimuth);
        float y = source.distance * std::cos(source.elevation) * std::sin(source.azimuth);
        float z = source.distance * std::sin(source.elevation);
        
        // Calculate distances to walls and back
        times[0] = (source.distance + std::abs(x)) / speedOfSound;        // Front wall
        times[1] = (source.distance + width - std::abs(x)) / speedOfSound; // Back wall
        times[2] = (source.distance + std::abs(y)) / speedOfSound;        // Left wall
        times[3] = (source.distance + width - std::abs(y)) / speedOfSound; // Right wall
        times[4] = (source.distance + std::abs(z)) / speedOfSound;        // Floor
        times[5] = (source.distance + height - std::abs(z)) / speedOfSound;// Ceiling
        times[6] = times[0] + times[2]; // Corner reflection
        times[7] = times[1] + times[3]; // Opposite corner
        
        return times;
    }
    
    void distributeToChannels(float input, float angle, std::vector<float>& channels)
    {
        if (channels.size() < 2) return;
        
        // Simple stereo distribution (can be extended for more channels)
        float pan = (angle + M_PI) / (2.0f * M_PI);
        channels[0] += input * std::cos(pan * M_PI / 2.0f);
        channels[1] += input * std::sin(pan * M_PI / 2.0f);
    }
    
    void applyDiffusion(std::vector<float>& channels)
    {
        // Simple allpass diffusion
        static float diffusionState[2] = {0.0f, 0.0f};
        
        for (size_t ch = 0; ch < channels.size() && ch < 2; ++ch)
        {
            float input = channels[ch];
            float output = -input + diffusionState[ch];
            diffusionState[ch] = input + output * 0.5f;
            channels[ch] = output;
        }
    }
};

//==============================================================================
// USAGE EXAMPLE
//==============================================================================
/*
int main()
{
    // 1. Surround Sound Example
    SurroundSoundProcessor surroundProc(SurroundFormat::Surround_5_1);
    std::vector<std::vector<float>> surroundChannels(6, std::vector<float>(512));
    surroundProc.processBassManagement(surroundChannels, 512);
    
    // 2. Ambisonics Example
    AmbisonicsProcessor ambiProc(AmbisonicOrder::FirstOrder);
    SphericalPosition sourcePos{0.785f, 0.2f, 2.0f}; // 45° azimuth, slight elevation, 2m away
    std::vector<float> bFormat(4);
    ambiProc.encodeToBFormat(1.0f, sourcePos, bFormat);
    
    // 3. Binaural Example
    BinauralProcessor binauralProc(128);
    float leftOut, rightOut;
    binauralProc.processBinaural(1.0f, sourcePos, leftOut, rightOut);
    
    // 4. Spatial Effects Example
    SpatialEffectsProcessor spatialProc(44100.0);
    std::vector<float> reverbOutput(2);
    spatialProc.process3DReverb(1.0f, sourcePos, reverbOutput, 2);
    
    return 0;
}
*/
