# Politigon — Political Actor Intelligence System

**Layer 2 — Actor Modeling**
Complements `geo_pol/` (nation-level) with individual politician and faction-level analysis.

---

## Source Documents

| File | Purpose |
|---|---|
| `polalgo.md` (root) | Ideology mapping — GNN embeddings, multipolar polarization, temporal drift |
| `veritlogicaddon1.md` (root) | Corruption scoring — 7 forensic indexes + Politigon™ Card output format |

---

## Two Sub-Systems

### 1. Ideology Engine (`polalgo.md`)
Moves beyond left-right spectrum to multidimensional actor profiling.

**Core capabilities:**
- **Multipolar Polarization Index** — Euclidean distance across ideological axes (economic · cultural · social · foreign policy)
- **GNN Ideology Embeddings** — PAR (Political Actor Representation) framework using Graph Neural Networks combining relational + textual data
- **Temporal Drift Tracking** — how an actor's position shifts over time in response to events or alliances
- **Belief System Coherence Score** — penalizes ideological fragmentation; high = stable faction; low = fracturing
- **Frame Salience Detection** — identifies which ideas polarize vs. bridge across groups
- **Node Centrality** — degree, betweenness, eigenvector centrality within ideological network

**Key classes (to implement):**
```python
class IdeologyGraphMetrics:
    def coherence_score(self, belief_network): ...
    def embedding_from_par(self, actor_social_graph, text_data): ...
    def detect_frame_salience(self, discourse_graph): ...
    def multipolar_polarization_index(self, actor_positions): ...
    def temporal_ideology_drift(self, actor_id, time_series): ...
```

### 2. Corruption Scoring Engine (`veritlogicaddon1.md`)
Seven interlocking forensic indexes for political corruption and manipulation detection.

**The 7 Indexes:**

| Index | Abbrev | Measures | Score Range |
|---|---|---|---|
| Campaign Contribution Hunger Index | CCHI | Donor capture — dark money %, vote-donor alignment, fundraising hours | 0–10 |
| Lobbyist Power Rankings | LPR | Network strength — bill success rate, revolving door, shell entities | 0–10 |
| Performative Virtue Index | PVI | Religious/moral rhetoric vs. actual votes — hypocrisy gap | 0–10 |
| Voter Manipulation Matrix | VMM | Culture war distraction — rhetoric frequency, legislative output gap | 0–10 |
| Grassroots Facade Score | GFS | Real vs. astroturfed support — LLC donors, bot followers, PR firm ties | 0–10 |
| Policy Lip Service Index | PLSI | Promise-to-delivery gap — committee inactivity, donor-driven votes | 0–10 |
| Social Media Virtue Signal Scanner | SVSS | Hashtag-to-vote mismatch — performative posts vs. policy record | 0–10 |

**Tier labels (CCHI example):**
`Straight Donor → Small Influence → Pay-to-Play → Donor Darling → Influence Overlord`

**Output format — Politigon™ Card (JSON):**
```json
{
  "politigon_card": {
    "politician": {
      "name": "...", "party": "...", "state": "...",
      "scores": {
        "cchi": {"score": 0.0, "tier": "...", "signals": {...}, "confidence": 0.0},
        "pvi":  {"score": 0.0, "tier": "...", "signals": {...}, "confidence": 0.0},
        "vmm":  {"score": 0.0, "tier": "...", "signals": {...}, "confidence": 0.0},
        "gfs":  {"score": 0.0, "tier": "...", "signals": {...}, "confidence": 0.0},
        "plsi": {"score": 0.0, "tier": "...", "signals": {...}, "confidence": 0.0},
        "svss": {"score": 0.0, "tier": "...", "signals": {...}, "confidence": 0.0}
      }
    },
    "lobbyist": {
      "name": "...", "firm": "...", "sector": "...",
      "lpr": {"score": 0.0, "tier": "...", "signals": {...}, "confidence": 0.0}
    }
  }
}
```

---

## Integration with Other Modules

| Module | Integration Point |
|---|---|
| `geo_pol/` | Nation-level context for actor — what nation profile does this actor operate within? |
| `znie/znie_score_engine.py` | NPRS feeds into SVSS; STD feeds into PLSI; NDPQ feeds into CCHI political pressure signals |
| `psych_module/identity/mega_identity.py` | MegaIdentityEngine output feeds Politigon's coherence score and threat-response modeling |
| `psych_module/misinformation/viral_dynamics.py` | ViralityPredictor scores for SVSS content analysis |
| `comparative_religious_political_intelligence/` | Weber conflict triangle (Literati↔Nobles↔Eunuchs) maps to modern faction roles |
| Epstein corpus | Cross-reference CCHI/LPR actors against knowledge graph relationships |

---

## Routing

Load this module when:
- Analyzing a specific politician, lobbyist, or political faction
- Detecting corruption patterns, performative virtue, or astroturfing
- Mapping ideological drift or realignment (MAGA fractures, neocon retreats)
- Building a Politigon™ Card for any public political figure

**Invoke as:** `politigon_actor_analysis` in pipeline Stage 3 (ROUTE)
