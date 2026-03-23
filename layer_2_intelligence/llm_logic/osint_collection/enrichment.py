"""
Data Enrichment
===============

Enrichment strategies for intelligence data.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import re


class EnrichmentStrategy(Enum):
    """Enrichment strategies"""
    METADATA_EXTRACTION = "metadata_extraction"
    CONTEXT_BUILDING = "context_building"
    ENTITY_EXTRACTION = "entity_extraction"
    GEOLOCATION = "geolocation"
    TEMPORAL_ANALYSIS = "temporal_analysis"
    SENTIMENT_ANALYSIS = "sentiment_analysis"
    LANGUAGE_DETECTION = "language_detection"


@dataclass
class EnrichmentResult:
    """Result from enrichment operation"""
    strategy: EnrichmentStrategy
    enriched_data: Dict[str, Any]
    
    # Quality
    confidence: float = 0.5
    completeness: float = 0.5
    
    # Metadata
    enriched_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


class MetadataExtractor:
    """
    Extracts metadata from content
    """
    
    def __init__(self):
        self.extraction_history: List[Dict[str, Any]] = []
    
    def extract_metadata(
        self,
        content: Any,
        content_type: str = "text"
    ) -> Dict[str, Any]:
        """
        Extract metadata from content
        
        Args:
            content: Content to analyze
            content_type: Type of content (text, html, json, etc.)
        
        Returns:
            Extracted metadata
        """
        metadata = {
            'content_type': content_type,
            'extracted_at': datetime.now()
        }
        
        if content_type == "text":
            text = str(content)
            
            # Basic text statistics
            metadata.update({
                'length': len(text),
                'word_count': len(text.split()),
                'line_count': len(text.split('\n'))
            })
            
            # Extract dates
            dates = self._extract_dates(text)
            if dates:
                metadata['dates_mentioned'] = dates
            
            # Extract URLs
            urls = self._extract_urls(text)
            if urls:
                metadata['urls_mentioned'] = urls
            
            # Extract emails
            emails = self._extract_emails(text)
            if emails:
                metadata['emails_mentioned'] = emails
        
        self.extraction_history.append({
            'content_type': content_type,
            'metadata': metadata,
            'timestamp': datetime.now()
        })
        
        return metadata
    
    def _extract_dates(self, text: str) -> List[str]:
        """Extract date patterns from text"""
        # Simple date patterns
        patterns = [
            r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
            r'\d{2}/\d{2}/\d{4}',  # MM/DD/YYYY
            r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}',  # DD Month YYYY
        ]
        
        dates = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            dates.extend(matches)
        
        return list(set(dates))
    
    def _extract_urls(self, text: str) -> List[str]:
        """Extract URLs from text"""
        url_pattern = r'https?://[^\s<>"]+|www\.[^\s<>"]+'
        urls = re.findall(url_pattern, text)
        return list(set(urls))
    
    def _extract_emails(self, text: str) -> List[str]:
        """Extract email addresses from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return list(set(emails))


class ContextBuilder:
    """
    Builds context around intelligence items
    """
    
    def __init__(self):
        self.context_cache: Dict[str, Dict[str, Any]] = {}
    
    def build_context(
        self,
        item_id: str,
        item_data: Dict[str, Any],
        related_items: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Build context for intelligence item
        
        Args:
            item_id: Item identifier
            item_data: Item data
            related_items: Related intelligence items
        
        Returns:
            Contextual information
        """
        context = {
            'item_id': item_id,
            'temporal_context': {},
            'topical_context': {},
            'source_context': {},
            'entity_context': {}
        }
        
        # Temporal context
        if 'timestamp' in item_data:
            context['temporal_context'] = {
                'timestamp': item_data['timestamp'],
                'time_of_day': 'daytime',  # Simplified
                'day_of_week': 'unknown'
            }
        
        # Topical context
        if 'tags' in item_data:
            context['topical_context'] = {
                'tags': item_data['tags'],
                'primary_topic': item_data['tags'][0] if item_data['tags'] else None
            }
        
        # Related items context
        if related_items:
            context['related_items_count'] = len(related_items)
            context['related_tags'] = self._extract_common_tags(related_items)
        
        self.context_cache[item_id] = context
        return context
    
    def _extract_common_tags(
        self,
        items: List[Dict[str, Any]]
    ) -> List[str]:
        """Extract common tags from related items"""
        tag_counts = {}
        
        for item in items:
            for tag in item.get('tags', []):
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        # Get tags appearing in multiple items
        common_tags = [
            tag for tag, count in tag_counts.items()
            if count > 1
        ]
        
        return common_tags


class GeoLocationEnricher:
    """
    Geolocation enrichment
    """
    
    def __init__(self):
        # Simplified location database
        self.location_database = {
            'new york': {'lat': 40.7128, 'lon': -74.0060, 'country': 'USA'},
            'london': {'lat': 51.5074, 'lon': -0.1278, 'country': 'UK'},
            'tokyo': {'lat': 35.6762, 'lon': 139.6503, 'country': 'Japan'},
            'paris': {'lat': 48.8566, 'lon': 2.3522, 'country': 'France'}
        }
    
    def enrich_geolocation(
        self,
        location_mention: str
    ) -> Optional[Dict[str, Any]]:
        """
        Enrich location mention with coordinates
        
        Args:
            location_mention: Location name or mention
        
        Returns:
            Geolocation data
        """
        # Normalize
        location_key = location_mention.lower().strip()
        
        # Lookup in database
        if location_key in self.location_database:
            return self.location_database[location_key].copy()
        
        # Not found
        return None
    
    def extract_locations(
        self,
        text: str
    ) -> List[Dict[str, Any]]:
        """Extract and enrich locations from text"""
        locations = []
        
        # Simple pattern matching (in production: use NER)
        for location_name in self.location_database.keys():
            if location_name in text.lower():
                geo_data = self.enrich_geolocation(location_name)
                if geo_data:
                    geo_data['mention'] = location_name
                    locations.append(geo_data)
        
        return locations


class DataEnricher:
    """
    Main data enrichment engine
    
    Enriches intelligence with additional context and metadata
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Enrichment components
        self.metadata_extractor = MetadataExtractor()
        self.context_builder = ContextBuilder()
        self.geolocation_enricher = GeoLocationEnricher()
        
        # Enrichment history
        self.enrichment_history: List[EnrichmentResult] = []
    
    def enrich(
        self,
        item_id: str,
        item_data: Dict[str, Any],
        strategies: Optional[List[EnrichmentStrategy]] = None
    ) -> Dict[str, EnrichmentResult]:
        """
        Enrich intelligence item
        
        Args:
            item_id: Item identifier
            item_data: Item data to enrich
            strategies: Enrichment strategies to apply
        
        Returns:
            Dict of {strategy: EnrichmentResult}
        """
        if strategies is None:
            strategies = [
                EnrichmentStrategy.METADATA_EXTRACTION,
                EnrichmentStrategy.CONTEXT_BUILDING,
                EnrichmentStrategy.GEOLOCATION
            ]
        
        results = {}
        
        # Apply each strategy
        for strategy in strategies:
            if strategy == EnrichmentStrategy.METADATA_EXTRACTION:
                enriched = self.metadata_extractor.extract_metadata(
                    item_data.get('content', ''),
                    item_data.get('content_type', 'text')
                )
                
                results[strategy] = EnrichmentResult(
                    strategy=strategy,
                    enriched_data=enriched,
                    confidence=0.9,
                    completeness=0.8
                )
            
            elif strategy == EnrichmentStrategy.CONTEXT_BUILDING:
                enriched = self.context_builder.build_context(
                    item_id,
                    item_data,
                    item_data.get('related_items', [])
                )
                
                results[strategy] = EnrichmentResult(
                    strategy=strategy,
                    enriched_data=enriched,
                    confidence=0.8,
                    completeness=0.7
                )
            
            elif strategy == EnrichmentStrategy.GEOLOCATION:
                content = str(item_data.get('content', ''))
                locations = self.geolocation_enricher.extract_locations(content)
                
                results[strategy] = EnrichmentResult(
                    strategy=strategy,
                    enriched_data={'locations': locations},
                    confidence=0.7 if locations else 0.5,
                    completeness=1.0 if locations else 0.0
                )
        
        # Store in history
        for result in results.values():
            self.enrichment_history.append(result)
        
        return results
    
    def get_enrichment_summary(
        self,
        item_id: str
    ) -> Dict[str, Any]:
        """Get enrichment summary for item"""
        # Find all enrichments for this item
        item_enrichments = [
            e for e in self.enrichment_history
            if e.metadata.get('item_id') == item_id
        ]
        
        return {
            'item_id': item_id,
            'enrichment_count': len(item_enrichments),
            'strategies_applied': [e.strategy.value for e in item_enrichments],
            'avg_confidence': sum(e.confidence for e in item_enrichments) / len(item_enrichments) if item_enrichments else 0.0
        }
