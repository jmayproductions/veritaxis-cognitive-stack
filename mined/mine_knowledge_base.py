"""
Batch-mine agents from a knowledge base directory using AgentMiningEngine.

Default behavior intentionally skips PDFs because large KBs often contain
thousands of PDFs and PDF extraction dependencies may not be installed.
"""

from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple

from layer_1_engines.agent_mining_engine import AgentMiningEngine


DEFAULT_EXTS = {".md", ".txt", ".html", ".htm"}
PDF_EXT = ".pdf"


def collect_files(root: Path, include_pdf: bool, pdf_only: bool) -> List[Path]:
    exts = {PDF_EXT} if pdf_only else set(DEFAULT_EXTS)
    if include_pdf:
        exts.add(PDF_EXT)

    files: List[Path] = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() in exts:
            files.append(p)
    files.sort()
    return files


def safe_slug(path: Path) -> str:
    return "".join(ch if ch.isalnum() or ch in ("-", "_", ".") else "_" for ch in path.name)


def run_batch(
    source_root: Path,
    output_root: Path,
    include_pdf: bool = False,
    pdf_only: bool = False,
    max_files: int = 0,
    confidence_threshold: float = 0.75,
    chunk_size: int = 3000,
) -> Dict[str, object]:
    engine = AgentMiningEngine(
        chunk_size=chunk_size,
        confidence_threshold=confidence_threshold,
    )

    files = collect_files(source_root, include_pdf=include_pdf, pdf_only=pdf_only)
    if max_files and max_files > 0:
        files = files[:max_files]

    processed = 0
    failed = 0
    total_agents = 0
    total_entities = 0
    written_files = 0
    failures: List[Dict[str, str]] = []
    per_file: List[Dict[str, object]] = []

    for doc in files:
        rel = doc.relative_to(source_root)
        target_dir = output_root / rel.parent / safe_slug(doc)
        try:
            result = engine.run(str(doc))
            written = engine.export_agents(result, str(target_dir), format="hybrid")
            processed += 1
            total_agents += len(result.agents)
            total_entities += len(result.extracted_entities)
            written_files += len(written)
            per_file.append(
                {
                    "source": str(doc),
                    "agents": len(result.agents),
                    "entities": len(result.extracted_entities),
                    "written_files": len(written),
                    "duration_ms": result.stats.get("duration_ms", 0),
                }
            )
        except Exception as exc:  # Keep mining even if one file fails.
            failed += 1
            failures.append({"source": str(doc), "error": str(exc)})

    summary: Dict[str, object] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source_root": str(source_root),
        "output_root": str(output_root),
        "include_pdf": include_pdf,
        "pdf_only": pdf_only,
        "max_files": max_files,
        "processed_files": processed,
        "failed_files": failed,
        "total_input_files": len(files),
        "total_agents": total_agents,
        "total_entities": total_entities,
        "total_exported_files": written_files,
        "failures": failures,
        "per_file": per_file,
    }
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Mine S:\\Knowledge_base with AgentMiningEngine")
    parser.add_argument(
        "--source",
        default=r"S:\Knowledge_base",
        help="Knowledge base root directory",
    )
    parser.add_argument(
        "--subject",
        default="",
        help="Optional subject folder inside source root (e.g., GameDev)",
    )
    parser.add_argument(
        "--out",
        default="mined/knowledge_base_agents",
        help="Output directory for mined agents",
    )
    parser.add_argument(
        "--include-pdf",
        action="store_true",
        help="Include .pdf files (can be very slow on large corpora)",
    )
    parser.add_argument(
        "--pdf-only",
        action="store_true",
        help="Mine only PDF files",
    )
    parser.add_argument(
        "--max-files",
        type=int,
        default=0,
        help="Limit number of files for a partial run (0 = no limit)",
    )
    parser.add_argument(
        "--confidence-threshold",
        type=float,
        default=0.75,
        help="AME confidence threshold",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=3000,
        help="AME chunk size",
    )
    args = parser.parse_args()

    source_root = Path(args.source)
    if args.subject:
        source_root = source_root / args.subject
    if not source_root.exists():
        raise SystemExit(f"Source path not found: {source_root}")

    # PDF-only implies include_pdf.
    include_pdf = args.include_pdf or args.pdf_only

    output_root = Path(args.out)
    output_root.mkdir(parents=True, exist_ok=True)

    summary = run_batch(
        source_root=source_root,
        output_root=output_root,
        include_pdf=include_pdf,
        pdf_only=args.pdf_only,
        max_files=args.max_files,
        confidence_threshold=args.confidence_threshold,
        chunk_size=args.chunk_size,
    )

    report_path = output_root / "mining_summary.json"
    report_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("Knowledge base mining complete")
    print(f"Source: {summary['source_root']}")
    print(f"Output: {summary['output_root']}")
    print(f"Input files: {summary['total_input_files']}")
    print(f"Processed: {summary['processed_files']} | Failed: {summary['failed_files']}")
    print(f"Agents: {summary['total_agents']} | Entities: {summary['total_entities']}")
    print(f"Exported files: {summary['total_exported_files']}")
    print(f"Summary: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
