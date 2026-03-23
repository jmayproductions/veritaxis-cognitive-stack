"""
Geopolitical Knowledge Batch Miner
===================================
Runs every PDF in a directory through the Agent Mining Engine and
writes structured agent specs + intelligence index into the geo_pol layer.

Usage:
    python geo_pol_batch_miner.py                            # defaults
    python geo_pol_batch_miner.py --src "s:/path" --limit 50
    python geo_pol_batch_miner.py --resume                   # skip already done

Output structure:
    layer_2_intelligence/geo_pol/mined_agents/
        <safe_filename>.md          ← agent spec
        <safe_filename>.json        ← structured metadata
    geo_pol_mine_progress.json      ← progress log (enables resume)
    geo_pol_mine_index.json         ← combined intelligence index
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import logging
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

# Force UTF-8 on Windows stdout
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore

# ── Path setup ─────────────────────────────────────────────────────────────────
_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(_ROOT))

from layer_1_engines.agent_mining_engine import AgentMiningEngine
from layer_1_engines.agent_mining_engine.models import ExtractionMode

# ── Config ─────────────────────────────────────────────────────────────────────
DEFAULT_SRC   = r"s:/Knowledge_base/02_Geopolitics_and_History/Middle_East_Studies"
DEFAULT_OUT   = str(_ROOT / "layer_2_intelligence" / "geo_pol" / "mined_agents")
PROGRESS_FILE = str(_ROOT / "geo_pol_mine_progress.json")
INDEX_FILE    = str(_ROOT / "geo_pol_mine_index.json")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(str(_ROOT / "geo_pol_mine.log"), encoding="utf-8",
                            errors="replace"),
    ],
)
log = logging.getLogger("geopol_miner")


# ── Progress tracking ──────────────────────────────────────────────────────────

def _load_progress() -> Dict[str, Any]:
    try:
        return json.loads(Path(PROGRESS_FILE).read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {"done": [], "failed": [], "total_agents": 0, "total_entities": 0}


def _save_progress(prog: Dict[str, Any]) -> None:
    Path(PROGRESS_FILE).write_text(json.dumps(prog, indent=2), encoding="utf-8")


def _load_index() -> Dict[str, Any]:
    try:
        return json.loads(Path(INDEX_FILE).read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {"sources": [], "total_agents": 0, "total_entities": 0,
                "entity_types": {}, "keywords": {}}


def _save_index(idx: Dict[str, Any]) -> None:
    Path(INDEX_FILE).write_text(json.dumps(idx, indent=2), encoding="utf-8")


def _merge_index(master: Dict[str, Any], result_meta: Dict[str, Any], source: str) -> None:
    """Merge a single AME result's metadata into the master index."""
    master["sources"].append(source)
    master["total_agents"]   += result_meta.get("agent_count",  0)
    master["total_entities"] += result_meta.get("entity_count", 0)

    for etype, count in result_meta.get("entity_types", {}).items():
        master["entity_types"][etype] = master["entity_types"].get(etype, 0) + count

    for kw in result_meta.get("top_keywords", []):
        master["keywords"][kw] = master["keywords"].get(kw, 0) + 1


# ── Core miner ─────────────────────────────────────────────────────────────────

def mine_directory(
    src_dir:    str,
    out_dir:    str,
    limit:      Optional[int] = None,
    resume:     bool          = True,
    mode:       str           = "full_scan",
    batch_size: int           = 20,
) -> Dict[str, Any]:
    """
    Mine all PDFs in src_dir through AME.

    Args:
        src_dir:    Path to geopolitical PDF directory.
        out_dir:    Where to write agent specs.
        limit:      Max files to process (None = all).
        resume:     Skip already-processed files.
        mode:       AME mode: full_scan | quick_scan | entity_only.
        batch_size: Save progress every N files.

    Returns:
        Summary dict with counts and timing.
    """
    src  = Path(src_dir)
    out  = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    # Collect PDFs — deduplicate by resolved path (Windows glob is case-insensitive)
    seen_paths: set = set()
    pdfs: List[Path] = []
    for p in sorted(src.iterdir()):
        if p.is_file() and p.suffix.lower() == ".pdf":
            rp = p.resolve()
            if rp not in seen_paths:
                seen_paths.add(rp)
                pdfs.append(p)
    log.info("Found %d PDF files in %s", len(pdfs), src)

    prog = _load_progress() if resume else {"done": [], "failed": [], "total_agents": 0, "total_entities": 0}
    done_set = set(prog["done"])

    idx = _load_index() if resume else _load_index()

    ext_mode = {
        "full_scan":    ExtractionMode.FULL_SCAN,
        "targeted":     ExtractionMode.TARGETED_SCAN,
        "algorithm":    ExtractionMode.ALGORITHM_ONLY,
        "logic":        ExtractionMode.LOGIC_ONLY,
    }.get(mode, ExtractionMode.FULL_SCAN)

    ame = AgentMiningEngine(chunk_size=3000, confidence_threshold=0.70)

    queued  = [p for p in pdfs if str(p) not in done_set]
    if limit:
        queued = queued[:limit]

    log.info("Processing %d files (%d already done, %d skipped by limit)",
             len(queued), len(done_set), max(0, len(pdfs) - len(done_set) - len(queued)))

    processed = 0
    failed    = 0
    new_agents = 0
    t_start   = time.perf_counter()

    for i, pdf_path in enumerate(queued, 1):
        safe_name = re.sub(r"[^\w\-]", "_", pdf_path.stem)[:120]
        log.info("[%d/%d] %s", i, len(queued), pdf_path.name[:80])

        try:
            result = ame.run(str(pdf_path), mode=ext_mode)

            # Write agent specs
            if result.agents:
                for agent in result.agents:
                    a_safe = re.sub(r"[^\w\-]", "_", agent.agent_name)[:80]
                    md_path   = out / f"{safe_name}__{a_safe}.md"
                    json_path = out / f"{safe_name}__{a_safe}.json"
                    md_path.write_text(ame.packager.to_md(agent), encoding="utf-8")
                    json_path.write_text(
                        json.dumps(dataclasses.asdict(agent), indent=2,
                                   ensure_ascii=False),
                        encoding="utf-8",
                    )

            _merge_index(idx, result.metadata_index, str(pdf_path))
            prog["done"].append(str(pdf_path))
            prog["total_agents"]   += len(result.agents)
            prog["total_entities"] += len(result.extracted_entities)
            new_agents += len(result.agents)
            processed  += 1

        except Exception as e:
            log.warning("  FAILED: %s — %s", pdf_path.name, e)
            prog["failed"].append(str(pdf_path))
            failed += 1

        # Save progress every batch_size files
        if i % batch_size == 0:
            _save_progress(prog)
            _save_index(idx)
            elapsed = time.perf_counter() - t_start
            rate    = i / elapsed
            eta     = (len(queued) - i) / rate if rate > 0 else 0
            log.info("  ── Progress: %d/%d done | %.1f files/s | ETA %.0fs",
                     i, len(queued), rate, eta)

    # Final save
    _save_progress(prog)
    _save_index(idx)

    duration = time.perf_counter() - t_start
    summary = {
        "processed":      processed,
        "failed":         failed,
        "new_agents":     new_agents,
        "total_done":     len(prog["done"]),
        "duration_s":     round(duration, 1),
        "rate_files_per_s": round(processed / duration, 2) if duration > 0 else 0,
        "output_dir":     str(out),
        "index_file":     INDEX_FILE,
        "progress_file":  PROGRESS_FILE,
    }

    log.info(
        "COMPLETE: %d processed, %d failed, %d agents synthesised in %.0fs",
        processed, failed, new_agents, duration,
    )
    return summary


# ── CLI ────────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Geopolitical Knowledge Batch Miner — runs AME on all PDFs in a directory"
    )
    parser.add_argument("--src",    default=DEFAULT_SRC,  help="Source PDF directory")
    parser.add_argument("--out",    default=DEFAULT_OUT,  help="Output directory for agents")
    parser.add_argument("--limit",  type=int, default=None, help="Max files to process")
    parser.add_argument("--resume", action="store_true", default=True,
                        help="Skip already-processed files (default: True)")
    parser.add_argument("--no-resume", dest="resume", action="store_false")
    parser.add_argument("--mode",   default="full_scan",
                        choices=["full_scan", "targeted", "algorithm", "logic"],
                        help="AME extraction mode")
    parser.add_argument("--batch-size", type=int, default=20,
                        help="Save progress every N files")
    parser.add_argument("--test",   action="store_true",
                        help="Test run: process first 5 files only")
    args = parser.parse_args()

    if args.test:
        args.limit = 5
        args.mode  = "targeted"
        log.info("TEST MODE: processing first 5 files with quick_scan")

    summary = mine_directory(
        src_dir    = args.src,
        out_dir    = args.out,
        limit      = args.limit,
        resume     = args.resume,
        mode       = args.mode,
        batch_size = args.batch_size,
    )
    print("\n" + "="*60)
    print("GEOPOLITICAL MINE SUMMARY")
    print("="*60)
    for k, v in summary.items():
        print(f"  {k:25s}: {v}")


if __name__ == "__main__":
    main()
