"""
OSINT Cyberattack Attribution
==============================

Indirect attribution engine for linking cyberattacks to threat actors.
Implements techniques from "Automating OSINT" (Layton & Watters, Ch. 3).

Key capabilities:
- Indirect attribution (code fingerprinting, TTP profiling)
- Malware authorship analysis (binary and source code)
- Threat actor profiling and campaign correlation
- Coding style fingerprinting (n-grams, AST patterns)
- Relative attribution between samples
- Confidence-scored attribution with evidence chains

Usage:
    from core.intelligence.osint.algorithms.cyberattack_attribution import CyberattackAttributor

    attributor = CyberattackAttributor()
    attribution = attributor.attribute_malware(
        sample_code=malware_source,
        known_actors=["APT28", "Lazarus Group"]
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import hashlib
import re
from collections import Counter

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class AttributionMethod(Enum):
    DIRECT = "direct"  # IP traceback (limited)
    INDIRECT_CODE = "indirect_code"  # Code fingerprinting
    INDIRECT_TTP = "indirect_ttp"  # Tactics, Techniques, Procedures
    INDIRECT_INFRA = "indirect_infra"  # Infrastructure reuse
    HYBRID = "hybrid"  # Multiple methods


class ThreatActorRole(Enum):
    MALWARE_WRITER = "malware_writer"
    INFRASTRUCTURE_OWNER = "infrastructure_owner"
    CAMPAIGN_MANAGER = "campaign_manager"
    CLIENT = "client"
    UNKNOWN = "unknown"


@dataclass
class CodeFeatures:
    """Extracted features from code sample."""
    ngrams: Counter  # Character/token n-grams
    function_names: Set[str]
    variable_naming_style: str  # snake_case, camelCase, etc.
    comment_style: str  # density, language
    imports: Set[str]
    code_complexity: float  # Cyclomatic complexity
    string_literals: List[str]
    error_messages: List[str]


@dataclass
class TTPProfile:
    """Tactics, Techniques, and Procedures profile."""
    attack_vectors: Set[str]  # phishing, exploit, supply_chain
    target_sectors: Set[str]  # finance, government, healthcare
    malware_families: Set[str]  # trojan, ransomware, backdoor
    c2_infrastructure: Set[str]  # Domain patterns
    obfuscation_techniques: Set[str]  # packing, encryption
    persistence_methods: Set[str]  # registry, scheduled_tasks
    lateral_movement: Set[str]  # psexec, wmi, rdp


@dataclass
class ThreatActor:
    """Threat actor profile."""
    actor_id: str
    name: str
    aliases: Set[str]
    role: ThreatActorRole
    code_samples: List[CodeFeatures] = field(default_factory=list)
    ttp_profile: Optional[TTPProfile] = None
    known_campaigns: List[str] = field(default_factory=list)
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Attribution:
    """Attribution result linking attack to actor."""
    target_sample_id: str
    attributed_actor: ThreatActor
    confidence: float  # 0.0-1.0
    method: AttributionMethod
    similarity_score: float
    evidence: List[str]
    alternative_candidates: List[Tuple[ThreatActor, float]] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)


class CyberattackAttributor(BaseModule):
    """Indirect cyberattack attribution engine."""

    # N-gram sizes for code fingerprinting
    NGRAM_SIZES = [3, 4, 5]  # Character n-grams

    # Similarity thresholds
    THRESHOLDS = {
        "high_confidence": 0.85,
        "medium_confidence": 0.65,
        "low_confidence": 0.45,
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.threat_actors: Dict[str, ThreatActor] = {}
        self.attributions: List[Attribution] = []

    def register_threat_actor(
        self,
        name: str,
        aliases: Optional[Set[str]] = None,
        role: ThreatActorRole = ThreatActorRole.UNKNOWN,
        ttp_profile: Optional[TTPProfile] = None,
    ) -> ThreatActor:
        """Register known threat actor."""
        actor_id = hashlib.sha256(name.encode()).hexdigest()[:12]
        
        actor = ThreatActor(
            actor_id=actor_id,
            name=name,
            aliases=aliases or set(),
            role=role,
            ttp_profile=ttp_profile,
        )
        
        self.threat_actors[actor_id] = actor
        return actor

    def add_code_sample(
        self,
        actor_id: str,
        code: str,
        language: str = "python",
    ) -> CodeFeatures:
        """Add code sample to threat actor profile."""
        features = self._extract_code_features(code, language)
        
        if actor_id in self.threat_actors:
            self.threat_actors[actor_id].code_samples.append(features)
        
        return features

    def _extract_code_features(self, code: str, language: str) -> CodeFeatures:
        """Extract fingerprinting features from code."""
        # N-grams
        ngrams = Counter()
        for n in self.NGRAM_SIZES:
            ngrams.update(self._generate_ngrams(code, n))
        
        # Function names (simplified regex)
        function_pattern = r'def\s+(\w+)\s*\(' if language == "python" else r'function\s+(\w+)\s*\('
        function_names = set(re.findall(function_pattern, code))
        
        # Variable naming style detection
        variables = re.findall(r'\b[a-z_][a-z0-9_]*\b', code.lower())
        if variables:
            snake_case_count = sum(1 for v in variables if "_" in v)
            camelCase_count = sum(1 for v in variables if any(c.isupper() for c in v[1:]))
            
            if snake_case_count > camelCase_count:
                naming_style = "snake_case"
            elif camelCase_count > snake_case_count:
                naming_style = "camelCase"
            else:
                naming_style = "mixed"
        else:
            naming_style = "unknown"
        
        # Comment density
        comment_lines = len(re.findall(r'^\s*#', code, re.MULTILINE))
        total_lines = len(code.split('\n'))
        comment_density = comment_lines / max(total_lines, 1)
        comment_style = f"density_{comment_density:.2f}"
        
        # Imports (Python-specific)
        imports = set(re.findall(r'(?:from|import)\s+([\w.]+)', code))
        
        # String literals
        string_literals = re.findall(r'["\']([^"\']+)["\']', code)
        
        # Error messages
        error_messages = [s for s in string_literals if any(
            keyword in s.lower() for keyword in ["error", "exception", "fail", "invalid"]
        )]
        
        # Code complexity (simplified - count control flow statements)
        complexity_keywords = ["if", "else", "elif", "for", "while", "try", "except"]
        complexity = sum(len(re.findall(rf'\b{kw}\b', code)) for kw in complexity_keywords)
        
        return CodeFeatures(
            ngrams=ngrams,
            function_names=function_names,
            variable_naming_style=naming_style,
            comment_style=comment_style,
            imports=imports,
            code_complexity=float(complexity),
            string_literals=string_literals[:20],  # Limit
            error_messages=error_messages,
        )

    def _generate_ngrams(self, text: str, n: int) -> List[str]:
        """Generate character n-grams."""
        # Normalize: lowercase, remove whitespace
        text = re.sub(r'\s+', '', text.lower())
        return [text[i:i+n] for i in range(len(text) - n + 1)]

    def attribute_malware(
        self,
        sample_code: str,
        language: str = "python",
        method: AttributionMethod = AttributionMethod.INDIRECT_CODE,
    ) -> Attribution:
        """Attribute malware sample to threat actor."""
        # Extract features from target sample
        target_features = self._extract_code_features(sample_code, language)
        sample_id = hashlib.sha256(sample_code.encode()).hexdigest()[:12]
        
        # Calculate similarity to all known actors
        candidates = []
        for actor in self.threat_actors.values():
            if actor.code_samples:
                avg_similarity = self._calculate_code_similarity(
                    target_features,
                    actor.code_samples,
                )
                candidates.append((actor, avg_similarity))
        
        if not candidates:
            # No known actors to compare
            unknown_actor = ThreatActor(
                actor_id="unknown",
                name="Unknown",
                aliases=set(),
                role=ThreatActorRole.UNKNOWN,
            )
            return Attribution(
                target_sample_id=sample_id,
                attributed_actor=unknown_actor,
                confidence=0.0,
                method=method,
                similarity_score=0.0,
                evidence=["No known threat actors for comparison"],
            )
        
        # Sort by similarity
        candidates.sort(key=lambda x: x[1], reverse=True)
        
        # Best match
        best_actor, best_score = candidates[0]
        
        # Determine confidence
        confidence = self._score_to_confidence(best_score)
        
        # Gather evidence
        evidence = self._build_evidence(target_features, best_actor.code_samples[0])
        
        attribution = Attribution(
            target_sample_id=sample_id,
            attributed_actor=best_actor,
            confidence=confidence,
            method=method,
            similarity_score=best_score,
            evidence=evidence,
            alternative_candidates=candidates[1:4],  # Top 3 alternatives
        )
        
        self.attributions.append(attribution)
        return attribution

    def _calculate_code_similarity(
        self,
        target: CodeFeatures,
        known_samples: List[CodeFeatures],
    ) -> float:
        """Calculate average similarity to known samples."""
        if not known_samples:
            return 0.0
        
        similarities = []
        for sample in known_samples:
            sim = self._feature_similarity(target, sample)
            similarities.append(sim)
        
        return sum(similarities) / len(similarities)

    def _feature_similarity(
        self,
        features1: CodeFeatures,
        features2: CodeFeatures,
    ) -> float:
        """Calculate similarity between two code feature sets."""
        scores = []
        
        # N-gram similarity (Jaccard)
        if features1.ngrams and features2.ngrams:
            common_ngrams = set(features1.ngrams.keys()) & set(features2.ngrams.keys())
            all_ngrams = set(features1.ngrams.keys()) | set(features2.ngrams.keys())
            ngram_sim = len(common_ngrams) / len(all_ngrams) if all_ngrams else 0.0
            scores.append(("ngrams", ngram_sim, 0.35))
        
        # Function name overlap
        if features1.function_names and features2.function_names:
            func_overlap = len(features1.function_names & features2.function_names)
            func_union = len(features1.function_names | features2.function_names)
            func_sim = func_overlap / func_union if func_union else 0.0
            scores.append(("functions", func_sim, 0.20))
        
        # Naming style match
        if features1.variable_naming_style == features2.variable_naming_style:
            scores.append(("naming_style", 1.0, 0.15))
        else:
            scores.append(("naming_style", 0.0, 0.15))
        
        # Import similarity
        if features1.imports and features2.imports:
            import_overlap = len(features1.imports & features2.imports)
            import_union = len(features1.imports | features2.imports)
            import_sim = import_overlap / import_union if import_union else 0.0
            scores.append(("imports", import_sim, 0.20))
        
        # Complexity similarity (normalized difference)
        max_complexity = max(features1.code_complexity, features2.code_complexity, 1.0)
        complexity_diff = abs(features1.code_complexity - features2.code_complexity)
        complexity_sim = 1.0 - (complexity_diff / max_complexity)
        scores.append(("complexity", complexity_sim, 0.10))
        
        # Weighted average
        total_weight = sum(weight for _, _, weight in scores)
        weighted_sum = sum(score * weight for _, score, weight in scores)
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0

    def _score_to_confidence(self, similarity_score: float) -> float:
        """Convert similarity score to confidence level."""
        # Apply non-linear transformation to penalize lower scores
        if similarity_score >= self.THRESHOLDS["high_confidence"]:
            return 0.85 + (similarity_score - 0.85) * 0.5  # 0.85-1.0
        elif similarity_score >= self.THRESHOLDS["medium_confidence"]:
            return 0.60 + (similarity_score - 0.65) * 1.25  # 0.60-0.85
        else:
            return similarity_score * 0.9  # Scale down low scores

    def _build_evidence(
        self,
        target: CodeFeatures,
        known: CodeFeatures,
    ) -> List[str]:
        """Build evidence list for attribution."""
        evidence = []
        
        # N-gram matches
        common_ngrams = set(target.ngrams.keys()) & set(known.ngrams.keys())
        if len(common_ngrams) > 50:
            evidence.append(f"Strong n-gram overlap: {len(common_ngrams)} common patterns")
        
        # Function name matches
        common_functions = target.function_names & known.function_names
        if common_functions:
            evidence.append(f"Shared function names: {', '.join(list(common_functions)[:5])}")
        
        # Naming style
        if target.variable_naming_style == known.variable_naming_style:
            evidence.append(f"Consistent naming style: {target.variable_naming_style}")
        
        # Imports
        common_imports = target.imports & known.imports
        if len(common_imports) >= 3:
            evidence.append(f"Shared imports: {', '.join(list(common_imports)[:5])}")
        
        # Error messages
        common_errors = set(target.error_messages) & set(known.error_messages)
        if common_errors:
            evidence.append(f"Identical error messages: {list(common_errors)[0][:50]}")
        
        return evidence

    def attribute_campaign(
        self,
        ttp_indicators: Dict[str, Set[str]],
    ) -> List[Tuple[ThreatActor, float]]:
        """Attribute campaign based on TTP profile."""
        candidates = []
        
        target_ttp = TTPProfile(
            attack_vectors=ttp_indicators.get("attack_vectors", set()),
            target_sectors=ttp_indicators.get("target_sectors", set()),
            malware_families=ttp_indicators.get("malware_families", set()),
            c2_infrastructure=ttp_indicators.get("c2_infrastructure", set()),
            obfuscation_techniques=ttp_indicators.get("obfuscation", set()),
            persistence_methods=ttp_indicators.get("persistence", set()),
            lateral_movement=ttp_indicators.get("lateral_movement", set()),
        )
        
        for actor in self.threat_actors.values():
            if actor.ttp_profile:
                similarity = self._ttp_similarity(target_ttp, actor.ttp_profile)
                candidates.append((actor, similarity))
        
        candidates.sort(key=lambda x: x[1], reverse=True)
        return candidates

    def _ttp_similarity(self, ttp1: TTPProfile, ttp2: TTPProfile) -> float:
        """Calculate TTP profile similarity."""
        scores = []
        
        for attr in ["attack_vectors", "target_sectors", "malware_families", 
                     "c2_infrastructure", "obfuscation_techniques", 
                     "persistence_methods", "lateral_movement"]:
            set1 = getattr(ttp1, attr)
            set2 = getattr(ttp2, attr)
            
            if set1 and set2:
                overlap = len(set1 & set2)
                union = len(set1 | set2)
                scores.append(overlap / union if union > 0 else 0.0)
        
        return sum(scores) / len(scores) if scores else 0.0


# Example usage
if __name__ == "__main__":
    attributor = CyberattackAttributor()

    print("=== CYBERATTACK ATTRIBUTION DEMO ===\n")
    
    # Register threat actor
    apt28 = attributor.register_threat_actor(
        name="APT28",
        aliases={"Fancy Bear", "Sofacy"},
        role=ThreatActorRole.MALWARE_WRITER,
        ttp_profile=TTPProfile(
            attack_vectors={"phishing", "watering_hole"},
            target_sectors={"government", "defense"},
            malware_families={"trojan", "backdoor"},
            c2_infrastructure={"*.bit domains"},
            obfuscation_techniques={"packing", "code_obfuscation"},
            persistence_methods={"registry", "scheduled_tasks"},
            lateral_movement={"psexec", "wmi"},
        ),
    )
    
    # Add known code sample
    known_sample = """
def connect_to_c2_server(server_url):
    import requests
    try:
        response = requests.get(server_url)
        return response.text
    except Exception as error_msg:
        print("Connection failed")
        return None

def execute_command(cmd):
    import subprocess
    result = subprocess.run(cmd, shell=True, capture_output=True)
    return result.stdout
"""
    
    attributor.add_code_sample(apt28.actor_id, known_sample)
    
    # Attribute new sample
    unknown_sample = """
def c2_connection(url):
    import requests
    try:
        resp = requests.get(url)
        return resp.text
    except Exception as err:
        print("Connection failed")
        return None

def run_command(command):
    import subprocess
    output = subprocess.run(command, shell=True, capture_output=True)
    return output.stdout
"""
    
    attribution = attributor.attribute_malware(unknown_sample)
    
    print(f"=== ATTRIBUTION RESULT ===")
    print(f"Sample ID: {attribution.target_sample_id}")
    print(f"Attributed to: {attribution.attributed_actor.name}")
    print(f"Confidence: {attribution.confidence:.2f}")
    print(f"Similarity: {attribution.similarity_score:.2f}")
    print(f"Method: {attribution.method.value}")
    
    print(f"\nEvidence:")
    for evidence in attribution.evidence:
        print(f"  • {evidence}")
    
    print(f"\nAlternative candidates:")
    for actor, score in attribution.alternative_candidates[:3]:
        print(f"  {actor.name}: {score:.2f}")
