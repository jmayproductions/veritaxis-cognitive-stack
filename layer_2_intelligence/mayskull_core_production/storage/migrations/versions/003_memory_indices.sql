-- MaySkull Memory System Schema
-- Version: 003
-- Description: Memory storage, indexing, and retrieval

-- Memory entries table
CREATE TABLE IF NOT EXISTS memory_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    memory_id VARCHAR(100) UNIQUE NOT NULL,
    memory_type VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    embedding_vector BLOB,
    importance_score REAL DEFAULT 0.5,
    access_count INTEGER DEFAULT 0,
    last_accessed_at TIMESTAMP,
    decay_rate REAL DEFAULT 0.01,
    consolidation_level INTEGER DEFAULT 0,
    metadata JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP
);

CREATE INDEX idx_memory_type ON memory_entries(memory_type);
CREATE INDEX idx_memory_importance ON memory_entries(importance_score DESC);
CREATE INDEX idx_memory_access_count ON memory_entries(access_count DESC);
CREATE INDEX idx_memory_created_at ON memory_entries(created_at);

-- Memory associations table (for semantic links)
CREATE TABLE IF NOT EXISTS memory_associations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_memory_id INTEGER NOT NULL,
    to_memory_id INTEGER NOT NULL,
    association_type VARCHAR(50),
    strength REAL DEFAULT 1.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (from_memory_id) REFERENCES memory_entries(id),
    FOREIGN KEY (to_memory_id) REFERENCES memory_entries(id),
    UNIQUE(from_memory_id, to_memory_id, association_type)
);

CREATE INDEX idx_associations_from ON memory_associations(from_memory_id);
CREATE INDEX idx_associations_to ON memory_associations(to_memory_id);

-- Memory consolidation log
CREATE TABLE IF NOT EXISTS memory_consolidation_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    consolidation_id VARCHAR(100) UNIQUE NOT NULL,
    memory_count INTEGER,
    entries_consolidated JSON,
    consolidation_method VARCHAR(100),
    execution_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Memory search cache
CREATE TABLE IF NOT EXISTS memory_search_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query_hash VARCHAR(64) UNIQUE NOT NULL,
    query_text TEXT,
    results JSON,
    hit_count INTEGER DEFAULT 1,
    last_hit_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_search_cache_hit_count ON memory_search_cache(hit_count DESC);
CREATE INDEX idx_search_cache_last_hit ON memory_search_cache(last_hit_at DESC);
