-- MaySkull Governance Schema
-- Version: 002
-- Description: Governance, audit, and compliance tables

-- Audit log table
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id VARCHAR(100) UNIQUE NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    actor_id VARCHAR(255),
    actor_type VARCHAR(50),
    resource_type VARCHAR(100),
    resource_id VARCHAR(255),
    action VARCHAR(100) NOT NULL,
    status VARCHAR(50),
    ip_address VARCHAR(45),
    user_agent TEXT,
    metadata JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_log_event_type ON audit_log(event_type);
CREATE INDEX idx_audit_log_actor_id ON audit_log(actor_id);
CREATE INDEX idx_audit_log_created_at ON audit_log(created_at);
CREATE INDEX idx_audit_log_resource ON audit_log(resource_type, resource_id);

-- Decision provenance table
CREATE TABLE IF NOT EXISTS decision_provenance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    decision_id VARCHAR(100) UNIQUE NOT NULL,
    decision_type VARCHAR(100),
    input_data JSON,
    output_data JSON,
    reasoning_trace JSON,
    model_used VARCHAR(255),
    confidence_score REAL,
    review_status VARCHAR(50),
    reviewed_by VARCHAR(255),
    reviewed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_decision_provenance_type ON decision_provenance(decision_type);
CREATE INDEX idx_decision_provenance_created_at ON decision_provenance(created_at);

-- Compliance policies table
CREATE TABLE IF NOT EXISTS compliance_policies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    policy_id VARCHAR(100) UNIQUE NOT NULL,
    policy_name VARCHAR(255) NOT NULL,
    policy_type VARCHAR(100),
    framework VARCHAR(100),
    rules JSON NOT NULL,
    enabled BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Compliance violations table
CREATE TABLE IF NOT EXISTS compliance_violations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    violation_id VARCHAR(100) UNIQUE NOT NULL,
    policy_id INTEGER NOT NULL,
    severity VARCHAR(50),
    resource_type VARCHAR(100),
    resource_id VARCHAR(255),
    violation_details JSON,
    status VARCHAR(50) DEFAULT 'open',
    resolved_at TIMESTAMP,
    resolved_by VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (policy_id) REFERENCES compliance_policies(id)
);

CREATE INDEX idx_violations_policy_id ON compliance_violations(policy_id);
CREATE INDEX idx_violations_status ON compliance_violations(status);
CREATE INDEX idx_violations_severity ON compliance_violations(severity);

-- Data retention policies
CREATE TABLE IF NOT EXISTS data_retention_policies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    policy_name VARCHAR(255) NOT NULL,
    table_name VARCHAR(100) NOT NULL,
    retention_days INTEGER NOT NULL,
    archive_before_delete BOOLEAN DEFAULT FALSE,
    enabled BOOLEAN DEFAULT TRUE,
    last_run_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
