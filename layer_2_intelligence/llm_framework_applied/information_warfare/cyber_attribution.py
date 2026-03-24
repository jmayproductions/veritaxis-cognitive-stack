"""
Module 146: Cyber Attribution Domain (R60-R64)
===============================================

Source: "The Chinese Information War" - Chapters on APT Groups and Cyber Espionage

Detection of state-sponsored Advanced Persistent Threat (APT) groups through:
- Infrastructure overlap and reuse patterns
- Tactics, Techniques, and Procedures (TTPs) consistency
- Target pattern alignment (victim selection)
- Temporal signatures and operational timing
- Language artifacts in code and communications

Key APT Groups Documented:
- APT1: Chinese PLA Unit 61398 (Shanghai)
- APT3: Chinese government-linked cyber espionage
- APT28 (Fancy Bear): Russian GRU military intelligence
- APT29 (Cozy Bear): Russian FSB intelligence
- APT groups: "Among the most capable groups that we track"

Attribution Challenges:
- Multiple groups attacking same target simultaneously
- Personas used to obfuscate true identity
- State-sponsored hackers with government immunity
- Supply chain infiltration (modified software, stolen certificates)

Detection Rules: R60-R64
------------------------
R60: Infrastructure Overlap - Track server reuse, domain patterns, IP ranges
R61: TTPs Consistency - Profile attack methodologies and toolsets
R62: Target Pattern Alignment - Analyze victim selection strategies
R63: Temporal Signatures - Identify operational timing patterns
R64: Language Artifacts - Detect code comments, malware strings, phishing language

Cyber Attribution Confidence Score (CACS): 0-100
"""

from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass
from datetime import datetime, time
from enum import Enum
import re


class APTGroup(Enum):
    """Known APT groups documented in research."""
    APT1 = "apt1_pla_unit_61398"  # Chinese PLA Shanghai
    APT3 = "apt3_chinese_government"
    APT28 = "apt28_fancy_bear_gru"  # Russian military intelligence
    APT29 = "apt29_cozy_bear_fsb"  # Russian FSB intelligence
    UNKNOWN = "unknown_apt"


class AttackPhase(Enum):
    """Phases of APT attack lifecycle."""
    RECONNAISSANCE = "reconnaissance"
    WEAPONIZATION = "weaponization"
    DELIVERY = "delivery"
    EXPLOITATION = "exploitation"
    INSTALLATION = "installation"
    COMMAND_CONTROL = "command_and_control"
    ACTIONS_ON_OBJECTIVES = "actions_on_objectives"


class TargetSector(Enum):
    """Target sector categories."""
    GOVERNMENT = "government"
    MILITARY = "military"
    POLITICAL_PARTY = "political_party"  # DNC/DCCC attacks documented
    INTELLIGENCE = "intelligence_agency"
    DEFENSE_CONTRACTOR = "defense_contractor"
    CRITICAL_INFRASTRUCTURE = "critical_infrastructure"
    TECHNOLOGY = "technology"
    FINANCIAL = "financial"
    HEALTHCARE = "healthcare"  # Chinese health data theft
    MEDIA = "media"


@dataclass
class InfrastructureIndicator:
    """Infrastructure patterns used by APT groups."""
    ip_addresses: List[str]
    domains: List[str]
    ssl_certificates: List[str]
    
    # Infrastructure characteristics
    hosting_providers: List[str]
    geographic_locations: List[str]
    registration_patterns: List[str]  # Domain registration techniques
    
    # Reuse patterns
    previously_seen_infrastructure: List[str]
    shared_with_known_campaigns: List[str]
    lookalike_domains: List[str]  # Typosquatting
    
    # Timing
    infrastructure_creation_date: datetime
    first_observed: datetime
    last_observed: datetime


@dataclass
class TTPProfile:
    """Tactics, Techniques, and Procedures profile."""
    attack_group_id: str
    campaign_name: str
    
    # Initial access
    initial_access_vectors: List[str]  # Spear phishing, watering hole, supply chain
    phishing_characteristics: List[str]  # Language, targeting, lures
    
    # Execution & persistence
    malware_families: List[str]
    exploit_techniques: List[str]
    persistence_mechanisms: List[str]
    
    # Defense evasion
    obfuscation_methods: List[str]
    anti_analysis_techniques: List[str]
    stolen_certificates: List[str]  # Research: "verified with stolen software certificates"
    
    # Collection & exfiltration
    data_collection_methods: List[str]
    exfiltration_channels: List[str]
    stealth_level: float  # 0.0-1.0 (1.0 = highly stealthy, like Cozy Bear)
    
    # Attribution indicators
    tool_overlap_with_known_groups: Dict[str, float]  # {group_id: similarity}
    technique_similarity_score: float  # 0.0-1.0


@dataclass
class TargetPattern:
    """Victim targeting and selection patterns."""
    target_sectors: List[TargetSector]
    target_countries: List[str]
    target_organizations: List[str]
    
    # Strategic targeting
    strategic_value: float  # 0.0-1.0 (value to state sponsor)
    intelligence_priority: float  # 0.0-1.0
    military_relevance: float  # 0.0-1.0
    
    # Pattern characteristics
    targeting_consistency: float  # 0.0-1.0 (how consistent with known group patterns)
    overlap_with_state_interests: float  # 0.0-1.0
    
    # Research finding: "China steals health care data for cyberwar (not identity theft)"
    data_type_objectives: List[str]  # health_data, military_plans, political_intel, etc.


@dataclass
class TemporalSignature:
    """Operational timing patterns."""
    attack_time_utc: datetime
    
    # Timezone analysis (attacker location inference)
    local_time_equivalent: time
    timezone_offset: str
    working_hours_pattern: bool  # True if attacks during typical working hours
    
    # Operational patterns
    weekday_preference: List[str]  # Days of week most active
    holiday_patterns: List[str]  # Attacks around specific national holidays
    campaign_duration: int  # Days
    
    # Research finding: "Cozy Bear had been inside the network for over a year"
    dwell_time: int  # Days between compromise and detection
    patience_level: float  # 0.0-1.0 (1.0 = very patient, long-term operations)


@dataclass
class LanguageArtifact:
    """Language patterns in code, malware, phishing."""
    artifact_type: str  # "code_comment", "phishing_email", "malware_string", "error_message"
    artifact_content: str
    
    # Language detection
    detected_language: str
    language_confidence: float  # 0.0-1.0
    
    # Native speaker analysis
    native_speaker_indicators: List[str]
    translation_artifacts: List[str]  # Signs of machine translation
    
    # Character encoding
    character_encoding: str  # UTF-8, GB2312 (Chinese), Windows-1251 (Russian), etc.
    non_ascii_characters: bool
    
    # Colloquialisms and idioms
    cultural_references: List[str]
    keyboard_layout_indicators: List[str]  # Cyrillic, Chinese input method, etc.


class InfrastructureAnalyzer:
    """
    R60: Infrastructure Overlap Detection
    
    Tracks infrastructure reuse patterns across APT campaigns.
    Research: Multiple groups attacking same target, shared infrastructure.
    
    Scoring: 0-20 points
    - <5: Unique infrastructure, low overlap
    - 5-10: Some infrastructure reuse
    - 10-15: Significant overlap with known campaigns
    - 15-20: High confidence infrastructure attribution
    """
    
    def __init__(self):
        # Known APT infrastructure patterns (simplified examples)
        self.known_infrastructure = {
            APTGroup.APT1: {
                "ip_ranges": ["61.*.*.* (Shanghai)", "218.*.*.*"],
                "domain_patterns": ["*.com.tw", "*.net.tw"],  # Taiwan targeting
                "hosting": ["China Telecom", "China Unicom"]
            },
            APTGroup.APT28: {
                "ip_ranges": ["176.*.*.* (Russia)", "185.*.*.*"],
                "domain_patterns": ["lookalike_government_domains"],
                "hosting": ["Russian providers"]
            },
            APTGroup.APT29: {
                "characteristics": ["highly_sophisticated", "long_dwell_time"],
                "stealth_indicators": ["over_a_year_undetected"]
            }
        }
    
    def analyze_infrastructure_overlap(
        self,
        indicator: InfrastructureIndicator,
        known_campaigns: List[Dict]
    ) -> Dict:
        """
        Analyze infrastructure overlap with known APT campaigns.
        
        Args:
            indicator: Infrastructure indicators from current campaign
            known_campaigns: List of previously attributed campaigns
        
        Returns:
            Dictionary with infrastructure overlap score
        """
        overlap_score = 0.0
        evidence = []
        
        # R60.1: IP address overlap
        ip_matches = self._find_ip_overlap(indicator.ip_addresses, known_campaigns)
        if ip_matches:
            points = min(6.0, len(ip_matches) * 2.0)
            overlap_score += points
            evidence.append({
                "indicator": "ip_address_overlap",
                "matches": ip_matches,
                "points": points,
                "note": "IP addresses used in previous APT campaigns"
            })
        
        # R60.2: Domain pattern similarity
        domain_matches = self._find_domain_patterns(indicator.domains, known_campaigns)
        if domain_matches:
            points = min(5.0, len(domain_matches) * 1.5)
            overlap_score += points
            evidence.append({
                "indicator": "domain_pattern_similarity",
                "matches": domain_matches,
                "points": points,
                "note": "Domain registration patterns match known APT groups"
            })
        
        # R60.3: SSL certificate reuse
        cert_matches = self._find_certificate_overlap(
            indicator.ssl_certificates,
            known_campaigns
        )
        if cert_matches:
            points = min(4.0, len(cert_matches) * 2.0)
            overlap_score += points
            evidence.append({
                "indicator": "ssl_certificate_reuse",
                "matches": cert_matches,
                "points": points,
                "note": "SSL certificates previously used by APT groups"
            })
        
        # R60.4: Hosting provider patterns
        hosting_matches = self._find_hosting_overlap(
            indicator.hosting_providers,
            known_campaigns
        )
        if hosting_matches:
            points = min(3.0, len(hosting_matches) * 1.0)
            overlap_score += points
            evidence.append({
                "indicator": "hosting_provider_pattern",
                "providers": hosting_matches,
                "points": points
            })
        
        # R60.5: Lookalike domains (typosquatting)
        if len(indicator.lookalike_domains) >= 2:
            points = 2.0
            overlap_score += points
            evidence.append({
                "indicator": "lookalike_domains",
                "domains": indicator.lookalike_domains,
                "points": points,
                "note": "Typosquatting domains mimicking legitimate sites"
            })
        
        # Cap at 20 points
        overlap_score = min(20.0, overlap_score)
        
        return {
            "R60_infrastructure_score": round(overlap_score, 2),
            "evidence_count": len(evidence),
            "evidence": evidence,
            "likely_groups": self._identify_likely_groups(evidence),
            "classification": self._classify_infrastructure_overlap(overlap_score)
        }
    
    def _find_ip_overlap(self, ips: List[str], campaigns: List[Dict]) -> List[Dict]:
        """Find IP addresses used in previous campaigns."""
        matches = []
        for ip in ips:
            for campaign in campaigns:
                if ip in campaign.get("infrastructure", {}).get("ips", []):
                    matches.append({
                        "ip": ip,
                        "campaign": campaign.get("name"),
                        "group": campaign.get("attributed_group")
                    })
        return matches
    
    def _find_domain_patterns(self, domains: List[str], campaigns: List[Dict]) -> List[Dict]:
        """Find domain pattern similarities."""
        matches = []
        for domain in domains:
            for campaign in campaigns:
                # Simplified pattern matching
                if any(pattern in domain for pattern in campaign.get("infrastructure", {}).get("domain_patterns", [])):
                    matches.append({
                        "domain": domain,
                        "campaign": campaign.get("name"),
                        "group": campaign.get("attributed_group")
                    })
        return matches
    
    def _find_certificate_overlap(self, certs: List[str], campaigns: List[Dict]) -> List[Dict]:
        """Find SSL certificate reuse."""
        matches = []
        for cert in certs:
            for campaign in campaigns:
                if cert in campaign.get("infrastructure", {}).get("certificates", []):
                    matches.append({
                        "certificate": cert,
                        "campaign": campaign.get("name"),
                        "note": "Certificate reused from previous campaign"
                    })
        return matches
    
    def _find_hosting_overlap(self, providers: List[str], campaigns: List[Dict]) -> List[str]:
        """Find hosting provider pattern matches."""
        matches = set()
        for provider in providers:
            for campaign in campaigns:
                if provider in campaign.get("infrastructure", {}).get("hosting", []):
                    matches.add(provider)
        return list(matches)
    
    def _identify_likely_groups(self, evidence: List[Dict]) -> List[Dict]:
        """Identify likely APT groups based on infrastructure evidence."""
        group_scores = {}
        
        for item in evidence:
            if "matches" in item:
                for match in item["matches"]:
                    group = match.get("group", "UNKNOWN")
                    group_scores[group] = group_scores.get(group, 0) + 1
        
        # Sort by match count
        sorted_groups = sorted(
            group_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [
            {"group": group, "match_count": count}
            for group, count in sorted_groups[:3]
        ]
    
    def _classify_infrastructure_overlap(self, score: float) -> str:
        """Classify infrastructure overlap level."""
        if score < 5:
            return "UNIQUE_INFRASTRUCTURE"
        elif score < 10:
            return "SOME_OVERLAP"
        elif score < 15:
            return "SIGNIFICANT_OVERLAP"
        else:
            return "HIGH_CONFIDENCE_ATTRIBUTION"


class TTPAnalyzer:
    """
    R61: Tactics, Techniques, and Procedures Consistency
    
    Profiles attack methodologies and compares with known APT group TTPs.
    Research: "Fancy Bear vs Cozy Bear" - different objectives, different TTPs.
    
    Scoring: 0-20 points
    - <5: Generic TTPs, low attribution value
    - 5-10: Some TTP similarities with known groups
    - 10-15: Strong TTP alignment with APT group
    - 15-20: High confidence TTP match
    """
    
    def analyze_ttp_consistency(
        self,
        ttp_profile: TTPProfile,
        known_group_ttps: Dict[APTGroup, TTPProfile]
    ) -> Dict:
        """
        Analyze TTP consistency with known APT groups.
        
        Args:
            ttp_profile: Current campaign TTP profile
            known_group_ttps: Dictionary of {APT_group: TTP_profile}
        
        Returns:
            Dictionary with TTP consistency score
        """
        ttp_score = 0.0
        similarities = []
        
        # R61.1: Malware family overlap
        for group, known_ttps in known_group_ttps.items():
            malware_overlap = set(ttp_profile.malware_families) & set(known_ttps.malware_families)
            if malware_overlap:
                points = min(5.0, len(malware_overlap) * 1.5)
                ttp_score += points
                similarities.append({
                    "ttp_type": "malware_families",
                    "group": group.value,
                    "overlap": list(malware_overlap),
                    "points": points
                })
        
        # R61.2: Phishing characteristics (research: spear phishing common)
        if ttp_profile.phishing_characteristics:
            phishing_sophistication = self._assess_phishing_sophistication(
                ttp_profile.phishing_characteristics
            )
            if phishing_sophistication >= 0.7:
                points = 4.0
                ttp_score += points
                similarities.append({
                    "ttp_type": "sophisticated_phishing",
                    "sophistication": phishing_sophistication,
                    "characteristics": ttp_profile.phishing_characteristics,
                    "points": points
                })
        
        # R61.3: Stolen certificates (research finding)
        if ttp_profile.stolen_certificates:
            points = len(ttp_profile.stolen_certificates) * 2.0
            ttp_score += points
            similarities.append({
                "ttp_type": "stolen_certificates",
                "count": len(ttp_profile.stolen_certificates),
                "points": points,
                "note": "Using stolen software certificates to appear legitimate"
            })
        
        # R61.4: Stealth level (research: "Cozy Bear" undetected for over a year)
        if ttp_profile.stealth_level >= 0.8:
            points = ttp_profile.stealth_level * 5.0
            ttp_score += points
            similarities.append({
                "ttp_type": "high_stealth",
                "stealth_level": ttp_profile.stealth_level,
                "points": points,
                "note": "Highly stealthy operation (APT29/Cozy Bear pattern)"
            })
        
        # R61.5: Tool overlap with known groups
        if ttp_profile.tool_overlap_with_known_groups:
            max_overlap = max(ttp_profile.tool_overlap_with_known_groups.values())
            if max_overlap >= 0.6:
                points = max_overlap * 4.0
                ttp_score += points
                best_match_group = max(
                    ttp_profile.tool_overlap_with_known_groups.items(),
                    key=lambda x: x[1]
                )[0]
                similarities.append({
                    "ttp_type": "tool_overlap",
                    "best_match_group": best_match_group,
                    "overlap_score": max_overlap,
                    "points": points
                })
        
        # Cap at 20 points
        ttp_score = min(20.0, ttp_score)
        
        return {
            "R61_ttp_score": round(ttp_score, 2),
            "similarity_count": len(similarities),
            "similarities": similarities,
            "most_similar_group": self._identify_most_similar_group(similarities),
            "classification": self._classify_ttp_consistency(ttp_score)
        }
    
    def _assess_phishing_sophistication(self, characteristics: List[str]) -> float:
        """Assess sophistication of phishing campaign."""
        sophistication_indicators = {
            "spear_phishing": 0.3,
            "targeted_lures": 0.2,
            "credential_harvesting": 0.2,
            "multi_stage_delivery": 0.15,
            "social_engineering": 0.15
        }
        
        score = 0.0
        for char in characteristics:
            for indicator, value in sophistication_indicators.items():
                if indicator in char.lower():
                    score += value
        
        return min(1.0, score)
    
    def _identify_most_similar_group(self, similarities: List[Dict]) -> Optional[str]:
        """Identify APT group with most TTP similarities."""
        if not similarities:
            return None
        
        group_scores = {}
        for sim in similarities:
            group = sim.get("group") or sim.get("best_match_group", "UNKNOWN")
            points = sim.get("points", 0)
            group_scores[group] = group_scores.get(group, 0) + points
        
        if group_scores:
            return max(group_scores.items(), key=lambda x: x[1])[0]
        return None
    
    def _classify_ttp_consistency(self, score: float) -> str:
        """Classify TTP consistency level."""
        if score < 5:
            return "GENERIC_TTPS"
        elif score < 10:
            return "SOME_SIMILARITIES"
        elif score < 15:
            return "STRONG_ALIGNMENT"
        else:
            return "HIGH_CONFIDENCE_MATCH"


class TargetPatternAnalyzer:
    """
    R62: Target Pattern Alignment
    
    Analyzes victim selection strategies to infer state sponsor.
    Research: DNC/DCCC targeting (political), health data theft (China), election interference (Russia).
    
    Scoring: 0-20 points
    - <5: Random or opportunistic targeting
    - 5-10: Some strategic targeting
    - 10-15: Clear state interest alignment
    - 15-20: High confidence state-sponsored targeting
    """
    
    def __init__(self):
        # State interest patterns from research
        self.state_interests = {
            "CHINA": {
                "sectors": [TargetSector.TECHNOLOGY, TargetSector.DEFENSE_CONTRACTOR, TargetSector.HEALTHCARE],
                "objectives": ["health_data", "IP_theft", "military_technology", "economic_espionage"],
                "note": "Research: 'China steals health care data for cyberwar (not identity theft)'"
            },
            "RUSSIA": {
                "sectors": [TargetSector.POLITICAL_PARTY, TargetSector.GOVERNMENT, TargetSector.MILITARY],
                "objectives": ["election_interference", "political_intel", "military_plans", "disrupt_democracy"],
                "note": "Research: DNC/DCCC attacks, 'disrupt free elections and constrain government ability to rule'"
            }
        }
    
    def analyze_target_pattern(
        self,
        target_pattern: TargetPattern,
        attack_timeline: List[datetime]
    ) -> Dict:
        """
        Analyze targeting patterns for state interest alignment.
        
        Args:
            target_pattern: Victim targeting data
            attack_timeline: Timeline of attacks
        
        Returns:
            Dictionary with target pattern score
        """
        pattern_score = 0.0
        alignments = []
        
        # R62.1: Strategic value of targets
        if target_pattern.strategic_value >= 0.7:
            points = target_pattern.strategic_value * 6.0
            pattern_score += points
            alignments.append({
                "alignment_type": "high_strategic_value",
                "value": target_pattern.strategic_value,
                "points": points,
                "note": "Targets have high strategic value to state actors"
            })
        
        # R62.2: State interest overlap
        if target_pattern.overlap_with_state_interests >= 0.6:
            points = target_pattern.overlap_with_state_interests * 5.0
            pattern_score += points
            
            # Identify which state's interests align
            matching_states = self._match_state_interests(target_pattern)
            alignments.append({
                "alignment_type": "state_interests",
                "overlap": target_pattern.overlap_with_state_interests,
                "matching_states": matching_states,
                "points": points
            })
        
        # R62.3: Sector consistency (research: China = healthcare/tech, Russia = political)
        sector_concentration = self._calculate_sector_concentration(target_pattern.target_sectors)
        if sector_concentration >= 0.7:
            points = 4.0
            pattern_score += points
            alignments.append({
                "alignment_type": "sector_concentration",
                "concentration": sector_concentration,
                "sectors": [s.value for s in target_pattern.target_sectors],
                "points": points
            })
        
        # R62.4: Intelligence priority
        if target_pattern.intelligence_priority >= 0.7:
            points = target_pattern.intelligence_priority * 3.0
            pattern_score += points
            alignments.append({
                "alignment_type": "intelligence_priority",
                "priority": target_pattern.intelligence_priority,
                "points": points
            })
        
        # R62.5: Targeting consistency over time
        if len(attack_timeline) >= 3:
            consistency = self._calculate_temporal_consistency(attack_timeline)
            if consistency >= 0.6:
                points = 2.0
                pattern_score += points
                alignments.append({
                    "alignment_type": "temporal_consistency",
                    "consistency": consistency,
                    "campaign_duration": (attack_timeline[-1] - attack_timeline[0]).days,
                    "points": points
                })
        
        # Cap at 20 points
        pattern_score = min(20.0, pattern_score)
        
        return {
            "R62_target_pattern_score": round(pattern_score, 2),
            "alignment_count": len(alignments),
            "alignments": alignments,
            "likely_state_sponsors": self._identify_likely_sponsors(target_pattern),
            "classification": self._classify_targeting(pattern_score)
        }
    
    def _match_state_interests(self, target_pattern: TargetPattern) -> List[Dict]:
        """Match targeting pattern with state interests."""
        matches = []
        
        for state, interests in self.state_interests.items():
            sector_overlap = set(target_pattern.target_sectors) & set(interests["sectors"])
            objective_overlap = set(target_pattern.data_type_objectives) & set(interests["objectives"])
            
            overlap_score = (len(sector_overlap) / len(interests["sectors"]) +
                           len(objective_overlap) / len(interests["objectives"]) if interests["objectives"] else 0) / 2
            
            if overlap_score >= 0.4:
                matches.append({
                    "state": state,
                    "overlap_score": round(overlap_score, 3),
                    "sector_matches": [s.value for s in sector_overlap],
                    "objective_matches": list(objective_overlap),
                    "note": interests["note"]
                })
        
        return sorted(matches, key=lambda x: x["overlap_score"], reverse=True)
    
    def _calculate_sector_concentration(self, sectors: List[TargetSector]) -> float:
        """Calculate how concentrated targeting is in specific sectors."""
        if not sectors:
            return 0.0
        
        # Count occurrences
        sector_counts = {}
        for sector in sectors:
            sector_counts[sector] = sector_counts.get(sector, 0) + 1
        
        # Calculate concentration (Herfindahl index)
        total = len(sectors)
        concentration = sum((count / total) ** 2 for count in sector_counts.values())
        
        return concentration
    
    def _calculate_temporal_consistency(self, timeline: List[datetime]) -> float:
        """Calculate consistency of targeting over time."""
        if len(timeline) < 2:
            return 0.0
        
        # Sort timeline
        sorted_timeline = sorted(timeline)
        
        # Calculate intervals between attacks
        intervals = [
            (sorted_timeline[i+1] - sorted_timeline[i]).days
            for i in range(len(sorted_timeline) - 1)
        ]
        
        # Calculate coefficient of variation (lower = more consistent)
        if not intervals:
            return 0.0
        
        mean_interval = sum(intervals) / len(intervals)
        if mean_interval == 0:
            return 1.0
        
        variance = sum((i - mean_interval) ** 2 for i in intervals) / len(intervals)
        std_dev = variance ** 0.5
        cv = std_dev / mean_interval
        
        # Convert to consistency score (inverse of CV, capped at 1.0)
        consistency = 1.0 / (1.0 + cv)
        return min(1.0, consistency)
    
    def _identify_likely_sponsors(self, target_pattern: TargetPattern) -> List[str]:
        """Identify likely state sponsors based on targeting."""
        sponsors = []
        
        # China indicators (from research)
        china_indicators = 0
        if TargetSector.HEALTHCARE in target_pattern.target_sectors:
            china_indicators += 1
        if TargetSector.TECHNOLOGY in target_pattern.target_sectors:
            china_indicators += 1
        if "health_data" in target_pattern.data_type_objectives:
            china_indicators += 1
        if "IP_theft" in target_pattern.data_type_objectives:
            china_indicators += 1
        
        if china_indicators >= 2:
            sponsors.append("CHINA")
        
        # Russia indicators (from research)
        russia_indicators = 0
        if TargetSector.POLITICAL_PARTY in target_pattern.target_sectors:
            russia_indicators += 1
        if TargetSector.GOVERNMENT in target_pattern.target_sectors:
            russia_indicators += 1
        if "election_interference" in target_pattern.data_type_objectives:
            russia_indicators += 2  # Strong signal
        if "political_intel" in target_pattern.data_type_objectives:
            russia_indicators += 1
        
        if russia_indicators >= 2:
            sponsors.append("RUSSIA")
        
        return sponsors if sponsors else ["UNKNOWN"]
    
    def _classify_targeting(self, score: float) -> str:
        """Classify targeting pattern."""
        if score < 5:
            return "OPPORTUNISTIC_TARGETING"
        elif score < 10:
            return "SOME_STRATEGIC_TARGETING"
        elif score < 15:
            return "CLEAR_STATE_INTEREST"
        else:
            return "HIGH_CONFIDENCE_STATE_SPONSORED"


class TemporalAnalyzer:
    """
    R63: Temporal Signatures Detection
    
    Identifies operational timing patterns that reveal attacker location and habits.
    Research: "Cozy Bear had been inside the network for over a year" - patience indicator.
    
    Scoring: 0-20 points
    - <5: No clear temporal patterns
    - 5-10: Some timing patterns emerge
    - 10-15: Strong operational timing signature
    - 15-20: High confidence timezone/location inference
    """
    
    def analyze_temporal_signature(
        self,
        temporal_data: List[TemporalSignature]
    ) -> Dict:
        """
        Analyze operational timing patterns.
        
        Args:
            temporal_data: List of temporal signatures from campaign
        
        Returns:
            Dictionary with temporal signature score
        """
        temporal_score = 0.0
        patterns = []
        
        if not temporal_data:
            return {
                "R63_temporal_score": 0.0,
                "patterns": [],
                "classification": "NO_DATA"
            }
        
        # R63.1: Working hours pattern (attacks during business hours = specific timezone)
        working_hours_count = sum(1 for sig in temporal_data if sig.working_hours_pattern)
        working_hours_ratio = working_hours_count / len(temporal_data)
        
        if working_hours_ratio >= 0.6:
            points = working_hours_ratio * 5.0
            temporal_score += points
            patterns.append({
                "pattern": "working_hours",
                "ratio": working_hours_ratio,
                "points": points,
                "note": "Attacks concentrated during specific timezone working hours"
            })
        
        # R63.2: Timezone clustering
        timezone_distribution = self._analyze_timezone_distribution(temporal_data)
        if timezone_distribution["concentration"] >= 0.7:
            points = 5.0
            temporal_score += points
            patterns.append({
                "pattern": "timezone_clustering",
                "primary_timezone": timezone_distribution["primary_timezone"],
                "concentration": timezone_distribution["concentration"],
                "points": points
            })
        
        # R63.3: Dwell time (research: "over a year" = patient APT)
        avg_dwell_time = sum(sig.dwell_time for sig in temporal_data) / len(temporal_data)
        if avg_dwell_time >= 180:  # 6+ months
            points = min(6.0, avg_dwell_time / 60)  # Scale with dwell time
            temporal_score += points
            patterns.append({
                "pattern": "long_dwell_time",
                "avg_dwell_days": avg_dwell_time,
                "points": points,
                "note": "Patient APT operation (Cozy Bear pattern)"
            })
        
        # R63.4: Patience level
        avg_patience = sum(sig.patience_level for sig in temporal_data) / len(temporal_data)
        if avg_patience >= 0.7:
            points = 3.0
            temporal_score += points
            patterns.append({
                "pattern": "high_patience",
                "patience_level": avg_patience,
                "points": points,
                "note": "Highly patient operation (intelligence collection vs disruption)"
            })
        
        # R63.5: Holiday patterns (attacks around specific national holidays)
        holiday_patterns = self._analyze_holiday_patterns(temporal_data)
        if holiday_patterns:
            points = 1.0
            temporal_score += points
            patterns.append({
                "pattern": "holiday_patterns",
                "holidays": holiday_patterns,
                "points": points
            })
        
        # Cap at 20 points
        temporal_score = min(20.0, temporal_score)
        
        return {
            "R63_temporal_score": round(temporal_score, 2),
            "pattern_count": len(patterns),
            "patterns": patterns,
            "inferred_timezone": timezone_distribution.get("primary_timezone", "UNKNOWN"),
            "avg_dwell_time_days": round(avg_dwell_time, 1) if temporal_data else 0,
            "classification": self._classify_temporal_signature(temporal_score)
        }
    
    def _analyze_timezone_distribution(self, temporal_data: List[TemporalSignature]) -> Dict:
        """Analyze timezone distribution of attacks."""
        timezone_counts = {}
        
        for sig in temporal_data:
            tz = sig.timezone_offset
            timezone_counts[tz] = timezone_counts.get(tz, 0) + 1
        
        if not timezone_counts:
            return {"concentration": 0.0, "primary_timezone": "UNKNOWN"}
        
        total = len(temporal_data)
        primary_tz = max(timezone_counts.items(), key=lambda x: x[1])
        
        return {
            "primary_timezone": primary_tz[0],
            "concentration": primary_tz[1] / total,
            "distribution": timezone_counts
        }
    
    def _analyze_holiday_patterns(self, temporal_data: List[TemporalSignature]) -> List[str]:
        """Identify holiday patterns in attacks."""
        all_holidays = []
        for sig in temporal_data:
            all_holidays.extend(sig.holiday_patterns)
        
        # Count frequency
        holiday_counts = {}
        for holiday in all_holidays:
            holiday_counts[holiday] = holiday_counts.get(holiday, 0) + 1
        
        # Return holidays that appear more than once
        return [h for h, count in holiday_counts.items() if count >= 2]
    
    def _classify_temporal_signature(self, score: float) -> str:
        """Classify temporal signature strength."""
        if score < 5:
            return "NO_CLEAR_PATTERN"
        elif score < 10:
            return "SOME_PATTERNS"
        elif score < 15:
            return "STRONG_SIGNATURE"
        else:
            return "HIGH_CONFIDENCE_LOCATION"


class LanguageAnalyzer:
    """
    R64: Language Artifacts Detection
    
    Detects language patterns in code, malware, and communications.
    Identifies native language, translation artifacts, and cultural indicators.
    
    Scoring: 0-20 points
    - <5: English or neutral language, low attribution value
    - 5-10: Some non-English indicators
    - 10-15: Clear native language patterns
    - 15-20: High confidence language attribution
    """
    
    def __init__(self):
        # Character encoding patterns
        self.encoding_indicators = {
            "GB2312": "CHINA",  # Simplified Chinese
            "GB18030": "CHINA",
            "Big5": "TAIWAN",
            "Windows-1251": "RUSSIA",  # Cyrillic
            "KOI8-R": "RUSSIA",
            "EUC-KR": "KOREA",
            "Shift_JIS": "JAPAN"
        }
    
    def analyze_language_artifacts(
        self,
        artifacts: List[LanguageArtifact]
    ) -> Dict:
        """
        Analyze language patterns in code and communications.
        
        Args:
            artifacts: List of language artifacts from campaign
        
        Returns:
            Dictionary with language artifact score
        """
        language_score = 0.0
        indicators = []
        
        if not artifacts:
            return {
                "R64_language_score": 0.0,
                "indicators": [],
                "classification": "NO_DATA"
            }
        
        # R64.1: Non-English language detection
        non_english_artifacts = [a for a in artifacts if a.detected_language != "English"]
        if non_english_artifacts:
            # Higher confidence = higher score
            avg_confidence = sum(a.language_confidence for a in non_english_artifacts) / len(non_english_artifacts)
            if avg_confidence >= 0.7:
                points = min(6.0, len(non_english_artifacts) * 2.0)
                language_score += points
                
                language_distribution = self._calculate_language_distribution(non_english_artifacts)
                indicators.append({
                    "indicator": "non_english_language",
                    "count": len(non_english_artifacts),
                    "avg_confidence": avg_confidence,
                    "languages": language_distribution,
                    "points": points
                })
        
        # R64.2: Character encoding analysis
        encoding_matches = self._analyze_character_encoding(artifacts)
        if encoding_matches:
            points = 5.0
            language_score += points
            indicators.append({
                "indicator": "character_encoding",
                "encodings": encoding_matches,
                "points": points
            })
        
        # R64.3: Native speaker indicators
        native_speaker_count = sum(
            len(a.native_speaker_indicators)
            for a in artifacts
        )
        if native_speaker_count >= 3:
            points = 4.0
            language_score += points
            indicators.append({
                "indicator": "native_speaker_patterns",
                "count": native_speaker_count,
                "points": points,
                "note": "Language patterns consistent with native speakers"
            })
        
        # R64.4: Translation artifacts (machine translation indicators)
        translation_artifacts_count = sum(
            len(a.translation_artifacts)
            for a in artifacts
        )
        if translation_artifacts_count >= 2:
            points = 3.0
            language_score += points
            indicators.append({
                "indicator": "translation_artifacts",
                "count": translation_artifacts_count,
                "points": points,
                "note": "Signs of machine translation or non-native English"
            })
        
        # R64.5: Cultural references
        cultural_refs = []
        for artifact in artifacts:
            cultural_refs.extend(artifact.cultural_references)
        
        if cultural_refs:
            points = 2.0
            language_score += points
            indicators.append({
                "indicator": "cultural_references",
                "references": cultural_refs[:5],  # Top 5
                "points": points
            })
        
        # Cap at 20 points
        language_score = min(20.0, language_score)
        
        return {
            "R64_language_score": round(language_score, 2),
            "indicator_count": len(indicators),
            "indicators": indicators,
            "primary_language": self._identify_primary_language(artifacts),
            "likely_origin": self._infer_origin_from_language(artifacts, encoding_matches),
            "classification": self._classify_language_artifacts(language_score)
        }
    
    def _calculate_language_distribution(self, artifacts: List[LanguageArtifact]) -> Dict[str, int]:
        """Calculate distribution of detected languages."""
        distribution = {}
        for artifact in artifacts:
            lang = artifact.detected_language
            distribution[lang] = distribution.get(lang, 0) + 1
        return distribution
    
    def _analyze_character_encoding(self, artifacts: List[LanguageArtifact]) -> List[Dict]:
        """Analyze character encodings for attribution."""
        encoding_matches = []
        
        for artifact in artifacts:
            encoding = artifact.character_encoding
            if encoding in self.encoding_indicators:
                encoding_matches.append({
                    "encoding": encoding,
                    "origin": self.encoding_indicators[encoding],
                    "artifact_type": artifact.artifact_type
                })
        
        return encoding_matches
    
    def _identify_primary_language(self, artifacts: List[LanguageArtifact]) -> str:
        """Identify primary language from artifacts."""
        language_scores = {}
        
        for artifact in artifacts:
            lang = artifact.detected_language
            confidence = artifact.language_confidence
            language_scores[lang] = language_scores.get(lang, 0) + confidence
        
        if not language_scores:
            return "UNKNOWN"
        
        return max(language_scores.items(), key=lambda x: x[1])[0]
    
    def _infer_origin_from_language(
        self,
        artifacts: List[LanguageArtifact],
        encoding_matches: List[Dict]
    ) -> str:
        """Infer likely origin based on language patterns."""
        if not artifacts:
            return "UNKNOWN"
        
        # Priority to encoding matches (stronger signal)
        if encoding_matches:
            origin_counts = {}
            for match in encoding_matches:
                origin = match["origin"]
                origin_counts[origin] = origin_counts.get(origin, 0) + 1
            
            if origin_counts:
                return max(origin_counts.items(), key=lambda x: x[1])[0]
        
        # Fallback to detected language
        primary_lang = self._identify_primary_language(artifacts)
        
        # Language to country mapping (simplified)
        lang_to_country = {
            "Chinese": "CHINA",
            "Russian": "RUSSIA",
            "Korean": "KOREA",
            "Farsi": "IRAN",
            "Arabic": "MIDDLE_EAST"
        }
        
        return lang_to_country.get(primary_lang, "UNKNOWN")
    
    def _classify_language_artifacts(self, score: float) -> str:
        """Classify language artifact strength."""
        if score < 5:
            return "NEUTRAL_LANGUAGE"
        elif score < 10:
            return "SOME_INDICATORS"
        elif score < 15:
            return "CLEAR_LANGUAGE_PATTERN"
        else:
            return "HIGH_CONFIDENCE_ATTRIBUTION"


class CyberAttributionAnalyzer:
    """
    Main analyzer for Cyber Attribution Confidence Score (CACS).
    
    CACS Formula:
    CACS = 0.25×R60 + 0.25×R61 + 0.20×R62 + 0.15×R63 + 0.15×R64
    
    Where:
    - R60 = Infrastructure Overlap Score (0-20)
    - R61 = TTP Consistency Score (0-20)
    - R62 = Target Pattern Score (0-20)
    - R63 = Temporal Signature Score (0-20)
    - R64 = Language Artifact Score (0-20)
    
    CACS Range: 0-100
    - 0-20: LOW - Insufficient attribution data
    - 20-40: MODERATE - Some indicators present
    - 40-60: SUBSTANTIAL - Likely APT group identified
    - 60-80: HIGH - Strong attribution confidence
    - 80-100: CRITICAL - High confidence APT attribution
    """
    
    def __init__(self):
        self.infrastructure_analyzer = InfrastructureAnalyzer()
        self.ttp_analyzer = TTPAnalyzer()
        self.target_analyzer = TargetPatternAnalyzer()
        self.temporal_analyzer = TemporalAnalyzer()
        self.language_analyzer = LanguageAnalyzer()
    
    def calculate_cacs(
        self,
        infrastructure_data: Tuple[InfrastructureIndicator, List[Dict]],
        ttp_data: Tuple[TTPProfile, Dict[APTGroup, TTPProfile]],
        target_data: Tuple[TargetPattern, List[datetime]],
        temporal_data: List[TemporalSignature],
        language_data: List[LanguageArtifact]
    ) -> Dict:
        """
        Calculate Cyber Attribution Confidence Score.
        
        Args:
            infrastructure_data: (indicators, known_campaigns)
            ttp_data: (current_profile, known_group_ttps)
            target_data: (target_pattern, attack_timeline)
            temporal_data: List of temporal signatures
            language_data: List of language artifacts
        
        Returns:
            Complete CACS analysis with component scores
        """
        # Calculate component scores
        r60_result = self.infrastructure_analyzer.analyze_infrastructure_overlap(*infrastructure_data)
        r61_result = self.ttp_analyzer.analyze_ttp_consistency(*ttp_data)
        r62_result = self.target_analyzer.analyze_target_pattern(*target_data)
        r63_result = self.temporal_analyzer.analyze_temporal_signature(temporal_data)
        r64_result = self.language_analyzer.analyze_language_artifacts(language_data)
        
        # Extract scores
        r60_score = r60_result["R60_infrastructure_score"]
        r61_score = r61_result["R61_ttp_score"]
        r62_score = r62_result["R62_target_pattern_score"]
        r63_score = r63_result["R63_temporal_score"]
        r64_score = r64_result["R64_language_score"]
        
        # Calculate CACS (weighted average)
        cacs = (0.25 * r60_score +
                0.25 * r61_score +
                0.20 * r62_score +
                0.15 * r63_score +
                0.15 * r64_score)
        
        # Overall confidence
        confidence = self._calculate_overall_confidence(
            r60_result, r61_result, r62_result, r63_result, r64_result
        )
        
        # Attributed APT group
        attributed_group = self._determine_attributed_group(
            r60_result, r61_result, r62_result, r63_result, r64_result
        )
        
        return {
            "cacs": round(cacs, 2),
            "confidence": round(confidence, 3),
            "attributed_apt_group": attributed_group,
            "interpretation": self._interpret_cacs(cacs),
            "component_scores": {
                "R60_infrastructure": r60_score,
                "R61_ttp": r61_score,
                "R62_target_pattern": r62_score,
                "R63_temporal": r63_score,
                "R64_language": r64_score
            },
            "detailed_results": {
                "R60": r60_result,
                "R61": r61_result,
                "R62": r62_result,
                "R63": r63_result,
                "R64": r64_result
            },
            "attribution_summary": self._generate_attribution_summary(
                attributed_group, r60_result, r61_result, r62_result
            ),
            "timestamp": datetime.now().isoformat()
        }
    
    def _calculate_overall_confidence(self, *results) -> float:
        """Calculate overall confidence in attribution."""
        confidence_sum = 0.0
        count = 0
        
        for result in results:
            if "confidence" in result:
                confidence_sum += result.get("confidence", 0.5)
                count += 1
            elif result.get("evidence_count", 0) > 0:
                # Estimate confidence from evidence count
                confidence_sum += min(0.9, 0.5 + result["evidence_count"] * 0.1)
                count += 1
        
        return confidence_sum / count if count > 0 else 0.5
    
    def _determine_attributed_group(self, *results) -> Dict:
        """Determine most likely APT group based on all evidence."""
        group_evidence = {}
        
        # Collect group mentions from all results
        for result in results:
            # Check for likely_groups
            if "likely_groups" in result:
                for group_data in result["likely_groups"]:
                    group = group_data.get("group", "UNKNOWN")
                    match_count = group_data.get("match_count", 1)
                    group_evidence[group] = group_evidence.get(group, 0) + match_count
            
            # Check for most_similar_group
            if "most_similar_group" in result and result["most_similar_group"]:
                group = result["most_similar_group"]
                group_evidence[group] = group_evidence.get(group, 0) + 2
            
            # Check for likely_state_sponsors
            if "likely_state_sponsors" in result:
                for sponsor in result["likely_state_sponsors"]:
                    group_evidence[sponsor] = group_evidence.get(sponsor, 0) + 1
        
        if not group_evidence:
            return {
                "group": "UNKNOWN",
                "confidence": "LOW",
                "evidence_strength": 0
            }
        
        # Get top group
        top_group = max(group_evidence.items(), key=lambda x: x[1])
        
        return {
            "group": top_group[0],
            "evidence_strength": top_group[1],
            "confidence": "HIGH" if top_group[1] >= 5 else "MODERATE" if top_group[1] >= 3 else "LOW",
            "alternative_groups": sorted(
                [(g, s) for g, s in group_evidence.items() if g != top_group[0]],
                key=lambda x: x[1],
                reverse=True
            )[:2]
        }
    
    def _interpret_cacs(self, cacs: float) -> Dict:
        """Interpret CACS value."""
        if cacs < 20:
            level = "LOW"
            description = "Insufficient data for confident attribution"
            recommendation = "Continue investigation; gather more indicators"
        elif cacs < 40:
            level = "MODERATE"
            description = "Some APT indicators present"
            recommendation = "Enhanced monitoring; correlate with threat intelligence"
        elif cacs < 60:
            level = "SUBSTANTIAL"
            description = "Likely APT group identified"
            recommendation = "High priority investigation; implement countermeasures"
        elif cacs < 80:
            level = "HIGH"
            description = "Strong attribution confidence"
            recommendation = "Incident response; consider attribution briefing"
        else:
            level = "CRITICAL"
            description = "High confidence APT attribution"
            recommendation = "Full incident response; law enforcement notification; diplomatic action"
        
        return {
            "level": level,
            "description": description,
            "recommendation": recommendation,
            "range": self._get_range_description(cacs)
        }
    
    def _get_range_description(self, cacs: float) -> str:
        """Get CACS range description."""
        if cacs < 20:
            return "0-20 (LOW)"
        elif cacs < 40:
            return "20-40 (MODERATE)"
        elif cacs < 60:
            return "40-60 (SUBSTANTIAL)"
        elif cacs < 80:
            return "60-80 (HIGH)"
        else:
            return "80-100 (CRITICAL)"
    
    def _generate_attribution_summary(
        self,
        attributed_group: Dict,
        infra_result: Dict,
        ttp_result: Dict,
        target_result: Dict
    ) -> str:
        """Generate human-readable attribution summary."""
        group_name = attributed_group["group"]
        confidence = attributed_group["confidence"]
        
        summary = f"Attribution: {group_name} ({confidence} confidence)\n\n"
        
        summary += "Key Evidence:\n"
        
        # Infrastructure evidence
        if infra_result.get("evidence_count", 0) > 0:
            summary += f"- Infrastructure: {infra_result['evidence_count']} overlap indicators\n"
        
        # TTP evidence
        if ttp_result.get("similarity_count", 0) > 0:
            summary += f"- TTPs: {ttp_result['similarity_count']} technique similarities\n"
        
        # Targeting evidence
        if target_result.get("likely_state_sponsors"):
            sponsors = ", ".join(target_result["likely_state_sponsors"])
            summary += f"- Targeting: Aligns with {sponsors} interests\n"
        
        return summary


# Export all classes
__all__ = [
    "APTGroup",
    "AttackPhase",
    "TargetSector",
    "InfrastructureIndicator",
    "TTPProfile",
    "TargetPattern",
    "TemporalSignature",
    "LanguageArtifact",
    "InfrastructureAnalyzer",
    "TTPAnalyzer",
    "TargetPatternAnalyzer",
    "TemporalAnalyzer",
    "LanguageAnalyzer",
    "CyberAttributionAnalyzer"
]
