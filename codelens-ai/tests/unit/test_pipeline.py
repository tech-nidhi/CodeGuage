"""Unit tests for the analysis pipeline."""
from __future__ import annotations

import pytest

from domain.submission import SubmissionStatus
from engine import pipeline


class TestPipelineSuccess:
    def test_valid_code_returns_success_result(self, clean_source):
        result = pipeline.run(submission_id="test-id-001", source_code=clean_source)
        assert result.parse_success is True
        assert result.overall_score is not None
        assert 0.0 <= result.overall_score <= 100.0

    def test_result_has_correct_submission_id(self, clean_source):
        result = pipeline.run(submission_id="test-id-002", source_code=clean_source)
        assert result.submission_id == "test-id-002"

    def test_result_has_all_seven_metrics(self, clean_source):
        result = pipeline.run(submission_id="test-id-003", source_code=clean_source)
        metric_names = {m.metric_name for m in result.metrics}
        expected = {"complexity", "naming", "functions", "nesting", "edge_cases", "duplication", "cohesion"}
        assert expected == metric_names

    def test_each_metric_score_in_valid_range(self, clean_source):
        result = pipeline.run(submission_id="test-id-004", source_code=clean_source)
        for metric in result.metrics:
            assert 0.0 <= metric.score <= 100.0, f"{metric.metric_name} score out of range"

    def test_analyzer_version_populated(self, clean_source):
        result = pipeline.run(submission_id="test-id-005", source_code=clean_source)
        assert result.analyzer_version != ""

    def test_result_id_is_uuid_string(self, clean_source):
        result = pipeline.run(submission_id="test-id-006", source_code=clean_source)
        assert len(result.id) == 36  # UUID format: 8-4-4-4-12

    def test_clean_code_scores_higher_than_messy(self, clean_source, messy_source):
        clean_result = pipeline.run(submission_id="clean", source_code=clean_source)
        messy_result = pipeline.run(submission_id="messy", source_code=messy_source)
        assert clean_result.overall_score > messy_result.overall_score


class TestPipelineParseFailure:
    def test_syntax_error_returns_failure_result(self, syntax_error_source):
        result = pipeline.run(submission_id="fail-id-001", source_code=syntax_error_source)
        assert result.parse_success is False
        assert result.overall_score is None
        assert result.parse_error is not None
        assert len(result.parse_error) > 0

    def test_failed_result_has_no_metrics(self, syntax_error_source):
        result = pipeline.run(submission_id="fail-id-002", source_code=syntax_error_source)
        assert result.metrics == []

    def test_empty_code_does_not_raise(self):
        result = pipeline.run(submission_id="empty-id", source_code="")
        assert result.parse_success is True
        assert result.overall_score is not None


class TestPipelineRegisteredAnalyzers:
    def test_get_registered_analyzers_returns_all(self):
        names = pipeline.get_registered_analyzers()
        assert len(names) == 7
        assert "complexity" in names
        assert "naming" in names
        assert "functions" in names
        assert "nesting" in names
        assert "edge_cases" in names
        assert "duplication" in names
        assert "cohesion" in names


class TestPipelineDeterminism:
    def test_same_input_same_score(self, clean_source):
        r1 = pipeline.run(submission_id="det-1", source_code=clean_source)
        r2 = pipeline.run(submission_id="det-2", source_code=clean_source)
        assert r1.overall_score == r2.overall_score
