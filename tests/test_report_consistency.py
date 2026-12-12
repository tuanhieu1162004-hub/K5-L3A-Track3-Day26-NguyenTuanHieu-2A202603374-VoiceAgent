from __future__ import annotations

import json

import pytest

from voice_agent.evaluation import load_cases
from voice_agent.latency import SILENCE_METHOD, TURN_METHOD, latency_report

from .conftest import ROOT


def test_voice_report_covers_each_case_and_matches_real_sample_statistics():
    path = ROOT / "report" / "voice-evaluation.json"
    report = json.loads(path.read_text(encoding="utf-8"))
    cases = load_cases(ROOT / "eval" / "questions.json")
    results = report["results"]
    assert sorted(row["case_id"] for row in results) == list(range(1, len(cases) + 1))
    assert len(results) == report["total"] == len(cases)
    assert {row["grade"] for row in results} <= {"correct", "partial", "incorrect"}
    for grade in ("correct", "partial", "incorrect"):
        assert report[grade] == sum(row["grade"] == grade for row in results)
    assert report["accuracy"] == pytest.approx(report["correct"] / len(cases))
    stats = latency_report([str(path)])[SILENCE_METHOD]
    assert stats.count == report["server_latency_samples"] == len(cases)
    assert stats.mean_s == pytest.approx(report["mean_server_speech_latency_s"])
    assert stats.p90_s == pytest.approx(report["p90_server_speech_latency_s"])


def test_selected_retry_preserves_the_failed_first_attempt_and_separate_score():
    final = json.loads((ROOT / "report/voice-evaluation-v4.json").read_text(encoding="utf-8"))
    first = json.loads(
        (ROOT / "report/voice-evaluation-v4-first-attempt.json").read_text(encoding="utf-8")
    )
    initial = {row["case_id"]: row for row in first["results"]}
    selected_retries = []
    for row in final["results"]:
        if "first_attempt" in row:
            selected_retries.append(row["case_id"])
            assert row["first_attempt"] == initial[row["case_id"]]
            assert row["first_attempt"]["grade"] == "incorrect"
            assert row["response_pair_number"] > row["first_attempt"]["response_pair_number"]
        else:
            assert row == initial[row["case_id"]]
    assert selected_retries == final["retry_selected_case_ids"]
    assert final["first_attempt_correct"] == first["correct"]
    assert final["first_attempt_accuracy"] == first["accuracy"]


def test_current_complete_round_uses_one_session_and_no_replacement():
    report = json.loads((ROOT / "report/voice-evaluation.json").read_text(encoding="utf-8"))
    first = json.loads(
        (ROOT / "report/voice-evaluation-first-attempt.json").read_text(encoding="utf-8")
    )
    assert report == first
    assert not report["retry_selected_case_ids"]
    assert len({row["session"] for row in report["results"]}) == 1
    assert report["first_attempt_correct"] == report["correct"]
    assert all("first_attempt" not in row for row in report["results"])
    assert len({row["response_pair_number"] for row in report["results"]}) == report["total"]


def test_exported_metrics_match_both_observers_and_deduplicate_against_the_report():
    report_path = ROOT / "report/voice-evaluation.json"
    metrics_path = ROOT / "report/latency-evaluation.jsonl"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    standalone = latency_report([str(metrics_path)])
    combined = latency_report([str(metrics_path), str(report_path)])
    assert combined == standalone
    turn = combined[TURN_METHOD]
    assert turn.count == report["turn_latency_samples"] == report["total"]
    assert turn.mean_s == pytest.approx(report["mean_turn_end_to_bot_speech_s"])
    assert turn.p90_s == pytest.approx(report["p90_turn_end_to_bot_speech_s"])
