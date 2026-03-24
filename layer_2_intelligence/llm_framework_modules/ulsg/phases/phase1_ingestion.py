"""
Phase 1: Document Ingestion
Extract all rules, constraints, entities, signals, metrics, and ambiguities
"""

import re
from typing import Dict, List, Any, Set
from dataclasses import dataclass
from ..core.compiler import CompilationResult, CompilationPhase
from datetime import datetime


@dataclass
class ExtractedEntity:
    """Extracted logical entity"""
    name: str
    type: str  # rule, metric, signal, constraint, actor, threshold
    content: str
    confidence: float
    line_number: int
    context: str


class DocumentIngestionPhase:
    """
    Phase 1: Document Ingestion
    
    Extracts:
    - Rules (IF-THEN, WHEN-THEN, conditions)
    - Constraints (MUST, SHALL, REQUIRED)
    - Entities (actors, systems, data types)
    - Signals (events, triggers, observations)
    - Metrics (measurements, KPIs, thresholds)
    - Ambiguities (unclear, conflicting, missing)
    """
    
    # Extraction patterns
    RULE_PATTERNS = [
        r'(?:IF|if|When|when|WHEN)\s+(.+?)\s+(?:THEN|then|THEN)\s+(.+)',
        r'(?:In case|In Case|IF)\s+(.+?),\s*(.+)',
        r'Rule\s*\d*:\s*(.+)',
    ]
    
    CONSTRAINT_PATTERNS = [
        r'(?:MUST|must|SHALL|shall|REQUIRED|required)\s+(.+)',
        r'(?:CANNOT|cannot|MUST NOT|must not)\s+(.+)',
        r'(?:ALWAYS|always|NEVER|never)\s+(.+)',
    ]
    
    METRIC_PATTERNS = [
        r'(\w+)\s*(?:score|metric|value|rating)\s*(?:=|is|of)\s*([\d.]+)',
        r'threshold\s*(?:of|:)?\s*([\d.]+)',
        r'weight\s*(?:of|:)?\s*([\d.]+)',
    ]
    
    ACTOR_PATTERNS = [
        r'(?:user|User|USER|agent|Agent|system|System)\s+(\w+)',
        r'(?:actor|Actor|role|Role):\s*(\w+)',
    ]
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
    def execute(self, document: Dict[str, Any]) -> CompilationResult:
        """
        Execute document ingestion phase
        
        Args:
            document: Parsed document
            
        Returns:
            Compilation result with extracted logic
        """
        content = document.get("content", "")
        
        # Extract all entities
        rules = self._extract_rules(content)
        constraints = self._extract_constraints(content)
        metrics = self._extract_metrics(content)
        actors = self._extract_actors(content)
        signals = self._extract_signals(content)
        thresholds = self._extract_thresholds(content)
        
        # Detect ambiguities
        ambiguities = self._detect_ambiguities(
            content, rules, constraints, metrics
        )
        
        # Build extracted logic structure
        extracted_logic = {
            "rules": [self._entity_to_dict(r) for r in rules],
            "constraints": [self._entity_to_dict(c) for c in constraints],
            "metrics": [self._entity_to_dict(m) for m in metrics],
            "actors": [self._entity_to_dict(a) for a in actors],
            "signals": [self._entity_to_dict(s) for s in signals],
            "thresholds": [self._entity_to_dict(t) for t in thresholds],
            "ambiguities": ambiguities
        }
        
        # Identify gaps (missing critical information)
        gaps_detected = self._identify_gaps(extracted_logic)
        
        return CompilationResult(
            phase=CompilationPhase.INGESTION,
            status="complete",
            artifacts={
                "extracted_logic": extracted_logic,
                "entity_count": sum([
                    len(rules), len(constraints), len(metrics),
                    len(actors), len(signals), len(thresholds)
                ]),
                "document_metadata": document
            },
            gaps_detected=gaps_detected,
            warnings=[f"Found {len(ambiguities)} ambiguities"] if ambiguities else [],
            errors=[],
            timestamp=datetime.utcnow().isoformat()
        )
    
    def _extract_rules(self, content: str) -> List[ExtractedEntity]:
        """Extract rule statements"""
        rules = []
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for pattern in self.RULE_PATTERNS:
                matches = re.finditer(pattern, line, re.IGNORECASE)
                for match in matches:
                    rules.append(ExtractedEntity(
                        name=f"rule_{len(rules) + 1}",
                        type="rule",
                        content=match.group(0),
                        confidence=0.9,
                        line_number=line_num,
                        context=line.strip()
                    ))
        
        return rules
    
    def _extract_constraints(self, content: str) -> List[ExtractedEntity]:
        """Extract constraint statements"""
        constraints = []
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for pattern in self.CONSTRAINT_PATTERNS:
                matches = re.finditer(pattern, line, re.IGNORECASE)
                for match in matches:
                    constraints.append(ExtractedEntity(
                        name=f"constraint_{len(constraints) + 1}",
                        type="constraint",
                        content=match.group(1),
                        confidence=0.95,
                        line_number=line_num,
                        context=line.strip()
                    ))
        
        return constraints
    
    def _extract_metrics(self, content: str) -> List[ExtractedEntity]:
        """Extract metrics and measurements"""
        metrics = []
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for pattern in self.METRIC_PATTERNS:
                matches = re.finditer(pattern, line, re.IGNORECASE)
                for match in matches:
                    metrics.append(ExtractedEntity(
                        name=f"metric_{len(metrics) + 1}",
                        type="metric",
                        content=match.group(0),
                        confidence=0.85,
                        line_number=line_num,
                        context=line.strip()
                    ))
        
        return metrics
    
    def _extract_actors(self, content: str) -> List[ExtractedEntity]:
        """Extract actors and roles"""
        actors = []
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for pattern in self.ACTOR_PATTERNS:
                matches = re.finditer(pattern, line, re.IGNORECASE)
                for match in matches:
                    actors.append(ExtractedEntity(
                        name=match.group(1),
                        type="actor",
                        content=match.group(0),
                        confidence=0.8,
                        line_number=line_num,
                        context=line.strip()
                    ))
        
        return actors
    
    def _extract_signals(self, content: str) -> List[ExtractedEntity]:
        """Extract signals and events"""
        signals = []
        signal_keywords = ['event', 'trigger', 'signal', 'notification', 'alert']
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for keyword in signal_keywords:
                if keyword in line.lower():
                    signals.append(ExtractedEntity(
                        name=f"signal_{len(signals) + 1}",
                        type="signal",
                        content=line.strip(),
                        confidence=0.7,
                        line_number=line_num,
                        context=line.strip()
                    ))
                    break
        
        return signals
    
    def _extract_thresholds(self, content: str) -> List[ExtractedEntity]:
        """Extract thresholds and limits"""
        thresholds = []
        threshold_pattern = r'(?:threshold|limit|maximum|minimum|min|max).*?([\d.]+)'
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            matches = re.finditer(threshold_pattern, line, re.IGNORECASE)
            for match in matches:
                thresholds.append(ExtractedEntity(
                    name=f"threshold_{len(thresholds) + 1}",
                    type="threshold",
                    content=match.group(0),
                    confidence=0.85,
                    line_number=line_num,
                    context=line.strip()
                ))
        
        return thresholds
    
    def _detect_ambiguities(
        self,
        content: str,
        rules: List[ExtractedEntity],
        constraints: List[ExtractedEntity],
        metrics: List[ExtractedEntity]
    ) -> List[Dict[str, Any]]:
        """Detect ambiguous or unclear statements"""
        ambiguities = []
        
        # Check for vague terms
        vague_terms = ['may', 'might', 'could', 'perhaps', 'possibly', 'sometimes']
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for term in vague_terms:
                if term in line.lower():
                    ambiguities.append({
                        "type": "vague_language",
                        "line": line_num,
                        "content": line.strip(),
                        "reason": f"Contains vague term: '{term}'"
                    })
        
        # Check for conflicting rules
        # (simplified - real implementation would use semantic analysis)
        if len(rules) > 1:
            # Look for obvious conflicts
            for i, rule1 in enumerate(rules):
                for rule2 in rules[i+1:]:
                    if self._might_conflict(rule1.content, rule2.content):
                        ambiguities.append({
                            "type": "potential_conflict",
                            "rules": [rule1.name, rule2.name],
                            "reason": "Rules may conflict"
                        })
        
        return ambiguities
    
    def _might_conflict(self, rule1: str, rule2: str) -> bool:
        """Simple heuristic to detect potential rule conflicts"""
        # Check for opposite keywords
        opposites = [
            ('must', 'must not'),
            ('allow', 'deny'),
            ('enable', 'disable'),
            ('true', 'false')
        ]
        
        for pos, neg in opposites:
            if pos in rule1.lower() and neg in rule2.lower():
                return True
            if neg in rule1.lower() and pos in rule2.lower():
                return True
        
        return False
    
    def _identify_gaps(self, extracted_logic: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify missing critical information"""
        gaps = []
        
        # Gap 1: No failure handling
        if not any('fail' in str(r).lower() or 'error' in str(r).lower() 
                   for r in extracted_logic['rules']):
            gaps.append({
                "type": "missing_failure_handling",
                "severity": "high",
                "description": "No error or failure handling rules found",
                "recommendation": "Add explicit failure handling logic"
            })
        
        # Gap 2: No thresholds
        if not extracted_logic['thresholds']:
            gaps.append({
                "type": "missing_thresholds",
                "severity": "medium",
                "description": "No thresholds or limits defined",
                "recommendation": "Define explicit thresholds for decision boundaries"
            })
        
        # Gap 3: No actors
        if not extracted_logic['actors']:
            gaps.append({
                "type": "missing_actors",
                "severity": "medium",
                "description": "No actors or authorities defined",
                "recommendation": "Specify who/what executes each rule"
            })
        
        # Gap 4: No conflict resolution
        if len(extracted_logic['rules']) > 1:
            gaps.append({
                "type": "missing_conflict_resolution",
                "severity": "high",
                "description": "Multiple rules exist but no conflict resolution strategy",
                "recommendation": "Define priority or resolution mechanism for conflicting rules"
            })
        
        return gaps
    
    def _entity_to_dict(self, entity: ExtractedEntity) -> Dict[str, Any]:
        """Convert entity to dictionary"""
        return {
            "name": entity.name,
            "type": entity.type,
            "content": entity.content,
            "confidence": entity.confidence,
            "line_number": entity.line_number,
            "context": entity.context
        }
