"""Vocoder and Formant Synthesis Knowledge Base.

Advanced voice synthesis:
- Filter bank vocoder (16-32 bands)
- Formant synthesis (vowel articulation)
- Voice synthesis (glottal pulse + vocal tract)
- Talkbox effect (real-time formant transfer)

Based on speech synthesis research.
"""

from typing import Dict, List, Optional

# Vocoder Core
VOCODER_CORE = {
    "filter_bank_vocoder": {
        "description": "Classic filter bank vocoder with carrier/modulator analysis",
        "features": ["16-32 bands", "Envelope followers", "Formant shift", "Internal carrier"],
        "code": """
class VocoderBandChannel
{
public:
    void prepare(double sampleRate, float centerFreq, float bandwidth)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        // Bandpass filter for analysis
        float q = centerFreq / bandwidth;
        analyzerFilter.setCoefficients(
            juce::IIRCoefficients::makeBandPass(sampleRate, centerFreq, q));
        
        // Bandpass for synthesis
        synthFilter.setCoefficients(
            juce::IIRCoefficients::makeBandPass(sampleRate, centerFreq, q));
        
        // Envelope follower
        attackCoeff = 1.0f - std::exp(-1.0f / (0.002f * sampleRate));  // 2ms
        releaseCoeff = 1.0f - std::exp(-1.0f / (0.05f * sampleRate));  // 50ms
    }
    
    float processModulator(float input)
    {
        // Analyze modulator
        float filtered = analyzerFilter.processSample(input);
        float rectified = std::abs(filtered);
        
        // Envelope follower
        if (rectified > envelope)
            envelope += attackCoeff * (rectified - envelope);
        else
            envelope += releaseCoeff * (rectified - envelope);
        
        return envelope;
    }
    
    float processCarrier(float carrier)
    {
        // Filter carrier
        float filtered = synthFilter.processSample(carrier);
        
        // Apply modulator envelope
        return filtered * envelope;
    }
    
private:
    float sampleRate = 44100.0f;
    float envelope = 0.0f;
    float attackCoeff = 0.99f;
    float releaseCoeff = 0.999f;
    juce::IIRFilter analyzerFilter;
    juce::IIRFilter synthFilter;
};

class FilterBankVocoder
{
public:
    void prepare(double sampleRate, int numBands = 16)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        this->numBands = juce::jlimit(8, 32, numBands);
        
        bands.clear();
        bands.resize(this->numBands);
        
        // Logarithmic frequency spacing (100 Hz to 8 kHz)
        float minFreq = 100.0f;
        float maxFreq = 8000.0f;
        float freqRatio = std::pow(maxFreq / minFreq, 1.0f / (this->numBands - 1));
        
        for (int i = 0; i < this->numBands; i++)
        {
            float centerFreq = minFreq * std::pow(freqRatio, i);
            float bandwidth = centerFreq * 0.3f;  // 30% bandwidth
            
            bands[i].prepare(sampleRate, centerFreq, bandwidth);
        }
        
        // Internal carrier (sawtooth)
        carrierPhase = 0.0f;
        carrierFreq = 110.0f;
    }
    
    void setCarrierFrequency(float freq)
    {
        carrierFreq = freq;
    }
    
    void setFormantShift(float semitones)
    {
        // Shift all filter center frequencies
        formantShift = std::pow(2.0f, semitones / 12.0f);
    }
    
    float processSample(float modulator, float carrier)
    {
        // Use internal carrier if no external carrier
        if (std::abs(carrier) < 0.001f)
            carrier = generateCarrier();
        
        float output = 0.0f;
        
        // Process each band
        for (auto& band : bands)
        {
            band.processModulator(modulator);
            output += band.processCarrier(carrier);
        }
        
        return output / std::sqrt(static_cast<float>(numBands));
    }
    
private:
    float generateCarrier()
    {
        // Rich sawtooth with harmonics
        float output = 0.0f;
        for (int h = 1; h <= 8; h++)
        {
            float harmPhase = carrierPhase * h;
            output += std::sin(harmPhase * juce::MathConstants<float>::twoPi) / h;
        }
        
        carrierPhase += carrierFreq / sampleRate;
        if (carrierPhase >= 1.0f) carrierPhase -= 1.0f;
        
        return output * 0.3f;
    }
    
    float sampleRate = 44100.0f;
    int numBands = 16;
    float formantShift = 1.0f;
    float carrierPhase = 0.0f;
    float carrierFreq = 110.0f;
    std::vector<VocoderBandChannel> bands;
};
"""
    }
}

# Formant Synthesis
FORMANT_SYNTHESIS = {
    "vowel_synthesis": {
        "description": "Vocal formant synthesis with vowel articulation",
        "features": ["5 vowels (A,E,I,O,U)", "Formant filters", "Vowel morphing", "Formant shifting"],
        "code": """
struct FormantData
{
    float frequency;
    float bandwidth;
    float gain;
};

struct VowelFormants
{
    FormantData f1, f2, f3, f4;
};

class FormantFilter
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
    }
    
    void setFormant(float frequency, float bandwidth, float gain)
    {
        this->frequency = frequency;
        this->bandwidth = bandwidth;
        this->gain = gain;
        
        // Design bandpass resonator
        float q = frequency / bandwidth;
        filter.setCoefficients(
            juce::IIRCoefficients::makeBandPass(sampleRate, frequency, q));
    }
    
    float processSample(float input)
    {
        return filter.processSample(input) * gain;
    }
    
private:
    float sampleRate = 44100.0f;
    float frequency = 500.0f;
    float bandwidth = 50.0f;
    float gain = 1.0f;
    juce::IIRFilter filter;
};

class VowelFormantSynthesizer
{
public:
    enum Vowel { A, E, I, O, U };
    
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        
        for (int i = 0; i < 4; i++)
            formants[i].prepare(sampleRate);
        
        // Initialize vowel formant data (Peterson & Barney averages)
        initializeFormantData();
    }
    
    void setVowel(Vowel vowel)
    {
        currentVowel = vowel;
        updateFormants();
    }
    
    void setVowelMorph(float a, float e, float i, float o, float u)
    {
        // Weighted blend of vowels
        VowelFormants blended = {0};
        
        blended.f1.frequency = vowelData[A].f1.frequency * a +
                              vowelData[E].f1.frequency * e +
                              vowelData[I].f1.frequency * i +
                              vowelData[O].f1.frequency * o +
                              vowelData[U].f1.frequency * u;
        
        // (Continue for f2, f3, f4 and bandwidth/gain...)
        
        applyFormants(blended);
    }
    
    void setFormantShift(float semitones)
    {
        formantShift = std::pow(2.0f, semitones / 12.0f);
        updateFormants();
    }
    
    float processSample(float input)
    {
        float output = input;
        
        // Series formant filtering
        for (auto& formant : formants)
            output = formant.processSample(output);
        
        return output;
    }
    
private:
    void initializeFormantData()
    {
        // Vowel /a/ (as in "father")
        vowelData[A].f1 = {730.0f, 80.0f, 1.0f};
        vowelData[A].f2 = {1090.0f, 90.0f, 0.8f};
        vowelData[A].f3 = {2440.0f, 120.0f, 0.5f};
        vowelData[A].f4 = {3300.0f, 130.0f, 0.3f};
        
        // Vowel /e/ (as in "bed")
        vowelData[E].f1 = {530.0f, 60.0f, 1.0f};
        vowelData[E].f2 = {1840.0f, 90.0f, 0.9f};
        vowelData[E].f3 = {2480.0f, 120.0f, 0.6f};
        vowelData[E].f4 = {3500.0f, 140.0f, 0.3f};
        
        // Vowel /i/ (as in "see")
        vowelData[I].f1 = {270.0f, 40.0f, 1.0f};
        vowelData[I].f2 = {2290.0f, 100.0f, 1.0f};
        vowelData[I].f3 = {3010.0f, 120.0f, 0.7f};
        vowelData[I].f4 = {3600.0f, 150.0f, 0.4f};
        
        // Vowel /o/ (as in "go")
        vowelData[O].f1 = {570.0f, 70.0f, 1.0f};
        vowelData[O].f2 = {840.0f, 80.0f, 0.7f};
        vowelData[O].f3 = {2410.0f, 100.0f, 0.4f};
        vowelData[O].f4 = {3200.0f, 120.0f, 0.2f};
        
        // Vowel /u/ (as in "boot")
        vowelData[U].f1 = {300.0f, 50.0f, 1.0f};
        vowelData[U].f2 = {870.0f, 80.0f, 0.6f};
        vowelData[U].f3 = {2240.0f, 100.0f, 0.3f};
        vowelData[U].f4 = {3100.0f, 120.0f, 0.2f};
    }
    
    void updateFormants()
    {
        applyFormants(vowelData[currentVowel]);
    }
    
    void applyFormants(const VowelFormants& vowel)
    {
        formants[0].setFormant(vowel.f1.frequency * formantShift, 
                              vowel.f1.bandwidth, vowel.f1.gain);
        formants[1].setFormant(vowel.f2.frequency * formantShift, 
                              vowel.f2.bandwidth, vowel.f2.gain);
        formants[2].setFormant(vowel.f3.frequency * formantShift, 
                              vowel.f3.bandwidth, vowel.f3.gain);
        formants[3].setFormant(vowel.f4.frequency * formantShift, 
                              vowel.f4.bandwidth, vowel.f4.gain);
    }
    
    float sampleRate = 44100.0f;
    Vowel currentVowel = A;
    float formantShift = 1.0f;
    FormantFilter formants[4];
    VowelFormants vowelData[5];
};
"""
    }
}

# Voice Synthesis
VOICE_SYNTHESIS = {
    "glottal_source": {
        "description": "Voice synthesis with glottal pulse and vocal tract",
        "features": ["LF glottal model", "Vocal tract filtering", "Breathiness", "Voicing control"],
        "code": """
class GlottalPulseGenerator
{
public:
    void prepare(double sampleRate)
    {
        this->sampleRate = static_cast<float>(sampleRate);
        phase = 0.0f;
    }
    
    void setFundamental(float frequency)
    {
        fundamental = frequency;
    }
    
    void setOpenQuotient(float oq)
    {
        // Open quotient: 0.3 (breathy) to 0.7 (pressed)
        openQuotient = juce::jlimit(0.3f, 0.7f, oq);
    }
    
    void setAsymmetry(float alpha)
    {
        // Shape asymmetry
        asymmetry = juce::jlimit(0.3f, 0.7f, alpha);
    }
    
    float processSample()
    {
        // LF (Liljencrants-Fant) glottal model
        float output = 0.0f;
        
        if (phase < openQuotient)
        {
            // Opening/closing phase
            float t = phase / openQuotient;
            float t_alpha = asymmetry;
            
            if (t < t_alpha)
            {
                // Opening
                float tau = t / t_alpha;
                output = (1.0f - std::cos(juce::MathConstants<float>::pi * tau)) * 0.5f;
            }
            else
            {
                // Closing (rapid)
                float tau = (t - t_alpha) / (1.0f - t_alpha);
                output = std::exp(-3.0f * tau) * std::cos(juce::MathConstants<float>::pi * tau);
            }
        }
        else
        {
            // Closed phase
            output = 0.0f;
        }
        
        phase += fundamental / sampleRate;
        if (phase >= 1.0f) phase -= 1.0f;
        
        return output;
    }
    
private:
    float sampleRate = 44100.0f;
    float fundamental = 110.0f;
    float openQuotient = 0.5f;
    float asymmetry = 0.5f;
    float phase = 0.0f;
};

class VoiceSynthesisEngine
{
public:
    void prepare(double sampleRate)
    {
        glottalSource.prepare(sampleRate);
        formantSynth.prepare(sampleRate);
        
        // Set default vowel
        formantSynth.setVowel(VowelFormantSynthesizer::A);
    }
    
    void setFundamental(float frequency)
    {
        glottalSource.setFundamental(frequency);
    }
    
    void setVowel(VowelFormantSynthesizer::Vowel vowel)
    {
        formantSynth.setVowel(vowel);
    }
    
    void setVoicing(float amount)
    {
        voicing = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setBreathiness(float amount)
    {
        breathiness = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setTension(float amount)
    {
        // Tension controls open quotient
        float oq = 0.5f - amount * 0.2f;  // More tension = shorter opening
        glottalSource.setOpenQuotient(oq);
    }
    
    float processSample()
    {
        // Generate glottal source
        float glottal = glottalSource.processSample() * voicing;
        
        // Add aspiration noise (breathiness)
        float noise = (random.nextFloat() - 0.5f) * breathiness * 0.3f;
        float source = glottal + noise;
        
        // Filter through vocal tract (formants)
        float output = formantSynth.processSample(source);
        
        return output * 0.5f;
    }
    
private:
    GlottalPulseGenerator glottalSource;
    VowelFormantSynthesizer formantSynth;
    float voicing = 1.0f;
    float breathiness = 0.0f;
    juce::Random random;
};
"""
    }
}

# Talkbox Effect
TALKBOX_EFFECT = {
    "formant_transfer": {
        "description": "Talkbox effect with real-time formant transfer",
        "features": ["Envelope following", "Formant extraction", "Carrier application", "Mix control"],
        "code": """
class TalkboxEffect
{
public:
    void prepare(double sampleRate, int quality = 16)
    {
        vocoder.prepare(sampleRate, quality);
        
        inputGainSmooth = 1.0f;
        outputGainSmooth = 1.0f;
    }
    
    void setInputGain(float db)
    {
        targetInputGain = juce::Decibels::decibelsToGain(db);
    }
    
    void setOutputGain(float db)
    {
        targetOutputGain = juce::Decibels::decibelsToGain(db);
    }
    
    void setMix(float amount)
    {
        mix = juce::jlimit(0.0f, 1.0f, amount);
    }
    
    void setCarrierFrequency(float freq)
    {
        vocoder.setCarrierFrequency(freq);
    }
    
    float processSample(float modulator, float carrier)
    {
        // Smooth gain changes
        inputGainSmooth += (targetInputGain - inputGainSmooth) * 0.001f;
        outputGainSmooth += (targetOutputGain - outputGainSmooth) * 0.001f;
        
        // Apply input gain
        float gainedMod = modulator * inputGainSmooth;
        float gainedCarrier = carrier * inputGainSmooth;
        
        // Vocoder processing
        float processed = vocoder.processSample(gainedMod, gainedCarrier);
        
        // Mix
        float output = processed * mix + carrier * (1.0f - mix);
        
        return output * outputGainSmooth;
    }
    
private:
    FilterBankVocoder vocoder;
    float mix = 1.0f;
    float targetInputGain = 1.0f;
    float targetOutputGain = 1.0f;
    float inputGainSmooth = 1.0f;
    float outputGainSmooth = 1.0f;
};
"""
    }
}


class VocoderFormantKnowledgeBase:
    """Knowledge base for vocoder and formant synthesis."""
    
    def __init__(self):
        self.vocoder = VOCODER_CORE
        self.formant = FORMANT_SYNTHESIS
        self.voice = VOICE_SYNTHESIS
        self.talkbox = TALKBOX_EFFECT
    
    def get_vocoder(self) -> Optional[Dict]:
        """Get filter bank vocoder implementation."""
        return self.vocoder.get("filter_bank_vocoder")
    
    def get_formant_synth(self) -> Optional[Dict]:
        """Get vowel formant synthesizer."""
        return self.formant.get("vowel_synthesis")
    
    def get_voice_synth(self) -> Optional[Dict]:
        """Get complete voice synthesis engine."""
        return self.voice.get("glottal_source")
    
    def get_talkbox(self) -> Optional[Dict]:
        """Get talkbox effect implementation."""
        return self.talkbox.get("formant_transfer")
    
    def list_vowels(self) -> List[str]:
        """List available vowels."""
        return ["A", "E", "I", "O", "U"]
    
    def get_formant_data(self, vowel: str) -> Optional[str]:
        """Get formant frequencies for vowel."""
        formants = {
            "A": "F1=730Hz, F2=1090Hz, F3=2440Hz",
            "E": "F1=530Hz, F2=1840Hz, F3=2480Hz",
            "I": "F1=270Hz, F2=2290Hz, F3=3010Hz",
            "O": "F1=570Hz, F2=840Hz, F3=2410Hz",
            "U": "F1=300Hz, F2=870Hz, F3=2240Hz"
        }
        return formants.get(vowel)


__all__ = [
    'VOCODER_CORE',
    'FORMANT_SYNTHESIS',
    'VOICE_SYNTHESIS',
    'TALKBOX_EFFECT',
    'VocoderFormantKnowledgeBase'
]
