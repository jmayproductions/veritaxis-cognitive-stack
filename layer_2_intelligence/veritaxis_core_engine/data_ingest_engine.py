#!/usr/bin/env python3
"""
Enhanced Data Ingest & Evidence Store - Priority 2
Multi-source ingestion + provenance ledger for Veritaxis

Role: Unified data ingestion hub with cryptographic provenance tracking
Assets: Enhanced veritaxis_feed_scan.py, provenance ledger, multi-source support
"""

import logging
import json
import hashlib
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timezone
from dataclasses import dataclass, asdict
from enum import Enum
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import existing functionality
try:
    from engines.veritaxis_feed_scan import fetch_recent_tweets, detect_contradiction, initialize_nlp_models
    from core.intelligence.media_scraping import SNScrapeClient, EventRegistryClient
    from core.intelligence.nlp_transformers import classify_text, analyze_sentiment, generate_embeddings
except ImportError as e:
    logger.warning(f"Could not import some feed scan dependencies: {e}")


class SourceType(Enum):
    """Types of data sources"""
    TWITTER = "twitter"
    NEWS_ARTICLE = "news_article"
    DOCUMENT = "document"
    TESTIMONY = "testimony"
    FINANCIAL_RECORD = "financial_record"
    SOCIAL_MEDIA = "social_media"
    WEB_SCRAPE = "web_scrape"
    API_FEED = "api_feed"
    USER_INPUT = "user_input"
    INTERNAL_ANALYSIS = "internal_analysis"


class DataQuality(Enum):
    """Data quality levels"""
    HIGH = "high"          # Verified, authenticated sources
    MEDIUM = "medium"      # Credible but unverified
    LOW = "low"           # Questionable or unverified
    UNKNOWN = "unknown"    # Quality not assessed


@dataclass
class ProvenanceRecord:
    """Cryptographic provenance record for evidence chain"""
    record_id: str
    source_hash: str
    content_hash: str
    timestamp: datetime
    chain_hash: str
    previous_hash: Optional[str]
    metadata: Dict[str, Any]


@dataclass
class DataSource:
    """Standardized data source information"""
    source_id: str
    source_type: SourceType
    url: Optional[str]
    api_endpoint: Optional[str]
    credentials: Optional[Dict[str, str]]
    metadata: Dict[str, Any]
    last_accessed: Optional[datetime]
    active: bool


@dataclass
class IngestedData:
    """Standardized ingested data container"""
    data_id: str
    content: str
    source: DataSource
    timestamp: datetime
    data_quality: DataQuality
    confidence_score: float
    extracted_entities: List[str]
    content_type: str
    raw_data: Dict[str, Any]
    provenance: ProvenanceRecord
    nlp_analysis: Optional[Dict[str, Any]]


class ProvenanceLedger:
    """Cryptographic provenance tracking for evidence chain integrity"""
    
    def __init__(self):
        self.chain = []
        self.genesis_hash = self._calculate_hash("VERITAXIS_GENESIS_BLOCK")
        logger.info("Provenance ledger initialized")

    def _calculate_hash(self, data: str) -> str:
        """Calculate SHA-256 hash of data"""
        return hashlib.sha256(data.encode('utf-8')).hexdigest()

    def _get_last_hash(self) -> str:
        """Get hash of last record in chain"""
        if not self.chain:
            return self.genesis_hash
        return self.chain[-1].chain_hash

    def add_record(self, source_info: str, content: str, metadata: Dict[str, Any]) -> ProvenanceRecord:
        """Add new record to provenance chain"""
        record_id = str(uuid.uuid4())
        source_hash = self._calculate_hash(source_info)
        content_hash = self._calculate_hash(content)
        timestamp = datetime.now(timezone.utc)
        previous_hash = self._get_last_hash()
        
        # Create chain hash from all components
        chain_data = f"{record_id}{source_hash}{content_hash}{timestamp.isoformat()}{previous_hash}"
        chain_hash = self._calculate_hash(chain_data)
        
        record = ProvenanceRecord(
            record_id=record_id,
            source_hash=source_hash,
            content_hash=content_hash,
            timestamp=timestamp,
            chain_hash=chain_hash,
            previous_hash=previous_hash,
            metadata=metadata
        )
        
        self.chain.append(record)
        logger.info(f"Provenance record added: {record_id}")
        return record

    def verify_chain(self) -> bool:
        """Verify integrity of provenance chain"""
        if not self.chain:
            return True
        
        expected_previous = self.genesis_hash
        for record in self.chain:
            if record.previous_hash != expected_previous:
                logger.error(f"Chain integrity violation at record {record.record_id}")
                return False
            expected_previous = record.chain_hash
        
        logger.info("Provenance chain verified successfully")
        return True

    def export_chain(self) -> List[Dict[str, Any]]:
        """Export complete provenance chain"""
        return [asdict(record) for record in self.chain]


class DataIngestEngine:
    """Enhanced multi-source data ingestion engine"""
    
    def __init__(self):
        self.sources = {}
        self.ingested_data = []
        self.provenance_ledger = ProvenanceLedger()
        self.nlp_models = None
        self._initialize_nlp()
        logger.info("Data Ingest Engine initialized")

    def _initialize_nlp(self):
        """Initialize NLP models for content analysis"""
        try:
            self.nlp_models = initialize_nlp_models()
            logger.info("NLP models initialized for content analysis")
        except Exception as e:
            logger.warning(f"Could not initialize NLP models: {e}")

    def register_source(self, source: DataSource):
        """Register a new data source"""
        self.sources[source.source_id] = source
        logger.info(f"Data source registered: {source.source_id} ({source.source_type.value})")

    def _assess_data_quality(self, content: str, source: DataSource) -> DataQuality:
        """Assess quality of ingested data"""
        # Basic quality assessment heuristics
        if source.source_type in [SourceType.DOCUMENT, SourceType.FINANCIAL_RECORD]:
            return DataQuality.HIGH
        elif source.source_type in [SourceType.NEWS_ARTICLE, SourceType.API_FEED]:
            return DataQuality.MEDIUM
        elif source.source_type in [SourceType.TWITTER, SourceType.SOCIAL_MEDIA]:
            return DataQuality.LOW if len(content) < 50 else DataQuality.MEDIUM
        else:
            return DataQuality.UNKNOWN

    def _extract_entities(self, content: str) -> List[str]:
        """Extract named entities from content"""
        # Placeholder for entity extraction
        # Could integrate with spaCy, NLTK, or custom NER models
        entities = []
        
        # Simple keyword-based entity detection
        political_keywords = ['senator', 'president', 'minister', 'congressman', 'mayor']
        org_keywords = ['corporation', 'company', 'organization', 'foundation', 'institute']
        
        content_lower = content.lower()
        for keyword in political_keywords + org_keywords:
            if keyword in content_lower:
                entities.append(keyword.title())
        
        return list(set(entities))

    def _run_nlp_analysis(self, content: str) -> Dict[str, Any]:
        """Run NLP analysis on content"""
        analysis = {}
        
        try:
            # Use existing NLP transformers
            analysis['classification'] = classify_text(content)
            analysis['sentiment'] = analyze_sentiment(content)
            analysis['embeddings'] = generate_embeddings(content)
            
            # Additional analysis if models available
            if self.nlp_models:
                nli_model, sentence_encoder = self.nlp_models
                # Could add more sophisticated analysis here
                
        except Exception as e:
            logger.error(f"NLP analysis error: {e}")
            analysis['error'] = str(e)
        
        return analysis

    def ingest_twitter_data(self, username: str, limit: int = 10) -> List[IngestedData]:
        """Ingest data from Twitter using enhanced feed scan"""
        ingested_items = []
        
        try:
            # Use existing feed scan functionality
            tweets = fetch_recent_tweets(username, limit)
            
            # Create or get Twitter source
            source_id = f"twitter_{username}"
            if source_id not in self.sources:
                source = DataSource(
                    source_id=source_id,
                    source_type=SourceType.TWITTER,
                    url=f"https://twitter.com/{username}",
                    api_endpoint=None,
                    credentials=None,
                    metadata={"username": username},
                    last_accessed=datetime.now(timezone.utc),
                    active=True
                )
                self.register_source(source)
            else:
                source = self.sources[source_id]
                source.last_accessed = datetime.now(timezone.utc)
            
            # Process each tweet
            for tweet in tweets:
                content = tweet['content']
                
                # Create provenance record
                provenance = self.provenance_ledger.add_record(
                    source_info=f"twitter_{username}_{tweet['date']}",
                    content=content,
                    metadata={'tweet_date': tweet['date'], 'username': username}
                )
                
                # Assess quality and extract entities
                quality = self._assess_data_quality(content, source)
                entities = self._extract_entities(content)
                nlp_analysis = self._run_nlp_analysis(content)
                
                # Create ingested data record
                data_record = IngestedData(
                    data_id=str(uuid.uuid4()),
                    content=content,
                    source=source,
                    timestamp=datetime.now(timezone.utc),
                    data_quality=quality,
                    confidence_score=0.7,  # Base confidence for Twitter
                    extracted_entities=entities,
                    content_type="text/tweet",
                    raw_data=tweet,
                    provenance=provenance,
                    nlp_analysis=nlp_analysis
                )
                
                self.ingested_data.append(data_record)
                ingested_items.append(data_record)
            
            logger.info(f"Ingested {len(ingested_items)} tweets from @{username}")
            
        except Exception as e:
            logger.error(f"Twitter ingestion error for {username}: {e}")
        
        return ingested_items

    def ingest_news_article(self, url: str, content: str, title: str = None) -> IngestedData:
        """Ingest news article data"""
        try:
            # Create news source
            source_id = f"news_{hashlib.sha256(url.encode()).hexdigest()[:8]}"
            source = DataSource(
                source_id=source_id,
                source_type=SourceType.NEWS_ARTICLE,
                url=url,
                api_endpoint=None,
                credentials=None,
                metadata={"title": title or "Unknown"},
                last_accessed=datetime.now(timezone.utc),
                active=True
            )
            
            if source_id not in self.sources:
                self.register_source(source)
            
            # Create provenance record
            provenance = self.provenance_ledger.add_record(
                source_info=f"news_article_{url}",
                content=content,
                metadata={'url': url, 'title': title}
            )
            
            # Process content
            quality = self._assess_data_quality(content, source)
            entities = self._extract_entities(content)
            nlp_analysis = self._run_nlp_analysis(content)
            
            data_record = IngestedData(
                data_id=str(uuid.uuid4()),
                content=content,
                source=source,
                timestamp=datetime.now(timezone.utc),
                data_quality=quality,
                confidence_score=0.8,  # Higher confidence for news
                extracted_entities=entities,
                content_type="text/article",
                raw_data={"url": url, "title": title},
                provenance=provenance,
                nlp_analysis=nlp_analysis
            )
            
            self.ingested_data.append(data_record)
            logger.info(f"News article ingested: {title or url}")
            return data_record
            
        except Exception as e:
            logger.error(f"News ingestion error for {url}: {e}")
            raise

    def ingest_document(self, content: str, document_type: str, metadata: Dict[str, Any]) -> IngestedData:
        """Ingest document data with high confidence"""
        try:
            source_id = f"document_{hashlib.sha256(content.encode()).hexdigest()[:8]}"
            source = DataSource(
                source_id=source_id,
                source_type=SourceType.DOCUMENT,
                url=metadata.get('source_url'),
                api_endpoint=None,
                credentials=None,
                metadata=metadata,
                last_accessed=datetime.now(timezone.utc),
                active=True
            )
            
            if source_id not in self.sources:
                self.register_source(source)
            
            # Create provenance record
            provenance = self.provenance_ledger.add_record(
                source_info=f"document_{document_type}",
                content=content,
                metadata=metadata
            )
            
            # Process content
            quality = DataQuality.HIGH  # Documents are high quality
            entities = self._extract_entities(content)
            nlp_analysis = self._run_nlp_analysis(content)
            
            data_record = IngestedData(
                data_id=str(uuid.uuid4()),
                content=content,
                source=source,
                timestamp=datetime.now(timezone.utc),
                data_quality=quality,
                confidence_score=0.95,  # Very high confidence for documents
                extracted_entities=entities,
                content_type=f"document/{document_type}",
                raw_data=metadata,
                provenance=provenance,
                nlp_analysis=nlp_analysis
            )
            
            self.ingested_data.append(data_record)
            logger.info(f"Document ingested: {document_type}")
            return data_record
            
        except Exception as e:
            logger.error(f"Document ingestion error: {e}")
            raise

    def get_ingested_data(self, limit: Optional[int] = None, 
                         source_type: Optional[SourceType] = None,
                         quality_filter: Optional[DataQuality] = None) -> List[IngestedData]:
        """Retrieve ingested data with optional filters"""
        filtered_data = self.ingested_data
        
        if source_type:
            filtered_data = [d for d in filtered_data if d.source.source_type == source_type]
        
        if quality_filter:
            filtered_data = [d for d in filtered_data if d.data_quality == quality_filter]
        
        if limit:
            filtered_data = filtered_data[-limit:]  # Get most recent
        
        return filtered_data

    def export_evidence_store(self) -> Dict[str, Any]:
        """Export complete evidence store with provenance"""
        return {
            'metadata': {
                'total_records': len(self.ingested_data),
                'sources_count': len(self.sources),
                'chain_integrity': self.provenance_ledger.verify_chain(),
                'export_timestamp': datetime.now(timezone.utc).isoformat()
            },
            'sources': {sid: asdict(source) for sid, source in self.sources.items()},
            'ingested_data': [asdict(data) for data in self.ingested_data],
            'provenance_chain': self.provenance_ledger.export_chain()
        }

    def detect_contradictions_in_store(self, entity: str) -> List[Dict[str, Any]]:
        """Detect contradictions across all ingested data for an entity"""
        contradictions = []
        
        if not self.nlp_models:
            logger.warning("NLP models not available for contradiction detection")
            return contradictions
        
        # Get all data mentioning the entity
        entity_data = [d for d in self.ingested_data if entity.lower() in d.content.lower()]
        
        if len(entity_data) < 2:
            return contradictions
        
        # Build past claims for contradiction detection
        past_claims = {entity: []}
        for data in entity_data[:-1]:  # All but the last one
            past_claims[entity].append({
                'claim': data.content,
                'timestamp': data.timestamp.isoformat(),
                'source': data.source.source_id
            })
        
        # Check latest data against past claims
        latest_data = entity_data[-1]
        nli_model, sentence_encoder = self.nlp_models
        
        contradiction = detect_contradiction(
            entity=entity,
            new_text=latest_data.content,
            past_claims=past_claims,
            nli_model=nli_model,
            sentence_encoder=sentence_encoder
        )
        
        if contradiction:
            contradictions.append(contradiction)
        
        return contradictions


# Global data ingest engine instance
ingest_engine_instance = None

def get_ingest_engine() -> DataIngestEngine:
    """Get global data ingest engine instance (singleton pattern)"""
    global ingest_engine_instance
    if ingest_engine_instance is None:
        ingest_engine_instance = DataIngestEngine()
    return ingest_engine_instance


if __name__ == "__main__":
    # Test the enhanced data ingest system
    print("Testing Enhanced Data Ingest & Evidence Store")
    print("=" * 50)
    
    engine = DataIngestEngine()
    
    # Test Twitter ingestion
    print("\n1. Testing Twitter ingestion...")
    try:
        twitter_data = engine.ingest_twitter_data("elonmusk", limit=3)
        print(f"✓ Ingested {len(twitter_data)} tweets")
    except Exception as e:
        print(f"Twitter test skipped: {e}")
    
    # Test document ingestion
    print("\n2. Testing document ingestion...")
    doc_content = "Official statement: We are committed to transparency and accountability in all operations."
    doc_data = engine.ingest_document(
        content=doc_content,
        document_type="official_statement",
        metadata={"author": "Test Organization", "date": "2025-09-18"}
    )
    print(f"✓ Document ingested: {doc_data.data_id}")
    
    # Test provenance verification
    print("\n3. Testing provenance chain...")
    chain_valid = engine.provenance_ledger.verify_chain()
    print(f"✓ Provenance chain valid: {chain_valid}")
    
    # Export evidence store
    print("\n4. Testing evidence store export...")
    export_data = engine.export_evidence_store()
    print(f"✓ Evidence store exported: {export_data['metadata']['total_records']} records")
    
    print("\n🎉 Enhanced Data Ingest & Evidence Store tests completed!")