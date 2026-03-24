"""JUCE GUI Framework Knowledge Base.

Modern JUCE GUI implementations:
- Custom components (rotary knobs, sliders, buttons, meters)
- Parameter attachments and bindings
- Flexible layout managers (FlexBox, Grid, responsive)
- Modern look and feel with theming
- Animation system with easing curves
- Component lifecycle and state management

Based on modern JUCE patterns and React-JUCE concepts.
"""

from typing import Dict, List, Optional

# Custom Components
CUSTOM_COMPONENTS = {
    "rotary_knob": {
        "description": "Rotary knob with custom rendering and value display",
        "features": ["Smooth rotation", "Value label", "Custom look and feel", "Mouse drag"],
        "code": """
class RotaryKnob : public juce::Slider
{
public:
    RotaryKnob()
    {
        setSliderStyle(juce::Slider::RotaryHorizontalVerticalDrag);
        setTextBoxStyle(juce::Slider::TextBoxBelow, false, 80, 20);
        setRotaryParameters(
            juce::MathConstants<float>::pi * 1.25f,  // Start angle
            juce::MathConstants<float>::pi * 2.75f,  // End angle
            true                                      // Stop at end
        );
    }
    
    void paint(juce::Graphics& g) override
    {
        auto bounds = getLocalBounds().toFloat();
        auto center = bounds.getCentre();
        auto radius = juce::jmin(bounds.getWidth(), bounds.getHeight()) / 2.0f - 10.0f;
        
        // Track background
        g.setColour(juce::Colours::darkgrey);
        g.fillEllipse(center.x - radius, center.y - radius, radius * 2.0f, radius * 2.0f);
        
        // Value arc
        auto toAngle = getRotaryParameters().startAngleRadians +
                      (getRotaryParameters().endAngleRadians - getRotaryParameters().startAngleRadians) *
                      valueToProportionOfLength(getValue());
        
        juce::Path valueArc;
        valueArc.addCentredArc(
            center.x, center.y,
            radius, radius,
            0.0f,
            getRotaryParameters().startAngleRadians,
            toAngle,
            true
        );
        
        g.setColour(juce::Colour(0xff4a9eff));
        g.strokePath(valueArc, juce::PathStrokeType(3.0f));
        
        // Pointer
        juce::Path pointer;
        pointer.addRectangle(-2.0f, -radius + 4.0f, 4.0f, radius * 0.4f);
        
        g.setColour(juce::Colours::white);
        g.fillPath(pointer, juce::AffineTransform::rotation(toAngle).translated(center.x, center.y));
        
        // Center dot
        g.setColour(juce::Colours::black);
        g.fillEllipse(center.x - 4.0f, center.y - 4.0f, 8.0f, 8.0f);
    }
    
    void mouseDown(const juce::MouseEvent& e) override
    {
        mouseDragStartValue = getValue();
        juce::Slider::mouseDown(e);
    }
    
    void mouseDrag(const juce::MouseEvent& e) override
    {
        auto sensitivity = 0.005f;
        auto newValue = mouseDragStartValue + e.getDistanceFromDragStartY() * -sensitivity * (getMaximum() - getMinimum());
        setValue(juce::jlimit(getMinimum(), getMaximum(), newValue), juce::sendNotificationSync);
    }
    
private:
    double mouseDragStartValue = 0.0;
};
"""
    },
    "vu_meter": {
        "description": "VU meter with peak hold and smooth ballistics",
        "features": ["RMS averaging", "Peak hold (2 seconds)", "Color gradients", "dBFS scale"],
        "code": """
class VUMeter : public juce::Component, public juce::Timer
{
public:
    VUMeter()
    {
        startTimerHz(60);  // 60 FPS refresh
    }
    
    void setLevel(float newLevel)
    {
        // RMS smoothing
        currentLevel = currentLevel * 0.7f + newLevel * 0.3f;
        
        // Peak detection
        if (newLevel > peakLevel)
        {
            peakLevel = newLevel;
            peakHoldCounter = peakHoldTime;
        }
    }
    
    void paint(juce::Graphics& g) override
    {
        auto bounds = getLocalBounds().toFloat();
        
        // Background
        g.setColour(juce::Colour(0xff1a1a1a));
        g.fillRect(bounds);
        
        // Convert to dB
        float currentDb = juce::Decibels::gainToDecibels(currentLevel, -60.0f);
        float peakDb = juce::Decibels::gainToDecibels(peakLevel, -60.0f);
        
        // Map to display range (-60dB to 0dB)
        float levelHeight = juce::jmap(currentDb, -60.0f, 0.0f, 0.0f, bounds.getHeight());
        float peakHeight = juce::jmap(peakDb, -60.0f, 0.0f, 0.0f, bounds.getHeight());
        
        // Level bar with gradient
        juce::ColourGradient gradient(
            juce::Colour(0xff00ff00), bounds.getX(), bounds.getBottom(),
            juce::Colour(0xffff0000), bounds.getX(), bounds.getY(),
            false
        );
        gradient.addColour(0.7, juce::Colour(0xffffff00));
        
        g.setGradientFill(gradient);
        g.fillRect(bounds.getX(), bounds.getBottom() - levelHeight, bounds.getWidth(), levelHeight);
        
        // Peak line
        g.setColour(juce::Colours::white);
        g.fillRect(bounds.getX(), bounds.getBottom() - peakHeight - 2.0f, bounds.getWidth(), 2.0f);
        
        // Scale markings
        g.setColour(juce::Colours::grey);
        for (float db = -60.0f; db <= 0.0f; db += 10.0f)
        {
            float y = bounds.getBottom() - juce::jmap(db, -60.0f, 0.0f, 0.0f, bounds.getHeight());
            g.drawLine(bounds.getX(), y, bounds.getRight(), y, 1.0f);
            
            g.drawText(juce::String(static_cast<int>(db)), 
                      bounds.getRight() + 5, y - 7, 30, 14,
                      juce::Justification::centredLeft);
        }
    }
    
    void timerCallback() override
    {
        // Peak hold decay
        if (peakHoldCounter > 0)
            peakHoldCounter--;
        else
            peakLevel *= 0.95f;  // Slow decay
        
        repaint();
    }
    
private:
    float currentLevel = 0.0f;
    float peakLevel = 0.0f;
    int peakHoldCounter = 0;
    int peakHoldTime = 120;  // 2 seconds at 60 FPS
};
"""
    }
}

# Parameter Attachments
PARAMETER_ATTACHMENTS = {
    "slider_attachment": {
        "description": "Bind slider to AudioProcessorValueTreeState parameter",
        "code": """
class ParameterBoundSlider
{
public:
    ParameterBoundSlider(
        juce::AudioProcessorValueTreeState& apvts,
        const juce::String& parameterID,
        juce::Slider& slider
    )
    {
        attachment = std::make_unique<juce::AudioProcessorValueTreeState::SliderAttachment>(
            apvts, parameterID, slider
        );
        
        // Setup slider from parameter
        auto* param = apvts.getParameter(parameterID);
        if (param != nullptr)
        {
            slider.setRange(param->getNormalisableRange().start,
                          param->getNormalisableRange().end);
            slider.setValue(param->getValue(), juce::dontSendNotification);
        }
    }
    
private:
    std::unique_ptr<juce::AudioProcessorValueTreeState::SliderAttachment> attachment;
};

// Usage example:
// ParameterBoundSlider cutoffSlider(apvts, "cutoff", mySlider);
"""
    },
    "smoothed_parameter": {
        "description": "Smoothed parameter changes for audio-rate interpolation",
        "code": """
class SmoothedParameter
{
public:
    void prepare(double sampleRate, float rampLengthMs = 50.0f)
    {
        smoothedValue.reset(sampleRate, rampLengthMs / 1000.0f);
    }
    
    void setTargetValue(float newTarget)
    {
        smoothedValue.setTargetValue(newTarget);
    }
    
    float getNextValue()
    {
        return smoothedValue.getNextValue();
    }
    
    void skip(int numSamples)
    {
        smoothedValue.skip(numSamples);
    }
    
private:
    juce::SmoothedValue<float> smoothedValue;
};
"""
    }
}

# Layout Managers
LAYOUT_MANAGERS = {
    "flexbox_layout": {
        "description": "CSS Flexbox-style layout manager",
        "code": """
class FlexBoxLayout
{
public:
    enum Direction { Row, Column };
    enum Justify { FlexStart, FlexEnd, Center, SpaceBetween, SpaceAround };
    enum Align { AlignStart, AlignEnd, AlignCenter, Stretch };
    
    FlexBoxLayout(Direction dir = Row)
    {
        flexBox.flexDirection = (dir == Row) ? 
            juce::FlexBox::Direction::row : 
            juce::FlexBox::Direction::column;
    }
    
    void setJustifyContent(Justify justify)
    {
        switch (justify)
        {
            case FlexStart: 
                flexBox.justifyContent = juce::FlexBox::JustifyContent::flexStart; 
                break;
            case FlexEnd: 
                flexBox.justifyContent = juce::FlexBox::JustifyContent::flexEnd; 
                break;
            case Center: 
                flexBox.justifyContent = juce::FlexBox::JustifyContent::center; 
                break;
            case SpaceBetween: 
                flexBox.justifyContent = juce::FlexBox::JustifyContent::spaceBetween; 
                break;
            case SpaceAround: 
                flexBox.justifyContent = juce::FlexBox::JustifyContent::spaceAround; 
                break;
        }
    }
    
    void addItem(juce::Component& component, float flexGrow = 1.0f, float flexShrink = 1.0f)
    {
        flexBox.items.add(juce::FlexItem(component)
            .withFlex(flexGrow, flexShrink)
            .withMargin(juce::FlexItem::Margin(5.0f)));
    }
    
    void performLayout(juce::Rectangle<int> bounds)
    {
        flexBox.performLayout(bounds);
    }
    
private:
    juce::FlexBox flexBox;
};

// Usage:
// FlexBoxLayout layout(FlexBoxLayout::Row);
// layout.setJustifyContent(FlexBoxLayout::SpaceBetween);
// layout.addItem(knob1, 1.0f);
// layout.addItem(knob2, 1.0f);
// layout.performLayout(getLocalBounds());
"""
    },
    "grid_layout": {
        "description": "Grid layout with rows and columns",
        "code": """
class GridLayout
{
public:
    GridLayout(int numRows, int numCols)
        : rows(numRows), cols(numCols)
    {
        grid.templateRows.clear();
        grid.templateColumns.clear();
        
        for (int i = 0; i < numRows; ++i)
            grid.templateRows.add(juce::Grid::TrackInfo(1_fr));
        
        for (int i = 0; i < numCols; ++i)
            grid.templateColumns.add(juce::Grid::TrackInfo(1_fr));
        
        grid.setGap(juce::Grid::Px(10));
    }
    
    void addItem(juce::Component& component)
    {
        grid.items.add(juce::GridItem(component));
    }
    
    void addItemAt(juce::Component& component, int row, int col, int rowSpan = 1, int colSpan = 1)
    {
        grid.items.add(
            juce::GridItem(component)
                .withArea(row + 1, col + 1, row + 1 + rowSpan, col + 1 + colSpan)
        );
    }
    
    void performLayout(juce::Rectangle<int> bounds)
    {
        grid.performLayout(bounds);
    }
    
private:
    juce::Grid grid;
    int rows, cols;
};
"""
    }
}

# Look and Feel
LOOK_AND_FEEL = {
    "modern_look_and_feel": {
        "description": "Modern flat design with custom theming",
        "code": """
class ModernLookAndFeel : public juce::LookAndFeel_V4
{
public:
    ModernLookAndFeel()
    {
        // Color scheme
        setColour(juce::Slider::thumbColourId, juce::Colour(0xff4a9eff));
        setColour(juce::Slider::trackColourId, juce::Colour(0xff2c3e50));
        setColour(juce::Slider::backgroundColourId, juce::Colour(0xff1a1a1a));
        setColour(juce::TextButton::buttonColourId, juce::Colour(0xff34495e));
        setColour(juce::TextButton::textColourOffId, juce::Colours::white);
    }
    
    void drawRotarySlider(juce::Graphics& g, int x, int y, int width, int height,
                         float sliderPos, float rotaryStartAngle, float rotaryEndAngle,
                         juce::Slider& slider) override
    {
        auto bounds = juce::Rectangle<float>(x, y, width, height);
        auto center = bounds.getCentre();
        auto radius = juce::jmin(bounds.getWidth(), bounds.getHeight()) / 2.0f - 10.0f;
        
        // Draw track
        g.setColour(juce::Colour(0xff2c3e50));
        g.fillEllipse(center.x - radius, center.y - radius, radius * 2.0f, radius * 2.0f);
        
        // Draw value arc
        auto toAngle = rotaryStartAngle + sliderPos * (rotaryEndAngle - rotaryStartAngle);
        
        juce::Path valueArc;
        valueArc.addCentredArc(center.x, center.y, radius - 2, radius - 2,
                              0.0f, rotaryStartAngle, toAngle, true);
        
        juce::ColourGradient gradient(
            juce::Colour(0xff00d4ff), center.x, center.y - radius,
            juce::Colour(0xff4a9eff), center.x, center.y + radius,
            false
        );
        g.setGradientFill(gradient);
        g.strokePath(valueArc, juce::PathStrokeType(4.0f));
        
        // Draw pointer
        juce::Path pointer;
        pointer.addRectangle(-3.0f, -radius + 8.0f, 6.0f, radius * 0.5f);
        g.setColour(juce::Colours::white);
        g.fillPath(pointer, juce::AffineTransform::rotation(toAngle).translated(center.x, center.y));
    }
    
    void drawLinearSlider(juce::Graphics& g, int x, int y, int width, int height,
                         float sliderPos, float minSliderPos, float maxSliderPos,
                         const juce::Slider::SliderStyle style, juce::Slider& slider) override
    {
        auto trackBounds = juce::Rectangle<float>(x, y, width, height).reduced(5.0f);
        
        // Background track
        g.setColour(juce::Colour(0xff2c3e50));
        g.fillRoundedRectangle(trackBounds, 3.0f);
        
        // Fill to current value
        auto fillBounds = trackBounds.withWidth(sliderPos - trackBounds.getX());
        
        juce::ColourGradient gradient(
            juce::Colour(0xff00d4ff), fillBounds.getX(), fillBounds.getCentreY(),
            juce::Colour(0xff4a9eff), fillBounds.getRight(), fillBounds.getCentreY(),
            false
        );
        g.setGradientFill(gradient);
        g.fillRoundedRectangle(fillBounds, 3.0f);
        
        // Thumb
        g.setColour(juce::Colours::white);
        auto thumbSize = 16.0f;
        g.fillEllipse(sliderPos - thumbSize / 2, trackBounds.getCentreY() - thumbSize / 2,
                     thumbSize, thumbSize);
    }
};
"""
    }
}

# Animation System
ANIMATION_SYSTEM = {
    "value_animator": {
        "description": "Smooth value animation with easing curves",
        "easing_functions": [
            "Linear", "EaseInQuad", "EaseOutQuad", "EaseInOutQuad",
            "EaseInCubic", "EaseOutCubic", "EaseInOutCubic",
            "EaseInElastic", "EaseOutElastic", "EaseOutBounce"
        ],
        "code": """
class ValueAnimator : public juce::Timer
{
public:
    enum EasingType
    {
        Linear,
        EaseInQuad,
        EaseOutQuad,
        EaseInOutQuad,
        EaseInElastic,
        EaseOutElastic,
        EaseOutBounce
    };
    
    using Callback = std::function<void(float)>;
    
    ValueAnimator(float start, float end, int durationMs, EasingType easing, Callback callback)
        : startValue(start)
        , endValue(end)
        , duration(durationMs)
        , easingType(easing)
        , updateCallback(callback)
    {
        startTimerHz(60);
    }
    
    void timerCallback() override
    {
        elapsedMs += 1000 / 60;
        
        if (elapsedMs >= duration)
        {
            updateCallback(endValue);
            stopTimer();
            return;
        }
        
        float t = static_cast<float>(elapsedMs) / duration;
        float easedValue = applyEasing(t);
        float currentValue = startValue + (endValue - startValue) * easedValue;
        
        updateCallback(currentValue);
    }
    
private:
    float applyEasing(float t)
    {
        switch (easingType)
        {
            case Linear:
                return t;
            
            case EaseInQuad:
                return t * t;
            
            case EaseOutQuad:
                return t * (2.0f - t);
            
            case EaseInOutQuad:
                return t < 0.5f ? 2.0f * t * t : -1.0f + (4.0f - 2.0f * t) * t;
            
            case EaseInElastic:
            {
                float c4 = (2.0f * juce::MathConstants<float>::pi) / 3.0f;
                return t == 0.0f ? 0.0f : t == 1.0f ? 1.0f :
                    -std::pow(2.0f, 10.0f * t - 10.0f) * std::sin((t * 10.0f - 10.75f) * c4);
            }
            
            case EaseOutElastic:
            {
                float c4 = (2.0f * juce::MathConstants<float>::pi) / 3.0f;
                return t == 0.0f ? 0.0f : t == 1.0f ? 1.0f :
                    std::pow(2.0f, -10.0f * t) * std::sin((t * 10.0f - 0.75f) * c4) + 1.0f;
            }
            
            case EaseOutBounce:
            {
                float n1 = 7.5625f;
                float d1 = 2.75f;
                
                if (t < 1.0f / d1)
                    return n1 * t * t;
                else if (t < 2.0f / d1)
                    return n1 * (t -= 1.5f / d1) * t + 0.75f;
                else if (t < 2.5f / d1)
                    return n1 * (t -= 2.25f / d1) * t + 0.9375f;
                else
                    return n1 * (t -= 2.625f / d1) * t + 0.984375f;
            }
            
            default:
                return t;
        }
    }
    
    float startValue, endValue;
    int duration, elapsedMs = 0;
    EasingType easingType;
    Callback updateCallback;
};

// Usage:
// auto animator = std::make_unique<ValueAnimator>(
//     0.0f, 1.0f, 500, ValueAnimator::EaseOutElastic,
//     [this](float value) { myComponent.setAlpha(value); }
// );
"""
    }
}


class GUIKnowledgeBase:
    """Knowledge base for JUCE GUI framework."""
    
    def __init__(self):
        self.components = CUSTOM_COMPONENTS
        self.attachments = PARAMETER_ATTACHMENTS
        self.layouts = LAYOUT_MANAGERS
        self.look_and_feel = LOOK_AND_FEEL
        self.animation = ANIMATION_SYSTEM
    
    def get_component(self, component_type: str) -> Optional[Dict]:
        """Get custom component implementation."""
        return self.components.get(component_type)
    
    def get_attachment(self, attachment_type: str) -> Optional[Dict]:
        """Get parameter attachment implementation."""
        return self.attachments.get(attachment_type)
    
    def get_layout_manager(self, layout_type: str) -> Optional[Dict]:
        """Get layout manager implementation."""
        return self.layouts.get(layout_type)
    
    def get_look_and_feel(self) -> Optional[Dict]:
        """Get modern look and feel implementation."""
        return self.look_and_feel.get("modern_look_and_feel")
    
    def get_animator(self) -> Optional[Dict]:
        """Get value animator implementation."""
        return self.animation.get("value_animator")
    
    def list_components(self) -> List[str]:
        """List available custom components."""
        return list(self.components.keys())
    
    def list_easing_functions(self) -> List[str]:
        """List available easing functions."""
        animator = self.animation.get("value_animator", {})
        return animator.get("easing_functions", [])


__all__ = [
    'CUSTOM_COMPONENTS',
    'PARAMETER_ATTACHMENTS',
    'LAYOUT_MANAGERS',
    'LOOK_AND_FEEL',
    'ANIMATION_SYSTEM',
    'GUIKnowledgeBase'
]
