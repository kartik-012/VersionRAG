from app.services.rag_service import rag_service
from app.models.conversation import QueryArchetype, ConfidenceLevel

def test_query_archetype_routing():
    # 1. Version-specific
    q1 = "Is function X supported in v15?"
    arch1, target1, _ = rag_service.classify_query(q1)
    assert arch1 == QueryArchetype.VERSION_SPECIFIC_QUERY
    assert target1 == "v15"

    # 2. Version comparison
    q2 = "What changed between v14 and v15?"
    arch2, target2, compare2 = rag_service.classify_query(q2)
    assert arch2 == QueryArchetype.VERSION_COMPARISON_QUERY
    assert target2 == "v14"
    assert compare2 == "v15"

    # 3. Timeline
    q3 = "Show me the timeline and evolution of error handling"
    arch3, _, _ = rag_service.classify_query(q3)
    assert arch3 == QueryArchetype.TIMELINE_QUERY

    # 4. Silent change
    q4 = "Was this changed silently without being mentioned in the changelog?"
    arch4, _, _ = rag_service.classify_query(q4)
    assert arch4 == QueryArchetype.SILENT_CHANGE_QUERY

def test_confidence_insufficient_evidence():
    level, score, reason = rag_service.calculate_confidence([], "v15", QueryArchetype.VERSION_SPECIFIC_QUERY)
    assert level == ConfidenceLevel.INSUFFICIENT
    assert "insufficient" in reason.lower()


def test_multi_version_ambiguity_resolver_compatibility_matrix(db_session):
    """
    Verifies Feature 4: Multi-Version Ambiguity Resolver.
    When a user asks an unscoped question in 'All Releases' mode without specifying a version,
    the engine checks across versions and automatically generates a Version Compatibility Matrix.
    """
    from app.models.document import Document, DocumentVersion
    from app.models.chunk import DocumentChunk
    from app.models.change import DocumentChange, ChangeType, ChangeSeverity

    doc = Document(
        id="doc-ambig-1", project_id="proj-ambig-1",
        title="Node.js Assert Docs", doc_type="markdown"
    )
    db_session.add(doc)

    v14 = DocumentVersion(id="ver-14", document_id=doc.id, version_tag="v14.0.0", version_order=1, status="ready")
    v15 = DocumentVersion(id="ver-15", document_id=doc.id, version_tag="v15.14.0", version_order=2, status="ready")
    v16 = DocumentVersion(id="ver-16", document_id=doc.id, version_tag="v16.0.0", version_order=3, status="ready")
    db_session.add_all([v14, v15, v16])

    c14 = DocumentChunk(
        id="chk-14", workspace_id="ws-1", project_id="proj-ambig-1", document_id=doc.id,
        version_id="ver-14", version_tag="v14.0.0",
        chunk_index=0, section_title="assert.CallTracker",
        content="assert.CallTracker is supported for tracking callback invocations.",
    )
    c15 = DocumentChunk(
        id="chk-15", workspace_id="ws-1", project_id="proj-ambig-1", document_id=doc.id,
        version_id="ver-15", version_tag="v15.14.0",
        chunk_index=0, section_title="assert.CallTracker",
        content="Deprecated: assert.CallTracker is deprecated in v15.14.0.",
    )
    c16 = DocumentChunk(
        id="chk-16", workspace_id="ws-1", project_id="proj-ambig-1", document_id=doc.id,
        version_id="ver-16", version_tag="v16.0.0",
        chunk_index=0, section_title="assert.CallTracker",
        content="Removed: assert.CallTracker has been removed in v16.0.0.",
    )
    db_session.add_all([c14, c15, c16])

    chg = DocumentChange(
        document_id=doc.id,
        from_version_id="ver-14",
        to_version_id="ver-15",
        from_version_tag="v14.0.0",
        to_version_tag="v15.14.0",
        location="assert.CallTracker",
        change_type=ChangeType.DEPRECATED,
        severity=ChangeSeverity.HIGH,
        is_breaking=False,
        is_silent=False,
        summary="assert.CallTracker was deprecated in v15.14.0.",
    )
    db_session.add(chg)
    db_session.commit()

    res = rag_service.execute_query(
        db=db_session,
        project_id="proj-ambig-1",
        question="How does assert.CallTracker work?",
        target_version=None,
        scope="all",
    )

    assert "compatibility_matrix" in res
    matrix = res["compatibility_matrix"]
    assert len(matrix) == 3
    assert res["is_invariant"] is False
    assert res["has_conflict"] is True
    statuses = {row["version_tag"]: row["status"] for row in matrix}
    assert statuses["v14.0.0"] == "Stable / Supported"
    assert statuses["v15.14.0"] == "Deprecated"
    assert statuses["v16.0.0"] == "Removed"
    assert "Multi-Version Compatibility Matrix" in res["answer"]


def test_query_request_schema_sanitization():
    import pytest
    from app.schemas.rag import QueryRequest
    from pydantic import ValidationError

    # Normalizes excess inner and outer whitespace
    req = QueryRequest(
        question="   how does   assert.deepEqual    work in v15?   ",
        project_id="proj-123"
    )
    assert req.question == "how does assert.deepEqual work in v15?"

    # Rejects whitespace-only string
    with pytest.raises(ValidationError):
        QueryRequest(question="    ", project_id="proj-123")


def test_rag_service_normalize_query_text():
    from app.services.rag_service import rag_service

    raw = "  What does `assert.deepEqual()` *actually* do in **v15**?  "
    normalized = rag_service.normalize_query_text(raw)
    assert normalized == "What does assert.deepEqual() actually do in v15?"
    assert "`" not in normalized
    assert "*" not in normalized


def test_evaluation_service_f1_metrics():
    """Validates EvaluationService.calculate_f1_score and calculate_macro_f1."""
    from app.services.evaluation_service import EvaluationService

    # Perfect precision and recall gives 1.0
    assert EvaluationService.calculate_f1_score(1.0, 1.0) == 1.0

    # Balanced precision and recall
    f1 = EvaluationService.calculate_f1_score(0.8, 0.6)
    assert 0.68 <= f1 <= 0.69

    # Zero precision or recall gives 0.0 without division by zero
    assert EvaluationService.calculate_f1_score(0.0, 0.5) == 0.0
    assert EvaluationService.calculate_f1_score(0.5, 0.0) == 0.0

    # Macro F1 calculation
    macro = EvaluationService.calculate_macro_f1([0.8, 0.6, 1.0])
    assert macro == 0.8
    assert EvaluationService.calculate_macro_f1([]) == 0.0


def test_query_request_scope_validation():
    """Validates QueryRequest.scope normalization and rejection of invalid modes."""
    import pytest
    from pydantic import ValidationError
    from app.schemas.rag import QueryRequest

    req = QueryRequest(question="What changed in v15?", project_id="proj-1", scope="  COMPARE  ")
    assert req.scope == "compare"

    with pytest.raises(ValidationError):
        QueryRequest(question="What changed in v15?", project_id="proj-1", scope="invalid_scope")


def test_llm_provider_service_switch_and_clear():
    """Validates LLMProviderService runtime switching, masking, and key clearing fallback."""
    from app.services.llm_provider_service import LLMProviderService

    svc = LLMProviderService()
    cfg = svc.update_config(provider="openai", api_key="sk-test-1234567890abcd", model_name="gpt-4o-mini")
    assert cfg["active_provider"] == "openai"
    assert cfg["masked_api_key"] == "sk-t...abcd"
    assert "openai" in cfg["configured_providers"]

    cleared = svc.clear_provider_key("openai")
    assert cleared["active_provider"] == "local_deterministic"
    assert "openai" not in cleared["configured_providers"]


def test_evaluation_run_read_computed_properties():
    """Validates EvaluationRunRead.precision_recall_f1 and scenario_pass_rate."""
    from datetime import datetime, timezone
    from app.schemas.evaluation import EvaluationRunRead

    run = EvaluationRunRead(
        id="run-1",
        workspace_id="ws-1",
        project_id="proj-1",
        name="Benchmark v1",
        dataset_name="Standard-v1",
        status="completed",
        naive_rag_accuracy=0.6,
        version_aware_accuracy=0.9,
        versionrag_accuracy=0.9,
        naive_rag_faithfulness=0.55,
        versionrag_faithfulness=0.94,
        retrieval_precision=0.9,
        retrieval_recall=0.7,
        silent_change_detection_rate=0.95,
        average_latency_ms=4.8,
        total_scenarios=10,
        passed_scenarios=9,
        created_at=datetime.now(timezone.utc),
    )
    assert run.precision_recall_f1 == 0.7875
    assert run.scenario_pass_rate == 0.9

    zero_run = run.model_copy(update={"retrieval_precision": 0.0, "total_scenarios": 0, "passed_scenarios": 0})
    assert zero_run.precision_recall_f1 == 0.0
    assert zero_run.scenario_pass_rate == 0.0


