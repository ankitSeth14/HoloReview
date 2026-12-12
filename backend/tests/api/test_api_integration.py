"""End-to-end API and orchestrator integration tests (Owner: Arya)."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.ai.coordinator import AIReviewCoordinator
from app.ai.providers import LLMProvider, MockLLMProvider
from app.core.exceptions import AIProviderError
from app.main import create_app
from app.schemas.analysis import ComplexityAssessment, StaticAnalysisResult
from app.schemas.findings import Finding
from app.schemas.problem import ProblemInput
from app.services.orchestrator import AuditOrchestrator


def _load_example_payload() -> dict:
    example_path = Path(__file__).resolve().parents[3] / "examples" / "flawed_problem.json"
    return json.loads(example_path.read_text(encoding="utf-8"))


def _fake_static_with_finding(problem: ProblemInput) -> StaticAnalysisResult:
    return StaticAnalysisResult(
        status="completed",
        findings=[
            Finding(
                id="stc_001",
                category="overflow",
                severity="critical",
                title="Product exceeds 32-bit signed integer",
                evidence="(-10^9) * (-10^9) = 10^18 > 2^31 - 1",
                explanation="Causes signed overflow in 32-bit int.",
                recommendation="Use 64-bit signed integers.",
                source="static",
                confidence=1.0,
                verification_status="verified_deterministic",
            ),
            Finding(
                id="stc_002",
                category="statement",
                severity="high",
                title="Statement requires distinct elements while constraints permit N = 1",
                evidence="1 <= N <= 200000 with distinct elements",
                explanation="Undefined for N = 1.",
                recommendation="Tighten constraint to 2 <= N <= 200000.",
                source="static",
                confidence=1.0,
                verification_status="verified_deterministic",
            ),
        ],
        complexity_assessment=ComplexityAssessment(
            expected_time_complexity=problem.expected_time_complexity,
            expected_space_complexity=problem.expected_space_complexity,
            estimated_max_operations=40_000_000_000,
            time_limit_budget_ops=100_000_000,
            verdict="likely_tle",
            notes=["Exceeds heuristic 1.0s budget."],
        ),
        warnings=[],
    )


def _failing_static(_problem: ProblemInput) -> StaticAnalysisResult:
    raise RuntimeError("Static engine crash")


class _FailingProvider(LLMProvider):
    def __init__(self) -> None:
        super().__init__(model="fail", max_retries=0)

    @property
    def provider_name(self) -> str:
        return "failing"

    async def _complete_json(self, **kwargs) -> str:
        raise AIProviderError("Simulated LLM outage")


def test_health_endpoint_returns_ok_without_secrets() -> None:
    client = TestClient(create_app())
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "holoreview-backend"
    assert "api_key" not in json.dumps(body).lower()


def test_post_and_get_audit_end_to_end_with_dedup() -> None:
    orchestrator = AuditOrchestrator(
        ai_coordinator=AIReviewCoordinator(provider=MockLLMProvider()),
        static_runner=_fake_static_with_finding,
    )
    client = TestClient(create_app(orchestrator=orchestrator))

    payload = _load_example_payload()
    create_resp = client.post("/api/audit", json=payload)
    assert create_resp.status_code == 200
    assert "X-Request-ID" in create_resp.headers

    data = create_resp.json()
    assert data["status"] == "completed"
    assert data["difficulty"] is not None
    assert data["summary"]["overall_verdict"] == "Needs Revision"
    assert data["findings"][0]["id"] == "fnd_001"
    assert data["findings"][0]["source"] == "static"
    assert data["findings"][0]["verification_status"] == "verified_deterministic"

    # Overlapping distinct-elements finding should keep deterministic static proof only.
    distinct_matches = [
        f for f in data["findings"] if "distinct elements" in f["title"].lower()
    ]
    assert len(distinct_matches) == 1
    assert distinct_matches[0]["source"] == "static"

    fetch_resp = client.get(f"/api/audit/{data['audit_id']}")
    assert fetch_resp.status_code == 200
    assert fetch_resp.json()["audit_id"] == data["audit_id"]


def test_get_unknown_audit_returns_404_error_response() -> None:
    client = TestClient(create_app())
    response = client.get("/api/audit/aud_doesnotexist")
    assert response.status_code == 404
    body = response.json()
    assert body["error_code"] == "AUDIT_NOT_FOUND"
    assert body["request_id"].startswith("req_")


def test_invalid_payload_returns_422_error_response() -> None:
    client = TestClient(create_app())
    payload = _load_example_payload()
    payload["samples"] = []
    response = client.post("/api/audit", json=payload)
    assert response.status_code == 422
    body = response.json()
    assert body["error_code"] == "VALIDATION_ERROR"
    assert any(detail["field"] == "samples" for detail in body["details"])


def test_both_engines_disabled_returns_400() -> None:
    client = TestClient(create_app())
    payload = _load_example_payload()
    payload["options"] = {"include_static": False, "include_ai": False}
    response = client.post("/api/audit", json=payload)
    assert response.status_code == 400
    assert response.json()["error_code"] == "BAD_REQUEST"


def test_ai_failure_with_static_enabled_returns_partial_200() -> None:
    orchestrator = AuditOrchestrator(
        ai_coordinator=AIReviewCoordinator(provider=_FailingProvider()),
        static_runner=_fake_static_with_finding,
    )
    client = TestClient(create_app(orchestrator=orchestrator))

    response = client.post("/api/audit", json=_load_example_payload())
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "partial"
    assert body["verification_metadata"]["static_engine_status"] == "completed"
    assert body["verification_metadata"]["ai_engine_status"] == "failed"
    assert len(body["findings"]) == 2


def test_ai_only_failure_returns_502_error_response() -> None:
    orchestrator = AuditOrchestrator(
        ai_coordinator=AIReviewCoordinator(provider=_FailingProvider()),
        static_runner=_fake_static_with_finding,
    )
    client = TestClient(create_app(orchestrator=orchestrator))

    payload = _load_example_payload()
    payload["options"] = {"include_static": False, "include_ai": True}
    response = client.post("/api/audit", json=payload)
    assert response.status_code == 502
    assert response.json()["error_code"] == "AI_PROVIDER_ERROR"


def test_static_failure_with_ai_enabled_returns_partial_200() -> None:
    orchestrator = AuditOrchestrator(
        ai_coordinator=AIReviewCoordinator(provider=MockLLMProvider()),
        static_runner=_failing_static,
    )
    client = TestClient(create_app(orchestrator=orchestrator))

    response = client.post("/api/audit", json=_load_example_payload())
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "partial"
    assert body["verification_metadata"]["static_engine_status"] == "failed"
    assert body["verification_metadata"]["ai_engine_status"] == "completed"
    assert all(f["source"] == "ai" for f in body["findings"])


def test_oversized_payload_returns_413_error_response() -> None:
    client = TestClient(create_app())
    response = client.post(
        "/api/audit",
        content="{}",
        headers={"Content-Type": "application/json", "Content-Length": "999999999"},
    )
    assert response.status_code == 413
    assert response.json()["error_code"] == "PAYLOAD_TOO_LARGE"


def test_jaccard_dedup_keeps_distinct_specific_findings() -> None:
    from app.services.aggregator import merge_and_normalize_findings

    static_f = [
        Finding(
            id="s1",
            category="statement",
            severity="high",
            title="Missing bound",
            evidence="constraints",
            explanation="Short static title.",
            recommendation="Add bound.",
            source="static",
            confidence=1.0,
            verification_status="verified_deterministic",
        )
    ]
    ai_f = [
        Finding(
            id="a1",
            category="statement",
            severity="medium",
            title="Missing bound for negative array indices in editorial",
            evidence="editorial",
            explanation="Distinct specific finding.",
            recommendation="Specify index range.",
            source="ai",
            confidence=0.7,
            verification_status="ai_suggested",
        )
    ]
    merged = merge_and_normalize_findings(static_f, ai_f)
    assert len(merged) == 2


def test_invalid_static_runner_return_type_fails_gracefully() -> None:
    orchestrator = AuditOrchestrator(
        ai_coordinator=AIReviewCoordinator(provider=MockLLMProvider()),
        static_runner=lambda _p: {"not": "a StaticAnalysisResult"},  # type: ignore[arg-type,return-value]
    )
    client = TestClient(create_app(orchestrator=orchestrator))
    response = client.post("/api/audit", json=_load_example_payload())
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "partial"
    assert body["verification_metadata"]["static_engine_status"] == "failed"
    assert body["verification_metadata"]["ai_engine_status"] == "completed"


def test_maximum_subarray_sum_demo_problem_end_to_end() -> None:
    payload = {
        "title": "Maximum Subarray Sum",
        "statement": (
            "Given an array of N integers, find the maximum possible sum of a "
            "non-empty contiguous subarray."
        ),
        "input_format": "First line contains N. Second line contains N integers A_i.",
        "output_format": "Output a single integer — the maximum subarray sum.",
        "constraints": "1 <= N <= 200000\n-10^9 <= A_i <= 10^9",
        "samples": [
            {
                "input": "5\n-2 1 -3 4 -1",
                "output": "99",  # Intentionally incorrect sample output
            }
        ],
        "intended_algorithm": "Brute force checking all pairs (l, r) and summing A[l..r].",
        "expected_time_complexity": "O(N^2)",
        "expected_space_complexity": "O(N)",
        "reference_implementation": (
            "int best = 0;\n"
            "for (int i = 0; i < n; i++) {\n"
            "  int sum = 0;\n"
            "  for (int j = i; j < n; j++) { sum += a[j]; best = max(best, sum); }\n"
            "}"
        ),
        "editorial": "Check all subarrays and take the max sum.",
        "time_limit_seconds": 1.0,
        "memory_limit_mb": 256,
    }
    client = TestClient(create_app())
    response = client.post("/api/audit", json=payload)
    assert response.status_code == 200
    body = response.json()

    # Both static analysis and AI review engines are now integrated and complete.
    assert body["status"] == "completed"
    assert body["verification_metadata"]["static_engine_status"] == "completed"
    assert body["verification_metadata"]["ai_engine_status"] == "completed"
    assert body["complexity_assessment"]["verdict"] == "likely_tle"
    assert body["difficulty"] is not None
    assert "not an official" in body["difficulty"]["rationale"].lower()
    assert any("all-negative" in c["title"].lower() for c in body["edge_cases"])

    static_findings = [f for f in body["findings"] if f["source"] == "static"]
    ai_findings = [f for f in body["findings"] if f["source"] == "ai"]
    assert len(static_findings) >= 2
    assert len(ai_findings) >= 1
    assert any(
        f["category"] == "complexity" and f["severity"] == "critical"
        for f in static_findings
    )
    assert any(
        f["category"] == "overflow" and f["severity"] == "high"
        for f in static_findings
    )
    assert all(
        f["verification_status"] == "verified_deterministic" for f in static_findings
    )
    assert all(f["verification_status"] == "ai_suggested" for f in ai_findings)
    assert body["summary"]["total_findings"] == len(body["findings"])
    assert body["summary"]["counts_by_source"] == {
        "static": len(static_findings),
        "ai": len(ai_findings),
    }
