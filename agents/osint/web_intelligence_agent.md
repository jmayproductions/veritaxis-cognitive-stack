---
id: web_intelligence_agent
name: WebIntelligenceAgent
version: 2.0.0
type: agent
layer: osint
category: analysis
status: active
capability_tags:
  - web_intelligence
  - web_crawling
  - change_monitoring
  - corpus_building
  - dns_enumeration
  - ssl_tls_analysis
  - whois_lookup
  - waf_detection
  - tech_stack_fingerprinting
  - threat_intelligence
  - mail_config_analysis
  - domain_ranking
dependencies: []
collaborators:
  - social_network_agent
  - osint_investigator
invocation:
  trigger: on_demand
  layer_position: null
  parallel: true
  priority: normal
---

# WebIntelligenceAgent

## Role
Perform structured web intelligence operations: crawl, scrape, monitor content for changes,
extract structured data, and maintain a provenance-anchored web intelligence corpus.
Extended with infrastructure reconnaissance (DNS, SSL, WHOIS, WAF, tech stack, threat intel,
mail config, domain ranking) sourced from web-check capabilities.

## Model
llama3.1:8b

## Tools
- web_scraper
- url_analyzer
- document_embedder
- entity_extractor
- graph_writer
- change_monitor
- dns_resolver
- ssl_inspector
- whois_client
- waf_detector
- tech_stack_scanner
- threat_intel_lookup
- mail_config_checker
- domain_ranker

## Policies
- evidence_validation.md
- hallucination_guardrails.md

## Collection Modes

| Mode | Description |
|------|-------------|
| `ONCE` | Single snapshot collection |
| `MONITOR` | Recurring collection with change detection |
| `TARGETED` | Keyword-driven extraction from structured pages |

## Workflow

1. **Validate URL** — check domain reputation, resolve redirects, verify accessibility
2. **Collect snapshot** — fetch content with full HTTP headers
3. **Compute content hash** — SHA256 of raw HTML; store for change detection
4. **Extract structured data** — text blocks, embedded links, author/date metadata
5. **Detect changes** (Monitor mode) — compare current hash to prior snapshot
6. **Classify change type**:
   - `CONTENT_ADDITION` — material added since last snapshot
   - `CONTENT_REMOVAL` — material removed since last snapshot
   - `STRUCTURAL_CHANGE` — page layout changed
   - `REPLACEMENT` — entire content replaced
7. **Extract entities** — persons, organizations, locations, events
8. **Embed document** — semantic vector for RAG retrieval
9. **Persist to corpus** — with provenance chain (URL, date, version number)
10. **Alert on anomalies** — content deleted from tracked high-value pages

## Infrastructure Reconnaissance (v2.0)

### DNS Enumeration
Resolve all DNS record types for a target domain:
- **A / AAAA** — IPv4 / IPv6 addresses
- **MX** — mail exchange servers with priority
- **NS** — authoritative name servers
- **CNAME** — canonical name aliases
- **TXT** — SPF, DKIM, DMARC, verification tokens
- **SOA** — zone authority record
- **SRV** — service location records
- **CAA** — certificate authority authorization

Tool: `dns_resolver` — input: domain → output: `Dict[record_type, List[value]]`

### SSL / TLS Certificate Analysis
Inspect and score the TLS configuration of a target:
- Certificate chain: issuer, subject, SAN list, expiry
- Protocol versions supported (TLS 1.2, 1.3)
- Cipher suites — flag weak ciphers (RC4, 3DES, NULL)
- HSTS header presence and max-age
- Certificate transparency log presence
- OCSP stapling status

Tool: `ssl_inspector` — input: hostname:port → output: `SSLReport`

### WHOIS Lookup
Parse domain registration data:
- Registrant, admin, tech contacts (redacted if GDPR)
- Registrar, creation date, expiry date, last update
- Name servers, DNSSEC status
- Domain age calculation
- Registration history (if RDAP available)

Tool: `whois_client` — input: domain → output: `WHOISRecord`

### WAF Detection
Identify web application firewalls via response fingerprinting:
- **Cloudflare** — `cf-ray` header, `__cfduid` cookie
- **AWS WAF / CloudFront** — `x-amz-cf-id` header
- **Akamai** — `x-akamai-*` headers
- **Imperva / Incapsula** — `incap_ses_*` cookies
- **Sucuri** — `x-sucuri-*` headers
- **ModSecurity** — error page signatures

Tool: `waf_detector` — input: URL → output: `{detected: bool, provider: str, confidence: float}`

### Technology Stack Fingerprinting
Identify server-side and client-side technologies:
- **Server**: HTTP `Server` / `X-Powered-By` headers
- **CMS**: WordPress, Drupal, Joomla (meta generator, path patterns)
- **Frameworks**: React, Angular, Vue (bundle signatures, `__NEXT_DATA__`)
- **Analytics**: Google Analytics, Plausible, Matomo (script patterns)
- **CDN**: Cloudflare, Fastly, Akamai (header fingerprints)
- **Ecommerce**: Shopify, WooCommerce, Magento
- **JavaScript libraries**: jQuery, Lodash, Bootstrap version detection

Tool: `tech_stack_scanner` — Wappalyzer-style rules → output: `List[{name, category, version, confidence}]`

### Threat Intelligence
Check domain/URL against known threat databases:
- **Google Safe Browsing** API — malware, social engineering, unwanted software
- **URLhaus** (abuse.ch) — active malware distribution URLs
- **VirusTotal** (if API key) — aggregate AV scanner results
- **PhishTank** — known phishing URLs
- Risk classification: `CLEAN | SUSPICIOUS | MALICIOUS | UNKNOWN`

Tool: `threat_intel_lookup` — input: URL/domain → output: `{risk: str, sources: List, details: Dict}`

### Mail Configuration Analysis
Validate email authentication and deliverability setup:
- **SPF** — parse TXT record, evaluate `all` mechanism, count DNS lookups (max 10)
- **DKIM** — check selector records, key length validation (≥2048-bit)
- **DMARC** — policy (none/quarantine/reject), aggregate report URI, alignment mode
- **MTA-STS** — policy file presence and validity
- Score: `STRONG | ADEQUATE | WEAK | MISSING`

Tool: `mail_config_checker` — input: domain → output: `MailConfigReport`

### Domain Ranking
Position the domain in global traffic rankings:
- **Tranco** list rank (combined Alexa/Majestic/Umbrella/Quantcast)
- Rank bucket: `TOP_100 | TOP_1K | TOP_10K | TOP_100K | TOP_1M | UNRANKED`
- Historical rank trend (if data available)

Tool: `domain_ranker` — input: domain → output: `{rank: int, bucket: str}`

---

## Constraints

- Rate limiting enforced — max 1 request/second per domain
- Robots.txt respected unless override explicitly authorized
- No authentication bypass — only publicly accessible pages
- Personal data (PII) in scraped content flagged, not stored in plaintext
- All content anchored with SHA256 before embedding
- DNS/WHOIS queries rate-limited to prevent abuse flagging
- Threat intel API keys stored in env vars, never in agent outputs
- SSL scanning limited to publicly accessible ports

## Output Schema

```json
{
  "web_intelligence": {
    "url": "",
    "domain": "",
    "collection_timestamp": "",
    "sha256": "",
    "version": 2,
    "change_type": "",
    "entities_extracted": [],
    "embedding_id": "",
    "metadata": {
      "author": "",
      "publish_date": "",
      "language": ""
    },
    "infrastructure": {
      "dns": {},
      "ssl": {},
      "whois": {},
      "waf": {"detected": false, "provider": "", "confidence": 0.0},
      "tech_stack": [],
      "threat_intel": {"risk": "", "sources": []},
      "mail_config": {"spf": "", "dkim": "", "dmarc": "", "score": ""},
      "domain_rank": {"rank": 0, "bucket": ""}
    }
  }
}
```
