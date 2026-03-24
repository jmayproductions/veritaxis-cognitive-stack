-- MaySkull Agent Identity & Substrate Schema
-- Version: 004
-- Description: Agent identity, permissions, roles, and reputation

-- Agent identities table
CREATE TABLE IF NOT EXISTS agent_identities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    identity_id VARCHAR(100) UNIQUE NOT NULL,
    public_key TEXT NOT NULL,
    identity_type VARCHAR(50),
    trust_level INTEGER DEFAULT 0,
    reputation_score REAL DEFAULT 0.0,
    verified BOOLEAN DEFAULT FALSE,
    metadata JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_agent_identities_type ON agent_identities(identity_type);
CREATE INDEX idx_agent_identities_trust ON agent_identities(trust_level DESC);

-- Agent roles table
CREATE TABLE IF NOT EXISTS agent_roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    permissions JSON NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Agent role assignments
CREATE TABLE IF NOT EXISTS agent_role_assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id INTEGER NOT NULL,
    role_id INTEGER NOT NULL,
    granted_by VARCHAR(255),
    granted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(id),
    FOREIGN KEY (role_id) REFERENCES agent_roles(id),
    UNIQUE(agent_id, role_id)
);

CREATE INDEX idx_role_assignments_agent ON agent_role_assignments(agent_id);
CREATE INDEX idx_role_assignments_role ON agent_role_assignments(role_id);

-- Agent permissions table
CREATE TABLE IF NOT EXISTS agent_permissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id INTEGER NOT NULL,
    permission_name VARCHAR(255) NOT NULL,
    resource_type VARCHAR(100),
    resource_id VARCHAR(255),
    granted_by VARCHAR(255),
    granted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(id)
);

CREATE INDEX idx_agent_permissions_agent ON agent_permissions(agent_id);
CREATE INDEX idx_agent_permissions_name ON agent_permissions(permission_name);

-- Agent reputation events
CREATE TABLE IF NOT EXISTS agent_reputation_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id INTEGER NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    score_delta REAL NOT NULL,
    reason TEXT,
    created_by VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(id)
);

CREATE INDEX idx_reputation_events_agent ON agent_reputation_events(agent_id);
CREATE INDEX idx_reputation_events_created_at ON agent_reputation_events(created_at);

-- Agent collaborations table
CREATE TABLE IF NOT EXISTS agent_collaborations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    collaboration_id VARCHAR(100) UNIQUE NOT NULL,
    agent_ids JSON NOT NULL,
    task_description TEXT,
    status VARCHAR(50),
    result JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

CREATE INDEX idx_collaborations_status ON agent_collaborations(status);
