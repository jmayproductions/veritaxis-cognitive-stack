# YES_CHEF OPERATIONS CONSTRAINT ENGINE

**Version:** 1.0  
**Document Type:** Operational Constraint Enforcement System  
**Source:** YES_CHEF_MENU_COMPILER.md, YES_CHEF_SCHEMAS.md  
**Purpose:** Validate menu/concept survivability under real service conditions

---

# ENGINE OVERVIEW

```
MENU INPUT → STAFFING CHECK → EQUIPMENT CHECK → STATION LOAD → PREP/SERVICE → CONTEXT → PASS/FAIL
                ↓                 ↓                 ↓              ↓            ↓
              REJECT            REJECT            REJECT         REJECT       REJECT
```

**Priority Order:** Operations constraints override culinary creativity.  
**Hard Rule:** A menu that passes culinary checks but fails ops is INVALID.

---

# 1. STAFFING CONSTRAINTS

---

## 1.1 SKILL TIER DEFINITIONS

| Tier | Role | Skill Level | Max Concurrent Tasks | Training Variance |
|------|------|-------------|---------------------|-------------------|
| T1 | Prep Cook | entry | 2 | ±15% |
| T2 | Line Cook | intermediate | 3 | ±10% |
| T3 | Station Lead | advanced | 4 | ±5% |
| T4 | Sous Chef | expert | 5 | ±3% |
| T5 | Executive Chef | master | 6 | 0% |
| P1 | Pastry Prep | entry-pastry | 2 | ±10% |
| P2 | Pastry Chef | advanced-pastry | 3 | ±5% |
| E1 | Expo | coordination | 1 (focus) | ±5% |

## 1.2 SKILL REQUIREMENT MAPPING

```
TECHNIQUE → REQUIRED_SKILL_TIER

MAPPING:
  chop, dice, julienne → T1
  sauté, pan_fry, blanch → T2
  braise, roast, confit → T2
  grill_high_heat, wok_hei → T3
  sauce_emulsion, reduction → T3
  sous_vide, molecular → T4
  tasting_menu_plate → T4
  menu_call, full_expo → E1
  
  pastry_prep, portion → P1
  custard, ganache, choux → P2
  lamination, temper → P2
  sugar_work, showpiece → T5 (pastry)
```

## 1.3 STAFFING PROFILE SCHEMA

```json
{
  "staffing_profile": {
    "service_id": "string",
    "total_staff": "integer",
    "roles": [
      {
        "role": "string",
        "tier": "T1 | T2 | T3 | T4 | T5 | P1 | P2 | E1",
        "count": "integer",
        "station_assignment": "string | null"
      }
    ],
    "peak_capacity": {
      "covers_per_hour": "integer",
      "max_concurrent_tickets": "integer"
    }
  }
}
```

## 1.4 STAFFING VALIDATION LOGIC

```
ENTRY:
  LOAD menu
  LOAD staffing_profile
  
FOR EACH item IN menu.items:
  EXTRACT required_techniques
  MAP techniques → required_skill_tiers
  SET item.min_skill_tier = MAX(required_skill_tiers)

STEP 1: SKILL COVERAGE CHECK
  FOR EACH tier IN required_skill_tiers:
    COUNT available_staff WHERE staff.tier >= tier
    IF available_staff == 0:
      REJECT "ERR_STAFF_SKILL_GAP"
      LOG "No staff qualified for {tier} techniques"

STEP 2: CONCURRENT TASK CHECK
  FOR EACH role IN staffing_profile.roles:
    COUNT items_assigned_to_role
    SET max_tasks = role.tier.max_concurrent_tasks * role.count
    
    IF items_assigned_to_role > max_tasks:
      REJECT "ERR_STAFF_OVERLOAD"
      LOG "{role} exceeds max concurrent tasks"

STEP 3: HIGH-SKILL OVERLAP CHECK
  COUNT high_skill_items WHERE item.min_skill_tier >= T3
  COUNT high_skill_staff WHERE staff.tier >= T3
  
  SET overlap_ratio = high_skill_items / high_skill_staff
  
  IF overlap_ratio > 2:
    REJECT "ERR_HIGH_SKILL_CONCENTRATION"
    LOG "Too many T3+ items for available skilled staff"

STEP 4: TRAINING VARIANCE CHECK
  FOR EACH item IN menu.items:
    IF item.technique_variance > role.training_variance:
      FLAG "TRAINING_RISK"
      LOG "{item} may exceed staff training tolerance"
```

## 1.5 STAFFING REJECTION CONDITIONS

| Condition | Error Code | Severity |
|-----------|------------|----------|
| No staff for required skill tier | `ERR_STAFF_SKILL_GAP` | HARD |
| Role exceeds concurrent task limit | `ERR_STAFF_OVERLOAD` | HARD |
| High-skill item concentration | `ERR_HIGH_SKILL_CONCENTRATION` | HARD |
| Training variance exceeded | `ERR_STAFF_TRAINING_RISK` | SOFT (flag) |
| No expo assigned | `ERR_NO_EXPO` | HARD (restaurant mode) |
| No pastry staff for pastry items | `ERR_NO_PASTRY_STAFF` | HARD |

---

# 2. EQUIPMENT CONSTRAINTS

---

## 2.1 EQUIPMENT TYPE DEFINITIONS

| Equipment | Category | Capacity Unit | Shared | Exclusive Conflicts |
|-----------|----------|---------------|--------|---------------------|
| grill | heat | sq_inches | YES | none |
| flat_top | heat | sq_inches | YES | none |
| fryer | heat | basket_count | YES | none |
| oven_convection | heat | rack_count | YES | none |
| oven_deck | heat | rack_count | NO | convection |
| salamander | heat | slot_count | YES | none |
| range_burner | heat | burner_count | YES | none |
| wok_station | heat | wok_count | NO | range_burner |
| sous_vide | precision | bath_count | NO | none |
| blast_chiller | cold | tray_count | NO | none |
| reach_in_freezer | cold | cubic_feet | YES | none |
| walk_in_cooler | cold | cubic_feet | YES | none |
| mixer_stand | pastry | unit_count | NO | none |
| sheeter | pastry | unit_count | NO | none |
| proofer | pastry | tray_count | NO | none |
| tempering_machine | pastry | unit_count | NO | none |
| ice_cream_machine | pastry | unit_count | NO | none |

## 2.2 EQUIPMENT PROFILE SCHEMA

```json
{
  "equipment_profile": {
    "kitchen_id": "string",
    "equipment": [
      {
        "type": "string",
        "capacity": "integer",
        "capacity_unit": "string",
        "available": "boolean",
        "condition": "good | degraded | unavailable"
      }
    ],
    "constraints": {
      "max_simultaneous_heat_sources": "integer",
      "electrical_limit_amps": "integer",
      "gas_limit_btu": "integer"
    }
  }
}
```

## 2.3 TECHNIQUE → EQUIPMENT MAPPING

```
TECHNIQUE → REQUIRED_EQUIPMENT

MAPPING:
  grill, char → grill
  sear, sauté → range_burner OR flat_top
  deep_fry → fryer
  roast, bake → oven_convection OR oven_deck
  braise → oven_convection + range_burner
  wok_hei → wok_station
  sous_vide → sous_vide + range_burner (finish)
  
  laminate → sheeter + reach_in_freezer
  proof → proofer
  temper → tempering_machine OR range_burner (manual)
  churn → ice_cream_machine
  blast_chill → blast_chiller
  bake_pastry → oven_deck (preferred) OR oven_convection
```

## 2.4 EQUIPMENT VALIDATION LOGIC

```
ENTRY:
  LOAD menu
  LOAD equipment_profile

STEP 1: EQUIPMENT AVAILABILITY CHECK
  FOR EACH item IN menu.items:
    EXTRACT required_equipment FROM technique_mapping
    
    FOR EACH equip IN required_equipment:
      LOOKUP equipment_profile.equipment[equip]
      
      IF NOT found OR available == FALSE:
        REJECT "ERR_EQUIPMENT_UNAVAILABLE"
        LOG "{item} requires {equip} which is unavailable"

STEP 2: CAPACITY CHECK
  FOR EACH equipment_type IN equipment_profile.equipment:
    SUM demand FROM menu.items WHERE technique requires equipment_type
    
    IF demand > equipment_type.capacity:
      REJECT "ERR_EQUIPMENT_OVERCAPACITY"
      LOG "{equipment_type} oversubscribed: {demand}/{capacity}"

STEP 3: EXCLUSIVE-USE CONFLICT CHECK
  FOR EACH equipment IN equipment_profile.equipment:
    IF equipment.exclusive_conflicts IS NOT EMPTY:
      FOR EACH conflict IN exclusive_conflicts:
        IF menu requires BOTH equipment AND conflict:
          IF concurrent_use_required:
            REJECT "ERR_EQUIPMENT_CONFLICT"
            LOG "{equipment} and {conflict} cannot run simultaneously"

STEP 4: PASTRY TEMPERATURE CONTROL CHECK
  IF menu CONTAINS pastry_items:
    REQUIRE blast_chiller OR reach_in_freezer
    REQUIRE proofer (if laminated doughs)
    REQUIRE tempering_machine OR skilled_manual_temper
    
    IF any missing:
      REJECT "ERR_PASTRY_TEMP_CONTROL_MISSING"

STEP 5: DEGRADED EQUIPMENT CHECK
  FOR EACH equipment WHERE condition == "degraded":
    REDUCE effective_capacity BY 30%
    FLAG "EQUIPMENT_DEGRADED"
    LOG "{equipment} operating at reduced capacity"
```

## 2.5 EQUIPMENT REJECTION CONDITIONS

| Condition | Error Code | Severity |
|-----------|------------|----------|
| Required equipment unavailable | `ERR_EQUIPMENT_UNAVAILABLE` | HARD |
| Equipment capacity exceeded | `ERR_EQUIPMENT_OVERCAPACITY` | HARD |
| Exclusive-use conflict | `ERR_EQUIPMENT_CONFLICT` | HARD |
| Pastry temp control missing | `ERR_PASTRY_TEMP_CONTROL_MISSING` | HARD |
| Degraded equipment in use | `ERR_EQUIPMENT_DEGRADED` | SOFT (flag) |
| No backup for critical equipment | `ERR_NO_EQUIPMENT_REDUNDANCY` | SOFT (flag) |

---

# 3. STATION LOAD ENGINE

---

## 3.1 STATION DEFINITIONS

| Station | Primary Equipment | Max Items/Hour | Peak Multiplier | Dependency Risk |
|---------|-------------------|----------------|-----------------|-----------------|
| grill | grill, salamander | 40 | 1.3x | LOW |
| sauté | range_burner, flat_top | 35 | 1.4x | MEDIUM |
| fry | fryer | 50 | 1.2x | LOW |
| garde_manger | prep_table, reach_in | 60 | 1.5x | LOW |
| pastry | oven, mixer, proofer | 25 | 1.1x | HIGH |
| expo | pass, heat_lamp | ∞ (bottleneck elsewhere) | 1.0x | CRITICAL |
| plating | prep_table | 45 | 1.3x | MEDIUM |

## 3.2 STATION LOAD PROFILE SCHEMA

```json
{
  "station_load_profile": {
    "service_id": "string",
    "stations": [
      {
        "station_id": "string",
        "base_throughput": "integer (items/hour)",
        "current_load": "integer",
        "load_percentage": "float (0-100)",
        "assigned_items": ["item_id"],
        "staff_assigned": ["role_id"],
        "bottleneck_risk": "none | low | medium | high | critical"
      }
    ],
    "peak_hour_expected": "boolean",
    "overall_bottleneck": "station_id | null"
  }
}
```

## 3.3 STATION LOAD CALCULATION

```
FOR EACH station IN stations:

  STEP 1: BASE LOAD CALCULATION
    SET base_load = SUM(item.expected_orders_per_hour) 
                    WHERE item.station == station
    
  STEP 2: PEAK ADJUSTMENT
    IF peak_hour_expected:
      SET adjusted_load = base_load * station.peak_multiplier
    ELSE:
      SET adjusted_load = base_load
  
  STEP 3: COMPLEXITY WEIGHTING
    FOR EACH item IN station.assigned_items:
      IF item.technique_complexity == "high":
        SET adjusted_load += (item.orders * 0.3)
      IF item.plating_complexity == "high":
        SET adjusted_load += (item.orders * 0.2)
  
  STEP 4: LOAD PERCENTAGE
    SET load_percentage = (adjusted_load / station.base_throughput) * 100
  
  STEP 5: BOTTLENECK CLASSIFICATION
    IF load_percentage < 60:
      SET bottleneck_risk = "none"
    ELSE IF load_percentage < 75:
      SET bottleneck_risk = "low"
    ELSE IF load_percentage < 90:
      SET bottleneck_risk = "medium"
    ELSE IF load_percentage < 100:
      SET bottleneck_risk = "high"
    ELSE:
      SET bottleneck_risk = "critical"
```

## 3.4 STATION VALIDATION LOGIC

```
ENTRY:
  LOAD menu
  LOAD station_load_profile
  CALCULATE station loads

STEP 1: CRITICAL BOTTLENECK CHECK
  FOR EACH station WHERE bottleneck_risk == "critical":
    REJECT "ERR_STATION_CRITICAL_BOTTLENECK"
    LOG "{station} at {load_percentage}% - exceeds safe capacity"

STEP 2: MULTIPLE HIGH-RISK CHECK
  COUNT stations WHERE bottleneck_risk >= "high"
  
  IF count > 1:
    REJECT "ERR_MULTIPLE_BOTTLENECKS"
    LOG "Multiple stations at high risk: {station_list}"

STEP 3: SINGLE-STATION DEPENDENCY CHECK
  FOR EACH item IN menu.items:
    IF item.stations.length == 1:
      SET single_dependency_items += 1
  
  SET dependency_ratio = single_dependency_items / menu.items.length
  
  IF dependency_ratio > 0.7:
    FLAG "SINGLE_STATION_DEPENDENCY_RISK"
    LOG "70%+ items depend on single station"

STEP 4: LOAD BALANCE CHECK
  SET highest_load = MAX(station.load_percentage)
  SET lowest_load = MIN(station.load_percentage)
  SET load_spread = highest_load - lowest_load
  
  IF load_spread > 50:
    FLAG "LOAD_IMBALANCE"
    LOG "Station load imbalance: {load_spread}% spread"

STEP 5: EXPO BOTTLENECK CHECK
  SET expo_throughput = SUM(all_station_outputs)
  SET expo_capacity = expo.staff_count * 60 (plates/hour/expo)
  
  IF expo_throughput > expo_capacity:
    REJECT "ERR_EXPO_BOTTLENECK"
    LOG "Expo cannot handle output volume"
```

## 3.5 STATION LOAD REJECTION CONDITIONS

| Condition | Error Code | Severity |
|-----------|------------|----------|
| Station at critical load (>100%) | `ERR_STATION_CRITICAL_BOTTLENECK` | HARD |
| Multiple stations at high risk | `ERR_MULTIPLE_BOTTLENECKS` | HARD |
| Expo cannot handle throughput | `ERR_EXPO_BOTTLENECK` | HARD |
| Single-station dependency >70% | `ERR_SINGLE_DEPENDENCY` | SOFT (flag) |
| Load imbalance >50% spread | `ERR_LOAD_IMBALANCE` | SOFT (flag) |
| No backup station for critical items | `ERR_NO_STATION_REDUNDANCY` | SOFT (flag) |

---

# 4. PREP vs SERVICE TIME LOGIC

---

## 4.1 TASK CLASSIFICATION

| Classification | Definition | Examples |
|----------------|------------|----------|
| PREP_ONLY | Completed before service, no service-time work | stocks, marinades, pickles, dough prep |
| PREP_HEAVY | 80%+ work before service, minimal finish | braises, confits, mise en place |
| BALANCED | 50/50 prep and service-time | grilled proteins, composed salads |
| SERVICE_HEAVY | Minimal prep, 80%+ work during service | sautéed dishes, fried items, plating |
| SERVICE_ONLY | All work during service, no prep | tableside preparations, à la minute sauces |

## 4.2 TASK CLASSIFICATION MAPPING

```
TECHNIQUE → TASK_CLASSIFICATION

MAPPING:
  stock, brine, pickle, cure → PREP_ONLY
  braise, confit, marinade → PREP_HEAVY
  roast, bake, sous_vide → PREP_HEAVY
  grill, sear, sauté → BALANCED
  deep_fry, wok → SERVICE_HEAVY
  tableside, flambé → SERVICE_ONLY
  
  pastry_base, dough → PREP_ONLY
  custard, ganache → PREP_HEAVY
  plate_dessert → SERVICE_HEAVY
  temper_chocolate → PREP_ONLY
```

## 4.3 PREP TIME BUDGET SCHEMA

```json
{
  "prep_budget": {
    "service_id": "string",
    "prep_staff_hours": "float",
    "prep_window_hours": "float",
    "total_prep_capacity": "float (staff_hours * window_hours)",
    "allocated_prep_time": {
      "stocks_bases": "float",
      "proteins": "float",
      "vegetables": "float",
      "sauces": "float",
      "pastry": "float",
      "mise_en_place": "float"
    },
    "buffer_percentage": "float (recommended 15%)"
  }
}
```

## 4.4 SERVICE TIME BUDGET SCHEMA

```json
{
  "service_budget": {
    "service_id": "string",
    "service_duration_hours": "float",
    "covers_expected": "integer",
    "peak_covers_per_hour": "integer",
    "max_service_time_tasks_per_station": "integer",
    "forbidden_during_service": [
      "new_stock_production",
      "dough_lamination",
      "large_batch_cooking",
      "deep_cleaning",
      "new_recipe_testing"
    ]
  }
}
```

## 4.5 PREP/SERVICE VALIDATION LOGIC

```
ENTRY:
  LOAD menu
  LOAD prep_budget
  LOAD service_budget

STEP 1: PREP CAPACITY CHECK
  FOR EACH item IN menu.items:
    CALCULATE item.prep_time_required
    CATEGORIZE BY prep_category
  
  SUM total_prep_required BY category
  
  FOR EACH category IN allocated_prep_time:
    IF total_prep_required[category] > allocated_prep_time[category]:
      REJECT "ERR_PREP_OVERCAPACITY"
      LOG "{category} prep exceeds budget: {required}/{allocated}"

STEP 2: BUFFER CHECK
  SET used_prep = SUM(all prep allocations)
  SET available_prep = total_prep_capacity * (1 - buffer_percentage)
  
  IF used_prep > available_prep:
    REJECT "ERR_PREP_NO_BUFFER"
    LOG "Prep schedule leaves no buffer for errors"

STEP 3: SERVICE-TIME TRANSFORMATION CHECK
  COUNT service_heavy_items WHERE classification IN [SERVICE_HEAVY, SERVICE_ONLY]
  SET service_ratio = service_heavy_items / menu.items.length
  
  IF service_ratio > 0.6:
    REJECT "ERR_TOO_MANY_SERVICE_ITEMS"
    LOG "60%+ items require heavy service-time work"

STEP 4: STATION SERVICE-TIME CHECK
  FOR EACH station:
    COUNT service_tasks = items WHERE requires_service_time_work AND station == this
    
    IF service_tasks > max_service_time_tasks_per_station:
      REJECT "ERR_STATION_SERVICE_OVERLOAD"
      LOG "{station} has too many service-time tasks"

STEP 5: FORBIDDEN TASK CHECK
  FOR EACH task IN service_budget.forbidden_during_service:
    IF menu.items CONTAINS item WHERE requires(task) AND during_service:
      REJECT "ERR_FORBIDDEN_SERVICE_TASK"
      LOG "{task} cannot be performed during service"

STEP 6: PASTRY PREP ISOLATION CHECK
  IF menu CONTAINS pastry_items:
    VERIFY pastry_prep_window DOES NOT OVERLAP with hot_kitchen_peak
    
    IF overlap_detected:
      FLAG "PASTRY_PREP_CONFLICT"
      LOG "Pastry prep conflicts with hot kitchen timing"
```

## 4.6 PREP/SERVICE REJECTION CONDITIONS

| Condition | Error Code | Severity |
|-----------|------------|----------|
| Prep category exceeds budget | `ERR_PREP_OVERCAPACITY` | HARD |
| No prep buffer remaining | `ERR_PREP_NO_BUFFER` | HARD |
| >60% service-heavy items | `ERR_TOO_MANY_SERVICE_ITEMS` | HARD |
| Station service-time overload | `ERR_STATION_SERVICE_OVERLOAD` | HARD |
| Forbidden task during service | `ERR_FORBIDDEN_SERVICE_TASK` | HARD |
| Pastry prep timing conflict | `ERR_PASTRY_PREP_CONFLICT` | SOFT (flag) |

---

# 5. SERVICE CONTEXT OVERRIDES

---

## 5.1 CONTEXT DEFINITIONS

| Context | Menu Cap | Technique Ceiling | Delivery | Staff Min | Equipment Min |
|---------|----------|-------------------|----------|-----------|---------------|
| full_service_restaurant | 20 | T5 | NO | 4 | full kitchen |
| fast_casual | 12 | T3 | OPTIONAL | 3 | limited |
| ghost_kitchen | 5 | T2 | YES | 2 | minimal |
| pop_up | 5 | T3 | NO | 2 | portable |
| food_truck | 4 | T2 | NO | 2 | mobile |
| catering | 8 | T3 | NO (transport) | 4 | off-site |
| tasting_menu | 12 | T5 | NO | 6 | full kitchen |

## 5.2 FULL-SERVICE RESTAURANT PROFILE

```json
{
  "context": "full_service_restaurant",
  "constraints": {
    "menu_cap": 20,
    "technique_ceiling": "T5",
    "delivery_required": false,
    "min_staff": 4,
    "required_stations": ["grill", "sauté", "garde_manger", "pastry", "expo"],
    "service_style": "plated",
    "covers_per_seating": "variable",
    "turn_time_minutes": 90,
    "dessert_required": true,
    "reset_dish_required": true
  },
  "overrides": {
    "high_skill_items_allowed": true,
    "tableside_allowed": true,
    "complex_plating_allowed": true
  }
}
```

## 5.3 GHOST KITCHEN PROFILE

```json
{
  "context": "ghost_kitchen",
  "constraints": {
    "menu_cap": 5,
    "technique_ceiling": "T2",
    "delivery_required": true,
    "hold_time_minimum_minutes": 20,
    "min_staff": 2,
    "required_stations": ["grill_or_flat", "fry", "expo"],
    "packaging_required": true,
    "dessert_required": false,
    "reset_dish_required": false
  },
  "overrides": {
    "reject_if_crisp_with_liquid": true,
    "reject_if_hold_unstable": true,
    "reject_if_complex_plating": true,
    "hero_item_required": true
  },
  "delivery_constraints": {
    "max_sauce_separation_risk": "low",
    "max_texture_degradation_risk": "medium",
    "packaging_type_required": true,
    "temperature_maintenance": "required"
  }
}
```

## 5.4 POP-UP PROFILE

```json
{
  "context": "pop_up",
  "constraints": {
    "menu_cap": 5,
    "technique_ceiling": "T3",
    "delivery_required": false,
    "min_staff": 2,
    "required_stations": ["single_heat", "prep", "expo"],
    "equipment_portable": true,
    "dessert_required": false,
    "power_limited": true,
    "water_limited": true
  },
  "overrides": {
    "reject_if_requires_oven": "unless_available",
    "reject_if_requires_fryer": "unless_available",
    "batch_friendly_required": true,
    "mise_en_place_heavy": true
  }
}
```

## 5.5 FOOD TRUCK PROFILE

```json
{
  "context": "food_truck",
  "constraints": {
    "menu_cap": 4,
    "technique_ceiling": "T2",
    "delivery_required": false,
    "min_staff": 2,
    "required_stations": ["flat_top_or_grill", "fryer", "assembly"],
    "equipment_mobile": true,
    "space_limited": true,
    "power_limited": true,
    "dessert_required": false,
    "water_limited": true,
    "storage_limited": true
  },
  "overrides": {
    "max_unique_ingredients": 20,
    "shared_base_required": true,
    "grab_and_go_friendly": true,
    "complex_plating_forbidden": true
  }
}
```

## 5.6 CONTEXT VALIDATION LOGIC

```
ENTRY:
  LOAD menu
  LOAD service_context
  LOAD context_profile FOR service_context

STEP 1: MENU CAP CHECK
  IF menu.items.length > context_profile.constraints.menu_cap:
    REJECT "ERR_CONTEXT_MENU_CAP"
    LOG "Menu exceeds {context} cap: {actual}/{max}"

STEP 2: TECHNIQUE CEILING CHECK
  FOR EACH item IN menu.items:
    IF item.required_skill_tier > context_profile.constraints.technique_ceiling:
      REJECT "ERR_CONTEXT_TECHNIQUE_CEILING"
      LOG "{item} requires {tier}, max allowed is {ceiling}"

STEP 3: DELIVERY VALIDATION (if required)
  IF context_profile.constraints.delivery_required:
    FOR EACH item IN menu.items:
      VALIDATE hold_stability >= hold_time_minimum_minutes
      VALIDATE sauce_separation_risk <= max_sauce_separation_risk
      VALIDATE texture_degradation_risk <= max_texture_degradation_risk
      
      IF any validation fails:
        REJECT "ERR_CONTEXT_DELIVERY_UNSUITABLE"
        LOG "{item} does not survive delivery requirements"

STEP 4: EQUIPMENT COMPATIBILITY CHECK
  IF context_profile.constraints.equipment_portable OR equipment_mobile:
    FOR EACH item IN menu.items:
      VERIFY required_equipment IS portable/mobile
      
      IF not compatible:
        REJECT "ERR_CONTEXT_EQUIPMENT_INCOMPATIBLE"
        LOG "{item} requires non-portable equipment"

STEP 5: STAFF MINIMUM CHECK
  IF staffing_profile.total_staff < context_profile.constraints.min_staff:
    REJECT "ERR_CONTEXT_UNDERSTAFFED"
    LOG "{context} requires minimum {min} staff"

STEP 6: CONTEXT-SPECIFIC OVERRIDES
  FOR EACH override IN context_profile.overrides:
    APPLY override TO menu validation
    IF override violation detected:
      REJECT "ERR_CONTEXT_OVERRIDE_VIOLATION"
      LOG "Menu violates {context} override: {override}"
```

## 5.7 SERVICE CONTEXT REJECTION CONDITIONS

| Condition | Error Code | Severity |
|-----------|------------|----------|
| Menu exceeds context cap | `ERR_CONTEXT_MENU_CAP` | HARD |
| Technique exceeds ceiling | `ERR_CONTEXT_TECHNIQUE_CEILING` | HARD |
| Item unsuitable for delivery | `ERR_CONTEXT_DELIVERY_UNSUITABLE` | HARD |
| Equipment incompatible with context | `ERR_CONTEXT_EQUIPMENT_INCOMPATIBLE` | HARD |
| Staff below context minimum | `ERR_CONTEXT_UNDERSTAFFED` | HARD |
| Context override violated | `ERR_CONTEXT_OVERRIDE_VIOLATION` | HARD |
| Power/water limits exceeded | `ERR_CONTEXT_UTILITY_LIMIT` | HARD |

---

# 6. FAILURE & DEGRADATION HANDLING

---

## 6.1 EARLY WARNING SIGNALS

| Signal | Threshold | Detection Method |
|--------|-----------|------------------|
| ticket_time_spike | >1.5x average | rolling 15-min window |
| station_queue_depth | >8 tickets | real-time count |
| expo_backup | >12 plates waiting | real-time count |
| staff_overtime | >30 min past shift | clock tracking |
| ingredient_low | <20% par level | inventory check |
| equipment_temp_drift | ±5°C from target | sensor (if available) |
| customer_wait_complaint | any | front-of-house signal |

## 6.2 WARNING LEVEL CLASSIFICATION

```
LEVEL 1 (WATCH):
  - ticket_time at 1.2x
  - station_queue at 5-6
  - single ingredient below 30%

LEVEL 2 (CONCERN):
  - ticket_time at 1.4x
  - station_queue at 7-8
  - multiple ingredients below 30%
  - one station at high bottleneck risk

LEVEL 3 (CRITICAL):
  - ticket_time at 1.5x+
  - station_queue at 8+
  - expo backup at 10+
  - equipment failure
  - staff no-show
```

## 6.3 AUTOMATIC DEGRADATION ACTIONS

```
DEGRADATION RULE: May REMOVE but NEVER ADD items.

LEVEL 1 ACTIONS (automatic suggestions):
  - alert_expo: "Watch {station} - approaching capacity"
  - alert_manager: "Consider slowing seating"

LEVEL 2 ACTIONS (semi-automatic):
  - menu_simplify: "Recommend 86ing lowest-margin high-complexity item"
  - prep_consolidate: "Merge prep tasks for {items}"
  - station_rebalance: "Move {task} from {station_a} to {station_b}"

LEVEL 3 ACTIONS (automatic with manager override):
  - menu_lock: "No new items can be added to tickets"
  - item_86: "Auto-remove {highest_complexity_item}"
  - service_pause: "Recommend 15-min pause on new seating"
  - emergency_simplify: "Reduce all items to base execution"
```

## 6.4 DEGRADATION ACTION SCHEMA

```json
{
  "degradation_action": {
    "action_id": "string",
    "trigger_level": "1 | 2 | 3",
    "action_type": "alert | menu_simplify | item_86 | menu_lock | service_pause",
    "target": "item_id | station_id | null",
    "requires_approval": "boolean",
    "reversible": "boolean",
    "auto_execute_after_seconds": "integer | null",
    "explanation": "string"
  }
}
```

## 6.5 DEGRADATION DECISION TREE

```
ENTRY:
  MONITOR warning_signals
  CLASSIFY warning_level

IF warning_level == 1:
  GENERATE alerts
  LOG "Level 1 warning: {signals}"
  CONTINUE monitoring

IF warning_level == 2:
  GENERATE alerts
  CALCULATE degradation_options:
    - IDENTIFY lowest_margin_high_complexity_item
    - IDENTIFY redundant_prep_tasks
    - IDENTIFY rebalanceable_stations
  
  PRESENT options TO manager
  AWAIT approval OR timeout (5 min)
  
  IF approved:
    EXECUTE selected_action
  IF timeout:
    ESCALATE to Level 3

IF warning_level == 3:
  EXECUTE automatic_actions:
    1. LOCK menu (no additions)
    2. 86 highest_complexity_item
    3. ALERT manager for service_pause decision
  
  LOG "Level 3 automatic degradation executed"
  MONITOR for recovery

RECOVERY:
  IF warning_signals RETURN to Level 1 OR below:
    ALLOW menu_unlock (manager approval required)
    ALLOW item_restoration (manager approval required)
    LOG "Service recovery detected"
```

## 6.6 86 PRIORITY LOGIC

```
WHEN selecting item to 86:

PRIORITY 1: Highest complexity + lowest margin
  SCORE = complexity_score + (1 / margin_percentage)
  SELECT highest_score

PRIORITY 2: Station bottleneck relief
  SELECT item FROM bottlenecked_station
  PREFER item with lowest_orders_pending

PRIORITY 3: Prep dependency reduction
  SELECT item with highest_unique_prep_components

NEVER 86:
  - Hero item (ghost kitchen)
  - Anchor item (if only one)
  - Dessert (if only one)
  - Vegetarian option (if only one)
```

## 6.7 DEGRADATION REJECTION CONDITIONS

| Condition | Action | Severity |
|-----------|--------|----------|
| Level 3 sustained >30 min | Force service_pause | CRITICAL |
| Equipment failure + no backup | Force related_items_86 | CRITICAL |
| Staff injury/emergency | Force service_halt | CRITICAL |
| Ingredient 86 affects >50% menu | Force limited_menu_mode | CRITICAL |
| Multiple Level 3 in single service | Post-service menu_review_required | FLAG |

---

# OUTPUT REQUIREMENTS

---

## OPERATIONS CONSTRAINT PROFILE SCHEMA

```json
{
  "operations_constraint_profile": {
    "profile_id": "string",
    "generated_at": "timestamp",
    "menu_id": "string",
    "service_context": "string",
    
    "validation_results": {
      "staffing": {
        "passed": "boolean",
        "errors": ["ErrorCode"],
        "flags": ["FlagCode"],
        "details": "object"
      },
      "equipment": {
        "passed": "boolean",
        "errors": ["ErrorCode"],
        "flags": ["FlagCode"],
        "details": "object"
      },
      "station_load": {
        "passed": "boolean",
        "errors": ["ErrorCode"],
        "flags": ["FlagCode"],
        "bottleneck_summary": "object"
      },
      "prep_service": {
        "passed": "boolean",
        "errors": ["ErrorCode"],
        "flags": ["FlagCode"],
        "time_allocation": "object"
      },
      "context": {
        "passed": "boolean",
        "errors": ["ErrorCode"],
        "flags": ["FlagCode"],
        "context_applied": "string"
      }
    },
    
    "overall_result": {
      "passed": "boolean",
      "total_errors": "integer",
      "total_flags": "integer",
      "blocking_errors": ["ErrorCode"],
      "action_required": "string | null"
    },
    
    "degradation_readiness": {
      "86_candidates": ["item_id"],
      "rebalance_options": ["object"],
      "emergency_menu": ["item_id"]
    }
  }
}
```

## PASS / FAIL SIGNALS

```
PASS CONDITIONS:
  - ALL dimension.passed == TRUE
  - total_errors == 0
  - blocking_errors.length == 0

FAIL CONDITIONS:
  - ANY dimension.passed == FALSE
  - blocking_errors.length > 0

FLAG CONDITIONS (pass with warnings):
  - total_flags > 0
  - flags require acknowledgment before service
```

## ACTIONABLE REJECTION REASONS

| Error Code | Rejection Reason | Required Action |
|------------|------------------|-----------------|
| `ERR_STAFF_SKILL_GAP` | No staff qualified for required techniques | Hire/train or simplify menu |
| `ERR_STAFF_OVERLOAD` | Staff cannot handle concurrent tasks | Reduce menu or add staff |
| `ERR_EQUIPMENT_UNAVAILABLE` | Required equipment not present | Acquire equipment or remove items |
| `ERR_EQUIPMENT_OVERCAPACITY` | Equipment cannot handle volume | Reduce items or add equipment |
| `ERR_STATION_CRITICAL_BOTTLENECK` | Station will fail during service | Rebalance or reduce load |
| `ERR_PREP_OVERCAPACITY` | Prep cannot be completed in time | Extend prep window or simplify |
| `ERR_TOO_MANY_SERVICE_ITEMS` | Too much work during service | Shift items to prep-heavy |
| `ERR_CONTEXT_MENU_CAP` | Menu too large for service type | Reduce menu |
| `ERR_CONTEXT_DELIVERY_UNSUITABLE` | Items won't survive delivery | Redesign for hold stability |

---

# GLOBAL RULES

---

## HIERARCHY

```
1. Canon constraints (culinary integrity)
2. Operations constraints (this document)
3. Creativity / preference

IF conflict:
  Operations overrides creativity.
  Canon overrides operations only for structural food failures.
```

## ENFORCEMENT

```
RULE: A menu that passes culinary but fails ops is INVALID.

RULE: Ops constraints cannot be "negotiated" - only resolved.

RULE: Degradation removes but never adds.

RULE: Context profiles are absolute within their scope.

RULE: All rejections must provide actionable remediation.
```

## VALIDATION SEQUENCE

```
1. Run culinary validation (Menu Compiler)
2. Run operations validation (this engine)
3. IF both pass → menu APPROVED
4. IF culinary fails → fix culinary first
5. IF ops fails → fix ops (culinary remains valid)
6. Output combined validation report
```

---

**END OF OPERATIONS CONSTRAINT ENGINE**

Constraint Dimensions: 6  
Rejection Conditions: 27  
Warning Signals: 7  
Degradation Levels: 3  
Service Contexts: 7
