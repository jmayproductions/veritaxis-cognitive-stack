"""
Detection Layer Demo - Section 2 in action.
Shows multi-signal detection with confidence scoring.
"""

import time
import random
from datetime import datetime
from ffap.detection import (
    MetricsDetector,
    SemanticDetector,
    BehavioralDetector,
    SilenceDetector,
)
from ffap.multi_signal import MultiSignalDetector, DetectionOrchestrator


def demo_metrics_detection():
    """Demonstrate metrics detection with rate-of-change."""
    print("=" * 80)
    print("DEMO 1: Metrics Detection (Rate-of-Change)")
    print("=" * 80)

    detector = MetricsDetector()

    # Simulate gradual memory leak
    print("\nSimulating gradual memory leak...")
    print("Memory usage gradually increasing (should trigger slope detection):\n")

    for i in range(10):
        memory_mb = 1000 + i * 150  # Increasing by 150MB each time
        event = detector.detect("memory_mb", memory_mb, "api_server")

        print(f"  Time {i}: memory={memory_mb}MB", end="")

        if event:
            print(f" -> ⚠️  DETECTED: {event.failure_type}")
            print(f"     Severity: {event.severity}")
            print(f"     Confidence: {event.confidence}")
            print(f"     Slope: {event.context.get('slope', 'N/A')}")
            break
        else:
            print(" -> ✓ OK")

        time.sleep(0.1)

    print("\n")


def demo_semantic_detection():
    """Demonstrate semantic detection with confidence decay."""
    print("=" * 80)
    print("DEMO 2: Semantic Detection (AI Confidence Decay)")
    print("=" * 80)

    detector = SemanticDetector()

    # Simulate declining confidence
    print("\nSimulating AI model confidence decay...")
    print("(Early warning before hallucination occurs)\n")

    confidences = [0.95, 0.92, 0.87, 0.81, 0.74, 0.65]

    for i, conf in enumerate(confidences):
        event = detector.detect_low_confidence(
            component="chatbot_agent",
            output=f"Sample response {i}...",
            confidence=conf,
            model_metadata={"model": "gpt-4", "temperature": 0.7},
        )

        print(f"  Request {i}: confidence={conf:.2f}", end="")

        if event:
            print(f" -> ⚠️  DETECTED: {event.failure_type}")
            print(f"     Severity: {event.severity}")
            print(f"     Confidence: {event.confidence}")
            print(f"     Action: {event.suggested_action}")

            if event.failure_type == "confidence_decay":
                print(f"     Rationale: {event.context['rationale']}")
            break
        else:
            print(" -> ✓ OK")

        time.sleep(0.1)

    print("\n")


def demo_behavioral_detection():
    """Demonstrate behavioral detection with recursion guard."""
    print("=" * 80)
    print("DEMO 3: Behavioral Detection (Runaway Recursion)")
    print("=" * 80)

    detector = BehavioralDetector()

    # Simulate runaway recursion
    print("\nSimulating runaway agent recursion...")
    print("(Catches infinite loops before stack overflow)\n")

    call_stack = []
    for i in range(6):
        call_stack.append("process_user_request")
        event = detector.detect_recursion("agent_executor", "process_user_request", call_stack)

        print(f"  Call depth {len(call_stack)}: stack={call_stack[:3]}...", end="")

        if event:
            print(f" -> 🛑 DETECTED: {event.failure_type}")
            print(f"     Severity: {event.severity}")
            print(f"     Confidence: {event.confidence}")
            print(f"     Reentry count: {event.context['reentry_count']}")
            print(f"     Action: {event.suggested_action}")
            break
        else:
            print(" -> ✓ OK")

        time.sleep(0.1)

    print("\n")


def demo_silence_detection():
    """Demonstrate silence detection."""
    print("=" * 80)
    print("DEMO 4: Silence Detection (Most Missed Signal)")
    print("=" * 80)

    detector = SilenceDetector()

    # Record some signals
    print("\nRecording heartbeat signals...")
    detector.record_signal("background_worker", "heartbeat")
    detector.record_signal("background_worker", "metrics")
    print("  ✓ Heartbeat and metrics recorded\n")

    # Simulate time passing (worker goes silent)
    print("Simulating time passing... (worker stops sending signals)")
    print("\nChecking for silence...")

    event = detector.detect_silence("background_worker")

    if event:
        print(f"  ⚠️  DETECTED: {event.failure_type}")
        print(f"     Severity: {event.severity}")
        print(f"     Confidence: {event.confidence}")
        print(f"     Context: {event.context['silence_type']}")
        print(f"     Action: {event.suggested_action}")
    else:
        print("  ✓ No silence detected")

    # Check completely unknown component
    print("\nChecking component that never sent signals...")
    event = detector.detect_silence("phantom_service")

    if event:
        print(f"  ⚠️  DETECTED: {event.failure_type}")
        print(f"     Severity: {event.severity}")
        print(f"     Message: {event.context['message']}")

    print("\n")


def demo_multi_signal_aggregation():
    """Demonstrate multi-signal detection with confidence scoring."""
    print("=" * 80)
    print("DEMO 5: Multi-Signal Aggregation (Confidence Scoring)")
    print("=" * 80)

    orchestrator = DetectionOrchestrator()

    print("\nSimulating multiple detection signals for same component...")
    print("(Multiple signals increase confidence)\n")

    # Simulate multiple detectors firing
    metrics_detector = MetricsDetector()
    semantic_detector = SemanticDetector()
    behavioral_detector = BehavioralDetector()

    # Metric signal
    print("  Signal 1: High memory usage detected")
    event1 = metrics_detector.detect("memory_mb", 3500, "agent_service")
    if event1:
        orchestrator.add_detection(event1)

    # Semantic signal
    print("  Signal 2: Low confidence output detected")
    event2 = semantic_detector.detect_low_confidence(
        "agent_service", "uncertain response", 0.65, {"model": "gpt-4"}
    )
    if event2:
        orchestrator.add_detection(event2)

    # Behavioral signal
    print("  Signal 3: High API call rate detected")
    event3 = behavioral_detector.detect_event_rate_anomaly("agent_service", "api_calls", 150)
    if event3:
        orchestrator.add_detection(event3)

    # Aggregate
    print("\nAggregating signals...\n")
    aggregated = orchestrator.flush_detections("agent_service")

    if aggregated:
        print(f"✓ AGGREGATED DETECTION:")
        print(f"  Failure Type: {aggregated.failure_type}")
        print(f"  Severity: {aggregated.severity}")
        print(f"  Confidence: {aggregated.confidence:.2f}")
        print(f"  Signal Count: {aggregated.signal_count}")
        print(f"  Signal Agreement: {aggregated.signal_agreement:.2f}")
        print(f"  Contributing Signals: {[s for s in aggregated.context['signal_types']]}")
        print(f"  Action: {aggregated.suggested_action}")

    print("\n")


def demo_full_pipeline():
    """Demonstrate complete detection pipeline."""
    print("=" * 80)
    print("DEMO 6: Full Detection Pipeline")
    print("=" * 80)
    print("Detect → Aggregate → Classify → Route")
    print("=" * 80 + "\n")

    orchestrator = DetectionOrchestrator()

    # Scenario: Agent experiencing multiple symptoms
    print("Scenario: AI Agent showing degradation symptoms\n")

    # Signal 1: Confidence decay
    semantic = SemanticDetector()
    for conf in [0.85, 0.78, 0.70, 0.63]:
        event = semantic.detect_low_confidence(
            "recommendation_agent",
            "product recommendation",
            conf,
            {"model": "gpt-4", "temperature": 0.7},
        )
        if event:
            print(f"  ✓ Semantic signal: {event.failure_type} (confidence={conf})")
            orchestrator.add_detection(event)
            break

    # Signal 2: High latency
    metrics = MetricsDetector()
    event = metrics.detect("latency_ms", 2500, "recommendation_agent")
    if event:
        print(f"  ✓ Metrics signal: {event.failure_type} (latency=2500ms)")
        orchestrator.add_detection(event)

    # Signal 3: Event rate spike
    behavioral = BehavioralDetector()
    event = behavioral.detect_event_rate_anomaly("recommendation_agent", "tool_calls", 120)
    if event:
        print(f"  ✓ Behavioral signal: {event.failure_type} (rate=120/min)")
        orchestrator.add_detection(event)

    # Aggregate and get final detection
    print("\n🔍 Aggregating signals...")
    final_detection = orchestrator.flush_detections("recommendation_agent")

    if final_detection:
        print("\n" + "=" * 80)
        print("FINAL DETECTION EVENT")
        print("=" * 80)
        print(f"Component: recommendation_agent")
        print(f"Failure Class: {final_detection.failure_class}")
        print(f"Failure Type: {final_detection.failure_type}")
        print(f"Severity: {final_detection.severity}")
        print(f"Confidence: {final_detection.confidence:.2%}")
        print(f"Signal Count: {final_detection.signal_count}")
        print(f"Signal Agreement: {final_detection.signal_agreement:.2%}")
        print(f"Suggested Action: {final_detection.suggested_action}")
        print(f"Timestamp: {final_detection.timestamp.isoformat()}")

        print("\nContributing Detections:")
        for contrib in final_detection.context["contributing_detections"]:
            print(f"  - {contrib['type']} (source={contrib['source']}, conf={contrib['confidence']})")

    print("\n✓ Detection complete. Ready for classification and routing.")
    print("(See Section 1 taxonomy for classification)")
    print("\n")


if __name__ == "__main__":
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 15 + "FFAP SECTION 2: DETECTION LAYER DEMO" + " " * 27 + "║")
    print("║" + " " * 78 + "║")
    print("║" + "  Multi-Signal Failure Detection with Confidence Scoring" + " " * 22 + "║")
    print("║" + "  Demonstrates: Metrics, Semantic, Behavioral, Silence Detection" + " " * 13 + "║")
    print("╚" + "=" * 78 + "╝")
    print("\n")

    demo_metrics_detection()
    demo_semantic_detection()
    demo_behavioral_detection()
    demo_silence_detection()
    demo_multi_signal_aggregation()
    demo_full_pipeline()

    print("=" * 80)
    print("All demos complete! 🎉")
    print("=" * 80)
    print("\nKey Takeaways:")
    print("  1. Rate-of-change detection catches gradual failures early")
    print("  2. Confidence decay predicts hallucination before it happens")
    print("  3. Recursion guards stop runaway agents before stack overflow")
    print("  4. Silence detection catches the most missed failure signal")
    print("  5. Multi-signal aggregation increases confidence with agreement")
    print("\n✓ Section 2 complete. Failures detected before users notice.\n")
