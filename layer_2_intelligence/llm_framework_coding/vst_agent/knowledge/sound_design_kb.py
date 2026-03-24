"""
Sound Design Knowledge Base
Contains knowledge about sound design techniques and synthesis recipes
"""

class SoundDesignKnowledgeBase:
    """Knowledge base for sound design and synthesis techniques"""
    
    def __init__(self):
        self.knowledge = {
            "classic_synth_sounds": {
                "description": "Classic synthesizer sound patches and recipes",
                "features": [
                    "Bass patches with multiple oscillator configurations",
                    "Lead synth patches with various waveform combinations",
                    "Pad sounds with rich harmonic content",
                    "Specific parameter values for authentic recreations"
                ],
                "code": """
// Classic Bass Patches
class ClassicBassPatch {
public:
    struct MoogBass {
        // Oscillators
        float osc1_freq = 55.0f;  // A1
        float osc1_waveform = 0.0f;  // Sawtooth
        float osc2_freq = 54.5f;  // Slightly detuned
        float osc2_waveform = 0.0f;  // Sawtooth
        float osc_mix = 0.5f;
        
        // Filter (24dB/oct Lowpass)
        float filter_cutoff = 800.0f;
        float filter_resonance = 0.7f;
        float filter_envelope_amount = 3500.0f;
        
        // Envelopes
        struct FilterEnvelope {
            float attack = 0.001f;
            float decay = 0.3f;
            float sustain = 0.0f;
            float release = 0.1f;
        } filter_env;
        
        struct AmpEnvelope {
            float attack = 0.001f;
            float decay = 0.5f;
            float sustain = 0.6f;
            float release = 0.3f;
        } amp_env;
    };
    
    struct TB303Bass {
        // Oscillator
        float osc_freq = 110.0f;  // A2
        float osc_waveform = 0.5f;  // Square
        
        // Filter (18dB/oct Lowpass)
        float filter_cutoff = 500.0f;
        float filter_resonance = 0.8f;
        float filter_envelope_amount = 2000.0f;
        float filter_accent = 0.5f;
        
        // Envelopes
        struct Envelope {
            float decay = 0.2f;
            float accent_decay = 0.05f;
        } env;
        
        // Glide
        float glide_time = 0.1f;
    };
    
    struct ReeseBass {
        // Multiple detuned oscillators
        struct Oscillator {
            float freq_offset;
            float detune_cents;
            float phase;
        };
        
        std::vector<Oscillator> oscillators = {
            {0.0f, -7.0f, 0.0f},
            {0.0f, -3.5f, 0.25f},
            {0.0f, 0.0f, 0.5f},
            {0.0f, 3.5f, 0.75f},
            {0.0f, 7.0f, 0.0f}
        };
        
        // Filter
        float filter_cutoff = 400.0f;
        float filter_resonance = 0.3f;
        
        // Chorus
        float chorus_rate = 0.5f;
        float chorus_depth = 0.3f;
    };
};

// Classic Lead Patches
class ClassicLeadPatch {
public:
    struct MinimoogLead {
        // Oscillators
        float osc1_freq = 440.0f;  // A4
        float osc1_waveform = 0.0f;  // Sawtooth
        float osc2_freq = 440.0f;
        float osc2_waveform = 0.33f;  // Triangle
        float osc3_freq = 880.0f;  // +1 octave
        float osc3_waveform = 0.0f;  // Sawtooth
        float osc_mix[3] = {0.4f, 0.3f, 0.3f};
        
        // Filter
        float filter_cutoff = 2500.0f;
        float filter_resonance = 0.5f;
        float filter_envelope_amount = 4000.0f;
        
        // Envelopes
        struct FilterEnvelope {
            float attack = 0.01f;
            float decay = 0.8f;
            float sustain = 0.3f;
            float release = 0.5f;
        } filter_env;
        
        struct AmpEnvelope {
            float attack = 0.01f;
            float decay = 0.3f;
            float sustain = 0.7f;
            float release = 0.3f;
        } amp_env;
    };
    
    struct SupersawLead {
        // 7 detuned sawtooth oscillators
        struct Oscillator {
            float detune_cents;
            float mix;
        };
        
        std::vector<Oscillator> oscillators = {
            {0.0f, 0.3f},      // Center
            {-10.0f, 0.15f},   // Left near
            {10.0f, 0.15f},    // Right near
            {-20.0f, 0.1f},    // Left far
            {20.0f, 0.1f},     // Right far
            {-30.0f, 0.1f},    // Left extreme
            {30.0f, 0.1f}      // Right extreme
        };
        
        // Filter
        float filter_cutoff = 8000.0f;
        float filter_resonance = 0.2f;
        
        // Unison
        float unison_detune = 0.2f;
        float unison_spread = 0.5f;
    };
};

// Classic Pad Patches
class ClassicPadPatch {
public:
    struct StringsPad {
        // Oscillators (multiple per voice for richness)
        struct VoiceLayer {
            float freq_offset = 0.0f;
            float detune_cents = 0.0f;
            float waveform = 0.5f;  // PWM Square
            float pulse_width = 0.5f;
        };
        
        std::vector<VoiceLayer> layers = {
            {0.0f, -5.0f, 0.5f, 0.3f},
            {0.0f, 0.0f, 0.5f, 0.5f},
            {0.0f, 5.0f, 0.5f, 0.7f}
        };
        
        // Filter (gentle lowpass)
        float filter_cutoff = 3000.0f;
        float filter_resonance = 0.1f;
        
        // Envelopes (very slow)
        struct Envelope {
            float attack = 1.5f;
            float decay = 0.5f;
            float sustain = 0.8f;
            float release = 2.0f;
        } env;
        
        // Chorus/Ensemble
        float chorus_rate = 0.3f;
        float chorus_depth = 0.4f;
        float ensemble_detune = 0.02f;
    };
    
    struct VocoderPad {
        // Carrier (synth)
        struct Carrier {
            float waveform = 0.0f;  // Sawtooth
            int num_oscillators = 7;
            float detune = 0.1f;
        } carrier;
        
        // Modulator (noise or voice)
        struct Modulator {
            float noise_color = 0.5f;  // Pink noise
            float mix = 1.0f;
        } modulator;
        
        // Vocoder bands
        int num_bands = 16;
        float band_spacing = 1.5f;  // Octaves
        float band_width = 0.5f;
        
        // Formant shift
        float formant_shift = 0.0f;  // Semitones
    };
};
"""
            },
            
            "sound_layering": {
                "description": "Techniques for layering multiple sounds for richness and depth",
                "features": [
                    "Frequency-based layering strategies",
                    "Stereo width enhancement through layering",
                    "Phase coherence management",
                    "Dynamic layer mixing"
                ],
                "code": """
// Sound Layering System
class SoundLayeringSystem {
public:
    struct Layer {
        std::unique_ptr<AudioSource> source;
        float frequency_low;
        float frequency_high;
        float pan;
        float gain;
        bool solo;
        bool mute;
    };
    
    class FrequencyBasedLayering {
    public:
        void setupDrumLayers() {
            // Kick drum layering
            Layer kick_sub;
            kick_sub.frequency_low = 20.0f;
            kick_sub.frequency_high = 80.0f;
            kick_sub.pan = 0.0f;  // Center
            kick_sub.gain = 1.0f;
            
            Layer kick_punch;
            kick_punch.frequency_low = 80.0f;
            kick_punch.frequency_high = 300.0f;
            kick_punch.pan = 0.0f;
            kick_punch.gain = 0.8f;
            
            Layer kick_click;
            kick_click.frequency_low = 2000.0f;
            kick_click.frequency_high = 8000.0f;
            kick_click.pan = 0.0f;
            kick_kick.gain = 0.4f;
            
            layers.push_back(std::move(kick_sub));
            layers.push_back(std::move(kick_punch));
            layers.push_back(std::move(kick_click));
        }
        
        void setupBassLayers() {
            // Bass layering
            Layer bass_sub;
            bass_sub.frequency_low = 30.0f;
            bass_sub.frequency_high = 100.0f;
            bass_sub.pan = 0.0f;  // Mono sub
            bass_sub.gain = 1.0f;
            
            Layer bass_mid;
            bass_mid.frequency_low = 100.0f;
            bass_mid.frequency_high = 500.0f;
            bass_mid.pan = 0.0f;
            bass_mid.gain = 0.7f;
            
            Layer bass_high;
            bass_high.frequency_low = 500.0f;
            bass_high.frequency_high = 3000.0f;
            bass_high.pan = 0.2f;  // Slight width
            bass_high.gain = 0.5f;
            
            layers.push_back(std::move(bass_sub));
            layers.push_back(std::move(bass_mid));
            layers.push_back(std::move(bass_high));
        }
        
        void processBlock(AudioBuffer<float>& buffer) {
            for (auto& layer : layers) {
                if (layer.mute || layer.solo && !layer.solo) continue;
                
                // Apply frequency filtering
                applyBandpassFilter(layer, buffer);
                
                // Apply panning
                applyPan(layer, buffer);
                
                // Mix with gain
                buffer.applyGain(layer.gain);
            }
        }
        
    private:
        std::vector<Layer> layers;
    };
    
    class StereoWidthLayering {
    public:
        struct WidthLayer {
            float width;  // 0.0 = mono, 1.0 = full stereo
            float pan;
            float detune_cents;
        };
        
        void setupWideLeadSound() {
            // Center layer (main sound)
            WidthLayer center;
            center.width = 0.0f;
            center.pan = 0.0f;
            center.detune_cents = 0.0f;
            
            // Left layer (slight detune)
            WidthLayer left;
            left.width = 1.0f;
            left.pan = -0.5f;
            left.detune_cents = -10.0f;
            
            // Right layer (opposite detune)
            WidthLayer right;
            right.width = 1.0f;
            right.pan = 0.5f;
            right.detune_cents = 10.0f;
            
            width_layers.push_back(center);
            width_layers.push_back(left);
            width_layers.push_back(right);
        }
        
        void processWithHaasEffect(AudioBuffer<float>& buffer) {
            // Haas effect for stereo width (5-30ms delay)
            float delay_ms = 15.0f;
            int delay_samples = static_cast<int>(delay_ms * sample_rate / 1000.0f);
            
            // Delay right channel slightly
            for (int i = buffer.getNumSamples() - 1; i >= delay_samples; --i) {
                buffer.setSample(1, i, buffer.getSample(1, i - delay_samples));
            }
        }
        
    private:
        std::vector<WidthLayer> width_layers;
        double sample_rate;
    };
    
    class PhaseCoherentLayering {
    public:
        void alignPhases(std::vector<AudioBuffer<float>>& layers) {
            if (layers.empty()) return;
            
            // Find transient peaks in each layer
            std::vector<int> peak_positions;
            for (const auto& layer : layers) {
                peak_positions.push_back(findFirstPeak(layer));
            }
            
            // Align all layers to the earliest peak
            int reference_position = *std::min_element(
                peak_positions.begin(), peak_positions.end()
            );
            
            for (size_t i = 0; i < layers.size(); ++i) {
                int offset = peak_positions[i] - reference_position;
                if (offset > 0) {
                    shiftSamples(layers[i], -offset);
                }
            }
        }
        
        bool checkPhaseCoherence(const AudioBuffer<float>& layer1,
                                const AudioBuffer<float>& layer2) {
            // Calculate cross-correlation
            float correlation = calculateCrossCorrelation(layer1, layer2);
            
            // If correlation is negative, layers are out of phase
            if (correlation < -0.3f) {
                return false;
            }
            return true;
        }
        
        void invertPhase(AudioBuffer<float>& buffer) {
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch) {
                auto* channel_data = buffer.getWritePointer(ch);
                for (int i = 0; i < buffer.getNumSamples(); ++i) {
                    channel_data[i] *= -1.0f;
                }
            }
        }
        
    private:
        int findFirstPeak(const AudioBuffer<float>& buffer) {
            float max_value = 0.0f;
            int max_position = 0;
            
            auto* channel_data = buffer.getReadPointer(0);
            for (int i = 0; i < buffer.getNumSamples(); ++i) {
                float abs_value = std::abs(channel_data[i]);
                if (abs_value > max_value) {
                    max_value = abs_value;
                    max_position = i;
                }
            }
            return max_position;
        }
        
        float calculateCrossCorrelation(const AudioBuffer<float>& a,
                                       const AudioBuffer<float>& b) {
            float correlation = 0.0f;
            int num_samples = std::min(a.getNumSamples(), b.getNumSamples());
            
            for (int i = 0; i < num_samples; ++i) {
                correlation += a.getSample(0, i) * b.getSample(0, i);
            }
            
            return correlation / num_samples;
        }
        
        void shiftSamples(AudioBuffer<float>& buffer, int shift) {
            // Positive shift = delay, negative shift = advance
            if (shift == 0) return;
            
            for (int ch = 0; ch < buffer.getNumChannels(); ++ch) {
                auto* channel_data = buffer.getWritePointer(ch);
                
                if (shift > 0) {
                    // Shift right (delay)
                    for (int i = buffer.getNumSamples() - 1; i >= shift; --i) {
                        channel_data[i] = channel_data[i - shift];
                    }
                    // Zero the beginning
                    for (int i = 0; i < shift; ++i) {
                        channel_data[i] = 0.0f;
                    }
                } else {
                    // Shift left (advance)
                    int abs_shift = -shift;
                    for (int i = 0; i < buffer.getNumSamples() - abs_shift; ++i) {
                        channel_data[i] = channel_data[i + abs_shift];
                    }
                    // Zero the end
                    for (int i = buffer.getNumSamples() - abs_shift;
                         i < buffer.getNumSamples(); ++i) {
                        channel_data[i] = 0.0f;
                    }
                }
            }
        }
    };
};
"""
            },
            
            "effect_chains": {
                "description": "Common effect chain configurations for various sound types",
                "features": [
                    "Vocal effect chains with compression and EQ",
                    "Drum processing chains",
                    "Bass enhancement chains",
                    "Synth polish chains"
                ],
                "code": """
// Effect Chain Configurations
class EffectChainProcessor {
public:
    class VocalEffectChain {
    public:
        void setupChain() {
            // 1. High-pass filter (remove rumble)
            high_pass.setType(juce::dsp::FirstOrderTPTFilterType::highpass);
            high_pass.setCutoffFrequency(80.0f);
            
            // 2. De-esser (reduce sibilance)
            de_esser.threshold_db = -20.0f;
            de_esser.frequency = 6000.0f;
            de_esser.bandwidth = 2.0f;
            de_esser.ratio = 4.0f;
            
            // 3. Compressor (control dynamics)
            compressor.threshold_db = -18.0f;
            compressor.ratio = 3.0f;
            compressor.attack_ms = 5.0f;
            compressor.release_ms = 50.0f;
            compressor.knee_db = 3.0f;
            
            // 4. EQ (shape tone)
            eq_low_shelf.frequency = 200.0f;
            eq_low_shelf.gain_db = -3.0f;
            eq_low_shelf.q = 0.7f;
            
            eq_presence.frequency = 3000.0f;
            eq_presence.gain_db = 4.0f;
            eq_presence.q = 1.5f;
            
            eq_air.frequency = 10000.0f;
            eq_air.gain_db = 2.0f;
            eq_air.q = 0.7f;
            
            // 5. Saturation (add warmth)
            saturation.drive = 1.5f;
            saturation.type = SaturationType::Tube;
            
            // 6. Reverb (add space)
            reverb.room_size = 0.3f;
            reverb.damping = 0.5f;
            reverb.wet_level = 0.15f;
            reverb.dry_level = 1.0f;
            reverb.width = 0.8f;
            
            // 7. Delay (add depth)
            delay.delay_time_ms = 250.0f;
            delay.feedback = 0.3f;
            delay.wet_level = 0.2f;
        }
        
        void processBlock(AudioBuffer<float>& buffer) {
            // Process in order
            high_pass.process(buffer);
            de_esser.process(buffer);
            compressor.process(buffer);
            eq_low_shelf.process(buffer);
            eq_presence.process(buffer);
            eq_air.process(buffer);
            saturation.process(buffer);
            reverb.process(buffer);
            delay.process(buffer);
        }
        
    private:
        juce::dsp::FirstOrderTPTFilter<float> high_pass;
        DeEsser de_esser;
        Compressor compressor;
        ParametricEQ eq_low_shelf, eq_presence, eq_air;
        Saturation saturation;
        Reverb reverb;
        Delay delay;
    };
    
    class DrumEffectChain {
    public:
        void setupKickChain() {
            // 1. Gate (remove bleed)
            gate.threshold_db = -40.0f;
            gate.attack_ms = 0.1f;
            gate.hold_ms = 50.0f;
            gate.release_ms = 100.0f;
            
            // 2. EQ (shape punch)
            eq_sub.frequency = 60.0f;
            eq_sub.gain_db = 6.0f;
            eq_sub.q = 1.0f;
            
            eq_punch.frequency = 100.0f;
            eq_punch.gain_db = 3.0f;
            eq_punch.q = 1.2f;
            
            eq_click.frequency = 3000.0f;
            eq_click.gain_db = 4.0f;
            eq_click.q = 2.0f;
            
            // 3. Transient shaper
            transient_shaper.attack_gain = 1.5f;
            transient_shaper.sustain_gain = 0.8f;
            
            // 4. Compressor (glue)
            compressor.threshold_db = -12.0f;
            compressor.ratio = 4.0f;
            compressor.attack_ms = 10.0f;
            compressor.release_ms = 80.0f;
            
            // 5. Saturation (add harmonics)
            saturation.drive = 2.0f;
            saturation.type = SaturationType::Tape;
        }
        
        void setupSnareChain() {
            // 1. Gate
            gate.threshold_db = -35.0f;
            gate.attack_ms = 0.1f;
            gate.release_ms = 150.0f;
            
            // 2. EQ
            eq_body.frequency = 200.0f;
            eq_body.gain_db = -2.0f;
            eq_body.q = 1.0f;
            
            eq_crack.frequency = 2500.0f;
            eq_crack.gain_db = 5.0f;
            eq_crack.q = 2.0f;
            
            // 3. Compressor (parallel)
            parallel_compressor.threshold_db = -20.0f;
            parallel_compressor.ratio = 8.0f;
            parallel_compressor.attack_ms = 1.0f;
            parallel_compressor.release_ms = 100.0f;
            parallel_compressor.mix = 0.4f;
            
            // 4. Reverb (short room)
            reverb.room_size = 0.2f;
            reverb.decay_time = 0.8f;
            reverb.wet_level = 0.3f;
        }
        
    private:
        Gate gate;
        ParametricEQ eq_sub, eq_punch, eq_click, eq_body, eq_crack;
        TransientShaper transient_shaper;
        Compressor compressor, parallel_compressor;
        Saturation saturation;
        Reverb reverb;
    };
    
    class BassEffectChain {
    public:
        void setupChain() {
            // 1. High-pass filter (clean up low end)
            high_pass.setCutoffFrequency(30.0f);
            
            // 2. Multiband compression
            multiband.addBand(30.0f, 80.0f, -15.0f, 3.0f);   // Sub
            multiband.addBand(80.0f, 250.0f, -12.0f, 2.5f);  // Low
            multiband.addBand(250.0f, 2000.0f, -10.0f, 2.0f); // Mid
            
            // 3. Saturation (add harmonics for audibility on small speakers)
            saturation.drive = 1.8f;
            saturation.mix = 0.3f;
            saturation.type = SaturationType::Diode;
            
            // 4. EQ (final shaping)
            eq_fundamental.frequency = 100.0f;
            eq_fundamental.gain_db = 2.0f;
            eq_fundamental.q = 1.0f;
            
            eq_presence.frequency = 800.0f;
            eq_presence.gain_db = 3.0f;
            eq_presence.q = 2.0f;
            
            // 5. Limiter (prevent clipping)
            limiter.threshold_db = -1.0f;
            limiter.release_ms = 50.0f;
        }
        
    private:
        juce::dsp::FirstOrderTPTFilter<float> high_pass;
        MultibandCompressor multiband;
        Saturation saturation;
        ParametricEQ eq_fundamental, eq_presence;
        Limiter limiter;
    };
    
    class SynthEffectChain {
    public:
        void setupPolishChain() {
            // 1. Chorus (add movement)
            chorus.rate = 0.5f;
            chorus.depth = 0.3f;
            chorus.feedback = 0.2f;
            chorus.mix = 0.3f;
            
            // 2. Phaser (add character)
            phaser.rate = 0.3f;
            phaser.depth = 0.5f;
            phaser.feedback = 0.4f;
            phaser.stages = 4;
            phaser.mix = 0.2f;
            
            // 3. EQ (brighten)
            eq_high_shelf.frequency = 8000.0f;
            eq_high_shelf.gain_db = 3.0f;
            eq_high_shelf.q = 0.7f;
            
            // 4. Stereo widener
            stereo_widener.width = 1.3f;
            stereo_widener.preserve_bass = true;
            stereo_widener.bass_frequency = 200.0f;
            
            // 5. Reverb (add space)
            reverb.room_size = 0.4f;
            reverb.damping = 0.6f;
            reverb.wet_level = 0.2f;
            reverb.width = 1.0f;
        }
        
    private:
        Chorus chorus;
        Phaser phaser;
        ParametricEQ eq_high_shelf;
        StereoWidener stereo_widener;
        Reverb reverb;
    };
};
"""
            },
            
            "synthesis_recipes": {
                "description": "Step-by-step synthesis recipes for common sound types",
                "features": [
                    "Detailed parameter settings for specific sounds",
                    "Modulation routing configurations",
                    "Effect processing recommendations",
                    "Real-world sound recreation recipes"
                ],
                "code": """
// Synthesis Recipes
class SynthesisRecipes {
public:
    struct Recipe {
        std::string name;
        std::string description;
        std::map<std::string, float> parameters;
        std::vector<std::string> steps;
    };
    
    class LeadSynthRecipes {
    public:
        Recipe createPluckLead() {
            Recipe recipe;
            recipe.name = "Pluck Lead";
            recipe.description = "Bright, percussive lead sound";
            
            // Oscillators
            recipe.parameters["osc1_waveform"] = 0.0f;  // Sawtooth
            recipe.parameters["osc1_octave"] = 0.0f;
            recipe.parameters["osc2_waveform"] = 0.33f;  // Triangle
            recipe.parameters["osc2_octave"] = 1.0f;  // +1 octave
            recipe.parameters["osc2_detune"] = 0.05f;
            recipe.parameters["osc_mix"] = 0.5f;
            
            // Filter
            recipe.parameters["filter_type"] = 0.0f;  // Lowpass
            recipe.parameters["filter_cutoff"] = 5000.0f;
            recipe.parameters["filter_resonance"] = 0.3f;
            recipe.parameters["filter_env_amount"] = 8000.0f;
            
            // Filter Envelope (fast attack, quick decay)
            recipe.parameters["filter_attack"] = 0.001f;
            recipe.parameters["filter_decay"] = 0.1f;
            recipe.parameters["filter_sustain"] = 0.0f;
            recipe.parameters["filter_release"] = 0.1f;
            
            // Amp Envelope (plucky)
            recipe.parameters["amp_attack"] = 0.001f;
            recipe.parameters["amp_decay"] = 0.3f;
            recipe.parameters["amp_sustain"] = 0.0f;
            recipe.parameters["amp_release"] = 0.1f;
            
            recipe.steps = {
                "1. Set oscillator 1 to sawtooth at base pitch",
                "2. Set oscillator 2 to triangle one octave up",
                "3. Mix oscillators equally",
                "4. Set filter cutoff to 5000 Hz with moderate resonance",
                "5. Apply fast filter envelope with no sustain",
                "6. Apply plucky amp envelope with quick decay",
                "7. Add chorus effect for width (rate: 0.5Hz, depth: 30%)",
                "8. Add short reverb for space (room: 0.2, wet: 15%)"
            };
            
            return recipe;
        }
        
        Recipe createAcidLead() {
            Recipe recipe;
            recipe.name = "Acid Lead";
            recipe.description = "TB-303 style acid lead";
            
            // Oscillator
            recipe.parameters["osc_waveform"] = 0.5f;  // Square
            recipe.parameters["osc_octave"] = 0.0f;
            
            // Filter (18dB/oct lowpass)
            recipe.parameters["filter_cutoff"] = 800.0f;
            recipe.parameters["filter_resonance"] = 0.85f;  // High resonance!
            recipe.parameters["filter_env_amount"] = 4000.0f;
            
            // Filter Envelope
            recipe.parameters["filter_decay"] = 0.2f;
            
            // Amp Envelope
            recipe.parameters["amp_attack"] = 0.001f;
            recipe.parameters["amp_decay"] = 0.5f;
            recipe.parameters["amp_sustain"] = 0.5f;
            recipe.parameters["amp_release"] = 0.1f;
            
            // Glide
            recipe.parameters["glide_time"] = 0.05f;
            
            // Accent
            recipe.parameters["accent_amount"] = 0.6f;
            
            recipe.steps = {
                "1. Use square wave oscillator",
                "2. Set filter resonance very high (85%)",
                "3. Apply heavy filter envelope modulation",
                "4. Use short decay envelope on filter",
                "5. Enable glide with short time (50ms)",
                "6. Add accent control for emphasis",
                "7. Optional: Add overdrive for grit",
                "8. Optional: Add delay for depth (tempo-synced)"
            };
            
            return recipe;
        }
    };
    
    class PadSynthRecipes {
    public:
        Recipe createLushPad() {
            Recipe recipe;
            recipe.name = "Lush Pad";
            recipe.description = "Rich, evolving pad sound";
            
            // Oscillators (multiple layers)
            recipe.parameters["osc1_waveform"] = 0.0f;  // Saw
            recipe.parameters["osc1_detune"] = -0.05f;
            recipe.parameters["osc2_waveform"] = 0.0f;  // Saw
            recipe.parameters["osc2_detune"] = 0.05f;
            recipe.parameters["osc3_waveform"] = 0.5f;  // Square/PWM
            recipe.parameters["osc3_pulse_width"] = 0.3f;
            recipe.parameters["osc3_octave"] = 1.0f;
            
            // Filter
            recipe.parameters["filter_cutoff"] = 3000.0f;
            recipe.parameters["filter_resonance"] = 0.2f;
            recipe.parameters["filter_env_amount"] = 2000.0f;
            
            // Envelopes (slow)
            recipe.parameters["filter_attack"] = 2.0f;
            recipe.parameters["filter_decay"] = 1.0f;
            recipe.parameters["filter_sustain"] = 0.7f;
            recipe.parameters["filter_release"] = 3.0f;
            
            recipe.parameters["amp_attack"] = 1.5f;
            recipe.parameters["amp_decay"] = 0.5f;
            recipe.parameters["amp_sustain"] = 0.8f;
            recipe.parameters["amp_release"] = 2.5f;
            
            // Modulation
            recipe.parameters["lfo1_rate"] = 0.2f;  // Slow
            recipe.parameters["lfo1_to_filter"] = 0.3f;
            recipe.parameters["lfo2_rate"] = 0.15f;
            recipe.parameters["lfo2_to_pulse_width"] = 0.4f;
            
            recipe.steps = {
                "1. Stack 3 oscillators with slight detuning",
                "2. Use PWM on one oscillator with LFO modulation",
                "3. Apply slow filter envelope (2s attack)",
                "4. Add slow LFO to filter cutoff for movement",
                "5. Apply slow amp envelope",
                "6. Add chorus with slow rate (0.3Hz, 40% depth)",
                "7. Add ensemble effect for thickness",
                "8. Add large reverb (room: 0.6, wet: 30%)"
            };
            
            return recipe;
        }
        
        Recipe createBrassPad() {
            Recipe recipe;
            recipe.name = "Brass Pad";
            recipe.description = "Warm, brass-like pad";
            
            // Oscillators
            recipe.parameters["osc1_waveform"] = 0.0f;  // Sawtooth
            recipe.parameters["osc2_waveform"] = 0.0f;  // Sawtooth
            recipe.parameters["osc2_detune"] = 0.03f;
            recipe.parameters["osc3_waveform"] = 0.0f;  // Sawtooth
            recipe.parameters["osc3_detune"] = -0.03f;
            
            // Filter
            recipe.parameters["filter_cutoff"] = 2000.0f;
            recipe.parameters["filter_resonance"] = 0.4f;
            recipe.parameters["filter_env_amount"] = 1500.0f;
            
            // Envelopes
            recipe.parameters["filter_attack"] = 0.8f;
            recipe.parameters["filter_decay"] = 0.3f;
            recipe.parameters["filter_sustain"] = 0.6f;
            recipe.parameters["filter_release"] = 1.0f;
            
            recipe.parameters["amp_attack"] = 0.5f;
            recipe.parameters["amp_decay"] = 0.2f;
            recipe.parameters["amp_sustain"] = 0.7f;
            recipe.parameters["amp_release"] = 0.8f;
            
            // Vibrato
            recipe.parameters["lfo_rate"] = 5.5f;
            recipe.parameters["lfo_to_pitch"] = 0.05f;
            recipe.parameters["lfo_delay"] = 0.5f;  // Delayed vibrato
            
            recipe.steps = {
                "1. Stack 3 sawtooth oscillators with slight detuning",
                "2. Set medium-fast attack on envelopes (0.5-0.8s)",
                "3. Add delayed vibrato (5.5Hz, starts after 0.5s)",
                "4. Apply moderate filter resonance",
                "5. Add tube saturation for warmth",
                "6. Apply subtle chorus",
                "7. Add room reverb (room: 0.3, wet: 20%)"
            };
            
            return recipe;
        }
    };
    
    class BassRecipes {
    public:
        Recipe createSubBass() {
            Recipe recipe;
            recipe.name = "Sub Bass";
            recipe.description = "Clean sub-bass with harmonics control";
            
            // Oscillator
            recipe.parameters["osc_waveform"] = 1.0f;  // Sine wave
            recipe.parameters["osc_octave"] = -1.0f;  // One octave down
            
            // Sub-oscillator
            recipe.parameters["sub_osc_level"] = 0.4f;
            recipe.parameters["sub_osc_octave"] = -2.0f;
            
            // Filter (gentle lowpass)
            recipe.parameters["filter_cutoff"] = 100.0f;
            recipe.parameters["filter_resonance"] = 0.1f;
            
            // Envelopes
            recipe.parameters["amp_attack"] = 0.005f;
            recipe.parameters["amp_decay"] = 0.3f;
            recipe.parameters["amp_sustain"] = 0.8f;
            recipe.parameters["amp_release"] = 0.5f;
            
            // Saturation (for harmonics on small speakers)
            recipe.parameters["saturation_amount"] = 0.2f;
            recipe.parameters["saturation_mix"] = 0.3f;
            
            recipe.steps = {
                "1. Use pure sine wave oscillator",
                "2. Add sub-oscillator for depth",
                "3. Apply gentle lowpass filter at 100Hz",
                "4. Use fast attack, medium decay envelope",
                "5. Add subtle saturation (30% mix) for audibility",
                "6. Keep mono below 120Hz",
                "7. Optional: Add sidechain compression to kick"
            };
            
            return recipe;
        }
    };
};
"""
            }
        }
    
    def get_knowledge(self, category: str) -> dict:
        """Retrieve knowledge for a specific category"""
        return self.knowledge.get(category, {})
    
    def get_all_categories(self) -> list:
        """Get list of all knowledge categories"""
        return list(self.knowledge.keys())
