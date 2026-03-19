"""
Entity Data Models
==================

Core entity representations for geopolitical analysis.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from pathlib import Path
import json


class EntityType(Enum):
    """Supported entity types for analysis"""
    COUNTRY = "country"
    FTO = "fto"  # Foreign Terrorist Organization
    FOUNDATION = "foundation"
    INFLUENCER = "influencer"
    CORPORATION = "corporation"


@dataclass
class EntityMetadata:
    """Metadata for entity tracking"""
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    version: str = "1.0.0"
    source: Optional[str] = None
    confidence_score: float = 0.0
    verification_status: str = "unverified"
    tags: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "version": self.version,
            "source": self.source,
            "confidence_score": self.confidence_score,
            "verification_status": self.verification_status,
            "tags": self.tags
        }


@dataclass
class Entity:
    """Base entity representation"""
    name: str
    entity_type: EntityType
    metadata: EntityMetadata = field(default_factory=EntityMetadata)
    
    # Basic identifiers
    official_name: Optional[str] = None
    aliases: List[str] = field(default_factory=list)
    iso_codes: Dict[str, str] = field(default_factory=dict)  # ISO-3166, etc.
    
    # Geographic
    region: Optional[str] = None
    subregion: Optional[str] = None
    capital: Optional[str] = None
    coordinates: Optional[tuple[float, float]] = None
    
    # Basic metrics
    population: Optional[int] = None
    gdp: Optional[float] = None
    area_km2: Optional[float] = None
    
    # Custom attributes
    attributes: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert entity to dictionary"""
        return {
            "name": self.name,
            "entity_type": self.entity_type.value,
            "metadata": self.metadata.to_dict(),
            "official_name": self.official_name,
            "aliases": self.aliases,
            "iso_codes": self.iso_codes,
            "region": self.region,
            "subregion": self.subregion,
            "capital": self.capital,
            "coordinates": self.coordinates,
            "population": self.population,
            "gdp": self.gdp,
            "area_km2": self.area_km2,
            "attributes": self.attributes
        }
    
    def to_json(self, filepath: Optional[Path] = None) -> str:
        """Export entity to JSON"""
        data = self.to_dict()
        json_str = json.dumps(data, indent=2)
        
        if filepath:
            filepath.write_text(json_str)
        
        return json_str
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Entity':
        """Create entity from dictionary"""
        entity_type = EntityType(data['entity_type'])
        metadata_data = data.get('metadata', {})
        
        # Reconstruct metadata
        metadata = EntityMetadata(
            created_at=datetime.fromisoformat(metadata_data.get('created_at', datetime.now().isoformat())),
            updated_at=datetime.fromisoformat(metadata_data.get('updated_at', datetime.now().isoformat())),
            version=metadata_data.get('version', '1.0.0'),
            source=metadata_data.get('source'),
            confidence_score=metadata_data.get('confidence_score', 0.0),
            verification_status=metadata_data.get('verification_status', 'unverified'),
            tags=metadata_data.get('tags', [])
        )
        
        return cls(
            name=data['name'],
            entity_type=entity_type,
            metadata=metadata,
            official_name=data.get('official_name'),
            aliases=data.get('aliases', []),
            iso_codes=data.get('iso_codes', {}),
            region=data.get('region'),
            subregion=data.get('subregion'),
            capital=data.get('capital'),
            coordinates=tuple(data['coordinates']) if data.get('coordinates') else None,
            population=data.get('population'),
            gdp=data.get('gdp'),
            area_km2=data.get('area_km2'),
            attributes=data.get('attributes', {})
        )


@dataclass
class GeopoliticalEntity(Entity):
    """Enhanced entity with geopolitical analysis capabilities"""
    
    # Political System
    government_type: Optional[str] = None
    head_of_state: Optional[str] = None
    head_of_government: Optional[str] = None
    political_stability_index: Optional[float] = None
    
    # Economic
    gdp_per_capita: Optional[float] = None
    gdp_growth_rate: Optional[float] = None
    unemployment_rate: Optional[float] = None
    inflation_rate: Optional[float] = None
    major_industries: List[str] = field(default_factory=list)
    trade_partners: List[str] = field(default_factory=list)
    
    # Military & Security
    military_expenditure: Optional[float] = None
    military_expenditure_pct_gdp: Optional[float] = None
    active_military_personnel: Optional[int] = None
    nuclear_capability: bool = False
    
    # Diplomatic
    un_membership: bool = True
    major_alliances: List[str] = field(default_factory=list)
    diplomatic_relations: Dict[str, str] = field(default_factory=dict)
    
    # Cultural
    official_languages: List[str] = field(default_factory=list)
    major_religions: List[str] = field(default_factory=list)
    ethnic_groups: Dict[str, float] = field(default_factory=dict)
    
    # Infrastructure
    internet_penetration: Optional[float] = None
    mobile_penetration: Optional[float] = None
    literacy_rate: Optional[float] = None
    
    # Energy & Resources
    energy_sources: Dict[str, float] = field(default_factory=dict)
    natural_resources: List[str] = field(default_factory=list)
    water_stress_level: Optional[str] = None
    
    # Social
    human_development_index: Optional[float] = None
    gini_coefficient: Optional[float] = None
    life_expectancy: Optional[float] = None
    
    # Blockchain & Tech
    crypto_adoption_index: Optional[float] = None
    blockchain_projects: List[str] = field(default_factory=list)
    cbdc_status: Optional[str] = None  # Central Bank Digital Currency
    
    # Cyber
    cyber_defense_ranking: Optional[int] = None
    cyber_attack_frequency: Optional[int] = None
    
    def to_dict(self) -> Dict:
        """Convert geopolitical entity to dictionary"""
        base_dict = super().to_dict()
        base_dict.update({
            "government_type": self.government_type,
            "head_of_state": self.head_of_state,
            "head_of_government": self.head_of_government,
            "political_stability_index": self.political_stability_index,
            "gdp_per_capita": self.gdp_per_capita,
            "gdp_growth_rate": self.gdp_growth_rate,
            "unemployment_rate": self.unemployment_rate,
            "inflation_rate": self.inflation_rate,
            "major_industries": self.major_industries,
            "trade_partners": self.trade_partners,
            "military_expenditure": self.military_expenditure,
            "military_expenditure_pct_gdp": self.military_expenditure_pct_gdp,
            "active_military_personnel": self.active_military_personnel,
            "nuclear_capability": self.nuclear_capability,
            "un_membership": self.un_membership,
            "major_alliances": self.major_alliances,
            "diplomatic_relations": self.diplomatic_relations,
            "official_languages": self.official_languages,
            "major_religions": self.major_religions,
            "ethnic_groups": self.ethnic_groups,
            "internet_penetration": self.internet_penetration,
            "mobile_penetration": self.mobile_penetration,
            "literacy_rate": self.literacy_rate,
            "energy_sources": self.energy_sources,
            "natural_resources": self.natural_resources,
            "water_stress_level": self.water_stress_level,
            "human_development_index": self.human_development_index,
            "gini_coefficient": self.gini_coefficient,
            "life_expectancy": self.life_expectancy,
            "crypto_adoption_index": self.crypto_adoption_index,
            "blockchain_projects": self.blockchain_projects,
            "cbdc_status": self.cbdc_status,
            "cyber_defense_ranking": self.cyber_defense_ranking,
            "cyber_attack_frequency": self.cyber_attack_frequency
        })
        return base_dict
    
    @classmethod
    def from_entity(cls, entity: Entity) -> 'GeopoliticalEntity':
        """Convert base Entity to GeopoliticalEntity"""
        return cls(
            name=entity.name,
            entity_type=entity.entity_type,
            metadata=entity.metadata,
            official_name=entity.official_name,
            aliases=entity.aliases,
            iso_codes=entity.iso_codes,
            region=entity.region,
            subregion=entity.subregion,
            capital=entity.capital,
            coordinates=entity.coordinates,
            population=entity.population,
            gdp=entity.gdp,
            area_km2=entity.area_km2,
            attributes=entity.attributes
        )
    
    def get_risk_profile(self) -> Dict[str, Any]:
        """Generate risk assessment profile"""
        risk_factors = {
            "political_stability": self.political_stability_index or 0.0,
            "economic_health": self._calculate_economic_health(),
            "security_posture": self._calculate_security_posture(),
            "cyber_risk": self._calculate_cyber_risk(),
            "overall_risk": 0.0
        }
        
        # Calculate overall risk
        scores = [v for v in risk_factors.values() if isinstance(v, (int, float))]
        if scores:
            risk_factors["overall_risk"] = sum(scores) / len(scores)
        
        return risk_factors
    
    def _calculate_economic_health(self) -> float:
        """Calculate economic health score (0-100)"""
        score = 50.0  # Baseline
        
        if self.gdp_growth_rate:
            score += min(self.gdp_growth_rate * 5, 20)
        
        if self.unemployment_rate:
            score -= min(self.unemployment_rate * 2, 20)
        
        if self.inflation_rate:
            score -= min(abs(self.inflation_rate - 2) * 5, 15)
        
        return max(0, min(100, score))
    
    def _calculate_security_posture(self) -> float:
        """Calculate security posture score (0-100)"""
        score = 50.0
        
        if self.military_expenditure_pct_gdp:
            # Normalize around 2% GDP
            score += min((self.military_expenditure_pct_gdp / 2) * 25, 30)
        
        if self.nuclear_capability:
            score += 20
        
        return max(0, min(100, score))
    
    def _calculate_cyber_risk(self) -> float:
        """Calculate cyber risk score (0-100, higher = more risk)"""
        score = 50.0
        
        if self.cyber_attack_frequency:
            score += min(self.cyber_attack_frequency / 10, 30)
        
        if self.cyber_defense_ranking:
            # Lower ranking = better defense = lower risk
            score -= min((100 - self.cyber_defense_ranking) / 2, 40)
        
        return max(0, min(100, score))
