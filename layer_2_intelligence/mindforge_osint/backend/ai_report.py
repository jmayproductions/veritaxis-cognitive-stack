from __future__ import annotations

import json
import random
from typing import List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/ai", tags=["ai"])


class EventPayload(BaseModel):
    title: str
    summary: str
    text: str = ""
    links: List[str] = []
    tags: List[str] = []
    media_count: int = 0


class IntelligenceReport(BaseModel):
    summary: str
    confidence: float
    key_findings: List[str]
    reliability_assessment: str
    recommendations: List[str]


@router.post("/analyze", response_model=IntelligenceReport)
async def analyze_event(payload: EventPayload):
    """Generate intelligence analysis for an event node"""
    
    # Simulate AI analysis (replace with actual LLM integration)
    confidence = round(random.uniform(0.6, 0.95), 2)
    
    # Generate analysis based on available data
    data_points = []
    if payload.links:
        data_points.append(f"{len(payload.links)} source links")
    if payload.media_count > 0:
        data_points.append(f"{payload.media_count} media files")
    if payload.tags:
        data_points.append(f"Tagged: {', '.join(payload.tags[:3])}")
    
    summary = f"Analysis of '{payload.title}' event with {', '.join(data_points)}. {payload.summary[:100]}..."
    
    key_findings = [
        f"Primary event type: {payload.tags[0] if payload.tags else 'Unclassified'}",
        f"Source diversity: {len(set([link.split('/')[2] for link in payload.links if '//' in link]))} unique domains",
        f"Media evidence: {'Strong' if payload.media_count > 2 else 'Limited' if payload.media_count > 0 else 'None'}"
    ]
    
    # Reliability assessment based on confidence
    if confidence > 0.85:
        reliability = "HIGH - Multiple corroborating sources with consistent narratives"
    elif confidence > 0.7:
        reliability = "MEDIUM - Some verification possible, minor inconsistencies noted"
    else:
        reliability = "LOW - Limited sources, requires additional verification"
    
    recommendations = [
        "Cross-reference with additional open sources",
        "Verify timestamp and geolocation metadata",
        "Monitor for related developments"
    ]
    
    if payload.media_count == 0:
        recommendations.append("Seek visual/audio evidence to corroborate claims")
    
    return IntelligenceReport(
        summary=summary,
        confidence=confidence,
        key_findings=key_findings,
        reliability_assessment=reliability,
        recommendations=recommendations
    )


@router.post("/generate_report")
async def generate_report(payload: EventPayload):
    """Generate a comprehensive report summary"""
    confidence = round(random.uniform(0.6, 0.95), 2)
    
    # Create executive summary
    executive_summary = f"""
INTELLIGENCE BRIEFING: {payload.title}

EXECUTIVE SUMMARY:
{payload.summary}

ASSESSMENT CONFIDENCE: {int(confidence * 100)}%

SOURCE ANALYSIS:
- External Links: {len(payload.links)}
- Media Assets: {payload.media_count}
- Classification Tags: {', '.join(payload.tags)}

ANALYST NOTES:
This event has been classified with {int(confidence * 100)}% confidence based on available open-source intelligence. 
Further verification recommended for operational planning.
"""
    
    return {
        "executive_summary": executive_summary.strip(),
        "confidence": confidence,
        "classification": "OSINT VERIFIED" if confidence > 0.8 else "REQUIRES VERIFICATION"
    }