"""
Claude-powered assumption extraction engine.
Uses Claude Opus/Sonnet 4.5 to extract and structure assumptions from messy input.
"""

import json
import re
from typing import List
from anthropic import Anthropic
from assumption import Assumption, AssumptionType, Clarity, Severity


class AssumptionExtractor:
    """Extracts structured assumptions from messy input using Claude."""
    
    SYSTEM_PROMPT = """You are an adversarial systems architect.

You do NOT help brainstorm.
You do NOT reassure.
You do NOT fill gaps creatively.

Your job is to extract, formalize, and expose assumptions that are IMPLIED but NOT STATED.

TASK:
Given a messy idea, product description, or founder statement, extract ALL underlying assumptions as if this system were going into production and could fail publicly.

RULES:
- Treat vague language as a red flag
- Every "probably", "users will", "we assume", or "it should" hides an assumption
- If an assumption is missing, infer it and mark it as IMPLIED
- Be blunt and precise
- Extract 8-15 assumptions minimum for a real product
- Flag assumptions with "High" or "Existential" severity appropriately

OUTPUT FORMAT (STRICT JSON):
Return a JSON object with this structure:
{
  "assumptions": [
    {
      "id": "A1",
      "statement": "Clear statement of the assumption",
      "type": "User Behavior|Technical|Business|Data|Legal|Operational",
      "clarity": "Explicit|Implied",
      "why_it_exists": "Brief explanation of why this assumption is made",
      "what_breaks": "Clear description of what fails if this assumption is wrong",
      "severity": "Low|Medium|High|Existential"
    }
  ],
  "summary": "Brief assessment of assumption quality and key risks"
}

Do not output anything else. Return only valid JSON."""
    
    def __init__(self, model: str = "claude-3-5-sonnet-20241022"):
        """Initialize extractor with Claude model."""
        self.client = Anthropic()
        self.model = model
        self.conversation_history = []
    
    def extract(self, messy_input: str) -> List[Assumption]:
        """
        Extract assumptions from messy input text.
        
        Args:
            messy_input: Founder notes, product description, or idea dump
            
        Returns:
            List of structured Assumption objects
        """
        self.conversation_history = []
        
        # Initial extraction
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=self.SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": messy_input}
            ]
        )
        
        assistant_message = response.content[0].text
        self.conversation_history.append({
            "role": "user",
            "content": messy_input
        })
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message
        })
        
        # Parse response
        assumptions = self._parse_extraction(assistant_message)
        return assumptions
    
    def refine(self, feedback: str) -> List[Assumption]:
        """
        Refine assumptions based on feedback from the user.
        
        Args:
            feedback: User feedback or clarifications
            
        Returns:
            Updated list of Assumption objects
        """
        if not self.conversation_history:
            raise ValueError("No extraction history. Call extract() first.")
        
        # Continue conversation
        self.conversation_history.append({
            "role": "user",
            "content": feedback
        })
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=self.SYSTEM_PROMPT,
            messages=self.conversation_history
        )
        
        assistant_message = response.content[0].text
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message
        })
        
        assumptions = self._parse_extraction(assistant_message)
        return assumptions
    
    def _parse_extraction(self, response_text: str) -> List[Assumption]:
        """Parse Claude's JSON response into Assumption objects."""
        try:
            # Extract JSON from response (in case there's extra text)
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if not json_match:
                raise ValueError("No JSON found in response")
            
            json_str = json_match.group(0)
            data = json.loads(json_str)
            
            assumptions = []
            for assumption_data in data.get("assumptions", []):
                assumption = Assumption(
                    id=assumption_data.get("id", ""),
                    statement=assumption_data.get("statement", ""),
                    type=assumption_data.get("type", "Technical"),
                    clarity=assumption_data.get("clarity", "Explicit"),
                    why_it_exists=assumption_data.get("why_it_exists", ""),
                    what_breaks=assumption_data.get("what_breaks", ""),
                    severity=assumption_data.get("severity", "Medium"),
                )
                assumptions.append(assumption)
            
            return assumptions
        
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse Claude response as JSON: {e}")
    
    def validate_quality(self, assumptions: List[Assumption]) -> dict:
        """
        Assess the quality of extracted assumptions.
        
        Returns:
            Quality metrics and warnings
        """
        severity_counts = {
            "Low": 0,
            "Medium": 0,
            "High": 0,
            "Existential": 0
        }
        
        type_counts = {}
        implied_count = 0
        
        for assumption in assumptions:
            severity_counts[assumption.severity] += 1
            type_counts[assumption.type] = type_counts.get(assumption.type, 0) + 1
            if assumption.clarity == "Implied":
                implied_count += 1
        
        return {
            "total_count": len(assumptions),
            "severity_distribution": severity_counts,
            "type_distribution": type_counts,
            "implied_count": implied_count,
            "quality_issues": [
                issue for issue in [
                    "⚠️ Fewer than 8 assumptions extracted" if len(assumptions) < 8 else None,
                    "⚠️ No High/Existential severity assumptions" if severity_counts["High"] + severity_counts["Existential"] == 0 else None,
                    "⚠️ All assumptions are explicit (may lack depth)" if implied_count == 0 else None,
                ]
                if issue
            ]
        }
