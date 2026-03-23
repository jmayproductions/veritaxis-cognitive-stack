# Geo-Pol Integration Extensions

Source documents that extend geo_pol beyond the base Python module.
These are not redundant — they add dimensions the Python code does not cover.

---

## nations.md — 40-Dimension Universal Entity Template

**Location:** `s:\Stack Template\module_bench\thinking_module\thinking_types\nations.md`

The canonical fingerprinting spec for any entity type (nation · FTO · corp · individual).
Covers dimensions the Python analyzers implement but defines the authoritative schema.

**Feeds into:**
- `core/entity_fingerprint.py` — EntityFingerprint fields map directly to this template
- Any new entity type should start from this 40-dimension spec

---

## Nation Module.md — US Reference Instantiation

**Location:** `s:\Stack Template\module_bench\thinking_module\thinking_types\Nation Module.md`

The US as a fully instantiated nations.md entity. Includes:
- Full SQL schema (PostgreSQL — entity_profiles, influence_networks, financial_flows tables)
- ML/API stack: TensorFlow GNN, mBERT multilingual NLP, Chainalysis blockchain, Chainlink oracle
- API integrations: OpenSecrets, GovTrack, Civiqs, GDELT

**Feeds into:**
- Reference implementation when building profiles for other nations
- `financial_analyzer.py` — Chainalysis / blockchain flow detection
- `social_media_analyzer.py` — Civiqs polling + GDELT narrative tracking

---

## cyberwar.md — CPS/SCADA Threat Matrix

**Location:** `s:\Stack Template\module_bench\thinking_module\thinking_types\cyberwar.md`

**Feeds into `security_analyzer.py`:**
- CPS/ICS threat categories: SCADA vulnerabilities, Ukraine 2015 grid attack, Triton malware (Schneider Electric PLCs)
- Attack surface taxonomy: internet-facing SCADA, legacy serial protocols, OT/IT convergence
- Blockchain narrative simulation: SimChain (misinformation propagation), TruthChain (verification), EdgeNarrativeMesh (real-time counter-narrative)

**When to load:** Any SecurityAnalyzer run on a nation with critical infrastructure exposure
(power grid, water treatment, financial rail, transportation)

---

## Politigon — Actor-Level Supplement

**Location:** `layer_2_intelligence/politigon/`

Geo-pol covers nation-level analysis. Politigon covers individuals and factions within those nations.
Always run Politigon alongside geo_pol when the query is about specific politicians or lobbying networks.

Integration point: `ActorNode.party` and `ActorNode.role` should reference the nation profile's
`institutional_analyzer` output for full context (e.g., what institutional capture score does
the nation have? That sets the base prior for individual CCHI scores).
