"""
YES_CHEF Line Cook / Restaurant Mode
Service-time culinary intelligence - speed and consistency under pressure
No theory during the rush. Binary fixes only.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from enum import Enum
import json
from datetime import datetime


class ServiceState(Enum):
    """Restaurant service states"""
    PREP = "prep"  # Before service - can suggest tweaks
    SERVICE = "service"  # During service - one fix only
    IN_THE_WEEDS = "in_the_weeds"  # Emergency - damage control only
    POST_SERVICE = "post_service"  # After service - training mode


class Station(Enum):
    """Kitchen stations"""
    GRILL = "grill"
    SAUTE = "sauté"
    GARDE_MANGER = "garde_manger"
    FRY = "fry"
    PASTRY = "pastry"
    EXPO = "expo"


class Priority(Enum):
    """Fix priority levels"""
    CRITICAL = "critical"  # Plate is going out wrong
    HIGH = "high"  # Affects next ticket
    MODERATE = "moderate"  # General quality issue
    LOW = "low"  # Training/improvement


@dataclass
class ServiceContext:
    """Real-time service context"""
    state: ServiceState
    covers_pending: int  # Number of orders waiting
    station: Station
    time_to_pickup_seconds: Optional[int] = None  # How long until plate goes out
    ticket_number: Optional[str] = None
    
    def is_rush(self) -> bool:
        """Is this a rush situation?"""
        return self.covers_pending > 10 or self.state == ServiceState.IN_THE_WEEDS


@dataclass
class LineFix:
    """Line cook fix - optimized for speed"""
    action: str  # What to do NOW
    time_seconds: int  # How long it takes
    priority: Priority
    do_not: Optional[str] = None  # Critical mistakes to avoid
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'action': self.action,
            'time_seconds': self.time_seconds,
            'priority': self.priority.value,
            'do_not': self.do_not
        }


@dataclass
class ServiceMetrics:
    """Service tracking metrics"""
    total_fixes: int = 0
    fixes_by_station: Dict[str, int] = field(default_factory=dict)
    fixes_by_failure: Dict[str, int] = field(default_factory=dict)
    common_failures: List[str] = field(default_factory=list)
    average_fix_time_seconds: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'total_fixes': self.total_fixes,
            'fixes_by_station': self.fixes_by_station,
            'fixes_by_failure': self.fixes_by_failure,
            'common_failures': self.common_failures,
            'average_fix_time_seconds': self.average_fix_time_seconds
        }


class LineCookEngine:
    """
    Service-time culinary intelligence.
    Operates in: PREP → SERVICE → IN THE WEEDS → POST SERVICE
    """
    
    # Station-specific quick fixes
    STATION_FIXES = {
        Station.GRILL: {
            'overcooked': {
                'action': 'Slice thin, plate with sauce',
                'time': 30,
                'do_not': 'Send dry'
            },
            'undercooked': {
                'action': 'Back on heat immediately',
                'time': 120,
                'do_not': 'Send raw'
            },
            'no_char': {
                'action': 'Flash on high heat for color',
                'time': 45,
                'do_not': 'Over-char to compensate'
            },
            'dry': {
                'action': 'Finish with compound butter or sauce',
                'time': 15,
                'do_not': 'Refire'
            }
        },
        Station.SAUTE: {
            'broken_sauce': {
                'action': 'Re-emulsify with butter/cream off heat',
                'time': 30,
                'do_not': 'Add water'
            },
            'over_reduced': {
                'action': 'Add stock to loosen',
                'time': 20,
                'do_not': 'Add water without fat'
            },
            'burnt': {
                'action': 'Start fresh - no salvage',
                'time': 180,
                'do_not': 'Send burnt'
            },
            'underseasoned': {
                'action': 'Salt the protein, not just sauce',
                'time': 5,
                'do_not': 'Over-salt sauce to compensate'
            }
        },
        Station.GARDE_MANGER: {
            'overdressed': {
                'action': 'Add more greens to absorb dressing',
                'time': 15,
                'do_not': 'Send soupy'
            },
            'warm': {
                'action': 'Flash in walk-in or ice bath',
                'time': 60,
                'do_not': 'Send warm salad'
            },
            'wilted': {
                'action': 'Pick fresh, toss to order',
                'time': 30,
                'do_not': 'Dress ahead'
            }
        },
        Station.FRY: {
            'soggy': {
                'action': 'Re-fry at higher temp briefly',
                'time': 45,
                'do_not': 'Send soggy'
            },
            'greasy': {
                'action': 'Drain on fresh paper, season immediately',
                'time': 10,
                'do_not': 'Season before draining'
            },
            'burnt_outside_raw_inside': {
                'action': 'Lower temp, finish in oven',
                'time': 120,
                'do_not': 'Fry at same temp'
            }
        },
        Station.EXPO: {
            'cold_plate': {
                'action': 'Reheat protein only, fresh sides',
                'time': 90,
                'do_not': 'Microwave entire plate'
            },
            'missing_component': {
                'action': 'Fire missing item immediately',
                'time': 60,
                'do_not': 'Send incomplete'
            },
            'unbalanced_portions': {
                'action': 'Replate if time allows',
                'time': 30,
                'do_not': 'Send visibly wrong'
            }
        }
    }
    
    # State-specific behavior
    STATE_RULES = {
        ServiceState.PREP: {
            'allow_technique_tweaks': True,
            'allow_mise_changes': True,
            'explanation_level': 'brief',
            'max_fix_time_seconds': 300
        },
        ServiceState.SERVICE: {
            'allow_technique_tweaks': False,
            'allow_mise_changes': False,
            'explanation_level': 'none',
            'max_fix_time_seconds': 60
        },
        ServiceState.IN_THE_WEEDS: {
            'allow_technique_tweaks': False,
            'allow_mise_changes': False,
            'explanation_level': 'none',
            'max_fix_time_seconds': 30
        },
        ServiceState.POST_SERVICE: {
            'allow_technique_tweaks': True,
            'allow_mise_changes': True,
            'explanation_level': 'full',
            'max_fix_time_seconds': None
        }
    }
    
    def __init__(self):
        self.metrics = ServiceMetrics()
        self.service_log: List[Dict[str, Any]] = []
    
    def fix(self,
           problem: str,
           context: ServiceContext,
           cuisine: str = 'contemporary') -> LineFix:
        """
        Main fix entry point - adapts to service state.
        """
        
        # Get state rules
        rules = self.STATE_RULES[context.state]
        
        # Get station-specific fix
        station_fixes = self.STATION_FIXES.get(context.station, {})
        fix_data = station_fixes.get(problem)
        
        if not fix_data:
            # Generic fix if station-specific not found
            fix_data = self._generic_fix(problem)
        
        # Determine priority
        priority = self._determine_priority(context, fix_data['time'])
        
        # Create fix
        fix = LineFix(
            action=fix_data['action'],
            time_seconds=fix_data['time'],
            priority=priority,
            do_not=fix_data.get('do_not')
        )
        
        # Filter by state constraints (skip if max_fix_time is None, e.g., POST_SERVICE)
        max_fix_time = rules['max_fix_time_seconds']
        if max_fix_time is not None and fix.time_seconds > max_fix_time:
            # Too slow for current state
            fix = self._emergency_alternative(problem, context)
        
        # Log for metrics
        self._log_fix(problem, context.station, fix)
        
        return fix
    
    def _determine_priority(self, context: ServiceContext, fix_time: int) -> Priority:
        """Determine fix priority"""
        
        if context.state == ServiceState.IN_THE_WEEDS:
            return Priority.CRITICAL
        
        if context.time_to_pickup_seconds:
            if context.time_to_pickup_seconds < fix_time:
                return Priority.CRITICAL
            elif context.time_to_pickup_seconds < fix_time * 2:
                return Priority.HIGH
        
        if context.covers_pending > 15:
            return Priority.HIGH
        
        return Priority.MODERATE
    
    def _generic_fix(self, problem: str) -> Dict[str, Any]:
        """Generic fix fallback"""
        
        generic_fixes = {
            'too_salty': {
                'action': 'Dilute with unsalted base or add acid',
                'time': 30,
                'do_not': 'Add water alone'
            },
            'bland': {
                'action': 'Salt and acid incrementally',
                'time': 15,
                'do_not': 'Over-season to compensate'
            },
            'default': {
                'action': 'Consult chef - not standard fix',
                'time': 60,
                'do_not': 'Guess'
            }
        }
        
        return generic_fixes.get(problem, generic_fixes['default'])
    
    def _emergency_alternative(self, problem: str, context: ServiceContext) -> LineFix:
        """Emergency fix when standard fix is too slow"""
        
        emergency_actions = {
            'overcooked': 'Plate lighter, push sauce/garnish',
            'broken_sauce': 'Sauce on side',
            'cold': 'Reheat protein only',
            'underseasoned': 'Salt immediately',
            'default': 'Comp and refire'
        }
        
        action = emergency_actions.get(problem, emergency_actions['default'])
        
        return LineFix(
            action=action,
            time_seconds=10,
            priority=Priority.CRITICAL,
            do_not='Send as-is'
        )
    
    def _log_fix(self, problem: str, station: Station, fix: LineFix):
        """Log fix for metrics"""
        
        self.metrics.total_fixes += 1
        
        # By station
        station_key = station.value
        self.metrics.fixes_by_station[station_key] = \
            self.metrics.fixes_by_station.get(station_key, 0) + 1
        
        # By failure
        self.metrics.fixes_by_failure[problem] = \
            self.metrics.fixes_by_failure.get(problem, 0) + 1
        
        # Log entry
        self.service_log.append({
            'timestamp': datetime.now().isoformat(),
            'problem': problem,
            'station': station.value,
            'fix_time': fix.time_seconds,
            'priority': fix.priority.value
        })
        
        # Update common failures
        self._update_common_failures()
    
    def _update_common_failures(self):
        """Update most common failures"""
        
        sorted_failures = sorted(
            self.metrics.fixes_by_failure.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        self.metrics.common_failures = [f[0] for f in sorted_failures[:5]]
    
    def print_fix(self, fix: LineFix, context: ServiceContext):
        """Print fix appropriate to service state"""
        
        if context.state == ServiceState.IN_THE_WEEDS:
            # ABSOLUTE MINIMUM
            print(f"\n→ {fix.action}")
            if fix.do_not:
                print(f"⚠ {fix.do_not}")
            print()
        
        elif context.state == ServiceState.SERVICE:
            # BRIEF
            print(f"\n{'='*50}")
            print(f"FIX: {fix.action}")
            print(f"TIME: {fix.time_seconds}s | {fix.priority.value.upper()}")
            if fix.do_not:
                print(f"DO NOT: {fix.do_not}")
            print(f"{'='*50}\n")
        
        else:
            # FULL (PREP or POST SERVICE)
            print(f"\n{'='*70}")
            print(f"FIX RECOMMENDATION".center(70))
            print(f"{'='*70}\n")
            print(f"Action: {fix.action}")
            print(f"Time: {fix.time_seconds} seconds")
            print(f"Priority: {fix.priority.value}")
            if fix.do_not:
                print(f"\n⚠ DO NOT: {fix.do_not}")
            print(f"\n{'='*70}\n")
    
    def get_metrics(self) -> ServiceMetrics:
        """Get service metrics"""
        
        # Calculate average fix time
        if self.service_log:
            total_time = sum(entry['fix_time'] for entry in self.service_log)
            self.metrics.average_fix_time_seconds = total_time / len(self.service_log)
        
        return self.metrics
    
    def print_metrics(self):
        """Print service metrics"""
        
        metrics = self.get_metrics()
        
        print(f"\n{'='*70}")
        print(f"SERVICE METRICS".center(70))
        print(f"{'='*70}\n")
        
        print(f"Total Fixes: {metrics.total_fixes}")
        print(f"Average Fix Time: {metrics.average_fix_time_seconds:.1f}s\n")
        
        if metrics.fixes_by_station:
            print("By Station:")
            for station, count in sorted(metrics.fixes_by_station.items(), 
                                        key=lambda x: x[1], reverse=True):
                print(f"  {station}: {count}")
            print()
        
        if metrics.common_failures:
            print("Top Failures:")
            for i, failure in enumerate(metrics.common_failures, 1):
                count = metrics.fixes_by_failure[failure]
                print(f"  {i}. {failure}: {count}x")
            print()
        
        print(f"{'='*70}\n")
    
    def training_mode(self) -> Dict[str, Any]:
        """Generate training recommendations from service data"""
        
        training = {
            'focus_areas': [],
            'station_needs': {},
            'skill_gaps': []
        }
        
        # Identify problem stations
        for station, count in self.metrics.fixes_by_station.items():
            if count > 3:
                training['station_needs'][station] = {
                    'total_issues': count,
                    'recommendation': f'Additional training needed for {station}'
                }
        
        # Identify skill gaps from common failures
        skill_map = {
            'overcooked': 'Heat control',
            'undercooked': 'Timing/temperature judgment',
            'broken_sauce': 'Emulsion technique',
            'underseasoned': 'Seasoning discipline',
            'burnt': 'Heat management'
        }
        
        for failure in self.metrics.common_failures:
            if failure in skill_map:
                training['skill_gaps'].append(skill_map[failure])
        
        # Focus areas
        if self.metrics.total_fixes > 10:
            training['focus_areas'].append('Consistency issues - mise en place review needed')
        
        return training


def demo_line_cook_mode():
    """Demonstrate line cook / restaurant mode"""
    
    print("\n" + "="*70)
    print("YES_CHEF LINE COOK / RESTAURANT MODE".center(70))
    print("="*70 + "\n")
    
    engine = LineCookEngine()
    
    # Scenario 1: PREP (before service)
    print("SCENARIO 1: PREP - Before Service")
    print("-" * 70)
    
    context1 = ServiceContext(
        state=ServiceState.PREP,
        covers_pending=0,
        station=Station.GRILL
    )
    
    fix1 = engine.fix('dry', context1)
    engine.print_fix(fix1, context1)
    
    # Scenario 2: SERVICE (during rush)
    print("\nSCENARIO 2: SERVICE - During Rush")
    print("-" * 70)
    
    context2 = ServiceContext(
        state=ServiceState.SERVICE,
        covers_pending=12,
        station=Station.SAUTE,
        time_to_pickup_seconds=45,
        ticket_number='T42'
    )
    
    fix2 = engine.fix('broken_sauce', context2)
    engine.print_fix(fix2, context2)
    
    # Scenario 3: IN THE WEEDS (emergency)
    print("\nSCENARIO 3: IN THE WEEDS - Emergency")
    print("-" * 70)
    
    context3 = ServiceContext(
        state=ServiceState.IN_THE_WEEDS,
        covers_pending=25,
        station=Station.GRILL,
        time_to_pickup_seconds=10
    )
    
    fix3 = engine.fix('overcooked', context3)
    engine.print_fix(fix3, context3)
    
    # Scenario 4: Multiple issues tracked
    print("\nSCENARIO 4: Service Tracking")
    print("-" * 70)
    
    # Simulate service
    problems = [
        ('broken_sauce', Station.SAUTE),
        ('overcooked', Station.GRILL),
        ('overcooked', Station.GRILL),
        ('overdressed', Station.GARDE_MANGER),
        ('broken_sauce', Station.SAUTE),
        ('soggy', Station.FRY)
    ]
    
    service_context = ServiceContext(
        state=ServiceState.SERVICE,
        covers_pending=8,
        station=Station.SAUTE
    )
    
    for problem, station in problems:
        service_context.station = station
        engine.fix(problem, service_context)
    
    engine.print_metrics()
    
    # Scenario 5: Training recommendations
    print("\nSCENARIO 5: POST-SERVICE Training")
    print("-" * 70)
    
    training = engine.training_mode()
    
    print("\nTraining Recommendations:")
    print("-" * 70)
    
    if training['focus_areas']:
        print("\nFocus Areas:")
        for area in training['focus_areas']:
            print(f"  • {area}")
    
    if training['station_needs']:
        print("\nStation Issues:")
        for station, data in training['station_needs'].items():
            print(f"  • {station}: {data['recommendation']}")
    
    if training['skill_gaps']:
        print("\nSkill Gaps:")
        for skill in training['skill_gaps']:
            print(f"  • {skill}")
    
    print("\n" + "="*70)
    print("KEY FEATURES".center(70))
    print("="*70 + "\n")
    print("✓ State-aware: PREP → SERVICE → IN THE WEEDS → POST")
    print("✓ Station-specific fixes")
    print("✓ Time-constrained decision making")
    print("✓ Emergency alternatives when too slow")
    print("✓ Service metrics tracking")
    print("✓ Automatic training recommendations")
    print("✓ Zero theory during rush")
    print("\nThis is LINE INTELLIGENCE, not dining room service.")


if __name__ == "__main__":
    demo_line_cook_mode()
