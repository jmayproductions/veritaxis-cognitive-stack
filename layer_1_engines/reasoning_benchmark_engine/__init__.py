"""
Reasoning Benchmark Engine — Layer 1
======================================
Procedural reasoning challenge generator with algorithmic answer verification.
Calibrates the stack's own reasoning accuracy across multiple task types.

Source: S:\\MaySkull\\utils\\reasoning-gym-main\\
Converted: 2026-03-17

Classes:
    ReasoningBenchmarkEngine  — Orchestrator
    ReasoningTask             — Base task class
    ArithmeticTask            — Arithmetic verification
    LogicTask                 — Propositional + constraint logic
    SequenceTask              — Number/pattern sequences
    SpatialTask               — Grid/graph reasoning
    BenchmarkResult           — Output dataclass
    ScoreBoard                — Aggregated stats tracker
"""

from __future__ import annotations

import hashlib
import logging
import math
import operator
import random
import re
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Tuple

log = logging.getLogger(__name__)


# ─── Data Structures ──────────────────────────────────────────────────

class TaskCategory(Enum):
    ARITHMETIC = "arithmetic"
    ALGEBRA = "algebra"
    LOGIC = "logic"
    SEQUENCE = "sequence"
    SPATIAL = "spatial"
    ALGORITHMIC = "algorithmic"


@dataclass
class Challenge:
    task_type: str
    category: TaskCategory
    question: str
    oracle_answer: str
    difficulty: int  # 1-10
    seed: int
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ScoreEntry:
    task_type: str
    score: float  # 0.0-1.0
    difficulty: int
    response_time: float


@dataclass
class BenchmarkResult:
    challenges_generated: int
    challenges_scored: int
    overall_accuracy: float
    by_category: Dict[str, Dict[str, float]]  # category → {mean, std, min, max, n}
    by_difficulty: Dict[int, float]  # difficulty → mean_score
    weakest_areas: List[str]
    strongest_areas: List[str]
    processing_time: float


# ─── Score Board ──────────────────────────────────────────────────────

class ScoreBoard:
    """Aggregated score tracking across task types and difficulties."""

    def __init__(self):
        self._entries: List[ScoreEntry] = []

    def record(self, entry: ScoreEntry) -> None:
        self._entries.append(entry)

    def stats_by_category(self) -> Dict[str, Dict[str, float]]:
        buckets: Dict[str, List[float]] = {}
        for e in self._entries:
            cat = e.task_type
            if cat not in buckets:
                buckets[cat] = []
            buckets[cat].append(e.score)

        result = {}
        for cat, scores in buckets.items():
            n = len(scores)
            mean = sum(scores) / n
            std = math.sqrt(sum((s - mean) ** 2 for s in scores) / max(n - 1, 1))
            result[cat] = {
                "n": n,
                "mean": round(mean, 4),
                "std": round(std, 4),
                "min": round(min(scores), 4),
                "max": round(max(scores), 4),
            }
        return result

    def stats_by_difficulty(self) -> Dict[int, float]:
        buckets: Dict[int, List[float]] = {}
        for e in self._entries:
            if e.difficulty not in buckets:
                buckets[e.difficulty] = []
            buckets[e.difficulty].append(e.score)
        return {d: round(sum(s) / len(s), 4) for d, s in sorted(buckets.items())}

    def overall_accuracy(self) -> float:
        if not self._entries:
            return 0.0
        return sum(e.score for e in self._entries) / len(self._entries)

    @property
    def count(self) -> int:
        return len(self._entries)


# ─── Abstract Task ────────────────────────────────────────────────────

class ReasoningTask(ABC):
    """Base class for all reasoning task generators."""

    category: TaskCategory
    name: str

    @abstractmethod
    def generate(self, seed: int, difficulty: int) -> Challenge:
        """Generate a challenge deterministically from seed + difficulty."""
        ...

    @abstractmethod
    def score_answer(self, answer: str, challenge: Challenge) -> float:
        """Score an answer 0.0-1.0 against the oracle answer."""
        ...

    def _rng(self, seed: int) -> random.Random:
        return random.Random(seed)


# ─── Arithmetic Tasks ─────────────────────────────────────────────────

class BasicArithmeticTask(ReasoningTask):
    category = TaskCategory.ARITHMETIC
    name = "basic_arithmetic"

    _OPS: List[Tuple[str, Callable]] = [
        ("+", operator.add),
        ("-", operator.sub),
        ("*", operator.mul),
    ]

    def generate(self, seed: int, difficulty: int) -> Challenge:
        rng = self._rng(seed)
        # Difficulty scales operand range and chain length
        max_val = 10 ** min(difficulty, 6)
        chain_len = min(difficulty, 5) + 1

        nums = [rng.randint(1, max_val) for _ in range(chain_len)]
        ops = [rng.choice(self._OPS) for _ in range(chain_len - 1)]

        expr_parts = [str(nums[0])]
        result = nums[0]
        for i, (sym, fn) in enumerate(ops):
            expr_parts.append(sym)
            expr_parts.append(str(nums[i + 1]))
            result = fn(result, nums[i + 1])

        expr = " ".join(expr_parts)
        return Challenge(
            task_type=self.name,
            category=self.category,
            question=f"What is {expr}?",
            oracle_answer=str(result),
            difficulty=difficulty,
            seed=seed,
            metadata={"expression": expr, "chain_length": chain_len},
        )

    def score_answer(self, answer: str, challenge: Challenge) -> float:
        try:
            return 1.0 if str(int(answer.strip())) == challenge.oracle_answer else 0.0
        except (ValueError, TypeError):
            return 0.0


class PrimeFactorizationTask(ReasoningTask):
    category = TaskCategory.ARITHMETIC
    name = "prime_factorization"

    def generate(self, seed: int, difficulty: int) -> Challenge:
        rng = self._rng(seed)
        max_val = 10 ** min(difficulty + 1, 7)
        n = rng.randint(4, max_val)
        factors = self._factorize(n)
        answer = " * ".join(str(f) for f in factors)
        return Challenge(
            task_type=self.name,
            category=self.category,
            question=f"What is the prime factorization of {n}?",
            oracle_answer=answer,
            difficulty=difficulty,
            seed=seed,
            metadata={"number": n},
        )

    def score_answer(self, answer: str, challenge: Challenge) -> float:
        try:
            given = sorted(int(x.strip()) for x in re.split(r'[*×x,\s]+', answer) if x.strip())
            expected = sorted(int(x.strip()) for x in challenge.oracle_answer.split("*") if x.strip())
            return 1.0 if given == expected else 0.0
        except (ValueError, TypeError):
            return 0.0

    @staticmethod
    def _factorize(n: int) -> List[int]:
        factors = []
        d = 2
        while d * d <= n:
            while n % d == 0:
                factors.append(d)
                n //= d
            d += 1
        if n > 1:
            factors.append(n)
        return factors


# ─── Logic Tasks ──────────────────────────────────────────────────────

class PropositionalLogicTask(ReasoningTask):
    category = TaskCategory.LOGIC
    name = "propositional_logic"

    def generate(self, seed: int, difficulty: int) -> Challenge:
        rng = self._rng(seed)
        n_vars = min(difficulty + 1, 5)
        var_names = list("PQRST"[:n_vars])
        assignments = {v: rng.choice([True, False]) for v in var_names}

        # Build expression with difficulty-scaled complexity
        expr, result = self._build_expression(rng, var_names, assignments, depth=min(difficulty, 4))

        given = ", ".join(f"{v}={'T' if b else 'F'}" for v, b in assignments.items())
        return Challenge(
            task_type=self.name,
            category=self.category,
            question=f"Given {given}, evaluate: {expr}",
            oracle_answer="TRUE" if result else "FALSE",
            difficulty=difficulty,
            seed=seed,
            metadata={"variables": assignments, "expression": expr},
        )

    def score_answer(self, answer: str, challenge: Challenge) -> float:
        normalized = answer.strip().upper()
        if normalized in ("TRUE", "T", "1", "YES"):
            normalized = "TRUE"
        elif normalized in ("FALSE", "F", "0", "NO"):
            normalized = "FALSE"
        return 1.0 if normalized == challenge.oracle_answer else 0.0

    def _build_expression(self, rng: random.Random, vars: List[str],
                          assignments: Dict[str, bool], depth: int) -> Tuple[str, bool]:
        if depth <= 0:
            v = rng.choice(vars)
            return v, assignments[v]

        op = rng.choice(["AND", "OR", "NOT", "IMPLIES"])

        if op == "NOT":
            sub_expr, sub_val = self._build_expression(rng, vars, assignments, depth - 1)
            return f"NOT({sub_expr})", not sub_val

        left_expr, left_val = self._build_expression(rng, vars, assignments, depth - 1)
        right_expr, right_val = self._build_expression(rng, vars, assignments, depth - 1)

        if op == "AND":
            return f"({left_expr} AND {right_expr})", left_val and right_val
        elif op == "OR":
            return f"({left_expr} OR {right_expr})", left_val or right_val
        else:  # IMPLIES
            return f"({left_expr} → {right_expr})", (not left_val) or right_val


class SyllogismTask(ReasoningTask):
    category = TaskCategory.LOGIC
    name = "syllogism"

    _TEMPLATES = [
        # (premise1, premise2, conclusion, valid)
        ("All {A} are {B}", "All {B} are {C}", "All {A} are {C}", True),
        ("All {A} are {B}", "No {B} are {C}", "No {A} are {C}", True),
        ("Some {A} are {B}", "All {B} are {C}", "Some {A} are {C}", True),
        ("All {A} are {B}", "Some {B} are {C}", "All {A} are {C}", False),
        ("Some {A} are {B}", "Some {B} are {C}", "Some {A} are {C}", False),
        ("No {A} are {B}", "All {B} are {C}", "No {A} are {C}", False),
    ]

    _TERMS = [
        ("mammals", "warm-blooded animals", "vertebrates"),
        ("philosophers", "thinkers", "humans"),
        ("roses", "flowers", "plants"),
        ("dogs", "pets", "animals"),
        ("scientists", "researchers", "professionals"),
    ]

    def generate(self, seed: int, difficulty: int) -> Challenge:
        rng = self._rng(seed)
        template = rng.choice(self._TEMPLATES)
        terms = rng.choice(self._TERMS)
        p1, p2, conc, valid = template
        a, b, c = terms
        p1 = p1.format(A=a, B=b, C=c)
        p2 = p2.format(A=a, B=b, C=c)
        conc = conc.format(A=a, B=b, C=c)

        return Challenge(
            task_type=self.name,
            category=self.category,
            question=f"Premise 1: {p1}\nPremise 2: {p2}\nConclusion: {conc}\nIs this syllogism VALID or INVALID?",
            oracle_answer="VALID" if valid else "INVALID",
            difficulty=difficulty,
            seed=seed,
        )

    def score_answer(self, answer: str, challenge: Challenge) -> float:
        normalized = answer.strip().upper()
        if "VALID" in normalized and "INVALID" not in normalized:
            normalized = "VALID"
        elif "INVALID" in normalized:
            normalized = "INVALID"
        return 1.0 if normalized == challenge.oracle_answer else 0.0


# ─── Sequence Tasks ───────────────────────────────────────────────────

class NumberSequenceTask(ReasoningTask):
    category = TaskCategory.SEQUENCE
    name = "number_sequence"

    def generate(self, seed: int, difficulty: int) -> Challenge:
        rng = self._rng(seed)
        seq_type = rng.choice(["arithmetic", "geometric", "fibonacci_like", "power"])
        length = min(difficulty + 3, 8)

        if seq_type == "arithmetic":
            start = rng.randint(1, 20)
            diff = rng.randint(1, difficulty * 3 + 1)
            seq = [start + i * diff for i in range(length + 1)]
        elif seq_type == "geometric":
            start = rng.randint(1, 5)
            ratio = rng.randint(2, min(difficulty + 1, 5))
            seq = [start * (ratio ** i) for i in range(length + 1)]
        elif seq_type == "fibonacci_like":
            a, b = rng.randint(1, 5), rng.randint(1, 5)
            seq = [a, b]
            for _ in range(length - 1):
                seq.append(seq[-1] + seq[-2])
        else:  # power
            base = rng.randint(2, min(difficulty + 1, 6))
            seq = [base ** i for i in range(1, length + 2)]

        shown = seq[:-1]
        answer = seq[-1]

        return Challenge(
            task_type=self.name,
            category=self.category,
            question=f"What is the next number in the sequence: {', '.join(str(x) for x in shown)}, ?",
            oracle_answer=str(answer),
            difficulty=difficulty,
            seed=seed,
            metadata={"sequence_type": seq_type},
        )

    def score_answer(self, answer: str, challenge: Challenge) -> float:
        try:
            return 1.0 if str(int(answer.strip())) == challenge.oracle_answer else 0.0
        except (ValueError, TypeError):
            return 0.0


# ─── Spatial / Grid Tasks ─────────────────────────────────────────────

class MazeTask(ReasoningTask):
    category = TaskCategory.SPATIAL
    name = "maze_navigation"

    def generate(self, seed: int, difficulty: int) -> Challenge:
        rng = self._rng(seed)
        size = min(difficulty + 2, 8)
        grid, path = self._generate_maze(rng, size)

        grid_str = "\n".join("".join(row) for row in grid)
        answer = " → ".join(f"({r},{c})" for r, c in path)

        return Challenge(
            task_type=self.name,
            category=self.category,
            question=f"Find the shortest path from S to E in this {size}x{size} grid:\n{grid_str}\nS=start, E=end, #=wall, .=open",
            oracle_answer=answer,
            difficulty=difficulty,
            seed=seed,
            metadata={"grid_size": size, "path_length": len(path)},
        )

    def score_answer(self, answer: str, challenge: Challenge) -> float:
        # Extract coordinates from answer
        coords = re.findall(r'\((\d+)\s*,\s*(\d+)\)', answer)
        expected = re.findall(r'\((\d+)\s*,\s*(\d+)\)', challenge.oracle_answer)
        if not coords or not expected:
            return 0.0
        # Score by path length ratio (correct if same length or shorter valid path)
        if len(coords) <= len(expected) and coords[0] == expected[0] and coords[-1] == expected[-1]:
            return 1.0
        return max(0.0, 1.0 - abs(len(coords) - len(expected)) / max(len(expected), 1))

    def _generate_maze(self, rng: random.Random, size: int) -> Tuple[List[List[str]], List[Tuple[int, int]]]:
        grid = [["." for _ in range(size)] for _ in range(size)]
        # Place walls randomly (30% density)
        for r in range(size):
            for c in range(size):
                if rng.random() < 0.3:
                    grid[r][c] = "#"

        grid[0][0] = "S"
        grid[size - 1][size - 1] = "E"

        # BFS to find path
        from collections import deque
        queue = deque([(0, 0, [(0, 0)])])
        visited = {(0, 0)}
        while queue:
            r, c, path = queue.popleft()
            if r == size - 1 and c == size - 1:
                return grid, path
            for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < size and 0 <= nc < size and (nr, nc) not in visited and grid[nr][nc] != "#":
                    visited.add((nr, nc))
                    queue.append((nr, nc, path + [(nr, nc)]))

        # No path found — clear a corridor
        for i in range(size):
            grid[i][i] = "." if (i > 0 and i < size - 1) else grid[i][i]
        grid[0][0] = "S"
        grid[size - 1][size - 1] = "E"
        path = [(i, i) for i in range(size)]
        return grid, path


# ─── Algorithmic Tasks ────────────────────────────────────────────────

class StringManipulationTask(ReasoningTask):
    category = TaskCategory.ALGORITHMIC
    name = "string_manipulation"

    _OPERATIONS = [
        ("reverse", lambda s: s[::-1]),
        ("sort_chars", lambda s: "".join(sorted(s))),
        ("remove_vowels", lambda s: re.sub(r'[aeiouAEIOU]', '', s)),
        ("capitalize_alternate", lambda s: "".join(
            c.upper() if i % 2 == 0 else c.lower() for i, c in enumerate(s))),
    ]

    def generate(self, seed: int, difficulty: int) -> Challenge:
        rng = self._rng(seed)
        word_len = min(difficulty * 2 + 3, 20)
        word = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(word_len))
        op_name, op_fn = rng.choice(self._OPERATIONS)
        answer = op_fn(word)

        return Challenge(
            task_type=self.name,
            category=self.category,
            question=f"Apply '{op_name}' to the string: \"{word}\"",
            oracle_answer=answer,
            difficulty=difficulty,
            seed=seed,
            metadata={"operation": op_name},
        )

    def score_answer(self, answer: str, challenge: Challenge) -> float:
        return 1.0 if answer.strip() == challenge.oracle_answer else 0.0


# ─── Task Registry ───────────────────────────────────────────────────

TASK_REGISTRY: Dict[str, ReasoningTask] = {}


def _register_tasks():
    for cls in [
        BasicArithmeticTask,
        PrimeFactorizationTask,
        PropositionalLogicTask,
        SyllogismTask,
        NumberSequenceTask,
        MazeTask,
        StringManipulationTask,
    ]:
        instance = cls()
        TASK_REGISTRY[instance.name] = instance


_register_tasks()


# ─── Engine ───────────────────────────────────────────────────────────

class ReasoningBenchmarkEngine:
    """
    Generate calibrated reasoning challenges and verify answers.
    Used for self-assessment of the stack's reasoning capability.
    """

    def __init__(self):
        self.scoreboard = ScoreBoard()

    @staticmethod
    def available_tasks() -> List[str]:
        return list(TASK_REGISTRY.keys())

    @staticmethod
    def available_categories() -> List[str]:
        return list({t.category.value for t in TASK_REGISTRY.values()})

    def generate(self, task_type: str, seed: int = 42, difficulty: int = 5,
                 count: int = 1) -> List[Challenge]:
        """Generate deterministic challenges."""
        if task_type not in TASK_REGISTRY:
            raise ValueError(f"Unknown task type: {task_type}. Available: {list(TASK_REGISTRY.keys())}")

        task = TASK_REGISTRY[task_type]
        challenges = []
        for i in range(count):
            # Derive unique seed per item
            item_seed = int(hashlib.md5(f"{seed}:{i}".encode()).hexdigest()[:8], 16)
            challenges.append(task.generate(item_seed, difficulty))
        return challenges

    def score(self, answer: str, challenge: Challenge) -> float:
        """Score answer against challenge, record to scoreboard."""
        if challenge.task_type not in TASK_REGISTRY:
            return 0.0
        task = TASK_REGISTRY[challenge.task_type]
        s = task.score_answer(answer, challenge)
        self.scoreboard.record(ScoreEntry(
            task_type=challenge.task_type,
            score=s,
            difficulty=challenge.difficulty,
            response_time=0.0,
        ))
        return s

    def benchmark(self, task_types: Optional[List[str]] = None, difficulty: int = 5,
                  count_per_task: int = 10, answer_fn: Optional[Callable[[str], str]] = None) -> BenchmarkResult:
        """
        Run a full benchmark across task types.
        answer_fn: callable that takes a question string and returns an answer string.
        If None, only generates challenges (no scoring).
        """
        start = time.time()
        types = task_types or list(TASK_REGISTRY.keys())
        total_generated = 0
        total_scored = 0

        for tt in types:
            challenges = self.generate(tt, seed=42, difficulty=difficulty, count=count_per_task)
            total_generated += len(challenges)
            if answer_fn:
                for ch in challenges:
                    ans = answer_fn(ch.question)
                    self.score(ans, ch)
                    total_scored += 1

        by_cat = self.scoreboard.stats_by_category()
        by_diff = self.scoreboard.stats_by_difficulty()

        # Identify weakest/strongest
        sorted_cats = sorted(by_cat.items(), key=lambda x: x[1]["mean"])
        weakest = [c for c, _ in sorted_cats[:3]]
        strongest = [c for c, _ in sorted_cats[-3:]]

        return BenchmarkResult(
            challenges_generated=total_generated,
            challenges_scored=total_scored,
            overall_accuracy=self.scoreboard.overall_accuracy(),
            by_category=by_cat,
            by_difficulty=by_diff,
            weakest_areas=weakest,
            strongest_areas=strongest,
            processing_time=time.time() - start,
        )
