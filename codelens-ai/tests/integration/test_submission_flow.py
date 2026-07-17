"""
Integration tests for the full HTTP submission flow.

Uses FastAPI's TestClient with dependency overrides to inject in-memory
repository fakes — no database required for these tests.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import pytest
from fastapi.testclient import TestClient

from api.app import create_app
from api.dependencies import get_results_repo, get_submissions_repo
from domain.analysis import AnalysisResult, MetricResult
from domain.errors import NotFoundError
from domain.submission import Language, Submission, SubmissionStatus


# ---------------------------------------------------------------------------
# In-memory repository fakes
# ---------------------------------------------------------------------------

class FakeSubmissionsRepo:
    def __init__(self):
        self._store: dict[str, Submission] = {}

    def save(self, submission: Submission) -> None:
        self._store[submission.id] = submission

    def update_status(self, submission_id: str, status: SubmissionStatus) -> None:
        if submission_id in self._store:
            self._store[submission_id].status = status

    def get_by_id(self, submission_id: str) -> Submission:
        if submission_id not in self._store:
            raise NotFoundError(resource="Submission", resource_id=submission_id)
        return self._store[submission_id]

    def update_display_name(self, submission_id: str, display_name: str | None) -> None:
        if submission_id in self._store:
            self._store[submission_id].display_name = display_name


class FakeResultsRepo:
    def __init__(self):
        self._store: dict[str, AnalysisResult] = {}

    def save(self, result: AnalysisResult) -> None:
        self._store[result.submission_id] = result

    def get_by_submission_id(self, submission_id: str) -> AnalysisResult:
        if submission_id not in self._store:
            raise NotFoundError(resource="AnalysisResult", resource_id=submission_id)
        return self._store[submission_id]


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def fake_submissions_repo():
    return FakeSubmissionsRepo()


@pytest.fixture
def fake_results_repo():
    return FakeResultsRepo()


@pytest.fixture
def client(fake_submissions_repo, fake_results_repo):
    app = create_app()
    app.dependency_overrides[get_submissions_repo] = lambda: fake_submissions_repo
    app.dependency_overrides[get_results_repo] = lambda: fake_results_repo
    return TestClient(app)


# ---------------------------------------------------------------------------
# POST /v1/submissions
# ---------------------------------------------------------------------------

class TestCreateSubmission:
    def test_valid_submission_returns_202(self, client):
        response = client.post(
            "/v1/submissions",
            json={"language": "python", "source_code": "def add(a, b):\n    return a + b\n"},
        )
        assert response.status_code == 202

    def test_response_has_submission_id(self, client):
        response = client.post(
            "/v1/submissions",
            json={"language": "python", "source_code": "x = 1\n"},
        )
        body = response.json()
        assert body["success"] is True
        assert "submission_id" in body["data"]
        assert len(body["data"]["submission_id"]) == 36  # UUID

    def test_response_envelope_shape(self, client):
        response = client.post(
            "/v1/submissions",
            json={"language": "python", "source_code": "x = 1\n"},
        )
        body = response.json()
        assert "success" in body
        assert "data" in body
        assert "error" in body

    def test_empty_code_returns_422(self, client):
        response = client.post(
            "/v1/submissions",
            json={"language": "python", "source_code": ""},
        )
        assert response.status_code == 422

    def test_missing_language_returns_422(self, client):
        response = client.post(
            "/v1/submissions",
            json={"source_code": "x = 1\n"},
        )
        assert response.status_code == 422

    def test_unsupported_language_returns_422(self, client):
        response = client.post(
            "/v1/submissions",
            json={"language": "rust", "source_code": "fn main() {}\n"},
        )
        assert response.status_code == 422

    def test_java_returns_202_accepted(self, client):
        response = client.post(
            "/v1/submissions",
            json={"language": "java", "source_code": "public class Test {}"},
        )
        assert response.status_code == 202

    def test_unimplemented_cpp_returns_400(self, client):
        response = client.post(
            "/v1/submissions",
            json={"language": "cpp", "source_code": "int main() {}"},
        )
        assert response.status_code == 400
        body = response.json()
        assert body["success"] is False
        assert body["error"]["code"] == "LANGUAGE_NOT_SUPPORTED"
        assert "Cpp analysis is under development" in body["error"]["message"]

    def test_code_exceeding_max_length_returns_422(self, client):
        oversized = "x = 1\n" * 10_000  # well over 50k chars
        response = client.post(
            "/v1/submissions",
            json={"language": "python", "source_code": oversized},
        )
        assert response.status_code == 422

    def test_syntax_error_code_returns_202_with_failed_status(self, client):
        # A parse failure is still a valid submission — status becomes 'failed'
        response = client.post(
            "/v1/submissions",
            json={"language": "python", "source_code": "def broken(\n"},
        )
        assert response.status_code == 202
        body = response.json()
        assert body["data"]["status"] == "failed"


# ---------------------------------------------------------------------------
# GET /v1/submissions/{submission_id}
# ---------------------------------------------------------------------------

class TestGetSubmission:
    def test_returns_submission_data(self, client):
        post_resp = client.post(
            "/v1/submissions",
            json={"language": "python", "source_code": "x = 1\n"},
        )
        sub_id = post_resp.json()["data"]["submission_id"]

        get_resp = client.get(f"/v1/submissions/{sub_id}")
        assert get_resp.status_code == 200
        body = get_resp.json()
        assert body["data"]["submission_id"] == sub_id
        assert body["data"]["language"] == "python"

    def test_unknown_id_returns_404(self, client):
        response = client.get("/v1/submissions/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404
        body = response.json()
        assert body["success"] is False
        assert body["error"]["code"] == "NOT_FOUND"


# ---------------------------------------------------------------------------
# GET /v1/submissions/{submission_id}/results
# ---------------------------------------------------------------------------

class TestGetResults:
    def test_returns_full_result_for_completed_submission(self, client):
        post_resp = client.post(
            "/v1/submissions",
            json={"language": "python", "source_code": "def add(a, b):\n    return a + b\n"},
        )
        sub_id = post_resp.json()["data"]["submission_id"]

        results_resp = client.get(f"/v1/submissions/{sub_id}/results")
        assert results_resp.status_code == 200

        body = results_resp.json()
        assert body["success"] is True
        data = body["data"]
        assert data["submission_id"] == sub_id
        assert data["parse_success"] is True
        assert data["overall_score"] is not None
        assert isinstance(data["metrics"], list)
        assert len(data["metrics"]) == 7

    def test_each_metric_has_required_fields(self, client):
        post_resp = client.post(
            "/v1/submissions",
            json={"language": "python", "source_code": "def fn(x):\n    return x\n"},
        )
        sub_id = post_resp.json()["data"]["submission_id"]
        body = client.get(f"/v1/submissions/{sub_id}/results").json()

        for metric in body["data"]["metrics"]:
            assert "metric_name" in metric
            assert "score" in metric
            assert "raw_values" in metric
            assert "findings" in metric

    def test_results_include_quality_report(self, client):
        post_resp = client.post(
            "/v1/submissions",
            json={"language": "python", "source_code": "def add(a, b):\n    return a + b\n"},
        )
        sub_id = post_resp.json()["data"]["submission_id"]
        body = client.get(f"/v1/submissions/{sub_id}/results").json()

        qr = body["data"]["quality_report"]
        assert qr is not None
        assert "dimensions" in qr
        assert "readability" in qr["dimensions"]
        assert "maintainability" in qr["dimensions"]
        assert "complexity" in qr["dimensions"]
        assert "overall_quality" in qr["dimensions"]

    def test_each_dimension_has_required_fields(self, client):
        post_resp = client.post(
            "/v1/submissions",
            json={"language": "python", "source_code": "def add(a, b):\n    return a + b\n"},
        )
        sub_id = post_resp.json()["data"]["submission_id"]
        body = client.get(f"/v1/submissions/{sub_id}/results").json()
        qr = body["data"]["quality_report"]

        for key, dim in qr["dimensions"].items():
            for field in ("name", "score", "label", "summary",
                          "contributing_metrics", "metric_weights", "top_issues"):
                assert field in dim, f"Dimension '{key}' missing field '{field}'"
            assert 0.0 <= dim["score"] <= 100.0
            assert dim["label"] != ""
            assert dim["summary"] != ""

    def test_results_for_unknown_id_returns_404(self, client):
        response = client.get("/v1/submissions/00000000-0000-0000-0000-000000000000/results")
        assert response.status_code == 404

    def test_failed_submission_results_show_parse_error(self, client):
        post_resp = client.post(
            "/v1/submissions",
            json={"language": "python", "source_code": "def broken(\n"},
        )
        sub_id = post_resp.json()["data"]["submission_id"]

        results_resp = client.get(f"/v1/submissions/{sub_id}/results")
        assert results_resp.status_code == 200
        body = results_resp.json()
        assert body["data"]["parse_success"] is False
        assert body["data"]["parse_error"] is not None

    def test_rename_submission_updates_display_name(self, client):
        # 1. Create a submission
        post_resp = client.post(
            "/v1/submissions",
            json={"language": "python", "source_code": "class BST:\n    pass\n"},
        )
        sub_id = post_resp.json()["data"]["submission_id"]

        # 2. Get status, should infer "BST" since display_name is empty
        get_resp = client.get(f"/v1/submissions/{sub_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["data"]["display_name"] == "BST"
        assert get_resp.json()["data"]["filename"] == "workspace.py"

        # 3. Rename it
        patch_resp = client.patch(
            f"/v1/submissions/{sub_id}",
            json={"display_name": "Binary Search Tree  "}  # has trailing space to test trim
        )
        assert patch_resp.status_code == 200
        assert patch_resp.json()["data"]["display_name"] == "Binary Search Tree"
        assert patch_resp.json()["data"]["filename"] == "workspace.py"

        # 4. Get again, check updated display_name
        get_resp = client.get(f"/v1/submissions/{sub_id}")
        assert get_resp.json()["data"]["display_name"] == "Binary Search Tree"

        # 5. Invalid empty name validation
        err_resp = client.patch(
            f"/v1/submissions/{sub_id}",
            json={"display_name": "   "}
        )
        assert err_resp.status_code == 422

        # 6. Invalid name too long validation (>80 chars)
        err_resp2 = client.patch(
            f"/v1/submissions/{sub_id}",
            json={"display_name": "a" * 81}
        )
        assert err_resp2.status_code == 422


# ---------------------------------------------------------------------------
# GET /v1/health
# ---------------------------------------------------------------------------

class TestHealthCheck:
    def test_health_returns_200_when_db_not_checked(self, client, monkeypatch):
        # Patch at the routes.health module level, which is where the name is looked up
        import api.routes.health as health_module
        monkeypatch.setattr(health_module, "check_connection", lambda: True)

        response = client.get("/v1/health")
        assert response.status_code == 200
        body = response.json()
        assert body["data"]["status"] == "ok"
        assert body["data"]["db"] == "ok"
        assert len(body["data"]["registered_analyzers"]) == 7

    def test_health_returns_503_when_db_unreachable(self, client, monkeypatch):
        import api.routes.health as health_module
        monkeypatch.setattr(health_module, "check_connection", lambda: False)

        response = client.get("/v1/health")
        assert response.status_code == 503
        body = response.json()
        assert body["data"]["status"] == "degraded"
        assert body["data"]["db"] == "unreachable"
