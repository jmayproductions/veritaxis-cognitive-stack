"""
Litigation Support Module
=========================

Damage calculations, expert report generation, discovery management,
deposition preparation, and testimony building for forensic accountants.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any


class DamageType(Enum):
    """Types of economic damages"""
    LOST_PROFITS = "lost_profits"
    LOST_VALUE = "lost_value"
    UNJUST_ENRICHMENT = "unjust_enrichment"
    DISGORGEMENT = "disgorgement"
    RESTITUTION = "restitution"
    PUNITIVE = "punitive"


class CalculationMethod(Enum):
    """Damage calculation methods"""
    BEFORE_AND_AFTER = "before_and_after"
    YARDSTICK = "yardstick"  # Compare to similar companies
    SALES_PROJECTION = "sales_projection"
    CASH_FLOW_ANALYSIS = "cash_flow_analysis"


@dataclass
class DamageCalculation:
    """Damage calculation result"""
    damage_type: DamageType
    method: CalculationMethod
    amount: float
    period_start: datetime
    period_end: datetime
    assumptions: List[str] = field(default_factory=list)
    supporting_data: Dict[str, Any] = field(default_factory=dict)
    confidence_level: str = "MEDIUM"  # LOW, MEDIUM, HIGH


class DamageCalculator:
    """Calculate economic damages"""
    
    def __init__(self):
        self.calculations: List[DamageCalculation] = []
        
    def calculate_lost_profits(
        self,
        actual_revenue: float,
        but_for_revenue: float,
        actual_expenses: float,
        but_for_expenses: float,
        period_start: datetime,
        period_end: datetime
    ) -> DamageCalculation:
        """
        Calculate lost profits using before-and-after method
        
        Args:
            actual_revenue: Actual revenue during damage period
            but_for_revenue: Revenue that would have been earned "but for" the wrong
            actual_expenses: Actual expenses
            but_for_expenses: Expenses that would have been incurred
        """
        actual_profit = actual_revenue - actual_expenses
        but_for_profit = but_for_revenue - but_for_expenses
        
        lost_profit = but_for_profit - actual_profit
        
        calculation = DamageCalculation(
            damage_type=DamageType.LOST_PROFITS,
            method=CalculationMethod.BEFORE_AND_AFTER,
            amount=max(0, lost_profit),
            period_start=period_start,
            period_end=period_end,
            assumptions=[
                f"But-for revenue: ${but_for_revenue:,.2f}",
                f"But-for expenses: ${but_for_expenses:,.2f}",
                "Assumes linear growth trend",
                "Excludes market-wide factors"
            ],
            supporting_data={
                "actual_revenue": actual_revenue,
                "but_for_revenue": but_for_revenue,
                "actual_profit": actual_profit,
                "but_for_profit": but_for_profit
            }
        )
        
        self.calculations.append(calculation)
        return calculation
    
    def calculate_unjust_enrichment(
        self,
        defendant_gain: float,
        period_start: datetime,
        period_end: datetime
    ) -> DamageCalculation:
        """Calculate unjust enrichment (defendant's gain)"""
        calculation = DamageCalculation(
            damage_type=DamageType.UNJUST_ENRICHMENT,
            method=CalculationMethod.CASH_FLOW_ANALYSIS,
            amount=defendant_gain,
            period_start=period_start,
            period_end=period_end,
            assumptions=[
                "Based on defendant's financial records",
                "Includes direct gains only",
                "Excludes incidental benefits"
            ],
            supporting_data={"defendant_gain": defendant_gain}
        )
        
        self.calculations.append(calculation)
        return calculation
    
    def apply_prejudgment_interest(
        self,
        principal: float,
        annual_rate: float,
        start_date: datetime,
        end_date: datetime
    ) -> float:
        """Calculate prejudgment interest"""
        days = (end_date - start_date).days
        years = days / 365.0
        
        # Simple interest
        interest = principal * annual_rate * years
        
        return interest
    
    def generate_damage_summary(self) -> Dict[str, Any]:
        """Generate summary of all damage calculations"""
        total_damages = sum(calc.amount for calc in self.calculations)
        
        by_type = {}
        for calc in self.calculations:
            damage_type = calc.damage_type.value
            if damage_type not in by_type:
                by_type[damage_type] = 0
            by_type[damage_type] += calc.amount
        
        return {
            "total_damages": total_damages,
            "calculation_count": len(self.calculations),
            "by_type": by_type,
            "period_covered": {
                "earliest": min((c.period_start for c in self.calculations), default=None),
                "latest": max((c.period_end for c in self.calculations), default=None)
            }
        }


class ExpertReportGenerator:
    """Generate expert witness reports"""
    
    def __init__(self, expert_name: str, credentials: str):
        self.expert_name = expert_name
        self.credentials = credentials
        self.reports: List[Dict[str, Any]] = []
        
    def generate_report(
        self,
        case_name: str,
        engagement_summary: str,
        opinions: List[str],
        damage_calculations: List[DamageCalculation],
        exhibits: List[str]
    ) -> Dict[str, Any]:
        """Generate expert report"""
        report = {
            "report_id": f"EXPERT-{len(self.reports) + 1:04d}",
            "date": datetime.now(),
            "expert": {
                "name": self.expert_name,
                "credentials": self.credentials
            },
            "case_name": case_name,
            "sections": {
                "engagement_summary": engagement_summary,
                "opinions": opinions,
                "methodology": self._generate_methodology(damage_calculations),
                "findings": self._generate_findings(damage_calculations),
                "conclusions": self._generate_conclusions(damage_calculations)
            },
            "exhibits": exhibits
        }
        
        self.reports.append(report)
        return report
    
    def _generate_methodology(self, calculations: List[DamageCalculation]) -> str:
        """Generate methodology section"""
        methods = set(calc.method.value for calc in calculations)
        
        return f"""
METHODOLOGY

The undersigned expert employed the following generally accepted methods 
in performing this economic damage analysis:

{chr(10).join(f'- {method.replace("_", " ").title()}' for method in methods)}

These methods are consistent with standards established by the American 
Institute of Certified Public Accountants (AICPA) and are commonly employed 
in forensic accounting engagements.
"""
    
    def _generate_findings(self, calculations: List[DamageCalculation]) -> str:
        """Generate findings section"""
        findings = ["FINDINGS\n"]
        
        for i, calc in enumerate(calculations, 1):
            findings.append(f"""
Finding {i}: {calc.damage_type.value.replace("_", " ").title()}

Amount: ${calc.amount:,.2f}
Period: {calc.period_start.strftime('%Y-%m-%d')} to {calc.period_end.strftime('%Y-%m-%d')}
Method: {calc.method.value.replace("_", " ").title()}

Key Assumptions:
{chr(10).join(f'- {assumption}' for assumption in calc.assumptions)}
""")
        
        return "\n".join(findings)
    
    def _generate_conclusions(self, calculations: List[DamageCalculation]) -> str:
        """Generate conclusions section"""
        total = sum(calc.amount for calc in calculations)
        
        return f"""
CONCLUSIONS

Based on my analysis of the available evidence and application of 
generally accepted forensic accounting methodologies, it is my expert 
opinion that the economic damages in this matter total:

${total:,.2f}

This amount represents the quantifiable economic harm resulting from 
the alleged wrongful acts, calculated with reasonable certainty based 
on the evidence reviewed.
"""


class DiscoveryManager:
    """Manage discovery process"""
    
    def __init__(self):
        self.document_requests: List[Dict[str, Any]] = []
        self.documents_produced: List[Dict[str, Any]] = []
        
    def create_document_request(
        self,
        request_number: int,
        description: str,
        relevance: str
    ) -> Dict[str, Any]:
        """Create document request"""
        request = {
            "request_number": request_number,
            "description": description,
            "relevance": relevance,
            "date_sent": datetime.now(),
            "response_due": None,
            "status": "PENDING"
        }
        
        self.document_requests.append(request)
        return request
    
    def log_production(
        self,
        request_number: int,
        document_count: int,
        production_date: datetime
    ) -> None:
        """Log document production"""
        self.documents_produced.append({
            "request_number": request_number,
            "document_count": document_count,
            "production_date": production_date
        })
        
        # Update request status
        for req in self.document_requests:
            if req["request_number"] == request_number:
                req["status"] = "PRODUCED"
    
    def get_discovery_status(self) -> Dict[str, Any]:
        """Get discovery status"""
        return {
            "total_requests": len(self.document_requests),
            "pending": len([r for r in self.document_requests if r["status"] == "PENDING"]),
            "produced": len([r for r in self.document_requests if r["status"] == "PRODUCED"]),
            "total_documents_received": sum(p["document_count"] for p in self.documents_produced)
        }


class DepositionPrep:
    """Prepare for depositions"""
    
    def __init__(self):
        self.key_topics: List[str] = []
        self.anticipated_questions: List[Dict[str, str]] = []
        
    def add_key_topic(self, topic: str, talking_points: List[str]) -> None:
        """Add key deposition topic"""
        self.key_topics.append({
            "topic": topic,
            "talking_points": talking_points
        })
    
    def add_anticipated_question(
        self,
        question: str,
        suggested_answer: str,
        cautions: Optional[List[str]] = None
    ) -> None:
        """Add anticipated question and answer"""
        self.anticipated_questions.append({
            "question": question,
            "suggested_answer": suggested_answer,
            "cautions": cautions or []
        })
    
    def generate_prep_guide(self) -> str:
        """Generate deposition preparation guide"""
        guide = ["DEPOSITION PREPARATION GUIDE\n"]
        
        guide.append("KEY TOPICS TO COVER:\n")
        for i, topic in enumerate(self.key_topics, 1):
            guide.append(f"\n{i}. {topic['topic']}")
            for point in topic['talking_points']:
                guide.append(f"   - {point}")
        
        guide.append("\n\nANTICIPATED QUESTIONS:\n")
        for i, qa in enumerate(self.anticipated_questions, 1):
            guide.append(f"\nQ{i}: {qa['question']}")
            guide.append(f"A: {qa['suggested_answer']}")
            if qa['cautions']:
                guide.append("CAUTIONS:")
                for caution in qa['cautions']:
                    guide.append(f"   ! {caution}")
        
        return "\n".join(guide)


class ExhibitManager:
    """Manage litigation exhibits"""
    
    def __init__(self):
        self.exhibits: Dict[str, Dict[str, Any]] = {}
        
    def create_exhibit(
        self,
        exhibit_id: str,
        title: str,
        description: str,
        file_path: str,
        category: str = "GENERAL"
    ) -> Dict[str, Any]:
        """Create exhibit"""
        exhibit = {
            "exhibit_id": exhibit_id,
            "title": title,
            "description": description,
            "file_path": file_path,
            "category": category,
            "created_date": datetime.now()
        }
        
        self.exhibits[exhibit_id] = exhibit
        return exhibit
    
    def get_exhibits_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Get exhibits by category"""
        return [ex for ex in self.exhibits.values() if ex["category"] == category]
    
    def generate_exhibit_list(self) -> str:
        """Generate exhibit list"""
        lines = ["EXHIBIT LIST\n"]
        
        for exhibit_id in sorted(self.exhibits.keys()):
            ex = self.exhibits[exhibit_id]
            lines.append(f"\nExhibit {ex['exhibit_id']}: {ex['title']}")
            lines.append(f"Description: {ex['description']}")
            lines.append(f"Category: {ex['category']}")
        
        return "\n".join(lines)


class TestimonyBuilder:
    """Build testimony structure"""
    
    def __init__(self):
        self.testimony_outline: List[Dict[str, Any]] = []
        
    def add_testimony_section(
        self,
        section_title: str,
        key_points: List[str],
        exhibits_to_reference: List[str]
    ) -> None:
        """Add testimony section"""
        self.testimony_outline.append({
            "section": section_title,
            "key_points": key_points,
            "exhibits": exhibits_to_reference
        })
    
    def generate_testimony_outline(self) -> str:
        """Generate testimony outline"""
        outline = ["EXPERT TESTIMONY OUTLINE\n"]
        
        for i, section in enumerate(self.testimony_outline, 1):
            outline.append(f"\n{i}. {section['section']}")
            
            outline.append("   Key Points:")
            for point in section['key_points']:
                outline.append(f"   - {point}")
            
            if section['exhibits']:
                outline.append(f"   Exhibits to Reference: {', '.join(section['exhibits'])}")
        
        return "\n".join(outline)
