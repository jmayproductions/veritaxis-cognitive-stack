"""
YES_CHEF Restaurant Operations & Logistics Engine

Fail-Proof Systems:
- Food supply chain resilience (dual suppliers, substitution matrices)
- Labor scheduling and failure recovery (callout protocols, cross-training)
- Inventory management (par levels, usage tracking, waste monitoring)
- Cost control (food cost %, labor %, prime cost governance)
- Vendor management (payment terms, delivery windows, quality control)
- Emergency protocols (ingredient shortages, staff shortages, equipment failure)

Philosophy:
"Assume failure is normal. Design systems that degrade gracefully, not collapse."
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Tuple
from datetime import datetime, time, timedelta
import json


# ============================================================================
# ENUMS & TYPE DEFINITIONS
# ============================================================================

class SupplyPriority(Enum):
    """Menu item supply criticality"""
    ANCHOR = "anchor"  # Cannot operate without (signature dishes)
    CORE = "core"  # Menu backbone
    FLEX = "flex"  # Can substitute or 86
    SEASONAL = "seasonal"  # Expected rotation


class VendorReliability(Enum):
    """Vendor performance tier"""
    PLATINUM = "platinum"  # <5% failure rate
    GOLD = "gold"  # 5-10% failure rate
    SILVER = "silver"  # 10-20% failure rate
    RISKY = "risky"  # >20% failure rate


class StaffRole(Enum):
    """BOH and FOH positions"""
    # BOH
    CHEF = "chef"
    CDC = "cdc"  # Chef de Cuisine
    SOUS = "sous"
    LINE_COOK = "line_cook"
    PREP_COOK = "prep_cook"
    DISH = "dish"
    EXPO = "expo"
    
    # FOH
    HOST = "host"
    SERVER = "server"
    BARTENDER = "bartender"
    BARBACK = "barback"
    RUNNER = "runner"
    MANAGER = "manager"


class ShiftCoverage(Enum):
    """Coverage status"""
    FULLY_STAFFED = "fully_staffed"
    ADEQUATE = "adequate"
    UNDERSTAFFED = "understaffed"
    CRITICAL = "critical"  # Cannot operate safely


class CostCategory(Enum):
    """Restaurant cost buckets"""
    FOOD_COST = "food_cost"
    BEVERAGE_COST = "beverage_cost"
    LABOR_COST = "labor_cost"
    OCCUPANCY = "occupancy"  # Rent, utilities
    OPERATING = "operating"  # Supplies, maintenance


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class IngredientSpec:
    """Single ingredient with supply chain data"""
    name: str
    category: str  # "protein", "produce", "dairy", etc.
    priority: SupplyPriority
    
    # Supply chain
    primary_vendor: str
    backup_vendor: Optional[str] = None
    
    # Inventory
    par_level_units: float = 0.0  # Minimum on hand
    current_units: float = 0.0
    unit_cost: float = 0.0
    
    # Substitution
    can_substitute: bool = False
    substitutes: List[str] = field(default_factory=list)
    
    def needs_reorder(self) -> bool:
        """Check if below par level"""
        return self.current_units < self.par_level_units
    
    def days_supply(self, daily_usage: float) -> float:
        """Calculate days of supply remaining"""
        if daily_usage == 0:
            return 999.0  # Infinite if not used
        return self.current_units / daily_usage


@dataclass
class VendorProfile:
    """Vendor relationship data"""
    name: str
    reliability: VendorReliability
    
    # Terms
    minimum_order: float = 0.0
    delivery_days: List[str] = field(default_factory=list)  # ["Monday", "Thursday"]
    payment_terms: str = "NET_30"  # "NET_30", "NET_15", "COD"
    
    # Performance
    on_time_rate: float = 95.0  # Percentage
    quality_rating: float = 4.5  # Out of 5
    substitution_rate: float = 5.0  # How often they substitute
    
    # Contact
    phone: str = ""
    email: str = ""
    
    def is_reliable(self) -> bool:
        """Quick reliability check"""
        return self.reliability in [VendorReliability.PLATINUM, VendorReliability.GOLD]


@dataclass
class StaffMember:
    """Individual staff member"""
    name: str
    role: StaffRole
    hourly_rate: float
    
    # Availability
    available_days: List[str] = field(default_factory=list)
    max_hours_per_week: float = 40.0
    
    # Skills
    stations_trained: List[str] = field(default_factory=list)
    cross_trained: bool = False
    
    # Performance
    reliability_score: float = 90.0  # Percentage (on-time, no callouts)
    skill_level: str = "competent"  # "learning", "competent", "proficient", "expert"
    
    def can_cover_station(self, station: str) -> bool:
        """Check if staff can cover station"""
        return station in self.stations_trained


@dataclass
class Shift:
    """Single shift definition"""
    day: str  # "Monday", "Tuesday", etc.
    shift_type: str  # "lunch", "dinner", "brunch"
    start_time: time
    end_time: time
    
    # Staffing requirements
    roles_needed: Dict[StaffRole, int] = field(default_factory=dict)
    
    # Actual staffing
    assigned_staff: List[StaffMember] = field(default_factory=list)
    
    def hours_duration(self) -> float:
        """Calculate shift duration in hours"""
        start = datetime.combine(datetime.today(), self.start_time)
        end = datetime.combine(datetime.today(), self.end_time)
        if end < start:  # Crosses midnight
            end += timedelta(days=1)
        duration = (end - start).total_seconds() / 3600
        return duration
    
    def coverage_status(self) -> ShiftCoverage:
        """Determine coverage adequacy"""
        total_needed = sum(self.roles_needed.values())
        total_assigned = len(self.assigned_staff)
        
        if total_assigned == 0:
            return ShiftCoverage.CRITICAL
        
        coverage_percent = (total_assigned / total_needed) * 100 if total_needed > 0 else 100
        
        if coverage_percent >= 100:
            return ShiftCoverage.FULLY_STAFFED
        elif coverage_percent >= 80:
            return ShiftCoverage.ADEQUATE
        elif coverage_percent >= 60:
            return ShiftCoverage.UNDERSTAFFED
        else:
            return ShiftCoverage.CRITICAL


@dataclass
class CostAnalysis:
    """Financial health snapshot"""
    period: str  # "week_1", "2025-01", etc.
    
    # Revenue
    total_revenue: float = 0.0
    
    # Costs
    food_cost: float = 0.0
    beverage_cost: float = 0.0
    labor_cost: float = 0.0
    occupancy_cost: float = 0.0
    operating_cost: float = 0.0
    
    def food_cost_percent(self) -> float:
        """Calculate food cost percentage"""
        return (self.food_cost / self.total_revenue * 100) if self.total_revenue > 0 else 0.0
    
    def labor_cost_percent(self) -> float:
        """Calculate labor cost percentage"""
        return (self.labor_cost / self.total_revenue * 100) if self.total_revenue > 0 else 0.0
    
    def prime_cost(self) -> float:
        """Food + Labor (most critical metric)"""
        return self.food_cost + self.labor_cost
    
    def prime_cost_percent(self) -> float:
        """Prime cost as percentage of revenue"""
        return (self.prime_cost() / self.total_revenue * 100) if self.total_revenue > 0 else 0.0
    
    def profit_margin(self) -> float:
        """Simple profit margin"""
        total_costs = self.food_cost + self.beverage_cost + self.labor_cost + self.occupancy_cost + self.operating_cost
        profit = self.total_revenue - total_costs
        return (profit / self.total_revenue * 100) if self.total_revenue > 0 else 0.0
    
    def health_check(self) -> Dict[str, str]:
        """Quick financial health assessment"""
        health = {}
        
        food_pct = self.food_cost_percent()
        if food_pct <= 30:
            health["food_cost"] = "✓ HEALTHY"
        elif food_pct <= 35:
            health["food_cost"] = "⚠ WATCH"
        else:
            health["food_cost"] = "✗ HIGH"
        
        labor_pct = self.labor_cost_percent()
        if labor_pct <= 30:
            health["labor_cost"] = "✓ HEALTHY"
        elif labor_pct <= 35:
            health["labor_cost"] = "⚠ WATCH"
        else:
            health["labor_cost"] = "✗ HIGH"
        
        prime_pct = self.prime_cost_percent()
        if prime_pct <= 60:
            health["prime_cost"] = "✓ EXCELLENT"
        elif prime_pct <= 65:
            health["prime_cost"] = "✓ GOOD"
        elif prime_pct <= 70:
            health["prime_cost"] = "⚠ WATCH"
        else:
            health["prime_cost"] = "✗ CRITICAL"
        
        return health


@dataclass
class EmergencyProtocol:
    """Failure response procedures"""
    scenario: str
    severity: str  # "minor", "moderate", "critical"
    
    immediate_actions: List[str] = field(default_factory=list)
    workarounds: List[str] = field(default_factory=list)
    communication_plan: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "scenario": self.scenario,
            "severity": self.severity,
            "immediate_actions": self.immediate_actions,
            "workarounds": self.workarounds,
            "communication": self.communication_plan
        }


# ============================================================================
# RESTAURANT OPERATIONS ENGINE
# ============================================================================

class RestaurantOperationsEngine:
    """
    Fail-proof operations intelligence:
    1. Supply chain resilience (dual vendors, substitution)
    2. Labor scheduling and failure recovery
    3. Inventory management (par levels, usage tracking)
    4. Cost control (food/labor/prime cost)
    5. Emergency protocols (shortages, callouts, breakdowns)
    """
    
    def __init__(self, restaurant_name: str, location: str = "US"):
        self.restaurant_name = restaurant_name
        self.location = location
        
        self.inventory: List[IngredientSpec] = []
        self.vendors: List[VendorProfile] = []
        self.staff: List[StaffMember] = []
        self.schedule: List[Shift] = []
        
        self._load_standard_protocols()
    
    def _load_standard_protocols(self):
        """Standard emergency protocols"""
        self.emergency_protocols = {
            "ingredient_shortage": EmergencyProtocol(
                scenario="Critical ingredient unavailable",
                severity="moderate",
                immediate_actions=[
                    "Check backup vendor immediately",
                    "Review substitution matrix",
                    "Notify FOH to 86 affected dishes",
                    "Update POS system"
                ],
                workarounds=[
                    "Use pre-approved substitute if available",
                    "Modify dish to work without ingredient",
                    "Feature alternative dish as special"
                ],
                communication_plan=[
                    "Pre-shift: Explain 86 and alternatives",
                    "Servers: Suggest similar dishes proactively",
                    "Guests: Apologize briefly, recommend confidently"
                ]
            ),
            "staff_callout": EmergencyProtocol(
                scenario="Staff member calls out <2 hours before shift",
                severity="moderate",
                immediate_actions=[
                    "Check on-call list",
                    "Call cross-trained staff",
                    "Assess critical coverage gaps",
                    "Simplify menu if necessary"
                ],
                workarounds=[
                    "Manager covers station if needed",
                    "Combine stations if feasible",
                    "Reduce table count to match capacity",
                    "86 labor-intensive items"
                ],
                communication_plan=[
                    "Host: Slow seating pace",
                    "FOH: Set realistic time expectations",
                    "BOH: Focus on anchor items only"
                ]
            ),
            "equipment_failure": EmergencyProtocol(
                scenario="Major equipment fails during service",
                severity="critical",
                immediate_actions=[
                    "Assess impact on menu",
                    "Call repair technician",
                    "86 affected dishes immediately",
                    "Reroute prep to working equipment"
                ],
                workarounds=[
                    "Use alternative cooking methods",
                    "Borrow equipment from nearby restaurant (if possible)",
                    "Simplify affected dishes",
                    "Focus on cold/raw dishes if necessary"
                ],
                communication_plan=[
                    "Be transparent with guests (equipment issue)",
                    "Offer discount or comp if delays occur",
                    "Servers upsell unaffected dishes"
                ]
            ),
            "vendor_noshow": EmergencyProtocol(
                scenario="Vendor fails to deliver on scheduled day",
                severity="moderate",
                immediate_actions=[
                    "Call vendor to confirm status",
                    "Contact backup vendor",
                    "Send runner to local supplier if urgent",
                    "Check inventory for short-term workarounds"
                ],
                workarounds=[
                    "Use backup vendor for emergency order",
                    "Substitute ingredients from existing stock",
                    "Temporarily 86 affected dishes",
                    "Adjust portions to stretch inventory"
                ],
                communication_plan=[
                    "Document vendor failure for records",
                    "Reassess vendor reliability rating",
                    "Consider switching primary vendor if recurring"
                ]
            )
        }
    
    # ========================================================================
    # INVENTORY MANAGEMENT
    # ========================================================================
    
    def add_ingredient(self, ingredient: IngredientSpec):
        """Add ingredient to inventory system"""
        self.inventory.append(ingredient)
    
    def check_par_levels(self) -> List[Dict]:
        """Check all ingredients against par levels"""
        reorder_needed = []
        
        for ing in self.inventory:
            if ing.needs_reorder():
                reorder_needed.append({
                    "ingredient": ing.name,
                    "current": ing.current_units,
                    "par_level": ing.par_level_units,
                    "shortage": ing.par_level_units - ing.current_units,
                    "primary_vendor": ing.primary_vendor,
                    "backup_vendor": ing.backup_vendor,
                    "priority": ing.priority.value
                })
        
        # Sort by priority
        priority_order = {"anchor": 0, "core": 1, "flex": 2, "seasonal": 3}
        reorder_needed.sort(key=lambda x: priority_order.get(x["priority"], 999))
        
        return reorder_needed
    
    def generate_order_list(self, vendor_name: str) -> Dict:
        """Generate order list for specific vendor"""
        order_items = []
        total_cost = 0.0
        
        for ing in self.inventory:
            if ing.primary_vendor == vendor_name or ing.backup_vendor == vendor_name:
                if ing.needs_reorder():
                    order_qty = ing.par_level_units - ing.current_units
                    item_total = order_qty * ing.unit_cost
                    
                    order_items.append({
                        "ingredient": ing.name,
                        "quantity": order_qty,
                        "unit_cost": ing.unit_cost,
                        "total": item_total
                    })
                    
                    total_cost += item_total
        
        return {
            "vendor": vendor_name,
            "items": order_items,
            "total_cost": total_cost,
            "item_count": len(order_items)
        }
    
    def simulate_ingredient_shortage(self, ingredient_name: str) -> Dict:
        """Simulate what happens if ingredient unavailable"""
        # Find ingredient
        ingredient = None
        for ing in self.inventory:
            if ing.name.lower() == ingredient_name.lower():
                ingredient = ing
                break
        
        if not ingredient:
            return {"error": f"Ingredient '{ingredient_name}' not found in inventory"}
        
        # Get emergency protocol
        protocol = self.emergency_protocols["ingredient_shortage"]
        
        # Check substitutes
        substitute_options = []
        if ingredient.can_substitute and ingredient.substitutes:
            substitute_options = ingredient.substitutes
        
        response = {
            "ingredient": ingredient.name,
            "priority": ingredient.priority.value,
            "primary_vendor": ingredient.primary_vendor,
            "backup_vendor": ingredient.backup_vendor,
            "can_substitute": ingredient.can_substitute,
            "substitutes": substitute_options,
            "protocol": protocol.to_dict()
        }
        
        # Add specific recommendations
        if ingredient.priority == SupplyPriority.ANCHOR:
            response["urgency"] = "CRITICAL - Anchor item, cannot operate without"
            response["recommendation"] = "Contact backup vendor immediately or send runner"
        elif ingredient.priority == SupplyPriority.CORE:
            response["urgency"] = "HIGH - Core menu item"
            response["recommendation"] = "Use substitute if available, otherwise 86"
        else:
            response["urgency"] = "MODERATE - Can 86 without major impact"
            response["recommendation"] = "86 and promote alternative dishes"
        
        return response
    
    # ========================================================================
    # LABOR MANAGEMENT
    # ========================================================================
    
    def add_staff_member(self, staff: StaffMember):
        """Add staff to roster"""
        self.staff.append(staff)
    
    def add_shift(self, shift: Shift):
        """Add shift to schedule"""
        self.schedule.append(shift)
    
    def analyze_shift_coverage(self) -> List[Dict]:
        """Analyze all shifts for coverage adequacy"""
        coverage_report = []
        
        for shift in self.schedule:
            status = shift.coverage_status()
            
            report = {
                "day": shift.day,
                "shift": shift.shift_type,
                "time": f"{shift.start_time} - {shift.end_time}",
                "roles_needed": shift.roles_needed,
                "assigned_count": len(shift.assigned_staff),
                "coverage_status": status.value,
                "hours": shift.hours_duration()
            }
            
            # Add warnings
            if status in [ShiftCoverage.UNDERSTAFFED, ShiftCoverage.CRITICAL]:
                report["warning"] = "⚠ NEEDS ATTENTION"
            
            coverage_report.append(report)
        
        return coverage_report
    
    def simulate_callout(self, staff_name: str, shift_day: str) -> Dict:
        """Simulate staff callout and generate response"""
        # Find staff member
        staff_member = None
        for s in self.staff:
            if s.name.lower() == staff_name.lower():
                staff_member = s
                break
        
        if not staff_member:
            return {"error": f"Staff member '{staff_name}' not found"}
        
        # Find affected shift
        affected_shift = None
        for shift in self.schedule:
            if shift.day.lower() == shift_day.lower() and staff_member in shift.assigned_staff:
                affected_shift = shift
                break
        
        if not affected_shift:
            return {"error": f"No shift found for {staff_name} on {shift_day}"}
        
        # Get protocol
        protocol = self.emergency_protocols["staff_callout"]
        
        # Find replacement candidates
        replacement_candidates = []
        for s in self.staff:
            if s != staff_member and shift_day in s.available_days:
                # Check if they can cover the role
                if s.role == staff_member.role or s.cross_trained:
                    replacement_candidates.append({
                        "name": s.name,
                        "role": s.role.value,
                        "reliability": s.reliability_score,
                        "cross_trained": s.cross_trained
                    })
        
        # Sort by reliability
        replacement_candidates.sort(key=lambda x: x["reliability"], reverse=True)
        
        response = {
            "callout_staff": staff_name,
            "role": staff_member.role.value,
            "day": shift_day,
            "shift": affected_shift.shift_type,
            "replacement_candidates": replacement_candidates[:3],  # Top 3
            "protocol": protocol.to_dict(),
            "urgency": "HIGH" if len(replacement_candidates) == 0 else "MODERATE"
        }
        
        return response
    
    def calculate_labor_cost(self, week_number: int = 1) -> Dict:
        """Calculate total labor cost for week"""
        total_hours = 0.0
        total_cost = 0.0
        role_breakdown = {}
        
        for shift in self.schedule:
            shift_hours = shift.hours_duration()
            
            for staff in shift.assigned_staff:
                total_hours += shift_hours
                staff_cost = shift_hours * staff.hourly_rate
                total_cost += staff_cost
                
                # Track by role
                role_key = staff.role.value
                if role_key not in role_breakdown:
                    role_breakdown[role_key] = {"hours": 0.0, "cost": 0.0}
                
                role_breakdown[role_key]["hours"] += shift_hours
                role_breakdown[role_key]["cost"] += staff_cost
        
        return {
            "week": week_number,
            "total_hours": total_hours,
            "total_cost": total_cost,
            "role_breakdown": role_breakdown,
            "avg_hourly_rate": total_cost / total_hours if total_hours > 0 else 0.0
        }
    
    # ========================================================================
    # COST ANALYSIS
    # ========================================================================
    
    def analyze_costs(
        self,
        period: str,
        revenue: float,
        food_cost: float,
        beverage_cost: float,
        labor_cost: float,
        occupancy_cost: float = 0.0,
        operating_cost: float = 0.0
    ) -> CostAnalysis:
        """Comprehensive cost analysis"""
        analysis = CostAnalysis(
            period=period,
            total_revenue=revenue,
            food_cost=food_cost,
            beverage_cost=beverage_cost,
            labor_cost=labor_cost,
            occupancy_cost=occupancy_cost,
            operating_cost=operating_cost
        )
        
        return analysis
    
    def optimize_prime_cost(self, current_analysis: CostAnalysis) -> Dict:
        """Generate recommendations to optimize prime cost"""
        recommendations = []
        
        food_pct = current_analysis.food_cost_percent()
        labor_pct = current_analysis.labor_cost_percent()
        prime_pct = current_analysis.prime_cost_percent()
        
        # Food cost recommendations
        if food_pct > 33:
            recommendations.append({
                "category": "food_cost",
                "issue": f"Food cost at {food_pct:.1f}% (target: 28-32%)",
                "actions": [
                    "Review portion sizes",
                    "Renegotiate vendor pricing",
                    "Reduce waste and trim loss",
                    "Menu engineer high-cost items",
                    "Increase menu prices 3-5%"
                ]
            })
        
        # Labor cost recommendations
        if labor_pct > 32:
            recommendations.append({
                "category": "labor_cost",
                "issue": f"Labor cost at {labor_pct:.1f}% (target: 25-30%)",
                "actions": [
                    "Review scheduling efficiency",
                    "Cross-train staff to reduce headcount",
                    "Simplify menu to reduce prep time",
                    "Optimize shift start/end times",
                    "Consider pre-prepped ingredients"
                ]
            })
        
        # Prime cost warning
        if prime_pct > 65:
            recommendations.append({
                "category": "prime_cost",
                "issue": f"Prime cost at {prime_pct:.1f}% (target: <60%)",
                "actions": [
                    "URGENT: Address both food and labor",
                    "Profitability at risk",
                    "Consider temporary menu simplification",
                    "Review all vendor contracts",
                    "Analyze top 20% of menu for margin"
                ]
            })
        
        return {
            "current_prime_cost_percent": prime_pct,
            "target": "60% or lower",
            "gap": prime_pct - 60.0,
            "recommendations": recommendations
        }
    
    # ========================================================================
    # VENDOR MANAGEMENT
    # ========================================================================
    
    def add_vendor(self, vendor: VendorProfile):
        """Add vendor to system"""
        self.vendors.append(vendor)
    
    def rank_vendors(self) -> List[Dict]:
        """Rank vendors by reliability and performance"""
        ranked = []
        
        for vendor in self.vendors:
            score = (
                vendor.on_time_rate * 0.4 +
                vendor.quality_rating * 20.0 * 0.4 +
                (100 - vendor.substitution_rate) * 0.2
            )
            
            ranked.append({
                "vendor": vendor.name,
                "reliability": vendor.reliability.value,
                "on_time_rate": vendor.on_time_rate,
                "quality_rating": vendor.quality_rating,
                "substitution_rate": vendor.substitution_rate,
                "overall_score": score,
                "is_reliable": vendor.is_reliable()
            })
        
        # Sort by score
        ranked.sort(key=lambda x: x["overall_score"], reverse=True)
        
        return ranked
    
    # ========================================================================
    # EMERGENCY RESPONSE
    # ========================================================================
    
    def get_emergency_protocol(self, scenario: str) -> Optional[EmergencyProtocol]:
        """Retrieve emergency protocol"""
        return self.emergency_protocols.get(scenario)
    
    def generate_emergency_response(self, scenario: str) -> Dict:
        """Generate complete emergency response"""
        protocol = self.get_emergency_protocol(scenario)
        
        if not protocol:
            return {"error": f"No protocol found for scenario: {scenario}"}
        
        return {
            "scenario": scenario,
            "protocol": protocol.to_dict(),
            "timestamp": datetime.now().isoformat(),
            "restaurant": self.restaurant_name
        }


# ============================================================================
# DEMO & TESTING
# ============================================================================

def demo_restaurant_operations():
    """Demonstrate restaurant operations & logistics intelligence"""
    
    print("="*80)
    print("YES_CHEF RESTAURANT OPERATIONS & LOGISTICS ENGINE")
    print("="*80)
    print()
    
    # Create restaurant
    engine = RestaurantOperationsEngine(
        restaurant_name="The Local Kitchen",
        location="Denver, CO"
    )
    
    # Test Case 1: Inventory Management
    print("TEST 1: Inventory & Par Level Management")
    print("-"*80)
    
    # Add ingredients
    engine.add_ingredient(IngredientSpec(
        name="Prime Ribeye",
        category="protein",
        priority=SupplyPriority.ANCHOR,
        primary_vendor="US Foods",
        backup_vendor="Sysco",
        par_level_units=50.0,
        current_units=15.0,  # Below par
        unit_cost=18.50,
        can_substitute=False
    ))
    
    engine.add_ingredient(IngredientSpec(
        name="Organic Tomatoes",
        category="produce",
        priority=SupplyPriority.CORE,
        primary_vendor="Local Farm Co-op",
        backup_vendor="US Foods",
        par_level_units=30.0,
        current_units=35.0,  # Above par
        unit_cost=3.25,
        can_substitute=True,
        substitutes=["Heirloom Tomatoes", "Roma Tomatoes"]
    ))
    
    engine.add_ingredient(IngredientSpec(
        name="Fresh Basil",
        category="herb",
        priority=SupplyPriority.FLEX,
        primary_vendor="Local Farm Co-op",
        backup_vendor=None,
        par_level_units=10.0,
        current_units=3.0,  # Below par
        unit_cost=2.50,
        can_substitute=True,
        substitutes=["Thai Basil", "Mint"]
    ))
    
    reorder_list = engine.check_par_levels()
    
    print("Items Needing Reorder:")
    for item in reorder_list:
        print(f"\n  {item['ingredient']} ({item['priority']})")
        print(f"    Current: {item['current']} | Par: {item['par_level']} | Shortage: {item['shortage']}")
        print(f"    Primary Vendor: {item['primary_vendor']}")
        if item['backup_vendor']:
            print(f"    Backup Vendor: {item['backup_vendor']}")
    print()
    print()
    
    # Test Case 2: Ingredient Shortage Simulation
    print("TEST 2: Ingredient Shortage Response")
    print("-"*80)
    
    shortage_response = engine.simulate_ingredient_shortage("Prime Ribeye")
    
    print(f"Ingredient: {shortage_response['ingredient']}")
    print(f"Priority: {shortage_response['priority']}")
    print(f"Urgency: {shortage_response['urgency']}")
    print(f"\nRecommendation: {shortage_response['recommendation']}")
    print(f"\nImmediate Actions:")
    for action in shortage_response['protocol']['immediate_actions']:
        print(f"  • {action}")
    print()
    print()
    
    # Test Case 3: Labor Scheduling
    print("TEST 3: Labor Scheduling & Coverage")
    print("-"*80)
    
    # Add staff
    engine.add_staff_member(StaffMember(
        name="Alex Martinez",
        role=StaffRole.LINE_COOK,
        hourly_rate=22.00,
        available_days=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
        stations_trained=["grill", "saute"],
        cross_trained=True,
        reliability_score=95.0
    ))
    
    engine.add_staff_member(StaffMember(
        name="Jordan Lee",
        role=StaffRole.SERVER,
        hourly_rate=15.00,
        available_days=["Friday", "Saturday", "Sunday"],
        reliability_score=88.0
    ))
    
    # Add shift
    dinner_shift = Shift(
        day="Friday",
        shift_type="dinner",
        start_time=time(17, 0),
        end_time=time(23, 0),
        roles_needed={
            StaffRole.LINE_COOK: 3,
            StaffRole.SERVER: 4,
            StaffRole.EXPO: 1
        }
    )
    dinner_shift.assigned_staff = [
        engine.staff[0],  # Alex
        engine.staff[1]   # Jordan
    ]
    
    engine.add_shift(dinner_shift)
    
    coverage = engine.analyze_shift_coverage()
    
    for shift_report in coverage:
        print(f"{shift_report['day']} {shift_report['shift']} ({shift_report['time']})")
        print(f"  Coverage: {shift_report['coverage_status']}")
        print(f"  Assigned: {shift_report['assigned_count']} staff")
        print(f"  Roles Needed: {shift_report['roles_needed']}")
        if 'warning' in shift_report:
            print(f"  {shift_report['warning']}")
    print()
    print()
    
    # Test Case 4: Staff Callout Simulation
    print("TEST 4: Staff Callout Emergency Response")
    print("-"*80)
    
    callout_response = engine.simulate_callout("Alex Martinez", "Friday")
    
    print(f"Callout: {callout_response['callout_staff']} ({callout_response['role']})")
    print(f"Shift: {callout_response['day']} {callout_response['shift']}")
    print(f"Urgency: {callout_response['urgency']}")
    print(f"\nReplacement Candidates:")
    for candidate in callout_response['replacement_candidates']:
        print(f"  • {candidate['name']} ({candidate['role']}) - Reliability: {candidate['reliability']}%")
    print(f"\nProtocol Actions:")
    for action in callout_response['protocol']['immediate_actions']:
        print(f"  • {action}")
    print()
    print()
    
    # Test Case 5: Cost Analysis
    print("TEST 5: Cost Analysis & Prime Cost Optimization")
    print("-"*80)
    
    cost_analysis = engine.analyze_costs(
        period="Week 1",
        revenue=45000.00,
        food_cost=15750.00,  # 35%
        beverage_cost=4500.00,  # 10%
        labor_cost=15750.00,  # 35%
        occupancy_cost=5000.00,
        operating_cost=2000.00
    )
    
    print(f"Period: {cost_analysis.period}")
    print(f"Revenue: ${cost_analysis.total_revenue:,.2f}")
    print()
    print(f"Food Cost: ${cost_analysis.food_cost:,.2f} ({cost_analysis.food_cost_percent():.1f}%)")
    print(f"Labor Cost: ${cost_analysis.labor_cost:,.2f} ({cost_analysis.labor_cost_percent():.1f}%)")
    print(f"Prime Cost: ${cost_analysis.prime_cost():,.2f} ({cost_analysis.prime_cost_percent():.1f}%)")
    print(f"Profit Margin: {cost_analysis.profit_margin():.1f}%")
    print()
    print("Health Check:")
    health = cost_analysis.health_check()
    for category, status in health.items():
        print(f"  {category}: {status}")
    print()
    
    # Optimization recommendations
    optimization = engine.optimize_prime_cost(cost_analysis)
    
    print(f"Current Prime Cost: {optimization['current_prime_cost_percent']:.1f}%")
    print(f"Target: {optimization['target']}")
    print(f"Gap: {optimization['gap']:.1f}%")
    print()
    print("Recommendations:")
    for rec in optimization['recommendations']:
        print(f"\n  {rec['category']}: {rec['issue']}")
        print("  Actions:")
        for action in rec['actions']:
            print(f"    • {action}")
    print()
    
    print("="*80)
    print("RESTAURANT OPERATIONS ENGINE: Complete and Operational")
    print("="*80)


if __name__ == "__main__":
    demo_restaurant_operations()
