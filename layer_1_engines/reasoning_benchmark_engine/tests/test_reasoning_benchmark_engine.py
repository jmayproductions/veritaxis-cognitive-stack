"""Tests for the Reasoning Benchmark Engine."""

import pytest
from layer_1_engines.reasoning_benchmark_engine import (
    TaskCategory,
    Challenge,
    ScoreEntry,
    BenchmarkResult,
    ScoreBoard,
    ReasoningTask,
    BasicArithmeticTask,
    PrimeFactorizationTask,
    PropositionalLogicTask,
    SyllogismTask,
    NumberSequenceTask,
    MazeTask,
    StringManipulationTask,
    TASK_REGISTRY,
    ReasoningBenchmarkEngine,
)


# ── ScoreBoard ────────────────────────────────────────────────────────────────

class TestScoreBoard:
    def test_empty_accuracy(self):
        sb = ScoreBoard()
        assert sb.overall_accuracy() == 0.0

    def test_record_and_count(self):
        sb = ScoreBoard()
        sb.record(ScoreEntry(task_type="arithmetic", score=1.0, difficulty=3, response_time=0.1))
        sb.record(ScoreEntry(task_type="arithmetic", score=0.0, difficulty=3, response_time=0.2))
        assert sb.count == 2

    def test_overall_accuracy(self):
        sb = ScoreBoard()
        sb.record(ScoreEntry("a", 1.0, 1, 0.0))
        sb.record(ScoreEntry("a", 0.0, 1, 0.0))
        assert sb.overall_accuracy() == pytest.approx(0.5)

    def test_stats_by_category(self):
        sb = ScoreBoard()
        sb.record(ScoreEntry("arithmetic", 0.8, 3, 0.0))
        sb.record(ScoreEntry("arithmetic", 1.0, 3, 0.0))
        sb.record(ScoreEntry("logic", 0.5, 5, 0.0))
        stats = sb.stats_by_category()
        assert "arithmetic" in stats
        assert "logic" in stats
        assert stats["arithmetic"]["n"] == 2
        assert stats["arithmetic"]["mean"] == pytest.approx(0.9)

    def test_stats_by_difficulty(self):
        sb = ScoreBoard()
        sb.record(ScoreEntry("a", 1.0, 3, 0.0))
        sb.record(ScoreEntry("a", 0.5, 5, 0.0))
        by_diff = sb.stats_by_difficulty()
        assert 3 in by_diff
        assert 5 in by_diff
        assert by_diff[3] == pytest.approx(1.0)

    def test_stats_min_max(self):
        sb = ScoreBoard()
        for score in [0.2, 0.5, 0.9]:
            sb.record(ScoreEntry("t", score, 1, 0.0))
        stats = sb.stats_by_category()
        assert stats["t"]["min"] == pytest.approx(0.2, abs=0.01)
        assert stats["t"]["max"] == pytest.approx(0.9, abs=0.01)


# ── BasicArithmeticTask ───────────────────────────────────────────────────────

class TestBasicArithmeticTask:
    def test_generate_returns_challenge(self):
        task = BasicArithmeticTask()
        ch = task.generate(seed=42, difficulty=3)
        assert isinstance(ch, Challenge)
        assert ch.task_type == "basic_arithmetic"
        assert ch.category == TaskCategory.ARITHMETIC

    def test_deterministic(self):
        task = BasicArithmeticTask()
        ch1 = task.generate(seed=42, difficulty=3)
        ch2 = task.generate(seed=42, difficulty=3)
        assert ch1.question == ch2.question
        assert ch1.oracle_answer == ch2.oracle_answer

    def test_different_seeds(self):
        task = BasicArithmeticTask()
        ch1 = task.generate(seed=1, difficulty=3)
        ch2 = task.generate(seed=2, difficulty=3)
        # Should (very likely) produce different questions
        assert ch1.question != ch2.question or ch1.oracle_answer != ch2.oracle_answer

    def test_score_correct_answer(self):
        task = BasicArithmeticTask()
        ch = task.generate(seed=42, difficulty=1)
        score = task.score_answer(ch.oracle_answer, ch)
        assert score == 1.0

    def test_score_wrong_answer(self):
        task = BasicArithmeticTask()
        ch = task.generate(seed=42, difficulty=1)
        score = task.score_answer("999999", ch)
        assert score == 0.0 or ch.oracle_answer == "999999"  # edge case: correct by chance

    def test_score_non_numeric(self):
        task = BasicArithmeticTask()
        ch = task.generate(seed=42, difficulty=1)
        score = task.score_answer("not a number", ch)
        assert score == 0.0

    def test_difficulty_scaling(self):
        task = BasicArithmeticTask()
        ch_easy = task.generate(seed=42, difficulty=1)
        ch_hard = task.generate(seed=42, difficulty=8)
        # Harder should have longer expressions
        assert len(ch_hard.question) >= len(ch_easy.question)


# ── PrimeFactorizationTask ────────────────────────────────────────────────────

class TestPrimeFactorizationTask:
    def test_generate(self):
        task = PrimeFactorizationTask()
        ch = task.generate(seed=42, difficulty=3)
        assert ch.category == TaskCategory.ARITHMETIC
        assert "*" in ch.oracle_answer or ch.oracle_answer.isdigit()

    def test_correct_answer(self):
        task = PrimeFactorizationTask()
        ch = task.generate(seed=42, difficulty=2)
        score = task.score_answer(ch.oracle_answer, ch)
        assert score == 1.0

    def test_factorize(self):
        factors = PrimeFactorizationTask._factorize(12)
        assert sorted(factors) == [2, 2, 3]

    def test_factorize_prime(self):
        factors = PrimeFactorizationTask._factorize(7)
        assert factors == [7]

    def test_score_reordered_factors(self):
        task = PrimeFactorizationTask()
        ch = task.generate(seed=1, difficulty=2)
        # Parse and reorder oracle factors
        parts = ch.oracle_answer.split("*")
        reordered = " * ".join(p.strip() for p in reversed(parts))
        score = task.score_answer(reordered, ch)
        assert score == 1.0


# ── PropositionalLogicTask ────────────────────────────────────────────────────

class TestPropositionalLogicTask:
    def test_generate(self):
        task = PropositionalLogicTask()
        ch = task.generate(seed=42, difficulty=2)
        assert ch.category == TaskCategory.LOGIC
        assert ch.oracle_answer in ("TRUE", "FALSE")

    def test_deterministic(self):
        task = PropositionalLogicTask()
        ch1 = task.generate(seed=77, difficulty=2)
        ch2 = task.generate(seed=77, difficulty=2)
        assert ch1.oracle_answer == ch2.oracle_answer

    def test_score_correct(self):
        task = PropositionalLogicTask()
        ch = task.generate(seed=42, difficulty=2)
        score = task.score_answer(ch.oracle_answer, ch)
        assert score == 1.0

    def test_score_wrong(self):
        task = PropositionalLogicTask()
        ch = task.generate(seed=42, difficulty=2)
        wrong = "FALSE" if ch.oracle_answer == "TRUE" else "TRUE"
        score = task.score_answer(wrong, ch)
        assert score == 0.0

    def test_score_aliases(self):
        task = PropositionalLogicTask()
        ch = task.generate(seed=42, difficulty=1)
        if ch.oracle_answer == "TRUE":
            assert task.score_answer("T", ch) == 1.0
            assert task.score_answer("1", ch) == 1.0
            assert task.score_answer("yes", ch) == 1.0


# ── SyllogismTask ─────────────────────────────────────────────────────────────

class TestSyllogismTask:
    def test_generate(self):
        task = SyllogismTask()
        ch = task.generate(seed=42, difficulty=3)
        assert ch.category == TaskCategory.LOGIC
        assert ch.oracle_answer in ("VALID", "INVALID")

    def test_score_correct(self):
        task = SyllogismTask()
        ch = task.generate(seed=42, difficulty=3)
        score = task.score_answer(ch.oracle_answer, ch)
        assert score == 1.0

    def test_score_wrong(self):
        task = SyllogismTask()
        ch = task.generate(seed=42, difficulty=3)
        wrong = "INVALID" if ch.oracle_answer == "VALID" else "VALID"
        score = task.score_answer(wrong, ch)
        assert score == 0.0

    def test_question_has_premises(self):
        task = SyllogismTask()
        ch = task.generate(seed=1, difficulty=2)
        assert "Premise 1" in ch.question
        assert "Premise 2" in ch.question
        assert "Conclusion" in ch.question


# ── NumberSequenceTask ────────────────────────────────────────────────────────

class TestNumberSequenceTask:
    def test_generate(self):
        task = NumberSequenceTask()
        ch = task.generate(seed=42, difficulty=3)
        assert ch.category == TaskCategory.SEQUENCE
        assert ch.oracle_answer.lstrip("-").isdigit()

    def test_correct_answer(self):
        task = NumberSequenceTask()
        ch = task.generate(seed=42, difficulty=2)
        score = task.score_answer(ch.oracle_answer, ch)
        assert score == 1.0

    def test_wrong_answer(self):
        task = NumberSequenceTask()
        ch = task.generate(seed=42, difficulty=2)
        score = task.score_answer("99999999", ch)
        assert score == 0.0 or ch.oracle_answer == "99999999"

    def test_sequence_in_question(self):
        task = NumberSequenceTask()
        ch = task.generate(seed=1, difficulty=2)
        assert "?" in ch.question
        assert "," in ch.question


# ── MazeTask ──────────────────────────────────────────────────────────────────

class TestMazeTask:
    def test_generate(self):
        task = MazeTask()
        ch = task.generate(seed=42, difficulty=3)
        assert ch.category == TaskCategory.SPATIAL
        assert "S" in ch.question
        assert "E" in ch.question

    def test_grid_in_question(self):
        task = MazeTask()
        ch = task.generate(seed=1, difficulty=2)
        assert "#" in ch.question or "." in ch.question

    def test_path_in_oracle(self):
        task = MazeTask()
        ch = task.generate(seed=42, difficulty=2)
        import re
        coords = re.findall(r'\(\d+,\d+\)', ch.oracle_answer)
        assert len(coords) >= 2  # at least start and end

    def test_score_exact_path(self):
        task = MazeTask()
        ch = task.generate(seed=42, difficulty=2)
        score = task.score_answer(ch.oracle_answer, ch)
        assert score == 1.0

    def test_metadata_has_grid_size(self):
        task = MazeTask()
        ch = task.generate(seed=42, difficulty=3)
        assert "grid_size" in ch.metadata
        assert "path_length" in ch.metadata


# ── StringManipulationTask ────────────────────────────────────────────────────

class TestStringManipulationTask:
    def test_generate(self):
        task = StringManipulationTask()
        ch = task.generate(seed=42, difficulty=2)
        assert ch.category == TaskCategory.ALGORITHMIC
        assert ch.task_type == "string_manipulation"

    def test_correct_answer(self):
        task = StringManipulationTask()
        ch = task.generate(seed=42, difficulty=2)
        score = task.score_answer(ch.oracle_answer, ch)
        assert score == 1.0

    def test_wrong_answer(self):
        task = StringManipulationTask()
        ch = task.generate(seed=42, difficulty=2)
        score = task.score_answer("wrong_answer_xyz", ch)
        assert score == 0.0

    def test_operation_in_metadata(self):
        task = StringManipulationTask()
        ch = task.generate(seed=1, difficulty=1)
        assert "operation" in ch.metadata


# ── TASK_REGISTRY ─────────────────────────────────────────────────────────────

class TestTaskRegistry:
    def test_all_tasks_registered(self):
        expected = {
            "basic_arithmetic", "prime_factorization", "propositional_logic",
            "syllogism", "number_sequence", "maze_navigation", "string_manipulation",
        }
        assert expected == set(TASK_REGISTRY.keys())

    def test_registry_values_are_reasoning_tasks(self):
        for name, task in TASK_REGISTRY.items():
            assert isinstance(task, ReasoningTask)


# ── ReasoningBenchmarkEngine ──────────────────────────────────────────────────

class TestReasoningBenchmarkEngine:
    def test_available_tasks(self):
        engine = ReasoningBenchmarkEngine()
        tasks = engine.available_tasks()
        assert len(tasks) == 7
        assert "basic_arithmetic" in tasks

    def test_available_categories(self):
        engine = ReasoningBenchmarkEngine()
        cats = engine.available_categories()
        assert "arithmetic" in cats
        assert "logic" in cats
        assert "sequence" in cats

    def test_generate_single(self):
        engine = ReasoningBenchmarkEngine()
        challenges = engine.generate("basic_arithmetic", seed=42, difficulty=3, count=1)
        assert len(challenges) == 1
        assert isinstance(challenges[0], Challenge)

    def test_generate_multiple(self):
        engine = ReasoningBenchmarkEngine()
        challenges = engine.generate("number_sequence", seed=42, difficulty=2, count=5)
        assert len(challenges) == 5
        # Seeds should be different → questions should differ
        questions = [c.question for c in challenges]
        assert len(set(questions)) > 1

    def test_generate_invalid_task(self):
        engine = ReasoningBenchmarkEngine()
        with pytest.raises(ValueError):
            engine.generate("nonexistent_task")

    def test_score_correct(self):
        engine = ReasoningBenchmarkEngine()
        ch = engine.generate("basic_arithmetic", seed=42, difficulty=1, count=1)[0]
        score = engine.score(ch.oracle_answer, ch)
        assert score == 1.0

    def test_score_records_to_scoreboard(self):
        engine = ReasoningBenchmarkEngine()
        ch = engine.generate("basic_arithmetic", seed=42, difficulty=1, count=1)[0]
        engine.score("wrong", ch)
        assert engine.scoreboard.count == 1

    def test_benchmark_generates_challenges(self):
        engine = ReasoningBenchmarkEngine()
        result = engine.benchmark(
            task_types=["basic_arithmetic"],
            difficulty=2,
            count_per_task=3,
            answer_fn=None,
        )
        assert isinstance(result, BenchmarkResult)
        assert result.challenges_generated == 3
        assert result.challenges_scored == 0  # no answer_fn

    def test_benchmark_with_oracle_fn(self):
        engine = ReasoningBenchmarkEngine()
        # Use oracle answer directly as answer function
        challenges_cache = {}

        def perfect_fn(question: str) -> str:
            # Can't easily reverse, so just score 0 — test that benchmark runs
            return "0"

        result = engine.benchmark(
            task_types=["syllogism"],
            difficulty=2,
            count_per_task=2,
            answer_fn=perfect_fn,
        )
        assert result.challenges_scored == 2
        assert 0.0 <= result.overall_accuracy <= 1.0

    def test_benchmark_result_fields(self):
        engine = ReasoningBenchmarkEngine()
        result = engine.benchmark(task_types=["basic_arithmetic"], difficulty=1, count_per_task=2)
        assert isinstance(result.challenges_generated, int)
        assert isinstance(result.challenges_scored, int)
        assert isinstance(result.overall_accuracy, float)
        assert isinstance(result.by_category, dict)
        assert isinstance(result.by_difficulty, dict)
        assert isinstance(result.weakest_areas, list)
        assert isinstance(result.strongest_areas, list)
        assert result.processing_time >= 0.0

    def test_deterministic_generation(self):
        engine1 = ReasoningBenchmarkEngine()
        engine2 = ReasoningBenchmarkEngine()
        ch1 = engine1.generate("basic_arithmetic", seed=100, difficulty=3, count=3)
        ch2 = engine2.generate("basic_arithmetic", seed=100, difficulty=3, count=3)
        assert [c.question for c in ch1] == [c.question for c in ch2]

    def test_challenge_difficulty_stored(self):
        engine = ReasoningBenchmarkEngine()
        ch = engine.generate("propositional_logic", seed=42, difficulty=5, count=1)[0]
        assert ch.difficulty == 5

    def test_challenge_seed_stored(self):
        engine = ReasoningBenchmarkEngine()
        ch = engine.generate("basic_arithmetic", seed=42, difficulty=2, count=1)[0]
        assert ch.seed is not None
