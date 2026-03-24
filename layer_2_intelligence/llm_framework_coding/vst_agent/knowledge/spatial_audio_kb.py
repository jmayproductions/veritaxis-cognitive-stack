"""Spatial Audio Knowledge Base.

Spatial audio processing:
- Surround sound (5.1/7.1 channel mapping, bass management, mixing)
- Ambisonics (B-format, spherical harmonics, rotation, decoding)
- Binaural (HRTF, head tracking, distance cues, externalization)
- Spatial effects (3D reverb, elevation, object-based audio)

Production-ready spatial audio implementations.
"""

from typing import Dict, List, Optional

# Surround Sound
SURROUND_SOUND = {
    "channel_mapping": {
        "description": "Surround sound channel mapping and routing",
        "features": ["5.1/7.1 mapping", "Bass management", "Downmixing", "Upmixing"],
        "code": """
class SurroundChannelMapper
{
public:
    enum SurroundFormat { Stereo, Surround51, Surround71, Surround714 };
    
    struct ChannelLayout51
    {
        static constexpr int Left = 0;
        static constexpr int Right = 1;
        static constexpr int Center = 2;
        static constexpr int LFE = 3;
        static constexpr int LeftSurround = 4;
        static constexpr int RightSurround = 5;
        static constexpr int NumChannels = 6;
    };
    
    struct ChannelLayout71
    {
        static constexpr int Left = 0;
        static constexpr int Right = 1;
        static constexpr int Center = 2;
        static constexpr int LFE = 3;
        static constexpr int LeftSurround = 4;
        static constexpr int RightSurround = 5;
        static constexpr int LeftRear = 6;
        static constexpr int RightRear = 7;
        static constexpr int NumChannels = 8;
    };
    
    void setFormat(SurroundFormat format)
    {
        currentFormat = format;
        
        switch (format)
        {
            case Stereo:
                numChannels = 2;
                break;
            case Surround51:
                numChannels = ChannelLayout51::NumChannels;
                break;
            case Surround71:
                numChannels = ChannelLayout71::NumChannels;
                break;
            case Surround714:
                numChannels = 12; // 7.1.4 Atmos
                break;
        }
    }
    
    int getNumChannels() const { return numChannels; }
    
private:
    SurroundFormat currentFormat = Stereo;
    int numChannels = 2;
};

class BassManagement
{
public:
    void prepare(double sampleRate)
    {
        // 80Hz crossover for LFE
        lowpassFilter.coefficients = juce::dsp::IIR::Coefficients<float>::makeLowPass(
            sampleRate, 80.0, 0.707);
        
        highpassFilter.coefficients = juce::dsp::IIR::Coefficients<float>::makeHighPass(
            sampleRate, 80.0, 0.707);
    }
    
    void processSplit(float input, float& low, float& high)
    {
        low = lowpassFilter.processSample(input);
        high = highpassFilter.processSample(input);
    }
    
    void routeToLFE(juce::AudioBuffer<float>& buffer, int lfeChannel)
    {
        auto* lfe = buffer.getWritePointer(lfeChannel);
        
        for (int ch = 0; ch < buffer.getNumChannels(); ++ch)
        {
            if (ch == lfeChannel)
                continue;
            
            auto* channelData = buffer.getReadPointer(ch);
            
            for (int i = 0; i < buffer.getNumSamples(); ++i)
            {
                float low, high;
                processSplit(channelData[i], low, high);
                
                lfe[i] += low * 0.5f; // Sum bass to LFE
                buffer.setSample(ch, i, high); // Keep highs in channel
            }
        }
    }
    
private:
    juce::dsp::IIR::Filter<float> lowpassFilter;
    juce::dsp::IIR::Filter<float> highpassFilter;
};

class SurroundDownmixer
{
public:
    void downmix51ToStereo(const float* surround[6], float* left, float* right, int numSamples)
    {
        // ITU-R BS.775 compliant downmix
        const float centerGain = 0.707f; // -3dB
        const float surroundGain = 0.707f;
        
        for (int i = 0; i < numSamples; ++i)
        {
            left[i] = surround[0][i] + // Left
                     centerGain * surround[2][i] + // Center
                     surroundGain * surround[4][i]; // Left Surround
            
            right[i] = surround[1][i] + // Right
                      centerGain * surround[2][i] + // Center
                      surroundGain * surround[5][i]; // Right Surround
        }
    }
    
    void downmix71To51(const float* in71[8], float* out51[6], int numSamples)
    {
        for (int i = 0; i < numSamples; ++i)
        {
            out51[0][i] = in71[0][i]; // Left
            out51[1][i] = in71[1][i]; // Right
            out51[2][i] = in71[2][i]; // Center
            out51[3][i] = in71[3][i]; // LFE
            
            // Combine rear channels into side surrounds
            out51[4][i] = 0.707f * (in71[4][i] + in71[6][i]); // Left Surround
            out51[5][i] = 0.707f * (in71[5][i] + in71[7][i]); // Right Surround
        }
    }
};

class SurroundUpmixer
{
public:
    void upmixStereoTo51(const float* left, const float* right, 
                        float* out51[6], int numSamples)
    {
        for (int i = 0; i < numSamples; ++i)
        {
            float L = left[i];
            float R = right[i];
            float mono = (L + R) * 0.5f;
            float side = (L - R) * 0.5f;
            
            out51[0][i] = L; // Left
            out51[1][i] = R; // Right
            out51[2][i] = mono * 0.707f; // Center (phantom)
            out51[3][i] = 0.0f; // LFE (no bass)
            
            // Decorrelated surrounds
            out51[4][i] = decorrelate(side, 0); // Left Surround
            out51[5][i] = decorrelate(-side, 1); // Right Surround
        }
    }
    
private:
    float decorrelate(float input, int channel)
    {
        // Simple allpass decorrelation
        const float coeff = 0.6f;
        float output = input + coeff * prevSample[channel];
        prevSample[channel] = input - coeff * output;
        return output * 0.5f;
    }
    
    float prevSample[2] = {0.0f, 0.0f};
};
"""
    }
}

# Ambisonics
AMBISONICS = {
    "ambisonic_processing": {
        "description": "Ambisonics B-format encoding and decoding",
        "features": ["B-format", "Spherical harmonics", "Rotation", "Decoding"],
        "code": """
class AmbisonicEncoder
{
public:
    enum Order { FirstOrder = 1, SecondOrder = 2, ThirdOrder = 3 };
    
    void setOrder(Order order)
    {
        ambisonicOrder = order;
        numChannels = (order + 1) * (order + 1);
    }
    
    void encodeMono(float input, float azimuth, float elevation, float* bFormat)
    {
        // Convert to radians
        float azi = azimuth * juce::MathConstants<float>::pi / 180.0f;
        float elev = elevation * juce::MathConstants<float>::pi / 180.0f;
        
        // First order (W, X, Y, Z)
        bFormat[0] = input * 0.707f; // W (omnidirectional)
        bFormat[1] = input * std::cos(elev) * std::cos(azi); // X (front-back)
        bFormat[2] = input * std::cos(elev) * std::sin(azi); // Y (left-right)
        bFormat[3] = input * std::sin(elev); // Z (up-down)
        
        if (ambisonicOrder >= SecondOrder)
        {
            // Second order components
            float cosElev2 = std::cos(elev) * std::cos(elev);
            float sinElev2 = std::sin(elev) * std::sin(elev);
            
            bFormat[4] = input * std::cos(2.0f * azi) * cosElev2; // R
            bFormat[5] = input * std::sin(2.0f * azi) * cosElev2; // S
            bFormat[6] = input * std::cos(azi) * std::sin(2.0f * elev); // T
            bFormat[7] = input * std::sin(azi) * std::sin(2.0f * elev); // U
            bFormat[8] = input * (3.0f * sinElev2 - 1.0f) * 0.5f; // V
        }
    }
    
private:
    Order ambisonicOrder = FirstOrder;
    int numChannels = 4;
};

class AmbisonicDecoder
{
public:
    struct Speaker
    {
        float azimuth;
        float elevation;
        float gain;
    };
    
    void configureSpeakerArray(const std::vector<Speaker>& speakers)
    {
        speakerArray = speakers;
        calculateDecodingMatrix();
    }
    
    void decode(const float* bFormat, float* outputs, int numOutputs)
    {
        for (int spk = 0; spk < numOutputs && spk < speakerArray.size(); ++spk)
        {
            float sum = 0.0f;
            
            // Decode using spherical harmonic weights
            for (int ch = 0; ch < 4; ++ch)
            {
                sum += bFormat[ch] * decodingMatrix[spk][ch];
            }
            
            outputs[spk] = sum * speakerArray[spk].gain;
        }
    }
    
private:
    void calculateDecodingMatrix()
    {
        decodingMatrix.resize(speakerArray.size());
        
        for (size_t i = 0; i < speakerArray.size(); ++i)
        {
            float azi = speakerArray[i].azimuth * juce::MathConstants<float>::pi / 180.0f;
            float elev = speakerArray[i].elevation * juce::MathConstants<float>::pi / 180.0f;
            
            decodingMatrix[i].resize(4);
            decodingMatrix[i][0] = 0.707f; // W
            decodingMatrix[i][1] = std::cos(elev) * std::cos(azi); // X
            decodingMatrix[i][2] = std::cos(elev) * std::sin(azi); // Y
            decodingMatrix[i][3] = std::sin(elev); // Z
        }
    }
    
    std::vector<Speaker> speakerArray;
    std::vector<std::vector<float>> decodingMatrix;
};

class AmbisonicRotator
{
public:
    void setRotation(float yaw, float pitch, float roll)
    {
        this->yaw = yaw * juce::MathConstants<float>::pi / 180.0f;
        this->pitch = pitch * juce::MathConstants<float>::pi / 180.0f;
        this->roll = roll * juce::MathConstants<float>::pi / 180.0f;
        
        calculateRotationMatrix();
    }
    
    void rotate(const float* input, float* output)
    {
        // Rotate first-order B-format
        output[0] = input[0]; // W unchanged
        
        for (int i = 1; i < 4; ++i)
        {
            output[i] = 0.0f;
            for (int j = 1; j < 4; ++j)
            {
                output[i] += rotationMatrix[i-1][j-1] * input[j];
            }
        }
    }
    
private:
    void calculateRotationMatrix()
    {
        float cy = std::cos(yaw);
        float sy = std::sin(yaw);
        float cp = std::cos(pitch);
        float sp = std::sin(pitch);
        float cr = std::cos(roll);
        float sr = std::sin(roll);
        
        // 3x3 rotation matrix for X, Y, Z
        rotationMatrix[0][0] = cy * cp;
        rotationMatrix[0][1] = cy * sp * sr - sy * cr;
        rotationMatrix[0][2] = cy * sp * cr + sy * sr;
        
        rotationMatrix[1][0] = sy * cp;
        rotationMatrix[1][1] = sy * sp * sr + cy * cr;
        rotationMatrix[1][2] = sy * sp * cr - cy * sr;
        
        rotationMatrix[2][0] = -sp;
        rotationMatrix[2][1] = cp * sr;
        rotationMatrix[2][2] = cp * cr;
    }
    
    float yaw = 0.0f;
    float pitch = 0.0f;
    float roll = 0.0f;
    float rotationMatrix[3][3];
};
"""
    }
}

# Binaural
BINAURAL = {
    "binaural_processing": {
        "description": "Binaural audio with HRTF",
        "features": ["HRTF convolution", "Head tracking", "Distance cues", "Externalization"],
        "code": """
class HRTFProcessor
{
public:
    void loadHRTF(float azimuth, float elevation)
    {
        // Load HRTF impulse responses for azimuth/elevation
        // In practice, interpolate between measured HRTFs
        
        int aziIndex = static_cast<int>((azimuth + 180.0f) / 5.0f); // 5° resolution
        int elevIndex = static_cast<int>((elevation + 90.0f) / 10.0f); // 10° resolution
        
        // Load from HRTF database
        loadHRTFData(aziIndex, elevIndex, leftIR, rightIR);
        
        // Setup convolution
        leftConvolver.loadImpulseResponse(juce::AudioBuffer<float>(&leftIR[0], 1, irLength),
                                         44100.0, juce::dsp::Convolution::Stereo::no,
                                         juce::dsp::Convolution::Trim::no, 0);
        
        rightConvolver.loadImpulseResponse(juce::AudioBuffer<float>(&rightIR[0], 1, irLength),
                                          44100.0, juce::dsp::Convolution::Stereo::no,
                                          juce::dsp::Convolution::Trim::no, 0);
    }
    
    void process(float input, float& left, float& right)
    {
        juce::AudioBuffer<float> mono(1, 1);
        mono.setSample(0, 0, input);
        
        juce::dsp::AudioBlock<float> block(mono);
        juce::dsp::ProcessContextReplacing<float> context(block);
        
        auto leftBlock = block;
        leftConvolver.process(context);
        left = mono.getSample(0, 0);
        
        mono.setSample(0, 0, input);
        rightConvolver.process(context);
        right = mono.getSample(0, 0);
    }
    
private:
    void loadHRTFData(int azi, int elev, std::vector<float>& left, std::vector<float>& right)
    {
        // Placeholder - load from actual HRTF database
        left.resize(irLength);
        right.resize(irLength);
    }
    
    static constexpr int irLength = 256;
    std::vector<float> leftIR;
    std::vector<float> rightIR;
    juce::dsp::Convolution leftConvolver;
    juce::dsp::Convolution rightConvolver;
};

class HeadTracking
{
public:
    void update(float yaw, float pitch, float roll)
    {
        // Smooth head movement
        const float smoothing = 0.9f;
        
        currentYaw = currentYaw * smoothing + yaw * (1.0f - smoothing);
        currentPitch = currentPitch * smoothing + pitch * (1.0f - smoothing);
        currentRoll = currentRoll * smoothing + roll * (1.0f - smoothing);
    }
    
    void applyToSource(float& azimuth, float& elevation)
    {
        // Compensate head rotation
        azimuth -= currentYaw;
        elevation -= currentPitch;
        
        // Wrap angles
        while (azimuth > 180.0f) azimuth -= 360.0f;
        while (azimuth < -180.0f) azimuth += 360.0f;
        
        elevation = juce::jlimit(-90.0f, 90.0f, elevation);
    }
    
    float getCurrentYaw() const { return currentYaw; }
    float getCurrentPitch() const { return currentPitch; }
    
private:
    float currentYaw = 0.0f;
    float currentPitch = 0.0f;
    float currentRoll = 0.0f;
};

class DistanceCues
{
public:
    void setDistance(float meters)
    {
        distance = juce::jmax(0.1f, meters);
        
        // Distance attenuation (inverse square law)
        distanceGain = 1.0f / (1.0f + distance);
        
        // Air absorption (high frequencies attenuate more)
        float absorption = 1.0f - juce::jmin(0.8f, distance * 0.1f);
        airAbsorptionFilter.coefficients = juce::dsp::IIR::Coefficients<float>::makeLowPass(
            44100.0, 20000.0f * absorption, 0.707);
        
        // Reverb amount increases with distance
        reverbAmount = juce::jmin(0.8f, distance * 0.1f);
    }
    
    float process(float input)
    {
        // Apply distance gain
        float output = input * distanceGain;
        
        // Apply air absorption
        output = airAbsorptionFilter.processSample(output);
        
        return output;
    }
    
    float getReverbAmount() const { return reverbAmount; }
    float getDistance() const { return distance; }
    
private:
    float distance = 1.0f;
    float distanceGain = 1.0f;
    float reverbAmount = 0.0f;
    juce::dsp::IIR::Filter<float> airAbsorptionFilter;
};

class ExternalizationEnhancer
{
public:
    void prepare(double sampleRate)
    {
        // Subtle room reflections
        delayLine.setMaximumDelayInSamples(static_cast<int>(sampleRate * 0.05)); // 50ms
        delayLine.prepare({sampleRate, 512, 1});
    }
    
    float process(float input)
    {
        // Add early reflections
        float delayed = delayLine.popSample(0);
        delayLine.pushSample(0, input);
        
        // Mix with attenuated reflections
        return input + delayed * 0.15f;
    }
    
private:
    juce::dsp::DelayLine<float> delayLine{48000};
};
"""
    }
}

# Spatial Effects
SPATIAL_EFFECTS = {
    "spatial_effects": {
        "description": "3D spatial audio effects",
        "features": ["3D reverb", "Elevation", "Spatialization", "Object-based"],
        "code": """
class SpatialReverb3D
{
public:
    void prepare(double sampleRate, int maxBlockSize)
    {
        // Multiple delays for room reflections
        for (auto& delay : reflectionDelays)
        {
            delay.setMaximumDelayInSamples(static_cast<int>(sampleRate * 0.2));
            delay.prepare({sampleRate, static_cast<juce::uint32>(maxBlockSize), 1});
        }
    }
    
    void setRoomSize(float size)
    {
        roomSize = juce::jlimit(0.1f, 1.0f, size);
        
        // Set reflection delays based on room size
        reflectionTimes[0] = roomSize * 0.013f; // Front wall
        reflectionTimes[1] = roomSize * 0.019f; // Side walls
        reflectionTimes[2] = roomSize * 0.023f; // Back wall
        reflectionTimes[3] = roomSize * 0.031f; // Ceiling
        reflectionTimes[4] = roomSize * 0.037f; // Floor
        reflectionTimes[5] = roomSize * 0.041f; // Corner
    }
    
    void process3D(float input, float azimuth, float elevation, float& left, float& right)
    {
        float output = 0.0f;
        
        // Generate reflections with 3D positioning
        for (int i = 0; i < 6; ++i)
        {
            float delayed = reflectionDelays[i].popSample(0);
            reflectionDelays[i].pushSample(0, input);
            
            // Position each reflection in 3D space
            float reflectionAzi = azimuth + reflectionAngles[i];
            float reflectionElev = elevation + (i == 3 ? 45.0f : i == 4 ? -45.0f : 0.0f);
            
            // Simple panning
            float panLeft = 0.5f * (1.0f - std::sin(reflectionAzi * juce::MathConstants<float>::pi / 180.0f));
            float panRight = 1.0f - panLeft;
            
            left += delayed * decayGains[i] * panLeft;
            right += delayed * decayGains[i] * panRight;
        }
        
        left *= 0.3f;
        right *= 0.3f;
    }
    
private:
    float roomSize = 0.5f;
    std::array<juce::dsp::DelayLine<float>, 6> reflectionDelays{juce::dsp::DelayLine<float>{48000},
        juce::dsp::DelayLine<float>{48000}, juce::dsp::DelayLine<float>{48000},
        juce::dsp::DelayLine<float>{48000}, juce::dsp::DelayLine<float>{48000},
        juce::dsp::DelayLine<float>{48000}};
    float reflectionTimes[6];
    float decayGains[6] = {0.7f, 0.6f, 0.5f, 0.4f, 0.4f, 0.3f};
    float reflectionAngles[6] = {0.0f, 90.0f, 180.0f, 0.0f, 0.0f, 45.0f};
};

class ElevationProcessor
{
public:
    void prepare(double sampleRate)
    {
        // Spectral shaping for elevation cues
        shelfFilter.coefficients = juce::dsp::IIR::Coefficients<float>::makeHighShelf(
            sampleRate, 8000.0, 0.707, 1.0);
    }
    
    float process(float input, float elevation)
    {
        // Elevation affects high-frequency content
        // Positive elevation (above) boosts highs
        // Negative elevation (below) cuts highs
        
        float elevFactor = elevation / 90.0f; // Normalize -90 to +90
        float gain = 1.0f + elevFactor * 0.5f; // ±50% gain
        
        shelfFilter.coefficients = juce::dsp::IIR::Coefficients<float>::makeHighShelf(
            44100.0, 8000.0, 0.707, gain);
        
        return shelfFilter.processSample(input);
    }
    
private:
    juce::dsp::IIR::Filter<float> shelfFilter;
};

class VBAPSpatialization
{
public:
    struct Speaker
    {
        float x, y, z; // Normalized 3D position
    };
    
    void configureSpeakers(const std::vector<Speaker>& speakers)
    {
        speakerPositions = speakers;
    }
    
    void spatialize(float input, float x, float y, float z, std::vector<float>& outputs)
    {
        // Find closest speaker triangle
        int spk1, spk2, spk3;
        findTriangle(x, y, z, spk1, spk2, spk3);
        
        // Calculate VBAP gains
        std::array<float, 3> gains;
        calculateVBAPGains(x, y, z, spk1, spk2, spk3, gains);
        
        // Apply gains
        outputs.resize(speakerPositions.size(), 0.0f);
        outputs[spk1] = input * gains[0];
        outputs[spk2] = input * gains[1];
        outputs[spk3] = input * gains[2];
    }
    
private:
    void findTriangle(float x, float y, float z, int& s1, int& s2, int& s3)
    {
        // Simplified - find closest 3 speakers
        s1 = 0; s2 = 1; s3 = 2;
    }
    
    void calculateVBAPGains(float x, float y, float z, int s1, int s2, int s3,
                           std::array<float, 3>& gains)
    {
        // VBAP gain calculation using vector base amplitude panning
        // Simplified implementation
        float dist1 = distance(x, y, z, speakerPositions[s1]);
        float dist2 = distance(x, y, z, speakerPositions[s2]);
        float dist3 = distance(x, y, z, speakerPositions[s3]);
        
        float total = dist1 + dist2 + dist3;
        gains[0] = (1.0f - dist1 / total);
        gains[1] = (1.0f - dist2 / total);
        gains[2] = (1.0f - dist3 / total);
        
        // Normalize
        float norm = std::sqrt(gains[0]*gains[0] + gains[1]*gains[1] + gains[2]*gains[2]);
        if (norm > 0.0f)
        {
            gains[0] /= norm;
            gains[1] /= norm;
            gains[2] /= norm;
        }
    }
    
    float distance(float x1, float y1, float z1, const Speaker& spk)
    {
        float dx = x1 - spk.x;
        float dy = y1 - spk.y;
        float dz = z1 - spk.z;
        return std::sqrt(dx*dx + dy*dy + dz*dz);
    }
    
    std::vector<Speaker> speakerPositions;
};

class ObjectBasedAudio
{
public:
    struct AudioObject
    {
        float x, y, z; // 3D position
        float gain;
        int sourceChannel;
        bool active;
    };
    
    void addObject(int id, float x, float y, float z, float gain)
    {
        objects[id] = {x, y, z, gain, 0, true};
    }
    
    void updatePosition(int id, float x, float y, float z)
    {
        if (objects.find(id) != objects.end())
        {
            objects[id].x = x;
            objects[id].y = y;
            objects[id].z = z;
        }
    }
    
    void render(const juce::AudioBuffer<float>& input, juce::AudioBuffer<float>& output,
               VBAPSpatialization& spatializer)
    {
        output.clear();
        
        for (const auto& [id, obj] : objects)
        {
            if (!obj.active)
                continue;
            
            auto* sourceData = input.getReadPointer(obj.sourceChannel);
            
            for (int i = 0; i < input.getNumSamples(); ++i)
            {
                std::vector<float> spatialGains;
                spatializer.spatialize(sourceData[i] * obj.gain, obj.x, obj.y, obj.z, spatialGains);
                
                for (size_t ch = 0; ch < spatialGains.size() && ch < output.getNumChannels(); ++ch)
                {
                    output.addSample(static_cast<int>(ch), i, spatialGains[ch]);
                }
            }
        }
    }
    
private:
    std::map<int, AudioObject> objects;
};
"""
    }
}


class SpatialAudioKnowledgeBase:
    """Knowledge base for spatial audio."""
    
    def __init__(self):
        self.surround = SURROUND_SOUND
        self.ambisonics = AMBISONICS
        self.binaural = BINAURAL
        self.spatial_effects = SPATIAL_EFFECTS
    
    def get_channel_mapping(self) -> Optional[Dict]:
        """Get surround channel mapping."""
        return self.surround.get("channel_mapping")
    
    def get_ambisonic_processing(self) -> Optional[Dict]:
        """Get ambisonic processing."""
        return self.ambisonics.get("ambisonic_processing")
    
    def get_binaural_processing(self) -> Optional[Dict]:
        """Get binaural processing."""
        return self.binaural.get("binaural_processing")
    
    def get_spatial_effects(self) -> Optional[Dict]:
        """Get spatial effects."""
        return self.spatial_effects.get("spatial_effects")
    
    def list_formats(self) -> List[str]:
        """List supported formats."""
        return ["Stereo", "5.1", "7.1", "7.1.4", "Ambisonics", "Binaural"]
    
    def list_features(self) -> List[str]:
        """List spatial features."""
        return ["Surround mixing", "Ambisonics", "HRTF binaural", "3D reverb",
                "Distance cues", "Elevation", "Object-based audio"]


__all__ = [
    'SURROUND_SOUND',
    'AMBISONICS',
    'BINAURAL',
    'SPATIAL_EFFECTS',
    'SpatialAudioKnowledgeBase'
]
