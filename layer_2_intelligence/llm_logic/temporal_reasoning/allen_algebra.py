"""
Allen's Interval Algebra
=========================

Allen's 13 temporal relations for interval reasoning.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta


class AllenRelation(Enum):
    """
    Allen's 13 basic relations between intervals
    
    Notation: X {relation} Y
    """
    BEFORE = "before"  # X < Y (XXX   YYY)
    AFTER = "after"  # X > Y (YYY   XXX)
    MEETS = "meets"  # X m Y (XXXYYY)
    MET_BY = "met_by"  # X mi Y (YYYXXX)
    OVERLAPS = "overlaps"  # X o Y (XXX)
                             #      (YYY)
    OVERLAPPED_BY = "overlapped_by"  # X oi Y
    STARTS = "starts"  # X s Y (XXX)
                       #       (YYYYY)
    STARTED_BY = "started_by"  # X si Y
    DURING = "during"  # X d Y ( XXX )
                       #       (YYYYY)
    CONTAINS = "contains"  # X di Y
    FINISHES = "finishes"  # X f Y (  XXX)
                           #       (YYYYY)
    FINISHED_BY = "finished_by"  # X fi Y
    EQUALS = "equals"  # X = Y (XXXXX)
                       #       (YYYYY)


@dataclass
class IntervalRelation:
    """Relation between two intervals"""
    interval1: str  # Interval ID
    interval2: str  # Interval ID
    relation: AllenRelation
    
    # Confidence
    confidence: float = 1.0
    
    # Source
    source: str = "inferred"
    
    def __str__(self) -> str:
        return f"{self.interval1} {self.relation.value} {self.interval2}"


class TemporalNetwork:
    """
    Temporal constraint network
    
    Maintains Allen relations between intervals
    """
    
    def __init__(self):
        # Intervals (event IDs)
        self.intervals: Set[str] = set()
        
        # Relations: (i, j) -> set of possible relations
        self.relations: Dict[Tuple[str, str], Set[AllenRelation]] = {}
    
    def add_interval(self, interval_id: str):
        """Add interval to network"""
        self.intervals.add(interval_id)
        
        # Initialize with universal relation
        for other in self.intervals:
            if other != interval_id:
                if (interval_id, other) not in self.relations:
                    # All 13 relations possible initially
                    self.relations[(interval_id, other)] = set(AllenRelation)
                
                if (other, interval_id) not in self.relations:
                    self.relations[(other, interval_id)] = set(AllenRelation)
    
    def add_constraint(
        self,
        interval1: str,
        interval2: str,
        relation: AllenRelation
    ):
        """Add constraint (restrict possible relations)"""
        if interval1 not in self.intervals:
            self.add_interval(interval1)
        if interval2 not in self.intervals:
            self.add_interval(interval2)
        
        # Restrict to single relation
        self.relations[(interval1, interval2)] = {relation}
        
        # Add inverse relation
        inverse = self._get_inverse(relation)
        self.relations[(interval2, interval1)] = {inverse}
    
    def _get_inverse(self, relation: AllenRelation) -> AllenRelation:
        """Get inverse of Allen relation"""
        inverses = {
            AllenRelation.BEFORE: AllenRelation.AFTER,
            AllenRelation.AFTER: AllenRelation.BEFORE,
            AllenRelation.MEETS: AllenRelation.MET_BY,
            AllenRelation.MET_BY: AllenRelation.MEETS,
            AllenRelation.OVERLAPS: AllenRelation.OVERLAPPED_BY,
            AllenRelation.OVERLAPPED_BY: AllenRelation.OVERLAPS,
            AllenRelation.STARTS: AllenRelation.STARTED_BY,
            AllenRelation.STARTED_BY: AllenRelation.STARTS,
            AllenRelation.DURING: AllenRelation.CONTAINS,
            AllenRelation.CONTAINS: AllenRelation.DURING,
            AllenRelation.FINISHES: AllenRelation.FINISHED_BY,
            AllenRelation.FINISHED_BY: AllenRelation.FINISHES,
            AllenRelation.EQUALS: AllenRelation.EQUALS
        }
        return inverses.get(relation, relation)
    
    def get_relation(
        self,
        interval1: str,
        interval2: str
    ) -> Set[AllenRelation]:
        """Get possible relations between intervals"""
        return self.relations.get((interval1, interval2), set(AllenRelation))
    
    def compose_relations(
        self,
        rel1: AllenRelation,
        rel2: AllenRelation
    ) -> Set[AllenRelation]:
        """
        Compose two Allen relations
        
        If X {rel1} Y and Y {rel2} Z, what can we infer about X and Z?
        """
        # Composition table (simplified subset)
        # Full table has 13x13=169 entries
        
        compositions = {
            (AllenRelation.BEFORE, AllenRelation.BEFORE): {AllenRelation.BEFORE},
            (AllenRelation.BEFORE, AllenRelation.MEETS): {AllenRelation.BEFORE},
            (AllenRelation.BEFORE, AllenRelation.OVERLAPS): {AllenRelation.BEFORE},
            (AllenRelation.MEETS, AllenRelation.BEFORE): {AllenRelation.BEFORE},
            (AllenRelation.MEETS, AllenRelation.MEETS): {AllenRelation.MEETS},
            (AllenRelation.AFTER, AllenRelation.AFTER): {AllenRelation.AFTER},
            (AllenRelation.EQUALS, AllenRelation.EQUALS): {AllenRelation.EQUALS},
        }
        
        # Default: return all possible relations
        return compositions.get((rel1, rel2), set(AllenRelation))


class PathConsistency:
    """Path consistency algorithm for temporal networks"""
    
    def __init__(self, network: TemporalNetwork):
        self.network = network
    
    def enforce(self) -> bool:
        """
        Enforce path consistency
        
        Returns True if network is consistent, False if inconsistent
        """
        changed = True
        iterations = 0
        max_iterations = 100
        
        while changed and iterations < max_iterations:
            changed = False
            iterations += 1
            
            # For each triple of intervals (i, j, k)
            intervals = list(self.network.intervals)
            
            for i in intervals:
                for j in intervals:
                    if i == j:
                        continue
                    
                    for k in intervals:
                        if k == i or k == j:
                            continue
                        
                        # Current relations
                        r_ij = self.network.get_relation(i, j)
                        r_ik = self.network.get_relation(i, k)
                        r_kj = self.network.get_relation(k, j)
                        
                        # Compose r_ik and r_kj
                        composed = set()
                        for rel_ik in r_ik:
                            for rel_kj in r_kj:
                                composed.update(
                                    self.network.compose_relations(rel_ik, rel_kj)
                                )
                        
                        # Intersect with r_ij
                        new_r_ij = r_ij & composed
                        
                        # Check if empty (inconsistent)
                        if not new_r_ij:
                            return False
                        
                        # Update if changed
                        if new_r_ij != r_ij:
                            self.network.relations[(i, j)] = new_r_ij
                            changed = True
        
        return True


class ConsistencyChecker:
    """Check temporal network consistency"""
    
    def __init__(self):
        self.violations: List[Dict[str, Any]] = []
    
    def check_network(
        self,
        network: TemporalNetwork
    ) -> Dict[str, Any]:
        """
        Check if temporal network is consistent
        
        Returns consistency report
        """
        # Use path consistency
        pc = PathConsistency(network)
        is_consistent = pc.enforce()
        
        # Count constraints
        total_constraints = len(network.relations)
        
        # Find tight constraints (single relation)
        tight_constraints = sum(
            1 for rels in network.relations.values()
            if len(rels) == 1
        )
        
        # Find ambiguous constraints (multiple relations)
        ambiguous_constraints = sum(
            1 for rels in network.relations.values()
            if len(rels) > 1
        )
        
        return {
            'is_consistent': is_consistent,
            'total_intervals': len(network.intervals),
            'total_constraints': total_constraints,
            'tight_constraints': tight_constraints,
            'ambiguous_constraints': ambiguous_constraints,
            'violations': self.violations
        }
    
    def check_timestamps(
        self,
        intervals: Dict[str, Tuple[datetime, datetime]],
        relations: List[IntervalRelation]
    ) -> Dict[str, Any]:
        """
        Check if timestamp assignments satisfy relations
        
        Args:
            intervals: {interval_id: (start, end)}
            relations: List of interval relations
        
        Returns:
            Consistency report
        """
        violations = []
        
        for relation in relations:
            i1 = relation.interval1
            i2 = relation.interval2
            
            if i1 not in intervals or i2 not in intervals:
                continue
            
            start1, end1 = intervals[i1]
            start2, end2 = intervals[i2]
            
            # Check if timestamps satisfy relation
            satisfied = self._check_relation(
                start1, end1, start2, end2, relation.relation
            )
            
            if not satisfied:
                violations.append({
                    'interval1': i1,
                    'interval2': i2,
                    'expected_relation': relation.relation.value,
                    'timestamps': {
                        i1: (start1.isoformat(), end1.isoformat()),
                        i2: (start2.isoformat(), end2.isoformat())
                    }
                })
        
        return {
            'is_consistent': len(violations) == 0,
            'num_relations': len(relations),
            'num_violations': len(violations),
            'violations': violations
        }
    
    def _check_relation(
        self,
        start1: datetime,
        end1: datetime,
        start2: datetime,
        end2: datetime,
        relation: AllenRelation
    ) -> bool:
        """Check if timestamps satisfy Allen relation"""
        if relation == AllenRelation.BEFORE:
            return end1 < start2
        elif relation == AllenRelation.AFTER:
            return start1 > end2
        elif relation == AllenRelation.MEETS:
            return end1 == start2
        elif relation == AllenRelation.MET_BY:
            return start1 == end2
        elif relation == AllenRelation.OVERLAPS:
            return start1 < start2 < end1 < end2
        elif relation == AllenRelation.OVERLAPPED_BY:
            return start2 < start1 < end2 < end1
        elif relation == AllenRelation.STARTS:
            return start1 == start2 and end1 < end2
        elif relation == AllenRelation.STARTED_BY:
            return start1 == start2 and end1 > end2
        elif relation == AllenRelation.DURING:
            return start1 > start2 and end1 < end2
        elif relation == AllenRelation.CONTAINS:
            return start1 < start2 and end1 > end2
        elif relation == AllenRelation.FINISHES:
            return start1 > start2 and end1 == end2
        elif relation == AllenRelation.FINISHED_BY:
            return start1 < start2 and end1 == end2
        elif relation == AllenRelation.EQUALS:
            return start1 == start2 and end1 == end2
        
        return False


class AllenAlgebra:
    """
    Allen's Interval Algebra
    
    Reasoning about temporal intervals using 13 basic relations
    """
    
    def __init__(self):
        self.network = TemporalNetwork()
        self.consistency_checker = ConsistencyChecker()
        
        # Statistics
        self.stats = {
            'total_intervals': 0,
            'total_relations': 0,
            'consistency_checks': 0,
            'is_consistent': True
        }
    
    def add_interval(self, interval_id: str):
        """Add interval to algebra"""
        self.network.add_interval(interval_id)
        self.stats['total_intervals'] = len(self.network.intervals)
    
    def add_relation(
        self,
        interval1: str,
        interval2: str,
        relation: AllenRelation
    ):
        """Add temporal relation"""
        self.network.add_constraint(interval1, interval2, relation)
        self.stats['total_relations'] += 1
    
    def infer_relation(
        self,
        interval1: str,
        interval2: str
    ) -> Set[AllenRelation]:
        """Get inferred relations between intervals"""
        return self.network.get_relation(interval1, interval2)
    
    def check_consistency(self) -> Dict[str, Any]:
        """Check if algebra is consistent"""
        result = self.consistency_checker.check_network(self.network)
        
        self.stats['consistency_checks'] += 1
        self.stats['is_consistent'] = result['is_consistent']
        
        return result
    
    def propagate_constraints(self) -> bool:
        """
        Propagate constraints to infer new relations
        
        Returns True if consistent, False if inconsistent
        """
        pc = PathConsistency(self.network)
        is_consistent = pc.enforce()
        
        self.stats['is_consistent'] = is_consistent
        
        return is_consistent
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get algebra statistics"""
        return self.stats.copy()
