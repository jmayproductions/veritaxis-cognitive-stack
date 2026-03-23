"""
geo_pol_intel_mine.py — GIM Batch Intelligence Runner

Full-spectrum geopolitical intelligence mining across the 02_Geopolitics_and_History
knowledge base. Uses GeopoliticalIntelligenceMiner (GIM) which extends the AME pipeline
with FININT, narrative decoding, actor network mapping, causal chains, and Epstein
network cross-reference.

Sources:
  - Middle_East_Studies/     (~3,218 PDFs)
  - Intelligence_Security/   (8 PDFs)
  - US_Government_and_Legislation/ (~1,791 PDFs)
  - Root loose files         (~51 PDFs)
  - Epstein structured data  (JSON/CSV as text — cross-reference ground truth)

Output:
  - layer_2_intelligence/geo_pol/intel_reports/<dir>/<filename>.json  — per-doc IntelReport
  - geo_pol_intel_index.json   — master index sorted by risk score / Epstein hits
  - geo_pol_intel_progress.json — resume state
  - geo_pol_intel_mine.log     — full log

Usage::

    # Full run
    python geo_pol_intel_mine.py

    # Resume interrupted run
    python geo_pol_intel_mine.py --resume

    # Dry-run to count sources
    python geo_pol_intel_mine.py --dry-run

    # Mine only one category
    python geo_pol_intel_mine.py --category middle_east

    # Limit files for testing
    python geo_pol_intel_mine.py --limit 50

    # Custom Knowledge_base root
    python geo_pol_intel_mine.py --kb-root S:/Knowledge_base
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List, Optional, Set

# ── Paths ──────────────────────────────────────────────────────────────────────

_THIS_DIR    = Path(__file__).resolve().parent                         # thinking_types root
_KB_ROOT     = Path("S:/Knowledge_base")
_GEO_BASE    = _KB_ROOT / "02_Geopolitics_and_History"

_EPSTEIN_ROOT = _THIS_DIR / "epstein_extract" / "Epstein-research-data-main"

_REPORTS_DIR  = _THIS_DIR / "layer_2_intelligence" / "geo_pol" / "intel_reports"
_INDEX_FILE   = _THIS_DIR / "geo_pol_intel_index.json"
_PROGRESS_FILE= _THIS_DIR / "geo_pol_intel_progress.json"
_LOG_FILE     = _THIS_DIR / "geo_pol_intel_mine.log"

# ── Source categories ─────────────────────────────────────────────────────────

CATEGORIES = {
    "middle_east":   _GEO_BASE / "Middle_East_Studies",
    "intel_sec":     _GEO_BASE / "Intelligence_Security",
    "us_gov":        _GEO_BASE / "US_Government_and_Legislation",
    "geo_root":      _GEO_BASE,          # loose files at root (not subdirs)
    "epstein_data":  _EPSTEIN_ROOT,      # structured JSON/CSV as text
}

CATEGORY_LABELS = {
    "middle_east":  "Middle East Studies",
    "intel_sec":    "Intelligence / Security",
    "us_gov":       "US Government & Legislation",
    "geo_root":     "Geopolitics Root",
    "epstein_data": "Epstein Network Data",
}

# Files to treat as text documents in the Epstein data directory
_EPSTEIN_TEXT_EXTENSIONS = {".json", ".csv", ".md", ".txt"}

# ── Logging setup ─────────────────────────────────────────────────────────────

def _setup_logging() -> logging.Logger:
    logger = logging.getLogger("gim_mine")
    logger.setLevel(logging.DEBUG)
    fmt = logging.Formatter("%(asctime)s  %(levelname)-8s  %(message)s",
                            datefmt="%H:%M:%S")

    # File handler — full detail
    fh = logging.FileHandler(_LOG_FILE, encoding="utf-8", errors="replace")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)

    # Console — INFO+
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)
    ch.setFormatter(fmt)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    logger.addHandler(fh)
    logger.addHandler(ch)
    return logger


log = _setup_logging()

# ── GIM import ────────────────────────────────────────────────────────────────

sys.path.insert(0, str(_THIS_DIR))

try:
    from layer_2_intelligence.geo_pol.intel_miner import GeopoliticalIntelligenceMiner
    from layer_2_intelligence.geo_pol.intel_miner.models import IntelReport
    _GIM_AVAILABLE = True
except ImportError as e:
    log.error("GIM import failed: %s", e)
    _GIM_AVAILABLE = False
    GeopoliticalIntelligenceMiner = None
    IntelReport = None


# ── Progress tracking ─────────────────────────────────────────────────────────

class Progress:
    """Persist and resume mining state."""

    def __init__(self, path: Path) -> None:
        self._path    = path
        self.done:    Set[str] = set()
        self.failed:  Dict[str, str] = {}
        self.counts:  Dict[str, int] = {}
        self.started: float = time.time()

    def load(self) -> "Progress":
        if self._path.exists():
            try:
                raw = json.loads(self._path.read_text(encoding="utf-8"))
                self.done   = set(raw.get("done", []))
                self.failed = raw.get("failed", {})
                self.counts = raw.get("counts", {})
                log.info("RESUME: %d docs already processed", len(self.done))
            except Exception as e:
                log.warning("Could not load progress file: %s", e)
        return self

    def save(self) -> None:
        self._path.write_text(
            json.dumps({
                "done":   sorted(self.done),
                "failed": self.failed,
                "counts": self.counts,
            }, indent=2),
            encoding="utf-8",
        )

    def mark_done(self, key: str) -> None:
        self.done.add(key)
        self.failed.pop(key, None)

    def mark_failed(self, key: str, reason: str) -> None:
        self.failed[key] = reason

    def is_done(self, key: str) -> bool:
        return key in self.done


# ── Index management ──────────────────────────────────────────────────────────

class IntelIndex:
    """Running index of all IntelReports sorted by risk and Epstein hits."""

    def __init__(self, path: Path) -> None:
        self._path = path
        self.entries: List[Dict] = []
        self._keys:   Set[str]  = set()

    def load(self) -> "IntelIndex":
        if self._path.exists():
            try:
                self.entries = json.loads(self._path.read_text(encoding="utf-8"))
                self._keys   = {e["source_path"] for e in self.entries}
                log.info("INDEX: loaded %d existing entries", len(self.entries))
            except Exception as e:
                log.warning("Could not load index: %s", e)
        return self

    def add(self, report: "IntelReport", category: str, report_path: str) -> None:
        key = report.source_path
        if key in self._keys:
            return
        self._keys.add(key)
        self.entries.append({
            "source_path":     report.source_path,
            "source_name":     report.source_name,
            "category":        category,
            "report_path":     report_path,
            "risk_score":      round(report.risk_score, 4),
            "epstein_hits":    report.epstein_entities,
            "epstein_count":   len(report.epstein_entities),
            "actor_count":     len(report.actors),
            "flow_count":      len(report.money_flows),
            "narrative_count": len(report.narratives),
            "chain_count":     len(report.causal_chains),
            "disciplines":     report.disciplines,
            "keywords":        report.keywords[:10],
            "summary":         report.summary[:300],
        })

    def save(self) -> None:
        # Sort: Epstein hits first, then by risk score descending
        sorted_entries = sorted(
            self.entries,
            key=lambda e: (-(e["epstein_count"]), -e["risk_score"]),
        )
        self._path.write_text(
            json.dumps(sorted_entries, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    @property
    def epstein_hit_count(self) -> int:
        return sum(1 for e in self.entries if e["epstein_count"] > 0)

    @property
    def high_risk_count(self) -> int:
        return sum(1 for e in self.entries if e["risk_score"] > 0.6)


# ── File collection ───────────────────────────────────────────────────────────

def collect_pdfs(directory: Path, recursive: bool = True) -> List[Path]:
    """Collect PDFs from directory, deduplicating on Windows case-insensitive FS."""
    seen: Set[Path] = set()
    results: List[Path] = []

    if not directory.exists():
        log.warning("Directory not found: %s", directory)
        return []

    if recursive:
        candidates = directory.rglob("*")
    else:
        candidates = directory.iterdir()

    for p in sorted(candidates):
        if p.is_file() and p.suffix.lower() == ".pdf":
            rp = p.resolve()
            if rp not in seen:
                seen.add(rp)
                results.append(p)

    return results


def collect_epstein_text_docs(directory: Path) -> List[Path]:
    """Collect readable text/JSON/CSV docs from Epstein data directory."""
    seen: Set[Path] = set()
    results: List[Path] = []

    if not directory.exists():
        log.warning("Epstein data directory not found: %s", directory)
        return []

    for p in sorted(directory.iterdir()):
        if p.is_file() and p.suffix.lower() in _EPSTEIN_TEXT_EXTENSIONS:
            rp = p.resolve()
            if rp not in seen:
                seen.add(rp)
                results.append(p)

    return results


def collect_geo_root_pdfs(directory: Path) -> List[Path]:
    """Collect only the loose PDFs at the root (not in subdirs)."""
    seen: Set[Path] = set()
    results: List[Path] = []

    if not directory.exists():
        return []

    for p in sorted(directory.iterdir()):
        if p.is_file() and p.suffix.lower() == ".pdf":
            rp = p.resolve()
            if rp not in seen:
                seen.add(rp)
                results.append(p)

    return results


# ── Epstein text loader ───────────────────────────────────────────────────────

def load_epstein_doc_as_text(path: Path) -> str:
    """Load an Epstein structured data file as a text string for GIM processing."""
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        log.warning("Cannot read %s: %s", path.name, e)
        return ""

    suffix = path.suffix.lower()

    if suffix == ".json":
        # Pretty-print JSON so text extractors can find names, amounts, etc.
        try:
            data = json.loads(raw)
            if isinstance(data, list):
                # Flatten list of dicts into readable lines
                lines = []
                for item in data[:2000]:  # cap for very large files
                    if isinstance(item, dict):
                        lines.append("  ".join(
                            f"{k}: {v}" for k, v in item.items()
                            if v and str(v).strip()
                        ))
                    else:
                        lines.append(str(item))
                return "\n".join(lines)
            elif isinstance(data, dict):
                return json.dumps(data, indent=2, ensure_ascii=False)[:500_000]
        except json.JSONDecodeError:
            pass

    # CSV / MD / TXT — return as-is (capped)
    return raw[:500_000]


# ── Core mining function ──────────────────────────────────────────────────────

def mine_doc(
    gim: "GeopoliticalIntelligenceMiner",
    path: Path,
    category: str,
    is_text_doc: bool = False,
) -> Optional["IntelReport"]:
    """Run GIM on a single document. Returns IntelReport or None on failure."""
    try:
        if is_text_doc:
            text = load_epstein_doc_as_text(path)
            if not text or len(text) < 100:
                return None
            report = gim.mine_text(text, source_name=path.name,
                                   source_path=str(path))
        else:
            report = gim.mine_file(str(path))
        return report
    except Exception as e:
        log.error("GIM failed on %s: %s", path.name, e)
        return None


def save_report(report: "IntelReport", category: str, out_dir: Path) -> str:
    """Serialize IntelReport to JSON file. Returns file path."""
    cat_dir = out_dir / category
    cat_dir.mkdir(parents=True, exist_ok=True)

    safe_name = "".join(
        c if (c.isalnum() or c in "._- ") else "_"
        for c in report.source_name
    )[:120]
    out_file = cat_dir / f"{safe_name}.json"

    # Avoid clobbering existing reports
    if out_file.exists():
        stem = out_file.stem
        out_file = cat_dir / f"{stem}_{int(time.time())}.json"

    try:
        out_file.write_text(
            json.dumps(report.to_dict(), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    except Exception as e:
        log.warning("Could not save report for %s: %s", report.source_name, e)

    return str(out_file)


# ── Batch runner ──────────────────────────────────────────────────────────────

def build_source_list(
    categories_filter: Optional[List[str]],
    kb_root: Optional[Path],
) -> Dict[str, List[Path]]:
    """Build {category: [file_paths]} map."""
    global _GEO_BASE, _EPSTEIN_ROOT

    if kb_root:
        geo_base = kb_root / "02_Geopolitics_and_History"
    else:
        geo_base = _GEO_BASE

    sources: Dict[str, List[Path]] = {}

    all_cats = list(CATEGORIES.keys())
    active = categories_filter if categories_filter else all_cats

    for cat in active:
        if cat not in CATEGORIES:
            log.warning("Unknown category: %s — skipping", cat)
            continue

        if cat == "geo_root":
            files = collect_geo_root_pdfs(geo_base)
        elif cat == "epstein_data":
            files = collect_epstein_text_docs(_EPSTEIN_ROOT)
        else:
            subdir_name = CATEGORIES[cat].name
            files = collect_pdfs(geo_base / subdir_name, recursive=True)

        sources[cat] = files
        log.info("%-20s %4d docs", CATEGORY_LABELS.get(cat, cat), len(files))

    return sources


def run_mining(
    gim:         "GeopoliticalIntelligenceMiner",
    sources:     Dict[str, List[Path]],
    progress:    Progress,
    index:       IntelIndex,
    out_dir:     Path,
    limit:       Optional[int],
    batch_size:  int,
    dry_run:     bool,
) -> None:
    total_docs = sum(len(v) for v in sources.values())
    total_to_do = sum(
        1 for files in sources.values()
        for p in files
        if not progress.is_done(str(p))
    )

    log.info("=" * 60)
    log.info("TOTAL SOURCES: %d  |  PENDING: %d  |  DRY_RUN: %s",
             total_docs, total_to_do, dry_run)
    log.info("=" * 60)

    if dry_run:
        for cat, files in sources.items():
            print(f"\n  {CATEGORY_LABELS.get(cat, cat)}: {len(files)} docs")
        return

    processed = 0
    saved_since_last_batch = 0
    t_start = time.time()

    for cat, files in sources.items():
        is_text = (cat == "epstein_data")
        cat_label = CATEGORY_LABELS.get(cat, cat)
        pending = [p for p in files if not progress.is_done(str(p))]

        if not pending:
            log.info("[%s] All %d docs already processed — skipping",
                     cat_label, len(files))
            continue

        log.info("[%s] Mining %d docs ...", cat_label, len(pending))
        progress.counts.setdefault(cat, 0)

        for path in pending:
            if limit and processed >= limit:
                log.info("LIMIT %d reached — stopping", limit)
                progress.save()
                index.save()
                return

            t0 = time.time()
            report = mine_doc(gim, path, cat, is_text_doc=is_text)
            elapsed = time.time() - t0

            if report is None:
                progress.mark_failed(str(path), "mine_doc returned None")
                log.debug("SKIP %-60s", path.name[:60])
                processed += 1
                continue

            report_path = save_report(report, cat, out_dir)
            index.add(report, cat, report_path)
            progress.mark_done(str(path))
            progress.counts[cat] += 1
            processed += 1
            saved_since_last_batch += 1

            # Progress log
            n_epstein = len(report.epstein_entities)
            epstein_str = f"  EPSTEIN:{n_epstein}" if n_epstein > 0 else ""
            total_processed = len(progress.done)
            rate = total_processed / max(time.time() - t_start, 1)
            eta_s = max(0, (total_to_do - total_processed) / max(rate, 0.01))
            eta_m = int(eta_s / 60)

            log.info(
                "[%d/%d] %-50s  risk=%.2f%s  %.1fs  ETA~%dm",
                total_processed, total_to_do,
                path.name[:50], report.risk_score, epstein_str, elapsed, eta_m,
            )

            # Batch save
            if saved_since_last_batch >= batch_size:
                progress.save()
                index.save()
                saved_since_last_batch = 0
                log.debug("Batch checkpoint saved")

    # Final save
    progress.save()
    index.save()

    elapsed_total = time.time() - t_start
    log.info("=" * 60)
    log.info("MINING COMPLETE")
    log.info("  Processed:      %d docs in %.1fs", processed, elapsed_total)
    log.info("  Total indexed:  %d", len(index.entries))
    log.info("  Epstein hits:   %d", index.epstein_hit_count)
    log.info("  High risk (>0.6): %d", index.high_risk_count)
    log.info("  Index:          %s", _INDEX_FILE)
    log.info("=" * 60)

    # Print top Epstein hits to stdout
    _print_epstein_summary(index)


def _print_epstein_summary(index: IntelIndex) -> None:
    """Print the top Epstein-network document hits."""
    hits = [e for e in index.entries if e["epstein_count"] > 0]
    if not hits:
        log.info("No Epstein network entity hits found in this batch.")
        return

    hits.sort(key=lambda e: (-e["epstein_count"], -e["risk_score"]))

    print("\n" + "=" * 70)
    print(f"  EPSTEIN NETWORK HITS — TOP {min(20, len(hits))} DOCUMENTS")
    print("=" * 70)
    for i, entry in enumerate(hits[:20], 1):
        entities = ", ".join(entry["epstein_hits"][:4])
        print(f"  {i:2d}. [{entry['risk_score']:.2f}] {entry['source_name'][:55]}")
        print(f"       Entities: {entities}")
        print(f"       Category: {CATEGORY_LABELS.get(entry['category'], entry['category'])}")
    print()


# ── CLI ───────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="GIM batch runner — mine 02_Geopolitics_and_History"
    )
    p.add_argument("--resume",   action="store_true",
                   help="Resume from previous progress checkpoint")
    p.add_argument("--dry-run",  action="store_true",
                   help="Count sources without mining")
    p.add_argument("--limit",    type=int, default=None,
                   help="Max documents to process (for testing)")
    p.add_argument("--batch-size", type=int, default=50,
                   help="Save progress every N docs (default: 50)")
    p.add_argument("--category", nargs="+",
                   choices=list(CATEGORIES.keys()),
                   help="Only mine these categories")
    p.add_argument("--kb-root",  type=str, default=None,
                   help="Override Knowledge_base root path")
    p.add_argument("--epstein-root", type=str, default=None,
                   help="Override Epstein KG data directory")
    p.add_argument("--confidence", type=float, default=0.60,
                   help="GIM confidence threshold (default: 0.60)")
    p.add_argument("--out-dir",  type=str, default=str(_REPORTS_DIR),
                   help="Output directory for intel reports")
    p.add_argument("--reset",    action="store_true",
                   help="Delete progress file and start fresh")
    return p.parse_args()


def main() -> None:
    args = parse_args()

    if not _GIM_AVAILABLE:
        log.error("GeopoliticalIntelligenceMiner not importable. Check GIM module.")
        sys.exit(1)

    # Apply overrides
    if args.epstein_root:
        global _EPSTEIN_ROOT
        _EPSTEIN_ROOT = Path(args.epstein_root)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Handle reset
    if args.reset and _PROGRESS_FILE.exists():
        _PROGRESS_FILE.unlink()
        log.info("Progress file deleted — starting fresh")

    # Load progress + index
    progress = Progress(_PROGRESS_FILE)
    if args.resume or not args.reset:
        progress.load()

    index = IntelIndex(_INDEX_FILE)
    if args.resume or not args.reset:
        index.load()

    # Build source list
    kb_root = Path(args.kb_root) if args.kb_root else None
    sources = build_source_list(args.category, kb_root)

    if not sources:
        log.error("No source directories found.")
        sys.exit(1)

    total = sum(len(v) for v in sources.values())
    if total == 0:
        log.error("No documents found to mine.")
        sys.exit(1)

    if args.dry_run:
        run_mining(None, sources, progress, index, out_dir,
                   args.limit, args.batch_size, dry_run=True)
        return

    # Initialise GIM with Epstein KG
    epstein_root = str(_EPSTEIN_ROOT) if _EPSTEIN_ROOT.exists() else None
    if epstein_root:
        log.info("Epstein KG: %s", epstein_root)
    else:
        log.warning("Epstein KG directory not found — cross-reference disabled")

    log.info("Initialising GeopoliticalIntelligenceMiner ...")
    gim = GeopoliticalIntelligenceMiner(
        epstein_data_root=epstein_root,
        confidence_threshold=args.confidence,
    )
    log.info("GIM ready (threshold=%.2f)", args.confidence)

    # Run
    run_mining(
        gim, sources, progress, index, out_dir,
        limit=args.limit,
        batch_size=args.batch_size,
        dry_run=False,
    )


if __name__ == "__main__":
    main()
