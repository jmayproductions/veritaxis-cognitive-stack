"""
Geo-Pol Intelligence Sandbox
==============================
Query, compare, and export nation/entity intelligence profiles.

Usage:

  # From Python
  from layer_2_intelligence.geo_pol.sandbox import Sandbox
  sb = Sandbox()
  sb.query("Israel")
  sb.compare("United States", "China")
  sb.compare("Israel", "Iran", "Saudi Arabia")

  # From CLI
  py -3.11 -m layer_2_intelligence.geo_pol.sandbox query "Russia"
  py -3.11 -m layer_2_intelligence.geo_pol.sandbox compare "US" "China"
  py -3.11 -m layer_2_intelligence.geo_pol.sandbox list
  py -3.11 -m layer_2_intelligence.geo_pol.sandbox export "Israel" out.json
"""

from __future__ import annotations

import json
import sys
from typing import List, Optional

from .core.engine import GeopoliticalEngine
from .models.entity import EntityType
from . import nations_registry as reg


# Width of the terminal output
_W = 68


def _hr(char="─"):
    return char * _W


def _header(title: str, char="═"):
    pad = (_W - len(title) - 2) // 2
    return f"{char * pad} {title} {char * (pad + (_W - len(title) - 2) % 2)}"


def _fmt_billions(v: Optional[float]) -> str:
    if v is None:
        return "N/A"
    if v >= 1_000_000_000_000:
        return f"${v/1_000_000_000_000:.2f}T"
    if v >= 1_000_000_000:
        return f"${v/1_000_000_000:.1f}B"
    return f"${v/1_000_000:.0f}M"


def _pct(v: Optional[float], suffix="%") -> str:
    return f"{v:.1f}{suffix}" if v is not None else "N/A"


class Sandbox:
    """
    Interactive intelligence sandbox wrapping GeopoliticalEngine + NationsRegistry.
    Handles output encoding for Windows terminals automatically.
    """

    def __init__(self, silent: bool = False):
        self._engine = GeopoliticalEngine()
        self._silent = silent
        # Force UTF-8 output on Windows
        if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
            import io
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

    # ── Core query ────────────────────────────────────────────────────────────

    def query(
        self,
        name: str,
        include_financial: bool = False,
        include_social_media: bool = False,
        include_blockchain: bool = False,
        export_path: Optional[str] = None,
    ) -> dict:
        """
        Full intelligence profile for a single entity.
        Returns the result dict; also prints formatted report.
        """
        entity = reg.get(name)
        if entity is None:
            print(f"[Sandbox] '{name}' not in registry. Available: {', '.join(reg.list_all())}")
            return {}

        result = self._engine.analyze_entity(
            name=entity.name,
            entity_type=entity.entity_type,
            entity=entity,
            include_financial=include_financial,
            include_social_media=include_social_media,
            include_blockchain=include_blockchain,
            use_cache=True,
        )

        output = self._format_report(entity, result)
        if not self._silent:
            print(output)

        data = self._to_dict(entity, result)
        if export_path:
            with open(export_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            if not self._silent:
                print(f"\n[Sandbox] Exported to {export_path}")

        return data

    # ── Multi-entity compare ──────────────────────────────────────────────────

    def compare(self, *names: str) -> dict:
        """
        Side-by-side dimension comparison for 2+ entities.
        """
        profiles = {}
        for name in names:
            entity = reg.get(name)
            if entity is None:
                print(f"[Sandbox] '{name}' not found — skipping.")
                continue
            result = self._engine.analyze_entity(
                name=entity.name,
                entity_type=entity.entity_type,
                entity=entity,
                use_cache=True,
            )
            profiles[entity.name] = (entity, result)

        if not profiles:
            return {}

        output = self._format_comparison(profiles)
        if not self._silent:
            print(output)

        return {
            name: {
                "overall_score": round(res.overall_score, 2),
                "risk_level": res.risk_level,
                "dimensions": {
                    str(k): round(v.score, 1)
                    for k, v in res.dimensions.items()
                },
            }
            for name, (_, res) in profiles.items()
        }

    # ── List registry ─────────────────────────────────────────────────────────

    def list_entities(self) -> List[str]:
        """Print and return all registered entity names."""
        entities = reg.list_all()
        print(_header("REGISTERED ENTITIES"))
        for name in entities:
            ent = reg.get(name)
            etype = ent.entity_type.value if ent else "?"
            print(f"  {name:<30} [{etype}]")
        print(_hr())
        return entities

    # ── Formatters ────────────────────────────────────────────────────────────

    def _format_report(self, entity, result) -> str:
        e = entity
        lines = []
        lines.append("")
        lines.append(_header(f"INTEL REPORT: {e.name.upper()}"))
        lines.append(_hr())

        # Identity block
        lines.append(f"  Type          : {e.entity_type.value.upper()}")
        if e.official_name and e.official_name != e.name:
            lines.append(f"  Official Name : {e.official_name}")
        if e.capital:
            lines.append(f"  Capital       : {e.capital}")
        if e.region:
            lines.append(f"  Region        : {e.region}")
        if e.government_type:
            lines.append(f"  Gov Type      : {e.government_type}")
        if getattr(e, "head_of_state", None):
            lines.append(f"  Head of State : {e.head_of_state}")
        if getattr(e, "head_of_government", None) and e.head_of_government != e.head_of_state:
            lines.append(f"  Head of Gov   : {e.head_of_government}")

        lines.append(_hr())

        # Economic block
        if any([e.gdp, e.gdp_per_capita, e.gdp_growth_rate]):
            lines.append("  ECONOMIC")
            if e.population:
                lines.append(f"    Population    : {e.population:,}")
            if e.gdp:
                lines.append(f"    GDP           : {_fmt_billions(e.gdp)}")
            if e.gdp_per_capita:
                lines.append(f"    GDP/capita    : ${e.gdp_per_capita:,.0f}")
            if e.gdp_growth_rate is not None:
                lines.append(f"    Growth        : {_pct(e.gdp_growth_rate)}")
            if e.unemployment_rate is not None:
                lines.append(f"    Unemployment  : {_pct(e.unemployment_rate)}")
            if e.inflation_rate is not None:
                lines.append(f"    Inflation     : {_pct(e.inflation_rate)}")
            if e.gini_coefficient:
                lines.append(f"    Gini          : {e.gini_coefficient:.1f}")
            if e.major_industries:
                lines.append(f"    Industries    : {', '.join(e.major_industries[:4])}")
            if e.trade_partners:
                lines.append(f"    Top Partners  : {', '.join(e.trade_partners[:4])}")

        # Military block
        if any([e.military_expenditure, e.active_military_personnel, e.nuclear_capability]):
            lines.append("  MILITARY")
            if e.military_expenditure:
                lines.append(f"    Expenditure   : {_fmt_billions(e.military_expenditure)}")
            if e.military_expenditure_pct_gdp:
                lines.append(f"    % of GDP      : {_pct(e.military_expenditure_pct_gdp)}")
            if e.active_military_personnel:
                lines.append(f"    Active Forces : {e.active_military_personnel:,}")
            lines.append(f"    Nuclear       : {'YES' if e.nuclear_capability else 'No'}")
            if e.major_alliances:
                lines.append(f"    Alliances     : {', '.join(e.major_alliances[:3])}")

        # Cyber
        if e.cyber_defense_ranking or e.cyber_attack_frequency:
            lines.append("  CYBER")
            if e.cyber_defense_ranking:
                lines.append(f"    Defense Rank  : #{e.cyber_defense_ranking}")
            if e.cyber_attack_frequency:
                lines.append(f"    Attack Freq   : {e.cyber_attack_frequency}/yr (estimated)")

        # Social
        if e.human_development_index or e.life_expectancy:
            lines.append("  SOCIAL")
            if e.human_development_index:
                lines.append(f"    HDI           : {e.human_development_index:.3f}")
            if e.life_expectancy:
                lines.append(f"    Life Expect   : {e.life_expectancy:.1f} years")
            if e.internet_penetration:
                lines.append(f"    Internet      : {e.internet_penetration*100:.0f}%")

        # Custom attributes
        if e.attributes:
            lines.append("  INTELLIGENCE NOTES")
            for k, v in list(e.attributes.items())[:8]:
                key_display = k.replace("_", " ").title()
                val_display = str(v)[:60]
                lines.append(f"    {key_display:<20}: {val_display}")

        lines.append(_hr())

        # Analysis scores
        lines.append("  VERITAXIS ANALYSIS SCORES")
        lines.append(f"    Overall Score : {result.overall_score:.1f}/100")
        lines.append(f"    Risk Level    : {result.risk_level}")
        lines.append(f"    Dimensions    : {len(result.dimensions)}")
        lines.append("")
        lines.append("  Dimension Breakdown:")
        for dim, score in sorted(result.dimensions.items(), key=lambda x: x[1].score, reverse=True):
            dim_name = str(dim).replace("AnalysisDimension.", "").replace("_", " ").title()
            bar_len = int(score.score / 100 * 30)
            bar = "#" * bar_len + "." * (30 - bar_len)
            conf = f"{score.confidence*100:.0f}%"
            lines.append(f"    {dim_name:<35} {score.score:5.1f} [{bar}] {conf}")

        lines.append(_hr())
        return "\n".join(lines)

    def _format_comparison(self, profiles: dict) -> str:
        names = list(profiles.keys())
        lines = []
        lines.append("")
        lines.append(_header(f"COMPARATIVE ANALYSIS: {' vs '.join(names).upper()}"))
        lines.append(_hr())

        # Overall scores
        lines.append("  OVERALL SCORES")
        for name, (ent, res) in profiles.items():
            bar_len = int(res.overall_score / 100 * 25)
            bar = "#" * bar_len + "." * (25 - bar_len)
            lines.append(f"    {name:<25} {res.overall_score:5.1f} [{bar}] {res.risk_level}")

        lines.append(_hr())

        # Key metrics table
        lines.append("  KEY METRICS")
        header = f"    {'Metric':<22}" + "".join(f"  {n[:15]:<15}" for n in names)
        lines.append(header)
        lines.append("    " + "-" * (22 + len(names) * 17))

        def row(label, getter):
            r = f"    {label:<22}"
            for name, (ent, _) in profiles.items():
                try:
                    val = getter(ent)
                except Exception:
                    val = "N/A"
                r += f"  {str(val):<15}"
            return r

        lines.append(row("GDP",               lambda e: _fmt_billions(e.gdp)))
        lines.append(row("GDP/capita",        lambda e: f"${e.gdp_per_capita:,.0f}" if e.gdp_per_capita else "N/A"))
        lines.append(row("GDP Growth",        lambda e: _pct(e.gdp_growth_rate)))
        lines.append(row("Population",        lambda e: f"{e.population/1e6:.1f}M" if e.population else "N/A"))
        lines.append(row("Military Exp",      lambda e: _fmt_billions(e.military_expenditure)))
        lines.append(row("Active Forces",     lambda e: f"{e.active_military_personnel/1e3:.0f}K" if e.active_military_personnel else "N/A"))
        lines.append(row("Nuclear",           lambda e: "YES" if e.nuclear_capability else "No"))
        lines.append(row("HDI",               lambda e: f"{e.human_development_index:.3f}" if e.human_development_index else "N/A"))
        lines.append(row("Cyber Rank",        lambda e: f"#{e.cyber_defense_ranking}" if e.cyber_defense_ranking else "N/A"))
        lines.append(row("Gov Type",          lambda e: (e.government_type or "N/A")[:15]))

        lines.append(_hr())

        # Dimension comparison
        lines.append("  DIMENSION SCORES (0-100)")
        # Collect all dims
        all_dims = set()
        for _, (_, res) in profiles.items():
            all_dims.update(res.dimensions.keys())

        dim_header = f"    {'Dimension':<35}" + "".join(f"  {n[:10]:<10}" for n in names)
        lines.append(dim_header)
        lines.append("    " + "-" * (35 + len(names) * 12))

        for dim in sorted(all_dims, key=str):
            dim_name = str(dim).replace("AnalysisDimension.", "").replace("_", " ").title()
            row_str = f"    {dim_name:<35}"
            for name, (_, res) in profiles.items():
                score = res.dimensions.get(dim)
                val = f"{score.score:.1f}" if score else "---"
                row_str += f"  {val:<10}"
            lines.append(row_str)

        lines.append(_hr())
        return "\n".join(lines)

    def _to_dict(self, entity, result) -> dict:
        return {
            "entity": entity.name,
            "type": entity.entity_type.value,
            "overall_score": round(result.overall_score, 2),
            "risk_level": result.risk_level,
            "profile": entity.to_dict(),
            "dimensions": {
                str(k): {
                    "score": round(v.score, 2),
                    "confidence": round(v.confidence, 2),
                    "narrative": v.narrative[:200] if v.narrative else "",
                }
                for k, v in result.dimensions.items()
            },
        }


# ── CLI entry point ───────────────────────────────────────────────────────────

def main():
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

    sb = Sandbox()
    args = sys.argv[1:]

    if not args or args[0] in ("help", "--help", "-h"):
        print("""
Geo-Pol Intelligence Sandbox CLI

Commands:
  query  <name>              Full intelligence report
  compare <name> [name ...]  Side-by-side comparison
  list                       All registered entities
  export <name> <file.json>  Export report to JSON

Examples:
  py -3.11 -m layer_2_intelligence.geo_pol.sandbox query "Israel"
  py -3.11 -m layer_2_intelligence.geo_pol.sandbox compare "US" "China" "Russia"
  py -3.11 -m layer_2_intelligence.geo_pol.sandbox list
  py -3.11 -m layer_2_intelligence.geo_pol.sandbox export "Iran" iran.json
""")
        return

    cmd = args[0].lower()

    if cmd == "list":
        sb.list_entities()

    elif cmd == "query" and len(args) >= 2:
        sb.query(args[1])

    elif cmd == "compare" and len(args) >= 3:
        sb.compare(*args[1:])

    elif cmd == "export" and len(args) >= 3:
        sb.query(args[1], export_path=args[2])

    else:
        print(f"Unknown command: {' '.join(args)}")
        print("Run with --help for usage.")


if __name__ == "__main__":
    main()
