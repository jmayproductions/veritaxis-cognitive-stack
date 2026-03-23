"""SEIS Agent — DeploymentAgent (UDE)"""
from ..models import SEISRegistry


def run(registry: SEISRegistry) -> dict:
    from ..scoring_engine import SEISEngine
    engine = SEISEngine(registry)

    deployed = engine.get_deployed_upgrades()
    total_gain = engine.compute_cumulative_performance_gain()
    version = engine.get_current_version()

    return {
        "status": "operational",
        "upgrades_deployed": len(deployed),
        "total_performance_gain": total_gain,
        "current_version": version,
        "deployment_log": [
            {
                "upgrade_id": u.upgrade_id,
                "version": u.version,
                "deployed_at": u.deployed_at,
                "performance_delta": u.performance_delta,
                "changelog": u.changelog[:60],
            }
            for u in deployed
        ],
        "pending_upgrades": [
            u.upgrade_id
            for u in registry.upgrade_records.values()
            if u.status.value == "candidate"
        ],
        "rejected_upgrades": [
            u.upgrade_id
            for u in registry.upgrade_records.values()
            if u.status.value == "rejected"
        ],
    }
