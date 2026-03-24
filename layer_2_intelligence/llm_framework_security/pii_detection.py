"""PII Detection Module - Stub for testing."""


class PIIDetector:
    """PII (Personally Identifiable Information) Detector."""
    
    def __init__(self):
        """Initialize PII detector."""
        self.patterns = {}
    
    def detect(self, text: str) -> list:
        """Detect PII in text."""
        found_pii = []
        
        # Email detection
        if "@" in text and "." in text:
            found_pii.append({"type": "email", "value": "redacted"})
        
        # Phone detection
        if any(c.isdigit() for c in text) and ("-" in text or "(" in text):
            found_pii.append({"type": "phone", "value": "redacted"})
        
        # SSN detection
        if "SSN" in text.upper() or "social security" in text.lower():
            found_pii.append({"type": "ssn", "value": "redacted"})
        
        # Credit card detection
        if "card" in text.lower() and any(c.isdigit() for c in text):
            found_pii.append({"type": "credit_card", "value": "redacted"})
        
        return found_pii
