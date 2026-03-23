"""Test suite for CodingOS v1.0 — ModeController, DiffEngine, SymbolIndexer, CodingOS."""
import os
import tempfile
import textwrap
from pathlib import Path

import pytest

# ── Fixtures ──────────────────────────────────────────────────────────────────

SIMPLE_PY = textwrap.dedent("""\
    def greet(name: str) -> str:
        \"\"\"Return a greeting.\"\"\"
        return f"Hello, {name}!"

    def farewell(name: str) -> str:
        return f"Goodbye, {name}!"

    class Greeter:
        def __init__(self, prefix: str = "Hi") -> None:
            self.prefix = prefix

        def greet(self, name: str) -> str:
            return f"{self.prefix}, {name}!"
""")

MODIFIED_PY = textwrap.dedent("""\
    def greet(name: str) -> str:
        \"\"\"Return a personalised greeting.\"\"\"
        return f"Hello there, {name}!"

    def farewell(name: str) -> str:
        return f"See you, {name}!"

    class Greeter:
        def __init__(self, prefix: str = "Hi") -> None:
            self.prefix = prefix

        def greet(self, name: str) -> str:
            return f"{self.prefix}, {name}!"
""")

JS_SOURCE = textwrap.dedent("""\
    class UserService {
      constructor(db) { this.db = db; }
      async findById(id) { return this.db.find(id); }
    }

    async function processPayment(amount, currency) {
      return await stripe.charge(amount, currency);
    }

    const fetchUser = async (id) => {
      return await UserService.findById(id);
    };
""")

JAVA_SOURCE = textwrap.dedent("""\
    public class OrderProcessor {
        private Repository repo;
        public OrderProcessor(Repository repo) { this.repo = repo; }
        public Order processOrder(String orderId) {
            return repo.find(orderId);
        }
    }
""")

CPP_SOURCE = textwrap.dedent("""\
    class Engine {
    public:
        Engine() {}
        void start() { running = true; }
    };

    int calculateValue(int x, int y) {
        return x + y;
    }
""")


@pytest.fixture
def tmp_workspace(tmp_path):
    """Create a workspace with a sample Python file."""
    f = tmp_path / "sample.py"
    f.write_text(SIMPLE_PY, encoding="utf-8")
    return tmp_path


@pytest.fixture
def mode_ctrl():
    from layer_1_engines.coding_os.core import ModeController
    return ModeController()   # no persistence


@pytest.fixture
def diff_engine(tmp_workspace):
    from layer_1_engines.coding_os.core import DiffEngine
    return DiffEngine(workspace_root=str(tmp_workspace))


@pytest.fixture
def symbol_indexer():
    from layer_1_engines.coding_os.core import SymbolIndexer
    return SymbolIndexer()


@pytest.fixture
def coding_os(tmp_workspace):
    from layer_1_engines.coding_os import CodingOS
    return CodingOS(workspace_root=str(tmp_workspace))


# ═════════════════════════════════════════════════════════════════════════════
# TestModeController
# ═════════════════════════════════════════════════════════════════════════════

class TestModeController:

    def test_default_mode_is_ask(self, mode_ctrl):
        info = mode_ctrl.get_current_mode()
        assert info["context"]["mode"] == "ask"

    def test_ask_allows_read(self, mode_ctrl):
        from layer_1_engines.coding_os.models import OperationType
        r = mode_ctrl.validate_operation(OperationType.READ_FILE, "main.py")
        assert r.allowed is True

    def test_ask_blocks_write(self, mode_ctrl):
        from layer_1_engines.coding_os.models import OperationType
        r = mode_ctrl.validate_operation(OperationType.WRITE_FILE, "main.py")
        assert r.allowed is False
        assert "ask" in r.reason

    def test_ask_blocks_execute(self, mode_ctrl):
        from layer_1_engines.coding_os.models import OperationType
        r = mode_ctrl.validate_operation(OperationType.EXECUTE_COMMAND)
        assert r.allowed is False

    def test_ask_blocks_apply_diff(self, mode_ctrl):
        from layer_1_engines.coding_os.models import OperationType
        r = mode_ctrl.validate_operation(OperationType.APPLY_DIFF)
        assert r.allowed is False

    def test_edit_requires_scope(self, mode_ctrl):
        from layer_1_engines.coding_os.models import Mode
        result = mode_ctrl.set_mode(Mode.EDIT)
        assert result["success"] is False
        assert "scope" in result["error"].lower()

    def test_edit_mode_with_scope(self, mode_ctrl):
        from layer_1_engines.coding_os.models import Mode
        result = mode_ctrl.set_mode(Mode.EDIT, scope=["src/main.py"])
        assert result["success"] is True
        assert result["mode"] == "edit"

    def test_edit_allows_diff(self, mode_ctrl):
        from layer_1_engines.coding_os.models import Mode, OperationType
        mode_ctrl.set_mode(Mode.EDIT, scope=["src/main.py"])
        r = mode_ctrl.validate_operation(OperationType.GENERATE_DIFF, "src/main.py")
        assert r.allowed is True

    def test_edit_blocks_out_of_scope_write(self, mode_ctrl):
        from layer_1_engines.coding_os.models import Mode, OperationType
        mode_ctrl.set_mode(Mode.EDIT, scope=["src/main.py"])
        r = mode_ctrl.validate_operation(OperationType.APPLY_DIFF, "src/other.py")
        assert r.allowed is False
        assert r.violation is not None

    def test_edit_in_scope_apply_allowed(self, mode_ctrl):
        from layer_1_engines.coding_os.models import Mode, OperationType
        mode_ctrl.set_mode(Mode.EDIT, scope=["src/main.py"])
        r = mode_ctrl.validate_operation(OperationType.APPLY_DIFF, "src/main.py")
        assert r.allowed is True

    def test_audit_allows_read(self, mode_ctrl):
        from layer_1_engines.coding_os.models import Mode, OperationType
        mode_ctrl.set_mode(Mode.AUDIT)
        r = mode_ctrl.validate_operation(OperationType.READ_FILE)
        assert r.allowed is True

    def test_audit_blocks_write(self, mode_ctrl):
        from layer_1_engines.coding_os.models import Mode, OperationType
        mode_ctrl.set_mode(Mode.AUDIT)
        r = mode_ctrl.validate_operation(OperationType.APPLY_DIFF)
        assert r.allowed is False

    def test_audit_allows_create_issue(self, mode_ctrl):
        from layer_1_engines.coding_os.models import Mode, OperationType
        mode_ctrl.set_mode(Mode.AUDIT)
        r = mode_ctrl.validate_operation(OperationType.CREATE_ISSUE)
        assert r.allowed is True

    def test_agent_requires_scope_and_task_graph(self, mode_ctrl):
        from layer_1_engines.coding_os.models import Mode
        r = mode_ctrl.set_mode(Mode.AGENT, scope=["src/"])
        assert r["success"] is False
        assert "task_graph" in r["error"].lower()

    def test_agent_mode_full_config(self, mode_ctrl):
        from layer_1_engines.coding_os.models import Mode
        r = mode_ctrl.set_mode(Mode.AGENT, scope=["src/"], task_graph_id="tg-001")
        assert r["success"] is True

    def test_agent_allows_swarm(self, mode_ctrl):
        from layer_1_engines.coding_os.models import Mode, OperationType
        mode_ctrl.set_mode(Mode.AGENT, scope=["src/"], task_graph_id="tg-001")
        r = mode_ctrl.validate_operation(OperationType.START_SWARM)
        assert r.allowed is True

    def test_violation_recorded(self, mode_ctrl):
        from layer_1_engines.coding_os.models import OperationType
        mode_ctrl.validate_operation(OperationType.WRITE_FILE, "bad.py")
        violations = mode_ctrl.get_violations()
        assert len(violations) == 1
        assert violations[0]["blocked"] is True

    def test_multiple_violations_tracked(self, mode_ctrl):
        from layer_1_engines.coding_os.models import OperationType
        for _ in range(3):
            mode_ctrl.validate_operation(OperationType.WRITE_FILE, "bad.py")
        assert mode_ctrl.get_stats()["total_violations"] == 3

    def test_clear_violations(self, mode_ctrl):
        from layer_1_engines.coding_os.models import OperationType
        mode_ctrl.validate_operation(OperationType.WRITE_FILE)
        cleared = mode_ctrl.clear_violations()
        assert cleared == 1
        assert mode_ctrl.get_stats()["total_violations"] == 0

    def test_get_stats_structure(self, mode_ctrl):
        stats = mode_ctrl.get_stats()
        assert "current_mode" in stats
        assert "total_violations" in stats
        assert "by_type" in stats

    def test_mode_persists_to_disk(self, tmp_path):
        from layer_1_engines.coding_os.core import ModeController
        from layer_1_engines.coding_os.models import Mode
        state_dir = str(tmp_path / ".coding_os")
        mc = ModeController(state_dir=state_dir)
        mc.set_mode(Mode.AUDIT)
        # Reload
        mc2 = ModeController(state_dir=state_dir)
        assert mc2.get_current_mode()["context"]["mode"] == "audit"

    def test_scope_directory_prefix_match(self, mode_ctrl):
        from layer_1_engines.coding_os.models import Mode, OperationType
        mode_ctrl.set_mode(Mode.EDIT, scope=["src/"])
        r = mode_ctrl.validate_operation(OperationType.APPLY_DIFF, "src/main.py")
        assert r.allowed is True


# ═════════════════════════════════════════════════════════════════════════════
# TestDiffEngine
# ═════════════════════════════════════════════════════════════════════════════

class TestDiffEngine:

    def test_generate_proposal_returns_proposal(self, diff_engine):
        p = diff_engine.generate_proposal(
            "sample.py", SIMPLE_PY, MODIFIED_PY, "update greetings"
        )
        assert p.id.startswith("chg_")
        assert p.file_path == "sample.py"
        assert p.reason == "update greetings"

    def test_proposal_has_diff(self, diff_engine):
        p = diff_engine.generate_proposal(
            "sample.py", SIMPLE_PY, MODIFIED_PY, "test"
        )
        assert len(p.diff) > 0

    def test_proposal_status_proposed(self, diff_engine):
        from layer_1_engines.coding_os.models import ChangeStatus
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "x")
        assert p.status == ChangeStatus.PROPOSED

    def test_risk_classification_low(self, diff_engine):
        from layer_1_engines.coding_os.models import RiskLevel
        original = "x = 1\n"
        modified = "x = 2\n"
        p = diff_engine.generate_proposal("tiny.py", original, modified, "update x")
        assert p.risk == RiskLevel.LOW

    def test_risk_classification_critical_file(self, diff_engine):
        from layer_1_engines.coding_os.models import RiskLevel
        p = diff_engine.generate_proposal("auth.py", SIMPLE_PY, MODIFIED_PY, "update auth")
        assert p.risk == RiskLevel.CRITICAL

    def test_risk_medium_moderate_changes(self, diff_engine):
        from layer_1_engines.coding_os.models import RiskLevel
        original = "\n".join([f"line_{i} = {i}" for i in range(20)])
        modified = "\n".join([f"line_{i} = {i + 1}" for i in range(20)])
        p = diff_engine.generate_proposal("calc.py", original, modified, "increment")
        assert p.risk in (RiskLevel.MEDIUM, RiskLevel.HIGH, RiskLevel.CRITICAL)

    def test_blast_radius_present(self, diff_engine):
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "test")
        assert p.blast_radius is not None
        assert p.blast_radius.files_touched == 1

    def test_symbols_extracted_from_diff(self, diff_engine):
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "test")
        assert isinstance(p.symbols_affected, list)

    def test_hash_stored(self, diff_engine):
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "test")
        assert p.original_hash is not None
        assert len(p.original_hash) == 64

    def test_approve_proposal(self, diff_engine):
        from layer_1_engines.coding_os.models import ChangeStatus
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "test")
        assert diff_engine.approve_proposal(p.id)
        assert diff_engine.get_proposal(p.id).status == ChangeStatus.APPROVED

    def test_reject_proposal(self, diff_engine):
        from layer_1_engines.coding_os.models import ChangeStatus
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "test")
        assert diff_engine.reject_proposal(p.id)
        assert diff_engine.get_proposal(p.id).status == ChangeStatus.REJECTED

    def test_apply_proposal_modifies_file(self, diff_engine, tmp_workspace):
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "update")
        result = diff_engine.apply_proposal(p.id)
        assert result.success is True
        content = (tmp_workspace / "sample.py").read_text(encoding="utf-8")
        assert "Hello there" in content

    def test_apply_creates_backup(self, diff_engine, tmp_workspace):
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "update")
        result = diff_engine.apply_proposal(p.id)
        assert result.backup_path is not None
        backup = tmp_workspace / result.backup_path
        assert backup.exists()

    def test_revert_restores_original(self, diff_engine, tmp_workspace):
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "update")
        diff_engine.apply_proposal(p.id)
        rev = diff_engine.revert_proposal(p.id)
        assert rev.success is True
        content = (tmp_workspace / "sample.py").read_text(encoding="utf-8")
        assert "Hello there" not in content
        assert "Hello," in content

    def test_apply_nonexistent_proposal(self, diff_engine):
        result = diff_engine.apply_proposal("nonexistent_id")
        assert result.success is False
        assert result.error == "NOT_FOUND"

    def test_apply_rejected_proposal_fails(self, diff_engine):
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "test")
        diff_engine.reject_proposal(p.id)
        result = diff_engine.apply_proposal(p.id)
        assert result.success is False
        assert result.error == "INVALID_STATUS"

    def test_hash_mismatch_blocks_apply(self, diff_engine, tmp_workspace):
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "test")
        # Mutate the file so hash no longer matches
        (tmp_workspace / "sample.py").write_text("completely different", encoding="utf-8")
        result = diff_engine.apply_proposal(p.id)
        assert result.success is False
        assert result.error == "HASH_MISMATCH"

    def test_dry_run_does_not_modify_file(self, diff_engine, tmp_workspace):
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "test")
        diff_engine.apply_proposal(p.id, dry_run=True)
        content = (tmp_workspace / "sample.py").read_text(encoding="utf-8")
        assert content == SIMPLE_PY

    def test_list_proposals_filter_by_status(self, diff_engine):
        from layer_1_engines.coding_os.models import ChangeStatus
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "test")
        diff_engine.approve_proposal(p.id)
        approved = diff_engine.list_proposals(status=ChangeStatus.APPROVED)
        assert any(x.id == p.id for x in approved)

    def test_full_file_diff_small_file(self, diff_engine, tmp_workspace):
        tiny = "x = 1\n"
        tiny_mod = "x = 2\n"
        (tmp_workspace / "tiny.py").write_text(tiny, encoding="utf-8")
        p = diff_engine.generate_proposal("tiny.py", tiny, tiny_mod, "update x")
        assert "FULL FILE REPLACEMENT" in p.diff

    def test_apply_diff_correct_content(self, diff_engine, tmp_workspace):
        """End-to-end: apply diff and verify exact output matches modified."""
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "update")
        diff_engine.apply_proposal(p.id)
        result = (tmp_workspace / "sample.py").read_text(encoding="utf-8")
        # Key changes should be present
        assert "Hello there" in result
        assert "See you" in result

    def test_apply_then_revert_idempotent(self, diff_engine, tmp_workspace):
        p = diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "update")
        diff_engine.apply_proposal(p.id)
        diff_engine.revert_proposal(p.id)
        content = (tmp_workspace / "sample.py").read_text(encoding="utf-8")
        assert "Hello," in content

    def test_get_stats(self, diff_engine):
        diff_engine.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "test")
        stats = diff_engine.get_stats()
        assert stats["total"] == 1
        assert "proposed" in stats["by_status"]

    def test_proposals_persisted_to_disk(self, tmp_workspace):
        from layer_1_engines.coding_os.core import DiffEngine
        de = DiffEngine(workspace_root=str(tmp_workspace))
        p = de.generate_proposal("sample.py", SIMPLE_PY, MODIFIED_PY, "persist test")
        # Reload engine
        de2 = DiffEngine(workspace_root=str(tmp_workspace))
        assert de2.get_proposal(p.id) is not None


# ═════════════════════════════════════════════════════════════════════════════
# TestDiffApply  (unit tests for _apply_diff)
# ═════════════════════════════════════════════════════════════════════════════

class TestDiffApply:

    @pytest.fixture
    def engine(self, tmp_path):
        from layer_1_engines.coding_os.core import DiffEngine
        return DiffEngine(workspace_root=str(tmp_path))

    def test_apply_full_replacement(self, engine):
        diff = "--- a/x.py\n+++ b/x.py\n@@ FULL FILE REPLACEMENT @@\nx = 999\n"
        result = engine._apply_diff("x = 1\n", diff)
        assert "999" in result

    def test_apply_unified_diff_add_line(self, engine):
        original = "line1\nline2\nline3\n"
        modified = "line1\nINSERTED\nline2\nline3\n"
        diff_text = engine._unified_diff("f.py", original, modified)
        result = engine._apply_diff(original, diff_text)
        assert "INSERTED" in result
        assert "line1" in result
        assert "line3" in result

    def test_apply_unified_diff_remove_line(self, engine):
        original = "line1\nREMOVE_ME\nline2\n"
        modified = "line1\nline2\n"
        diff_text = engine._unified_diff("f.py", original, modified)
        result = engine._apply_diff(original, diff_text)
        assert "REMOVE_ME" not in result
        assert "line1" in result
        assert "line2" in result

    def test_apply_unified_diff_replace_line(self, engine):
        original = "a = 1\nb = 2\nc = 3\n"
        modified = "a = 1\nb = 99\nc = 3\n"
        diff_text = engine._unified_diff("f.py", original, modified)
        result = engine._apply_diff(original, diff_text)
        assert "b = 99" in result
        assert "b = 2" not in result

    def test_apply_no_diff_returns_original(self, engine):
        original = "x = 1\n"
        diff_text = engine._unified_diff("f.py", original, original)
        result = engine._apply_diff(original, diff_text)
        assert result == original or "x = 1" in result

    def test_apply_multi_hunk_diff(self, engine):
        original = "\n".join([f"line{i}" for i in range(1, 21)]) + "\n"
        lines = original.splitlines()
        lines[1]  = "CHANGED_2"
        lines[18] = "CHANGED_19"
        modified = "\n".join(lines) + "\n"
        diff_text = engine._unified_diff("f.py", original, modified)
        result = engine._apply_diff(original, diff_text)
        assert "CHANGED_2" in result
        assert "CHANGED_19" in result


# ═════════════════════════════════════════════════════════════════════════════
# TestSymbolIndexer
# ═════════════════════════════════════════════════════════════════════════════

class TestSymbolIndexer:

    def test_index_python_functions(self, symbol_indexer, tmp_path):
        f = tmp_path / "sample.py"
        f.write_text(SIMPLE_PY, encoding="utf-8")
        symbols = symbol_indexer.index_python_file(f)
        names = [s.name for s in symbols]
        assert "greet" in names
        assert "farewell" in names

    def test_index_python_class(self, symbol_indexer, tmp_path):
        f = tmp_path / "sample.py"
        f.write_text(SIMPLE_PY, encoding="utf-8")
        symbols = symbol_indexer.index_python_file(f)
        classes = [s for s in symbols if s.type == "class"]
        assert any(s.name == "Greeter" for s in classes)

    def test_index_python_methods(self, symbol_indexer, tmp_path):
        f = tmp_path / "sample.py"
        f.write_text(SIMPLE_PY, encoding="utf-8")
        symbols = symbol_indexer.index_python_file(f)
        methods = [s for s in symbols if s.type == "method"]
        assert any(s.name == "greet" and s.parent == "Greeter" for s in methods)

    def test_index_python_imports(self, symbol_indexer, tmp_path):
        src = "import os\nimport json\nfrom pathlib import Path\n"
        f = tmp_path / "imports.py"
        f.write_text(src, encoding="utf-8")
        symbols = symbol_indexer.index_python_file(f)
        imports = [s for s in symbols if s.type == "import"]
        assert len(imports) >= 2

    def test_index_js_functions(self, symbol_indexer, tmp_path):
        f = tmp_path / "app.js"
        f.write_text(JS_SOURCE, encoding="utf-8")
        symbols = symbol_indexer.index_js_file(f)
        names = [s.name for s in symbols]
        assert "processPayment" in names

    def test_index_js_classes(self, symbol_indexer, tmp_path):
        f = tmp_path / "app.js"
        f.write_text(JS_SOURCE, encoding="utf-8")
        symbols = symbol_indexer.index_js_file(f)
        classes = [s for s in symbols if s.type == "class"]
        assert any(s.name == "UserService" for s in classes)

    def test_index_java_class(self, symbol_indexer, tmp_path):
        f = tmp_path / "Order.java"
        f.write_text(JAVA_SOURCE, encoding="utf-8")
        symbols = symbol_indexer.index_java_file(f)
        names = [s.name for s in symbols]
        assert "OrderProcessor" in names

    def test_index_java_method(self, symbol_indexer, tmp_path):
        f = tmp_path / "Order.java"
        f.write_text(JAVA_SOURCE, encoding="utf-8")
        symbols = symbol_indexer.index_java_file(f)
        names = [s.name for s in symbols]
        assert "processOrder" in names

    def test_index_cpp_class(self, symbol_indexer, tmp_path):
        f = tmp_path / "engine.cpp"
        f.write_text(CPP_SOURCE, encoding="utf-8")
        symbols = symbol_indexer.index_cpp_file(f)
        names = [s.name for s in symbols]
        assert "Engine" in names

    def test_index_cpp_function(self, symbol_indexer, tmp_path):
        f = tmp_path / "engine.cpp"
        f.write_text(CPP_SOURCE, encoding="utf-8")
        symbols = symbol_indexer.index_cpp_file(f)
        names = [s.name for s in symbols]
        assert "calculateValue" in names

    def test_find_symbol(self, symbol_indexer, tmp_path):
        f = tmp_path / "sample.py"
        f.write_text(SIMPLE_PY, encoding="utf-8")
        symbol_indexer.index_python_file(f)
        results = symbol_indexer.find_symbol("greet")
        assert len(results) >= 1

    def test_get_definition(self, symbol_indexer, tmp_path):
        f = tmp_path / "sample.py"
        f.write_text(SIMPLE_PY, encoding="utf-8")
        symbol_indexer.index_python_file(f)
        sym = symbol_indexer.get_definition("Greeter")
        assert sym is not None
        assert sym.type == "class"

    def test_search_partial_name(self, symbol_indexer, tmp_path):
        f = tmp_path / "sample.py"
        f.write_text(SIMPLE_PY, encoding="utf-8")
        symbol_indexer.index_python_file(f)
        results = symbol_indexer.search("greet")
        assert len(results) >= 1

    def test_find_in_file(self, symbol_indexer, tmp_path):
        f = tmp_path / "sample.py"
        f.write_text(SIMPLE_PY, encoding="utf-8")
        symbol_indexer.index_python_file(f)
        results = symbol_indexer.find_in_file(str(f))
        assert len(results) > 0

    def test_stats_after_indexing(self, symbol_indexer, tmp_path):
        f = tmp_path / "sample.py"
        f.write_text(SIMPLE_PY, encoding="utf-8")
        symbol_indexer.index_python_file(f)
        s = symbol_indexer.stats()
        assert s["files_indexed"] == 1
        assert s["total_symbols"] > 0

    def test_clear_removes_all(self, symbol_indexer, tmp_path):
        f = tmp_path / "sample.py"
        f.write_text(SIMPLE_PY, encoding="utf-8")
        symbol_indexer.index_python_file(f)
        symbol_indexer.clear()
        assert symbol_indexer.stats()["total_symbols"] == 0

    def test_syntax_error_returns_empty(self, symbol_indexer, tmp_path):
        f = tmp_path / "bad.py"
        f.write_text("def (broken:", encoding="utf-8")
        symbols = symbol_indexer.index_python_file(f)
        assert symbols == []

    def test_index_workspace_python(self, symbol_indexer, tmp_path):
        (tmp_path / "a.py").write_text(SIMPLE_PY, encoding="utf-8")
        (tmp_path / "b.py").write_text("def helper(): pass\n", encoding="utf-8")
        total = symbol_indexer.index_workspace(tmp_path, extensions={".py"})
        assert total > 0

    def test_symbol_has_line_number(self, symbol_indexer, tmp_path):
        f = tmp_path / "sample.py"
        f.write_text(SIMPLE_PY, encoding="utf-8")
        symbols = symbol_indexer.index_python_file(f)
        for s in symbols:
            assert s.line >= 1

    def test_function_has_signature(self, symbol_indexer, tmp_path):
        f = tmp_path / "sample.py"
        f.write_text(SIMPLE_PY, encoding="utf-8")
        symbols = symbol_indexer.index_python_file(f)
        fns = [s for s in symbols if s.type == "function"]
        assert any(s.signature is not None for s in fns)


# ═════════════════════════════════════════════════════════════════════════════
# TestCodingOS  (integration)
# ═════════════════════════════════════════════════════════════════════════════

class TestCodingOS:

    def test_initialises_in_ask_mode(self, coding_os):
        info = coding_os.current_mode()
        assert info["context"]["mode"] == "ask"

    def test_set_mode_edit(self, coding_os):
        from layer_1_engines.coding_os.models import Mode
        r = coding_os.set_mode(Mode.EDIT, scope=["sample.py"])
        assert r["success"] is True

    def test_validate_read_in_ask(self, coding_os):
        r = coding_os.validate("read_file", "sample.py")
        assert r.allowed is True

    def test_validate_write_blocked_in_ask(self, coding_os):
        r = coding_os.validate("write_file", "sample.py")
        assert r.allowed is False

    def test_propose_generates_proposal(self, coding_os):
        p = coding_os.propose("sample.py", SIMPLE_PY, MODIFIED_PY, "update greetings")
        assert p is not None
        assert p.id.startswith("chg_")

    def test_apply_blocked_in_ask_mode(self, coding_os):
        p = coding_os.propose("sample.py", SIMPLE_PY, MODIFIED_PY, "test")
        result = coding_os.apply(p.id)
        assert result.success is False
        assert result.error == "MODE_BLOCKED"

    def test_apply_allowed_in_edit_mode(self, coding_os, tmp_workspace):
        from layer_1_engines.coding_os.models import Mode
        coding_os.set_mode(Mode.EDIT, scope=["sample.py"])
        p = coding_os.propose("sample.py", SIMPLE_PY, MODIFIED_PY, "update")
        result = coding_os.apply(p.id)
        assert result.success is True

    def test_revert_after_apply(self, coding_os, tmp_workspace):
        from layer_1_engines.coding_os.models import Mode
        coding_os.set_mode(Mode.EDIT, scope=["sample.py"])
        p = coding_os.propose("sample.py", SIMPLE_PY, MODIFIED_PY, "update")
        coding_os.apply(p.id)
        rev = coding_os.revert(p.id)
        assert rev.success is True

    def test_approve_proposal(self, coding_os):
        p = coding_os.propose("sample.py", SIMPLE_PY, MODIFIED_PY, "test")
        assert coding_os.approve(p.id)

    def test_reject_proposal(self, coding_os):
        p = coding_os.propose("sample.py", SIMPLE_PY, MODIFIED_PY, "test")
        assert coding_os.reject(p.id)

    def test_index_workspace(self, coding_os):
        result = coding_os.index_workspace()
        assert "total_symbols" in result
        assert result["total_symbols"] > 0

    def test_find_symbol_after_index(self, coding_os):
        coding_os.index_workspace()
        syms = coding_os.find_symbol("greet")
        assert len(syms) >= 1

    def test_search_symbols(self, coding_os):
        coding_os.index_workspace()
        results = coding_os.search_symbols("greet")
        assert len(results) >= 1

    def test_stats_structure(self, coding_os):
        s = coding_os.stats()
        assert hasattr(s, "mode")
        assert hasattr(s, "violations_logged")
        assert hasattr(s, "proposals_pending")

    def test_violations_list(self, coding_os):
        coding_os.validate("write_file", "x.py")
        vs = coding_os.violations()
        assert len(vs) == 1

    def test_report_is_string(self, coding_os):
        r = coding_os.report()
        assert isinstance(r, str)
        assert "CodingOS" in r

    def test_audit_mode_no_write(self, coding_os):
        from layer_1_engines.coding_os.models import Mode
        coding_os.set_mode(Mode.AUDIT)
        r = coding_os.validate("apply_diff")
        assert r.allowed is False

    def test_list_proposals_empty_initially(self, coding_os):
        proposals = coding_os.list_proposals()
        assert proposals == []


# ═════════════════════════════════════════════════════════════════════════════
# TestRegistryEntry
# ═════════════════════════════════════════════════════════════════════════════

class TestRegistryEntry:

    def test_agent_structure(self):
        from layer_1_engines.coding_os import get_coding_os_agent
        agent = get_coding_os_agent()
        assert agent["id"] == "coding_os"
        assert "capabilities" in agent
        assert "engine" in agent

    def test_capabilities_coverage(self):
        from layer_1_engines.coding_os import get_coding_os_agent
        caps = get_coding_os_agent()["capabilities"]
        required = {
            "mode_enforcement", "diff_proposal", "blast_radius_analysis",
            "change_approval", "auto_revert", "symbol_indexing",
        }
        assert required.issubset(set(caps))
