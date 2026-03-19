# DecisionOS Security

**Version:** 1.0.0  
**Last Updated:** January 5, 2026

---

## Threat Model

### Assets We Protect

1. **Decision Integrity**: Decisions must be correct and deterministic
2. **Audit Trails**: Historical records must be tamper-proof
3. **Learning System**: Must not be poisoned by adversarial feedback
4. **Configuration**: Must not be manipulated by unauthorized parties

### Trust Boundaries

```
┌─────────────────────────────────────────────────────┐
│  External World (UNTRUSTED)                         │
│  - User inputs                                       │
│  - ML model outputs                                  │
│  - Feedback signals                                  │
│  - Network data                                      │
└──────────────────┬──────────────────────────────────┘
                   ↓ VALIDATION
┌─────────────────────────────────────────────────────┐
│  DecisionOS Boundary (VALIDATED)                    │
│  - Input validation                                  │
│  - Schema checking                                   │
│  - Sanitization                                      │
└──────────────────┬──────────────────────────────────┘
                   ↓ PROCESSING
┌─────────────────────────────────────────────────────┐
│  DecisionOS Core (TRUSTED)                          │
│  - Deterministic processing                          │
│  - Cryptographic hashing                             │
│  - Audit trail generation                            │
└─────────────────────────────────────────────────────┘
```

---

## Threats Defended Against

### 1. Feedback Poisoning (Layer 7)

**Threat:** Adversary provides false feedback to manipulate learning.

**Defense:**
- Dynamic trust scoring based on historical accuracy
- Anomaly detection (timing, content, behavioral patterns)
- Influence capping per source
- Quarantine system with auto-release

**Configuration:**
```python
config = ConfigBuilder() \\
    .enable_adversarial_defense(DefenseLevel.BALANCED) \\
    .build()
```

### 2. Sybil Attacks (Layer 7)

**Threat:** Adversary creates multiple fake identities to amplify influence.

**Defense:**
- Correlation analysis detects similar sources
- Cluster-level influence caps
- Behavioral pattern detection
- Source diversity penalties

### 3. Collusion (Layer 7)

**Threat:** Multiple sources coordinate to manipulate decisions.

**Defense:**
- Correlation scoring between sources
- Timing anomaly detection
- Content similarity analysis
- Cluster quarantine

### 4. History Rewriting (Layer 8)

**Threat:** Adversary attempts to modify past decisions or audit trails.

**Defense:**
- Immutable dataclasses (frozen=True)
- Cryptographic hashing (SHA-256)
- Rollback creates NEW version (never modifies old)
- Version graph validation

**Guarantee:** History NEVER mutates.

### 5. Policy Manipulation (Layer 8)

**Threat:** Unauthorized changes to decision policies.

**Defense:**
- Role-based authorization
- Only 5 permitted approval actions
- Explicit reviewer identity
- Audit trail of all approvals

### 6. Replay Attacks

**Threat:** Adversary replays old inputs to cause stale decisions.

**Defense:**
- Timestamp validation
- Nonce support (optional)
- Staleness detection

**Configuration:**
```python
input_data = DecisionInput(
    signals=signals,
    context={'timestamp': datetime.utcnow(), 'nonce': uuid.uuid4()}
)
```

### 7. Configuration Tampering

**Threat:** Adversary modifies configuration to weaken security.

**Defense:**
- Configuration validation at build time
- Immutable after build (frozen dataclass)
- Capability checks enforce license

**Anti-Pattern (BLOCKED):**
```python
# ❌ FORBIDDEN
config.audit.enabled = False  # Raises AttributeError (frozen)
```

---

## Threats NOT Defended Against

### 1. Compromised Approval Authority

**Scenario:** Adversary obtains valid reviewer credentials.

**Why Not Defended:** This is an identity/access management problem, not a decision engine problem.

**Mitigation:** Use your IAM system (OAuth, SSO, etc.) to protect reviewer accounts.

### 2. Physical Compromise

**Scenario:** Adversary has physical access to server.

**Why Not Defended:** Physical security is outside scope.

**Mitigation:** Use secure hosting, disk encryption, HSM for keys.

### 3. Initial Data Poisoning

**Scenario:** Training data for ML models was poisoned before DecisionOS involvement.

**Why Not Defended:** Layer 7 defends against ONGOING poisoning, not initial.

**Mitigation:** Validate ML training data before deployment.

### 4. Cryptographic Breaks

**Scenario:** SHA-256 collision found.

**Why Not Defended:** We assume SHA-256 is secure.

**Mitigation:** Monitor NIST recommendations. We can swap hash function if needed.

### 5. Side-Channel Attacks

**Scenario:** Timing attacks, power analysis, etc.

**Why Not Defended:** Pure Python is not designed for side-channel resistance.

**Mitigation:** Use hardware security modules (HSM) for cryptographic operations in ultra-sensitive deployments.

---

## Cryptographic Guarantees

### Hashing Algorithm

**Algorithm:** SHA-256  
**Use:** Audit trail integrity, determinism verification  
**Strength:** 2^256 collision resistance

**Properties:**
- Deterministic: Same input → same hash
- Collision-resistant: Computationally infeasible to find two inputs with same hash
- One-way: Cannot reverse hash to recover input

**Implementation:**
```python
def compute_audit_hash(audit_trail: Dict[str, Any]) -> str:
    canonical_json = json.dumps(audit_trail, sort_keys=True)
    return hashlib.sha256(canonical_json.encode()).hexdigest()
```

### Key Management

**DecisionOS does NOT handle encryption keys.**

If you need encrypted storage:
- Provide your own storage backend with encryption
- Use your organization's key management system
- Consider hardware security modules (HSM)

---

## Security Configuration

### Paranoid Mode

Maximum protection, high false positive rate:

```python
config = ConfigBuilder() \\
    .enable_adversarial_defense(DefenseLevel.PARANOID) \\
    .enable_governance() \\
    .audit_level(AuditLevel.DEBUG) \\
    .build()
```

**Use When:**
- Financial transactions
- Safety-critical systems
- High-value targets

### Balanced Mode (Recommended)

Good protection, acceptable false positive rate:

```python
config = ConfigBuilder() \\
    .enable_adversarial_defense(DefenseLevel.BALANCED) \\
    .enable_governance() \\
    .audit_level(AuditLevel.FULL) \\
    .build()
```

**Use When:**
- Most production systems
- SaaS platforms
- General AI agent orchestration

### Permissive Mode

Minimal protection, low false positive rate:

```python
config = ConfigBuilder() \\
    .enable_adversarial_defense(DefenseLevel.PERMISSIVE) \\
    .audit_level(AuditLevel.NORMAL) \\
    .build()
```

**Use When:**
- Development environments
- Low-risk applications
- Trusted closed systems

---

## Vulnerability Reporting

**DO NOT report security vulnerabilities via public GitHub issues.**

**Email:** security@decisionos.dev  
**PGP Key:** [Published on website]

**Response SLA:**
- Critical: 24 hours
- High: 72 hours
- Medium: 1 week

**Disclosure Policy:** Coordinated disclosure with 90-day embargo.

---

## Security Checklist

Before deploying to production:

- [ ] Adversarial defense enabled
- [ ] Audit level set to FULL or higher
- [ ] Governance enabled for high-risk changes
- [ ] Configuration validated and frozen
- [ ] Reviewer authorization properly configured
- [ ] Storage backend uses encryption at rest
- [ ] Network connections use TLS
- [ ] Audit trails backed up regularly
- [ ] Monitoring for DeterminismViolationError
- [ ] Incident response plan documented

---

## Compliance

### GDPR Article 22

**Requirement:** Right to explanation for automated decisions.

**How DecisionOS Helps:**
- Full audit trails with reasoning
- Explainability diffs (Layer 8)
- Weight breakdowns show how entities were scored
- Strategy evaluation shows why a strategy was chosen

### SOC 2 Type II

**Requirements:** Audit trails, access controls, integrity verification.

**How DecisionOS Helps:**
- Cryptographic audit trails
- Role-based reviewer authorization
- Audit chain verification
- Immutable history

### HIPAA (Healthcare)

**Requirements:** Access controls, audit trails, data integrity.

**How DecisionOS Helps:**
- Authorization checks
- Complete audit trails
- Deterministic replay for audits
- No hidden side effects

**Note:** DecisionOS does NOT handle PHI encryption. You must provide encrypted storage backend.

---

## Secure Development Practices

### Code Review Requirements

All changes require:
- [ ] 2 approvals from core maintainers
- [ ] Security review for crypto/auth changes
- [ ] Dependency audit (no new deps without review)
- [ ] Test coverage > 80%

### Dependency Management

**Policy:** Minimize dependencies.

**Current Status:** ZERO external dependencies (pure Python stdlib only)

**If adding dependency:**
- Must be security-audited
- Must have active maintenance
- Must have CVE monitoring
- Must provide determinism guarantees

### Testing

**Security test coverage:**
- Adversarial attack simulations
- Replay hash verification
- Configuration tampering attempts
- Error handling edge cases

**Run security tests:**
```bash
python -m decisionos.tests.security
```

---

## Incident Response

### DeterminismViolationError Detected

**CRITICAL - Immediate Action Required**

1. **Stop accepting new decisions**
2. **Preserve all logs and state**
3. **Notify security team**
4. **Investigate cause**
5. **Do NOT restart until root cause found**

This error means core guarantees are broken.

### Audit Hash Mismatch

**HIGH PRIORITY**

1. **Quarantine affected decisions**
2. **Check for system compromise**
3. **Verify audit trail integrity**
4. **Replay affected decisions**

### Suspected Adversarial Attack

**MEDIUM PRIORITY**

1. **Review trust scores**
2. **Check quarantined feedback**
3. **Analyze correlation clusters**
4. **Adjust defense level if needed**

---

**Next:** Read [GOVERNANCE.md](GOVERNANCE.md) for organizational policies.
