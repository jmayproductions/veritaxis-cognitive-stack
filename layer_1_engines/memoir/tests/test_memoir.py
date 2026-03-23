"""Tests for the MEMOIR engine."""

import json
import pytest
from pathlib import Path
from layer_1_engines.memoir import (
    ToneEngine,
    TonePreset,
    ToneProfile,
    SessionManager,
    ChapterSession,
    NarrativeCompiler,
    MemoryProcessor,
    MemoryFragment,
    MockAdapter,
    MemoirLLMIntegration,
    create_llm_adapter,
    get_memoir_agent,
    get_narrative_agent,
)


# ── TonePreset / ToneProfile ──────────────────────────────────────────────────

class TestTonePreset:
    def test_all_five_tones(self):
        values = {t.value for t in TonePreset}
        assert values == {"journalist", "investigator", "spook", "diplomat", "authentic"}

    def test_from_string(self):
        tone = TonePreset("journalist")
        assert tone == TonePreset.JOURNALIST

    def test_invalid_tone_raises(self):
        with pytest.raises(ValueError):
            TonePreset("nonexistent")


class TestToneEngine:
    def test_init_no_current_tone(self):
        engine = ToneEngine()
        assert engine.current_tone is None

    def test_set_tone(self):
        engine = ToneEngine()
        engine.set_tone(TonePreset.JOURNALIST)
        assert engine.current_tone == TonePreset.JOURNALIST

    def test_get_tone_profile_explicit(self):
        engine = ToneEngine()
        profile = engine.get_tone_profile(TonePreset.SPOOK)
        assert isinstance(profile, ToneProfile)
        assert profile.key == "spook"

    def test_get_tone_profile_uses_current(self):
        engine = ToneEngine()
        engine.set_tone(TonePreset.DIPLOMAT)
        profile = engine.get_tone_profile()
        assert profile.key == "diplomat"

    def test_get_tone_profile_no_tone_raises(self):
        engine = ToneEngine()
        with pytest.raises(ValueError):
            engine.get_tone_profile()

    def test_get_style_rules(self):
        engine = ToneEngine()
        rules = engine.get_style_rules(TonePreset.JOURNALIST)
        assert isinstance(rules, list)
        assert len(rules) > 0

    def test_get_voice_markers(self):
        engine = ToneEngine()
        markers = engine.get_voice_markers(TonePreset.AUTHENTIC)
        assert isinstance(markers, dict)
        assert "sentence_style" in markers
        assert "pacing" in markers

    def test_generate_tone_prompt(self):
        engine = ToneEngine()
        engine.set_tone(TonePreset.INVESTIGATOR)
        prompt = engine.generate_tone_prompt()
        assert "Investigator" in prompt
        assert "Style Rules" in prompt
        assert "Voice Markers" in prompt
        assert "Example Lines" in prompt

    def test_list_tones(self):
        engine = ToneEngine()
        tones = engine.list_tones()
        assert len(tones) == 5
        keys = {t["key"] for t in tones}
        assert keys == {"journalist", "investigator", "spook", "diplomat", "authentic"}

    def test_all_profiles_have_required_fields(self):
        engine = ToneEngine()
        for tone in TonePreset:
            profile = engine.get_tone_profile(tone)
            assert len(profile.style_rules) > 0
            assert len(profile.example_lines) > 0
            assert len(profile.voice_markers) > 0

    def test_validate_tone_application(self):
        engine = ToneEngine()
        result = engine.validate_tone_application(
            "Short sentence. Another. Third.", TonePreset.JOURNALIST
        )
        assert "tone" in result
        assert "text_length" in result
        assert "sentence_count" in result
        assert "validation_passed" in result
        assert "suggestions" in result
        assert result["tone"] == "journalist"

    def test_validate_spook_short_text_suggestion(self):
        engine = ToneEngine()
        result = engine.validate_tone_application("Short.", TonePreset.SPOOK)
        assert len(result["suggestions"]) > 0

    def test_validate_investigator_no_tension_suggestion(self):
        engine = ToneEngine()
        result = engine.validate_tone_application("Simple text with no ellipsis.", TonePreset.INVESTIGATOR)
        assert any("tension" in s for s in result["suggestions"])


# ── ChapterSession ────────────────────────────────────────────────────────────

class TestChapterSession:
    def test_create(self):
        s = ChapterSession(session_id="abc", chapter_number=1, tone="journalist")
        assert s.session_id == "abc"
        assert s.chapter_number == 1
        assert s.tone == "journalist"
        assert s.raw_memories == []
        assert s.narrative_text is None

    def test_add_memory(self):
        s = ChapterSession(session_id="abc", chapter_number=1, tone="journalist")
        s.add_memory("I remember the rain.")
        assert len(s.raw_memories) == 1
        assert s.raw_memories[0] == "I remember the rain."

    def test_set_narrative(self):
        s = ChapterSession(session_id="abc", chapter_number=1, tone="journalist")
        s.set_narrative("The narrative text here.")
        assert s.narrative_text == "The narrative text here."

    def test_set_title(self):
        s = ChapterSession(session_id="abc", chapter_number=1, tone="journalist")
        s.set_title("Echoes of Rain")
        assert s.title == "Echoes of Rain"

    def test_to_dict(self):
        s = ChapterSession(session_id="abc", chapter_number=1, tone="journalist")
        d = s.to_dict()
        assert d["session_id"] == "abc"
        assert d["chapter_number"] == 1
        assert d["tone"] == "journalist"
        assert isinstance(d["raw_memories"], list)

    def test_from_dict_roundtrip(self):
        s = ChapterSession(session_id="abc", chapter_number=2, tone="spook")
        s.add_memory("memory one")
        d = s.to_dict()
        s2 = ChapterSession.from_dict(d)
        assert s2.session_id == s.session_id
        assert s2.raw_memories == s.raw_memories


# ── SessionManager ────────────────────────────────────────────────────────────

class TestSessionManager:
    @pytest.fixture
    def manager(self, tmp_path):
        return SessionManager(storage_path=tmp_path / "sessions")

    def test_create_session(self, manager):
        session = manager.create_session(TonePreset.JOURNALIST)
        assert isinstance(session, ChapterSession)
        assert session.chapter_number == 1
        assert session.tone == "journalist"

    def test_chapter_counter_increments(self, manager):
        s1 = manager.create_session(TonePreset.JOURNALIST)
        s2 = manager.create_session(TonePreset.SPOOK)
        assert s1.chapter_number == 1
        assert s2.chapter_number == 2

    def test_current_session_updated(self, manager):
        session = manager.create_session(TonePreset.AUTHENTIC)
        assert manager.get_current_session() is session

    def test_add_memory_to_session(self, manager):
        manager.create_session(TonePreset.JOURNALIST)
        manager.add_memory("It was a cold morning.")
        assert len(manager.current_session.raw_memories) == 1

    def test_add_memory_no_session_raises(self, manager):
        with pytest.raises(ValueError):
            manager.add_memory("No session")

    def test_set_narrative(self, manager):
        manager.create_session(TonePreset.DIPLOMAT)
        manager.set_narrative("The polished narrative.")
        assert manager.current_session.narrative_text == "The polished narrative."

    def test_set_title(self, manager):
        manager.create_session(TonePreset.INVESTIGATOR)
        manager.set_title("Cold Case Memories")
        assert manager.current_session.title == "Cold Case Memories"

    def test_get_session_by_id(self, manager):
        session = manager.create_session(TonePreset.JOURNALIST)
        found = manager.get_session_by_id(session.session_id)
        assert found is session

    def test_get_session_by_chapter(self, manager):
        manager.create_session(TonePreset.JOURNALIST)
        found = manager.get_session_by_chapter(1)
        assert found is not None
        assert found.chapter_number == 1

    def test_get_session_by_id_not_found(self, manager):
        assert manager.get_session_by_id("nonexistent") is None

    def test_list_sessions(self, manager):
        manager.create_session(TonePreset.JOURNALIST)
        manager.create_session(TonePreset.SPOOK)
        sessions_list = manager.list_sessions()
        assert len(sessions_list) == 2
        for item in sessions_list:
            assert "session_id" in item
            assert "chapter" in item
            assert "tone" in item
            assert "has_narrative" in item

    def test_delete_session(self, manager):
        session = manager.create_session(TonePreset.JOURNALIST)
        sid = session.session_id
        result = manager.delete_session(sid)
        assert result is True
        assert manager.get_session_by_id(sid) is None

    def test_delete_nonexistent_session(self, manager):
        assert manager.delete_session("ghost") is False

    def test_reset_session_preserve_tone(self, manager):
        manager.create_session(TonePreset.INVESTIGATOR)
        old_count = manager.chapter_counter
        manager.reset_session(preserve_tone=True)
        assert manager.chapter_counter == old_count + 1
        assert manager.current_session.tone == "investigator"

    def test_reset_session_no_preserve(self, manager):
        manager.create_session(TonePreset.JOURNALIST)
        manager.reset_session(preserve_tone=False)
        assert manager.current_session is None

    def test_export_json(self, manager):
        session = manager.create_session(TonePreset.JOURNALIST)
        manager.add_memory("A rainy morning.")
        exported = manager.export_session(session.session_id, format="json")
        data = json.loads(exported)
        assert data["session_id"] == session.session_id
        assert data["tone"] == "journalist"

    def test_export_markdown(self, manager):
        session = manager.create_session(TonePreset.JOURNALIST)
        manager.set_narrative("The narrative here.")
        manager.set_title("Rain Chapter")
        exported = manager.export_session(session.session_id, format="markdown")
        assert "# Rain Chapter" in exported
        assert "The narrative here." in exported

    def test_export_txt(self, manager):
        session = manager.create_session(TonePreset.AUTHENTIC)
        manager.set_narrative("Plain truth.")
        exported = manager.export_session(session.session_id, format="txt")
        assert "Plain truth." in exported

    def test_export_invalid_format_raises(self, manager):
        session = manager.create_session(TonePreset.JOURNALIST)
        with pytest.raises(ValueError):
            manager.export_session(session.session_id, format="pdf")

    def test_export_missing_session_raises(self, manager):
        with pytest.raises(ValueError):
            manager.export_session("ghost", format="json")

    def test_get_stats(self, manager):
        manager.create_session(TonePreset.JOURNALIST)
        manager.add_memory("m1")
        manager.add_memory("m2")
        stats = manager.get_stats()
        assert stats["total_sessions"] == 1
        assert stats["total_chapters"] == 1
        assert stats["total_memories"] == 2
        assert stats["completed_narratives"] == 0

    def test_persistence_reload(self, tmp_path):
        storage = tmp_path / "persist_test"
        m1 = SessionManager(storage_path=storage)
        s = m1.create_session(TonePreset.DIPLOMAT)
        m1.add_memory("Memory from session 1")
        sid = s.session_id

        # New manager loads from disk
        m2 = SessionManager(storage_path=storage)
        reloaded = m2.get_session_by_id(sid)
        assert reloaded is not None
        assert reloaded.raw_memories == ["Memory from session 1"]


# ── MemoryProcessor ───────────────────────────────────────────────────────────

class TestMemoryProcessor:
    def test_process_memory_returns_fragment(self):
        mp = MemoryProcessor()
        frag = mp.process_memory("I saw Portland in summer 2019, the rain was loud.")
        assert isinstance(frag, MemoryFragment)
        assert frag.text == "I saw Portland in summer 2019, the rain was loud."

    def test_extract_temporal(self):
        mp = MemoryProcessor()
        frag = mp.process_memory("It was summer 2019 on a Monday morning.")
        assert "2019" in frag.temporal_markers
        assert "summer" in frag.temporal_markers

    def test_extract_sensory_visual(self):
        mp = MemoryProcessor()
        frag = mp.process_memory("I saw the bright lights gleam across the street.")
        sensory_types = [s.split(":")[0] for s in frag.sensory_details]
        assert "visual" in sensory_types

    def test_extract_sensory_auditory(self):
        mp = MemoryProcessor()
        frag = mp.process_memory("Someone yelled and the music was loud.")
        sensory_types = [s.split(":")[0] for s in frag.sensory_details]
        assert "auditory" in sensory_types

    def test_extract_emotional(self):
        mp = MemoryProcessor()
        frag = mp.process_memory("I felt happy but also afraid and sad.")
        assert len(frag.emotional_markers) > 0

    def test_extract_characters(self):
        mp = MemoryProcessor()
        frag = mp.process_memory("Marcus walked in with Sarah behind him.")
        assert "Marcus" in frag.characters or "Sarah" in frag.characters

    def test_extract_locations(self):
        mp = MemoryProcessor()
        frag = mp.process_memory("We met at Portland near the bridge.")
        assert "Portland" in frag.locations

    def test_processed_memories_accumulated(self):
        mp = MemoryProcessor()
        mp.process_memory("Memory one.")
        mp.process_memory("Memory two.")
        assert len(mp.processed_memories) == 2

    def test_analyze_memory_cluster(self):
        mp = MemoryProcessor()
        memories = [
            "I saw Marcus in Portland in summer 2019.",
            "The rain was loud and I felt sad.",
            "We laughed at the bright lights.",
        ]
        analysis = mp.analyze_memory_cluster(memories)
        assert analysis["memory_count"] == 3
        assert "temporal_span" in analysis
        assert "dominant_senses" in analysis
        assert "emotional_tone" in analysis
        assert "recurring_characters" in analysis
        assert "locations" in analysis
        assert "fragments" in analysis
        assert len(analysis["fragments"]) == 3

    def test_suggest_narrative_structure_thematic(self):
        mp = MemoryProcessor()
        memories = ["A memory.", "Another memory."]
        structure = mp.suggest_narrative_structure(memories)
        assert "structure_type" in structure
        assert structure["structure_type"] in ("chronological", "thematic")

    def test_suggest_narrative_structure_chronological(self):
        mp = MemoryProcessor()
        memories = [
            "In 2010 I started working.",
            "In 2012 morning everything changed.",
            "By winter 2015 it was over.",
            "December 2018 I left.",
        ]
        structure = mp.suggest_narrative_structure(memories)
        # 4 temporal markers → chronological
        assert structure["structure_type"] == "chronological"

    def test_generate_narrative_prompt(self):
        mp = MemoryProcessor()
        memories = ["I saw the bright lights.", "Marcus was there."]
        prompt = mp.generate_narrative_prompt(memories, "journalist")
        assert "journalist" in prompt
        assert "Raw Memories" in prompt
        assert "1." in prompt
        assert "2." in prompt

    def test_count_frequency(self):
        mp = MemoryProcessor()
        result = mp._count_frequency(["a", "b", "a", "a", "b"])
        assert result["a"] == 3
        assert result["b"] == 2


# ── NarrativeCompiler ─────────────────────────────────────────────────────────

class TestNarrativeCompiler:
    def test_init_creates_tone_engine(self):
        compiler = NarrativeCompiler()
        assert isinstance(compiler.tone_engine, ToneEngine)
        assert isinstance(compiler.memory_processor, MemoryProcessor)

    def test_compile_session_no_memories_raises(self):
        compiler = NarrativeCompiler()
        session = ChapterSession(session_id="x", chapter_number=1, tone="journalist")
        with pytest.raises(ValueError):
            compiler.compile_session(session)

    def test_compile_session_simple_journalist(self):
        compiler = NarrativeCompiler()
        session = ChapterSession(session_id="x", chapter_number=1, tone="journalist")
        session.add_memory("The rain was heavy.")
        session.add_memory("The site was quiet.")
        result = compiler.compile_session(session)
        assert isinstance(result, str)
        assert len(result) > 0
        assert "Journalist" in result

    def test_compile_session_investigator_separator(self):
        compiler = NarrativeCompiler()
        session = ChapterSession(session_id="x", chapter_number=1, tone="investigator")
        session.add_memory("The file was missing.")
        session.add_memory("The timestamp was wrong.")
        result = compiler.compile_session(session)
        assert " — " in result

    def test_compile_session_with_llm_callback(self):
        compiler = NarrativeCompiler()
        session = ChapterSession(session_id="x", chapter_number=1, tone="authentic")
        session.add_memory("I kept showing up.")
        result = compiler.compile_session(session, llm_callback=lambda p: "Mock narrative from callback.")
        assert result == "Mock narrative from callback."

    @pytest.mark.parametrize("tone", ["journalist", "investigator", "spook", "diplomat", "authentic"])
    def test_all_tones_compile(self, tone):
        compiler = NarrativeCompiler()
        session = ChapterSession(session_id="x", chapter_number=1, tone=tone)
        session.add_memory("A memory.")
        result = compiler.compile_session(session)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_generate_title_no_llm(self):
        compiler = NarrativeCompiler()
        session = ChapterSession(session_id="x", chapter_number=3, tone="journalist")
        title = compiler.generate_title("Some narrative here.", session)
        assert title == "Chapter 3"

    def test_generate_title_with_llm(self):
        compiler = NarrativeCompiler()
        session = ChapterSession(session_id="x", chapter_number=1, tone="journalist")
        title = compiler.generate_title("Some narrative.", session, llm_callback=lambda p: '"Rain and Rust"')
        assert title == "Rain and Rust"

    def test_add_reflection_no_llm(self):
        compiler = NarrativeCompiler()
        result = compiler.add_reflection("Base narrative.", TonePreset.AUTHENTIC)
        assert result == "Base narrative."

    def test_add_reflection_with_llm(self):
        compiler = NarrativeCompiler()
        result = compiler.add_reflection(
            "Base narrative.", TonePreset.AUTHENTIC,
            llm_callback=lambda p: "And that was enough."
        )
        assert "Base narrative." in result
        assert "And that was enough." in result

    def test_validate_narrative(self):
        compiler = NarrativeCompiler()
        result = compiler.validate_narrative("A sentence. Another.", TonePreset.JOURNALIST)
        assert result["tone"] == "journalist"

    def test_compile_book_markdown(self, tmp_path):
        compiler = NarrativeCompiler()
        sessions = []
        for i, tone in enumerate(["journalist", "spook"], 1):
            s = ChapterSession(session_id=str(i), chapter_number=i, tone=tone)
            s.set_narrative(f"Narrative for chapter {i}.")
            s.set_title(f"Chapter {i} Title")
            sessions.append(s)

        out = compiler.compile_book(sessions, tmp_path / "book.md", format="markdown")
        assert out.exists()
        content = out.read_text(encoding="utf-8")
        assert "# Memoir" in content
        assert "Narrative for chapter 1." in content

    def test_compile_book_txt(self, tmp_path):
        compiler = NarrativeCompiler()
        s = ChapterSession(session_id="1", chapter_number=1, tone="authentic")
        s.set_narrative("Raw truth here.")
        out = compiler.compile_book([s], tmp_path / "book.txt", format="txt")
        assert out.exists()
        assert "Raw truth here." in out.read_text(encoding="utf-8")

    def test_compile_book_html(self, tmp_path):
        compiler = NarrativeCompiler()
        s = ChapterSession(session_id="1", chapter_number=1, tone="diplomat")
        s.set_narrative("Elegant words.")
        out = compiler.compile_book([s], tmp_path / "book.html", format="html")
        assert out.exists()
        content = out.read_text(encoding="utf-8")
        assert "<html>" in content
        assert "Elegant words." in content

    def test_compile_book_invalid_format(self, tmp_path):
        compiler = NarrativeCompiler()
        s = ChapterSession(session_id="1", chapter_number=1, tone="journalist")
        with pytest.raises(ValueError):
            compiler.compile_book([s], tmp_path / "book.xyz", format="pdf")

    def test_compile_book_sorted_by_chapter(self, tmp_path):
        compiler = NarrativeCompiler()
        sessions = []
        for i in [3, 1, 2]:
            s = ChapterSession(session_id=str(i), chapter_number=i, tone="journalist")
            s.set_narrative(f"Ch{i} narrative.")
            sessions.append(s)
        out = compiler.compile_book(sessions, tmp_path / "sorted.md", format="markdown")
        content = out.read_text(encoding="utf-8")
        pos1 = content.index("Ch1")
        pos2 = content.index("Ch2")
        pos3 = content.index("Ch3")
        assert pos1 < pos2 < pos3


# ── LLM Integration ───────────────────────────────────────────────────────────

class TestLLMIntegration:
    def test_mock_adapter_sync(self):
        adapter = MockAdapter()
        result = adapter.generate_sync("some prompt")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_create_llm_adapter_mock(self):
        adapter = create_llm_adapter("mock")
        assert isinstance(adapter, MockAdapter)

    def test_create_llm_adapter_invalid_raises(self):
        with pytest.raises(ValueError):
            create_llm_adapter("unknown_provider")

    def test_memoir_llm_integration_generate_sync(self):
        integration = MemoirLLMIntegration(adapter=MockAdapter())
        result = integration.generate_narrative_sync(
            memories=["I remember the workshop.", "The rain was constant."],
            tone="journalist",
            tone_prompt="Journalist style prompt here.",
            style_rules=["Be direct", "Use sensory detail"],
        )
        assert isinstance(result, str)
        assert len(result) > 0

    def test_memoir_llm_integration_title_sync(self):
        integration = MemoirLLMIntegration(adapter=MockAdapter())
        title = integration.generate_title_sync("Some narrative text.", "journalist")
        assert isinstance(title, str)

    def test_memoir_llm_integration_reflection_sync(self):
        integration = MemoirLLMIntegration(adapter=MockAdapter())
        reflection = integration.generate_reflection_sync("A narrative passage.", "authentic")
        assert isinstance(reflection, str)


# ── Module-level factories ────────────────────────────────────────────────────

class TestModuleFactories:
    def test_get_memoir_agent(self):
        agent = get_memoir_agent()
        assert agent["id"] == "memoir"
        assert "session_manager" in agent
        assert "tone_engine" in agent
        assert "capabilities" in agent

    def test_get_narrative_agent(self):
        agent = get_narrative_agent()
        assert agent["id"] == "narrative"
        assert "compiler" in agent
        assert "capabilities" in agent

    def test_memoir_agent_classes(self):
        agent = get_memoir_agent()
        assert agent["session_manager"] is SessionManager
        assert agent["tone_engine"] is ToneEngine

    def test_narrative_agent_compiler(self):
        agent = get_narrative_agent()
        assert agent["compiler"] is NarrativeCompiler
