"""
YES_CHEF Operations Engine (v1.1)

Validates menu survivability under real service conditions:
- Staffing constraints (skill tiers, concurrent tasks)
- Equipment constraints (capacity, conflicts)
- Station load balance (throughput, bottlenecks)
- Prep/service time windows (buffer, forbidden tasks)

Priority: Operations constraints override culinary creativity.
Hard Rule: A menu that passes culinary checks but fails ops is INVALID.
"""

from dataclasses import dataclass, field
from decimal import Decimal
from typing import List, Dict, Optional, Tuple
from enum import Enum

from core.schemas.operations import (
    SkillTier, StaffRole, StaffingProfile,
    Equipment, EquipmentProfile,
    Station, StationLoadProfile,
    TaskClassification, PrepBudget, ServiceBudget,
    OperationsValidationResult
)
from core.schemas.menu import Menu


# ============================================================================
# SKILL TIER ORDERING
# ============================================================================

# Define skill tier ordering for comparisons
SKILL_TIER_ORDER = {
    SkillTier.T1: 1,
    SkillTier.T2: 2,
    SkillTier.T3: 3,
    SkillTier.T4: 4,
    SkillTier.T5: 5,
    SkillTier.P1: 1,  # Pastry tiers parallel to standard
    SkillTier.P2: 3,
    SkillTier.E1: 3,  # Expo tier
}

def compare_skill_tiers(tier1: SkillTier, tier2: SkillTier) -> int:
    """Compare two skill tiers. Returns -1 if tier1 < tier2, 0 if equal, 1 if tier1 > tier2."""
    order1 = SKILL_TIER_ORDER.get(tier1, 0)
    order2 = SKILL_TIER_ORDER.get(tier2, 0)
    if order1 < order2:
        return -1
    elif order1 > order2:
        return 1
    return 0


# ============================================================================
# TECHNIQUE REQUIREMENTS
# ============================================================================

TECHNIQUE_SKILL_MAPPING: Dict[str, SkillTier] = {
    # T1 - Prep Cook
    "chop": SkillTier.T1,
    "dice": SkillTier.T1,
    "julienne": SkillTier.T1,
    "prep": SkillTier.T1,
    
    # T2 - Line Cook
    "sauté": SkillTier.T2,
    "pan_fry": SkillTier.T2,
    "blanch": SkillTier.T2,
    "braise": SkillTier.T2,
    "roast": SkillTier.T2,
    "confit": SkillTier.T2,
    "deep_fry": SkillTier.T2,
    
    # T3 - Station Lead
    "grill_high_heat": SkillTier.T3,
    "wok_hei": SkillTier.T3,
    "sauce_emulsion": SkillTier.T3,
    "reduction": SkillTier.T3,
    "char": SkillTier.T3,
    
    # T4 - Sous Chef
    "sous_vide": SkillTier.T4,
    "molecular": SkillTier.T4,
    "tasting_menu_plate": SkillTier.T4,
    "advanced_emulsion": SkillTier.T4,
    
    # T5 - Executive Chef
    "menu_call": SkillTier.T5,
    "full_expo": SkillTier.T5,
    
    # P1 - Pastry Prep
    "pastry_prep": SkillTier.P1,
    "portion_pastry": SkillTier.P1,
    
    # P2 - Pastry Chef
    "custard": SkillTier.P2,
    "ganache": SkillTier.P2,
    "choux": SkillTier.P2,
    "lamination": SkillTier.P2,
    "temper_chocolate": SkillTier.P2,
    "sugar_work": SkillTier.P2,
}

TECHNIQUE_EQUIPMENT_MAPPING: Dict[str, List[str]] = {
    "grill": ["grill"],
    "char": ["grill", "salamander"],
    "sear": ["range_burner", "flat_top"],
    "sauté": ["range_burner", "flat_top"],
    "deep_fry": ["fryer"],
    "roast": ["oven_convection", "oven_deck"],
    "bake": ["oven_convection", "oven_deck"],
    "braise": ["oven_convection", "range_burner"],
    "wok_hei": ["wok_station"],
    "sous_vide": ["sous_vide", "range_burner"],
    "lamination": ["sheeter", "reach_in_freezer"],
    "proof": ["proofer"],
    "temper_chocolate": ["tempering_machine"],
    "churn": ["ice_cream_machine"],
    "blast_chill": ["blast_chiller"],
    "bake_pastry": ["oven_deck", "oven_convection"],
}

TECHNIQUE_TASK_CLASSIFICATION: Dict[str, TaskClassification] = {
    # PREP_ONLY
    "stock": TaskClassification.PREP_ONLY,
    "brine": TaskClassification.PREP_ONLY,
    "pickle": TaskClassification.PREP_ONLY,
    "cure": TaskClassification.PREP_ONLY,
    "marinade": TaskClassification.PREP_ONLY,
    "temper_chocolate": TaskClassification.PREP_ONLY,
    
    # PREP_HEAVY
    "braise": TaskClassification.PREP_HEAVY,
    "confit": TaskClassification.PREP_HEAVY,
    "roast": TaskClassification.PREP_HEAVY,
    "bake": TaskClassification.PREP_HEAVY,
    "sous_vide": TaskClassification.PREP_HEAVY,
    "custard": TaskClassification.PREP_HEAVY,
    "ganache": TaskClassification.PREP_HEAVY,
    
    # BALANCED
    "grill": TaskClassification.BALANCED,
    "sear": TaskClassification.BALANCED,
    "sauté": TaskClassification.BALANCED,
    
    # SERVICE_HEAVY
    "deep_fry": TaskClassification.SERVICE_HEAVY,
    "wok_hei": TaskClassification.SERVICE_HEAVY,
    "plate_dessert": TaskClassification.SERVICE_HEAVY,
    
    # SERVICE_ONLY
    "tableside": TaskClassification.SERVICE_ONLY,
    "flambé": TaskClassification.SERVICE_ONLY,
}


# ============================================================================
# OPERATIONS ENGINE
# ============================================================================

@dataclass
class OperationalConstraints:
    """Complete operational constraint set for menu validation."""
    staffing: StaffingProfile
    equipment: EquipmentProfile
    station_load: StationLoadProfile
    prep_budget: PrepBudget
    service_budget: ServiceBudget


class OperationsEngine:
    """
    Validates menu survivability under real service conditions.
    
    Validation Order:
    1. Staffing (skill gaps, overload, high-skill concentration)
    2. Equipment (availability, capacity, conflicts)
    3. Station Load (throughput, bottlenecks, balance)
    4. Prep/Service Time (capacity, buffer, forbidden tasks)
    """
    
    def __init__(self):
        self.technique_skill_map = TECHNIQUE_SKILL_MAPPING
        self.technique_equipment_map = TECHNIQUE_EQUIPMENT_MAPPING
        self.technique_task_map = TECHNIQUE_TASK_CLASSIFICATION
    
    def validate_menu(
        self,
        menu: Menu,
        constraints: OperationalConstraints
    ) -> OperationsValidationResult:
        """
        Validate menu against operational constraints.
        
        Returns:
            OperationsValidationResult with errors, warnings, and issue lists
        """
        result = OperationsValidationResult(valid=True)
        
        # 1. Staffing validation
        staffing_errors, staffing_warnings = self._validate_staffing(menu, constraints.staffing)
        result.errors.extend(staffing_errors)
        result.warnings.extend(staffing_warnings)
        result.staffing_issues = [e["description"] for e in staffing_errors]
        
        # 2. Equipment validation
        equipment_errors, equipment_warnings = self._validate_equipment(menu, constraints.equipment)
        result.errors.extend(equipment_errors)
        result.warnings.extend(equipment_warnings)
        result.equipment_issues = [e["description"] for e in equipment_errors]
        
        # 3. Station load validation
        station_errors, station_warnings = self._validate_station_load(menu, constraints.station_load)
        result.errors.extend(station_errors)
        result.warnings.extend(station_warnings)
        result.station_issues = [e["description"] for e in station_errors]
        
        # 4. Prep/Service time validation
        prep_errors, prep_warnings = self._validate_prep_service(
            menu, constraints.prep_budget, constraints.service_budget
        )
        result.errors.extend(prep_errors)
        result.warnings.extend(prep_warnings)
        result.prep_service_issues = [e["description"] for e in prep_errors]
        
        # Set valid flag
        result.valid = len(result.errors) == 0
        
        return result
    
    # ========================================================================
    # 1. STAFFING VALIDATION
    # ========================================================================
    
    def _validate_staffing(
        self,
        menu: Menu,
        staffing: StaffingProfile
    ) -> Tuple[List[Dict], List[Dict]]:
        """Validate staffing constraints."""
        errors = []
        warnings = []
        
        # Get required skill tiers from menu
        required_tiers = self._get_required_skill_tiers(menu)
        
        # STEP 1: Skill coverage check
        available_tiers = set()
        for role in staffing.roles:
            available_tiers.add(role.tier)
            # Higher tiers can cover lower tiers
            if role.tier == SkillTier.T5:
                available_tiers.update([SkillTier.T4, SkillTier.T3, SkillTier.T2, SkillTier.T1])
            elif role.tier == SkillTier.T4:
                available_tiers.update([SkillTier.T3, SkillTier.T2, SkillTier.T1])
            elif role.tier == SkillTier.T3:
                available_tiers.update([SkillTier.T2, SkillTier.T1])
            elif role.tier == SkillTier.T2:
                available_tiers.add(SkillTier.T1)
        
        for tier in required_tiers:
            if tier not in available_tiers:
                errors.append({
                    "code": "ERR_STAFF_SKILL_GAP",
                    "severity": "HARD",
                    "description": f"No staff qualified for {tier.value} techniques"
                })
        
        # STEP 2: Concurrent task check
        for role in staffing.roles:
            items_for_role = self._count_items_for_skill_tier(menu, role.tier)
            max_tasks = role.max_concurrent_tasks * role.count
            
            if items_for_role > max_tasks:
                errors.append({
                    "code": "ERR_STAFF_OVERLOAD",
                    "severity": "HARD",
                    "description": f"{role.role} ({role.tier.value}) exceeds max concurrent tasks: {items_for_role}/{max_tasks}"
                })
        
        # STEP 3: High-skill concentration check
        high_skill_items = len([item for item in menu.items if compare_skill_tiers(self._get_item_min_skill(item), SkillTier.T3) >= 0])
        high_skill_staff = sum(role.count for role in staffing.roles if compare_skill_tiers(role.tier, SkillTier.T3) >= 0)
        
        if high_skill_staff > 0:
            overlap_ratio = high_skill_items / high_skill_staff
            if overlap_ratio > 2:
                errors.append({
                    "code": "ERR_HIGH_SKILL_CONCENTRATION",
                    "severity": "HARD",
                    "description": f"Too many T3+ items ({high_skill_items}) for available skilled staff ({high_skill_staff})"
                })
        
        # STEP 4: Expo check
        has_expo = any(role.tier == SkillTier.E1 for role in staffing.roles)
        if not has_expo and len(menu.items) > 5:
            errors.append({
                "code": "ERR_NO_EXPO",
                "severity": "HARD",
                "description": "No expo assigned for menu with >5 items"
            })
        
        # STEP 5: Pastry staff check
        has_pastry_items = any("dessert" in item.item_id.lower() or "pastry" in item.item_id.lower() for item in menu.items)
        has_pastry_staff = any(role.tier in [SkillTier.P1, SkillTier.P2] for role in staffing.roles)
        
        if has_pastry_items and not has_pastry_staff:
            errors.append({
                "code": "ERR_NO_PASTRY_STAFF",
                "severity": "HARD",
                "description": "Pastry items on menu but no pastry staff assigned"
            })
        
        return errors, warnings
    
    def _get_required_skill_tiers(self, menu: Menu) -> set:
        """Extract all required skill tiers from menu items."""
        tiers = set()
        for item in menu.items:
            tier = self._get_item_min_skill(item)
            tiers.add(tier)
        return tiers
    
    def _get_item_min_skill(self, item) -> SkillTier:
        """Get minimum skill tier required for an item."""
        # In real implementation, this would check item.recipe.techniques
        # For now, return T2 as default
        item_name = item.item_id.lower()
        
        if any(word in item_name for word in ["molecular", "sous_vide", "tasting"]):
            return SkillTier.T4
        elif any(word in item_name for word in ["grill", "wok", "emulsion"]):
            return SkillTier.T3
        elif any(word in item_name for word in ["pastry", "dessert", "chocolate"]):
            return SkillTier.P2
        else:
            return SkillTier.T2
    
    def _count_items_for_skill_tier(self, menu: Menu, tier: SkillTier) -> int:
        """Count menu items requiring this skill tier."""
        count = 0
        for item in menu.items:
            if self._get_item_min_skill(item) == tier:
                count += 1
        return count
    
    # ========================================================================
    # 2. EQUIPMENT VALIDATION
    # ========================================================================
    
    def _validate_equipment(
        self,
        menu: Menu,
        equipment_profile: EquipmentProfile
    ) -> Tuple[List[Dict], List[Dict]]:
        """Validate equipment constraints."""
        errors = []
        warnings = []
        
        # Build equipment map
        equipment_map = {e.equipment_type: e for e in equipment_profile.equipment}
        
        # Get required equipment from menu
        required_equipment = self._get_required_equipment(menu)
        
        # STEP 1: Availability check
        for equip_type in required_equipment:
            if equip_type not in equipment_map:
                errors.append({
                    "code": "ERR_EQUIPMENT_UNAVAILABLE",
                    "severity": "HARD",
                    "description": f"Required equipment '{equip_type}' not available"
                })
            elif not equipment_map[equip_type].available:
                errors.append({
                    "code": "ERR_EQUIPMENT_UNAVAILABLE",
                    "severity": "HARD",
                    "description": f"Required equipment '{equip_type}' marked unavailable"
                })
        
        # STEP 2: Capacity check
        equipment_demand = self._calculate_equipment_demand(menu)
        for equip_type, demand in equipment_demand.items():
            if equip_type in equipment_map:
                equip = equipment_map[equip_type]
                if demand > equip.capacity:
                    errors.append({
                        "code": "ERR_EQUIPMENT_OVERCAPACITY",
                        "severity": "HARD",
                        "description": f"{equip_type} oversubscribed: {demand}/{equip.capacity} {equip.capacity_unit}"
                    })
        
        # STEP 3: Degraded equipment check
        for equip in equipment_profile.equipment:
            if equip.condition == "degraded" and equip.equipment_type in required_equipment:
                warnings.append({
                    "code": "EQUIPMENT_DEGRADED",
                    "severity": "SOFT",
                    "description": f"{equip.equipment_type} operating at reduced capacity"
                })
        
        # STEP 4: Pastry temperature control check
        has_pastry = any("dessert" in item.item_id.lower() or "pastry" in item.item_id.lower() for item in menu.items)
        if has_pastry:
            required_pastry_equip = ["blast_chiller", "reach_in_freezer", "oven_deck"]
            missing = [e for e in required_pastry_equip if e not in equipment_map or not equipment_map[e].available]
            if missing:
                errors.append({
                    "code": "ERR_PASTRY_TEMP_CONTROL_MISSING",
                    "severity": "HARD",
                    "description": f"Pastry menu requires: {', '.join(missing)}"
                })
        
        return errors, warnings
    
    def _get_required_equipment(self, menu: Menu) -> set:
        """Extract all required equipment from menu items."""
        equipment = set()
        # In real implementation, this would analyze item.recipe.techniques
        # For now, infer from item names
        for item in menu.items:
            item_name = item.item_id.lower()
            if "grill" in item_name:
                equipment.add("grill")
            if "fry" in item_name or "fried" in item_name:
                equipment.add("fryer")
            if "roast" in item_name or "bake" in item_name:
                equipment.add("oven_convection")
            if "dessert" in item_name or "pastry" in item_name:
                equipment.update(["oven_deck", "mixer_stand", "reach_in_freezer"])
        
        return equipment
    
    def _calculate_equipment_demand(self, menu: Menu) -> Dict[str, int]:
        """Calculate demand for each equipment type."""
        demand = {}
        for item in menu.items:
            required = self._get_required_equipment_for_item(item)
            for equip in required:
                demand[equip] = demand.get(equip, 0) + 1
        return demand
    
    def _get_required_equipment_for_item(self, item) -> List[str]:
        """Get equipment needed for one item."""
        equipment = []
        item_name = item.item_id.lower()
        
        if "grill" in item_name:
            equipment.append("grill")
        if "fry" in item_name:
            equipment.append("fryer")
        if "roast" in item_name or "bake" in item_name:
            equipment.append("oven_convection")
        if "sauté" in item_name:
            equipment.append("range_burner")
        
        return equipment
    
    # ========================================================================
    # 3. STATION LOAD VALIDATION
    # ========================================================================
    
    def _validate_station_load(
        self,
        menu: Menu,
        station_load: StationLoadProfile
    ) -> Tuple[List[Dict], List[Dict]]:
        """Validate station load distribution."""
        errors = []
        warnings = []
        
        # Calculate load for each station
        self._calculate_station_loads(menu, station_load)
        
        # STEP 1: Critical bottleneck check
        critical_stations = [s for s in station_load.stations if s.bottleneck_risk == "critical"]
        for station in critical_stations:
            errors.append({
                "code": "ERR_STATION_CRITICAL_BOTTLENECK",
                "severity": "HARD",
                "description": f"{station.station_id} at {station.load_percentage:.0f}% - exceeds safe capacity"
            })
        
        # STEP 2: Multiple high-risk check
        high_risk_stations = [s for s in station_load.stations if s.bottleneck_risk in ["high", "critical"]]
        if len(high_risk_stations) > 1:
            station_names = ", ".join([s.station_id for s in high_risk_stations])
            errors.append({
                "code": "ERR_MULTIPLE_BOTTLENECKS",
                "severity": "HARD",
                "description": f"Multiple stations at high risk: {station_names}"
            })
        
        # STEP 3: Load balance check
        if len(station_load.stations) > 1:
            loads = [s.load_percentage for s in station_load.stations]
            load_spread = max(loads) - min(loads)
            
            if load_spread > 50:
                warnings.append({
                    "code": "LOAD_IMBALANCE",
                    "severity": "SOFT",
                    "description": f"Station load imbalance: {load_spread:.0f}% spread"
                })
        
        # STEP 4: Expo bottleneck check
        expo_station = next((s for s in station_load.stations if s.station_id == "expo"), None)
        if expo_station:
            total_output = sum(s.current_load for s in station_load.stations if s.station_id != "expo")
            expo_capacity = len(expo_station.staff_assigned) * 60  # plates/hour/expo
            
            if total_output > expo_capacity:
                errors.append({
                    "code": "ERR_EXPO_BOTTLENECK",
                    "severity": "HARD",
                    "description": f"Expo cannot handle output volume: {total_output}/{expo_capacity} plates/hour"
                })
        
        return errors, warnings
    
    def _calculate_station_loads(self, menu: Menu, station_load: StationLoadProfile):
        """Calculate load for each station based on menu items."""
        # Assign items to stations based on technique
        for station in station_load.stations:
            station.current_load = 0
            station.assigned_items = []
        
        for item in menu.items:
            # Simple station assignment based on item name
            station_name = self._assign_item_to_station(item)
            station = next((s for s in station_load.stations if s.station_id == station_name), None)
            
            if station:
                station.current_load += 5  # Assume 5 orders per item per hour
                station.assigned_items.append(item.item_id)
    
    def _assign_item_to_station(self, item) -> str:
        """Assign item to primary station."""
        item_name = item.item_id.lower()
        
        if "grill" in item_name:
            return "grill"
        elif "fry" in item_name or "fried" in item_name:
            return "fry"
        elif "sauté" in item_name or "pan" in item_name:
            return "sauté"
        elif "salad" in item_name or "cold" in item_name:
            return "garde_manger"
        elif "dessert" in item_name or "pastry" in item_name:
            return "pastry"
        else:
            return "sauté"  # Default
    
    # ========================================================================
    # 4. PREP/SERVICE TIME VALIDATION
    # ========================================================================
    
    def _validate_prep_service(
        self,
        menu: Menu,
        prep_budget: PrepBudget,
        service_budget: ServiceBudget
    ) -> Tuple[List[Dict], List[Dict]]:
        """Validate prep and service time constraints."""
        errors = []
        warnings = []
        
        # Calculate prep time required
        prep_required = self._calculate_prep_time_required(menu)
        
        # STEP 1: Prep capacity check
        for category, time_required in prep_required.items():
            if category in prep_budget.allocated_prep_time:
                allocated = prep_budget.allocated_prep_time[category]
                if time_required > allocated:
                    errors.append({
                        "code": "ERR_PREP_OVERCAPACITY",
                        "severity": "HARD",
                        "description": f"{category} prep exceeds budget: {time_required:.1f}h/{allocated:.1f}h"
                    })
        
        # STEP 2: Buffer check
        total_prep_used = sum(prep_required.values())
        available_prep = prep_budget.total_prep_capacity * (1 - prep_budget.buffer_percentage)
        
        if total_prep_used > available_prep:
            errors.append({
                "code": "ERR_PREP_NO_BUFFER",
                "severity": "HARD",
                "description": f"Prep schedule leaves no buffer: {total_prep_used:.1f}h/{available_prep:.1f}h available"
            })
        
        # STEP 3: Service-time transformation check
        service_heavy = self._count_service_heavy_items(menu)
        service_ratio = service_heavy / max(len(menu.items), 1)
        
        if service_ratio > 0.6:
            errors.append({
                "code": "ERR_TOO_MANY_SERVICE_ITEMS",
                "severity": "HARD",
                "description": f"{service_ratio*100:.0f}% of items require heavy service-time work (max 60%)"
            })
        
        # STEP 4: Forbidden task check
        for item in menu.items:
            item_tasks = self._get_item_tasks(item)
            for task in item_tasks:
                if task in service_budget.forbidden_during_service:
                    errors.append({
                        "code": "ERR_FORBIDDEN_SERVICE_TASK",
                        "severity": "HARD",
                        "description": f"{item.item_id} requires '{task}' which is forbidden during service"
                    })
        
        return errors, warnings
    
    def _calculate_prep_time_required(self, menu: Menu) -> Dict[str, float]:
        """Calculate prep time needed by category."""
        prep_time = {
            "stocks_bases": 0.0,
            "proteins": 0.0,
            "vegetables": 0.0,
            "sauces": 0.0,
            "pastry": 0.0,
            "mise_en_place": 0.0
        }
        
        for item in menu.items:
            item_name = item.item_id.lower()
            
            if "protein" in item_name or "meat" in item_name or "fish" in item_name:
                prep_time["proteins"] += 0.5
            elif "vegetable" in item_name or "salad" in item_name:
                prep_time["vegetables"] += 0.3
            elif "dessert" in item_name or "pastry" in item_name:
                prep_time["pastry"] += 1.0
            elif "sauce" in item_name:
                prep_time["sauces"] += 0.4
            else:
                prep_time["mise_en_place"] += 0.3
        
        return prep_time
    
    def _count_service_heavy_items(self, menu: Menu) -> int:
        """Count items requiring heavy service-time work."""
        count = 0
        for item in menu.items:
            item_name = item.item_id.lower()
            # Items that need last-minute work
            if any(word in item_name for word in ["fry", "sauté", "grill", "wok"]):
                count += 1
        return count
    
    def _get_item_tasks(self, item) -> List[str]:
        """Get tasks required for an item."""
        tasks = []
        item_name = item.item_id.lower()
        
        if "stock" in item_name:
            tasks.append("new_stock_production")
        if "dough" in item_name:
            tasks.append("dough_lamination")
        
        return tasks
