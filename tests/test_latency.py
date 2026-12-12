from __future__ import annotations

import json
import subprocess
import sys

import pytest

from voice_agent.latency import SILENCE_METHOD, TURN_METHOD, latency_report, summarize_latency

from .conftest import ROOT


def write_rows(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def test_p90_uses_nearest_rank_and_preserves_zero():
    stats = summarize_latency([0, 1, 2, 3, 4, 5, 6, 7, 8, 100])
    assert stats.count == 10
    assert stats.mean_s == pytest.approx(13.6)
    assert stats.p90_s == 8
    assert stats.min_s == 0 and stats.max_s == 100
    assert summarize_latency([0]).p90_s == 0


@pytest.mark.parametrize("value", [-1, float("nan"), float("inf"), True, "2"])
def test_bad_latency_values_are_rejected(value):
    with pytest.raises(ValueError, match="hữu hạn"):
        summarize_latency([value])


def test_empty_latency_has_no_fabricated_average():
    with pytest.raises(ValueError, match="Không có mẫu"):
        summarize_latency([])


def test_copies_in_transcript_and_timing_file_count_once(tmp_path):
    sample = {
        "session": "abc",
        "sample": 1,
        "method": SILENCE_METHOD,
        "server_speech_latency_s": 4.25,
    }
    write_rows(tmp_path / "timing.jsonl", [sample])
    write_rows(
        tmp_path / "transcript.jsonl",
        [
            {"role": "user", "ts": 1, "text": "question"},
            {"role": "assistant", "ts": 100, "text": "answer"},
            {**sample, "role": "metric", "text": "response_latency"},
        ],
    )
    stats = latency_report([str(tmp_path / "*.jsonl"), str(tmp_path / "timing.jsonl")])
    assert stats[SILENCE_METHOD].count == 1
    assert stats[SILENCE_METHOD].mean_s == 4.25


def test_different_measurement_methods_are_not_mixed(tmp_path):
    path = tmp_path / "timing.jsonl"
    write_rows(
        path,
        [
            {"session": "a", "sample": 1, "server_speech_latency_s": 4},
            {"session": "a", "sample": 1, "method": TURN_METHOD, "turn_end_to_bot_speech_s": 2},
        ],
    )
    stats = latency_report([str(path)])
    assert stats[SILENCE_METHOD].mean_s == 4
    assert stats[TURN_METHOD].mean_s == 2


def test_conflicting_duplicate_measurements_fail(tmp_path):
    path = tmp_path / "timing.jsonl"
    write_rows(
        path,
        [
            {"session": "a", "sample": 1, "server_speech_latency_s": 1},
            {"session": "a", "sample": 1, "server_speech_latency_s": 2},
        ],
    )
    with pytest.raises(ValueError, match="bản sao"):
        latency_report([str(path)])


def test_legacy_text_timestamps_are_not_latency_samples(tmp_path):
    path = tmp_path / "transcript.jsonl"
    write_rows(
        path,
        [
            {"role": "user", "ts": 1, "text": "question"},
            {"role": "assistant", "ts": 100, "text": "answer"},
        ],
    )
    assert latency_report([str(path)]) == {}


def test_selected_evaluation_samples_exclude_unselected_attempts(tmp_path):
    path = tmp_path / "evaluation.json"
    path.write_text(
        json.dumps(
            {
                "results": [
                    {"case_id": 1, "server_latency_sample": {"server_speech_latency_s": 2}},
                    {"case_id": 2, "server_latency_sample": {"server_speech_latency_s": 4}},
                ],
                "other_attempts": [{"server_speech_latency_s": 100}],
            }
        ),
        encoding="utf-8",
    )
    stats = latency_report([str(path)])[SILENCE_METHOD]
    assert stats.count == 2 and stats.mean_s == 3 and stats.p90_s == 4


def test_missing_glob_is_reported(tmp_path):
    with pytest.raises(ValueError, match="Không tìm thấy"):
        latency_report([str(tmp_path / "missing-*.jsonl")])


def test_evaluation_json_reads_both_observers_without_mixing_their_clocks(tmp_path):
    path = tmp_path / "evaluation.json"
    path.write_text(
        json.dumps(
            {
                "results": [
                    {
                        "server_latency_sample": {"server_speech_latency_s": 5},
                        "turn_latency_sample": {"turn_end_to_bot_speech_s": 2},
                    },
                    {
                        "server_latency_sample": {"server_speech_latency_s": 7},
                        "turn_latency_sample": {"turn_end_to_bot_speech_s": 4},
                    },
                ]
            }
        ),
        encoding="utf-8",
    )
    stats = latency_report([str(path)])
    assert stats[SILENCE_METHOD].count == stats[TURN_METHOD].count == 2
    assert stats[SILENCE_METHOD].mean_s == 6
    assert stats[TURN_METHOD].mean_s == 3
    assert stats[TURN_METHOD].p90_s == 4


def test_invalid_json_line_is_reported_without_echoing_content(tmp_path):
    path = tmp_path / "broken.jsonl"
    path.write_text("{}\nprivate-invalid-content\n", encoding="utf-8")
    with pytest.raises(ValueError, match=":2:") as error:
        latency_report([str(path)])
    assert "private-invalid-content" not in str(error.value)


def test_cli_expands_windows_glob_and_returns_json(tmp_path):
    write_rows(tmp_path / "sample-a.jsonl", [{"server_speech_latency_s": 1}])
    write_rows(tmp_path / "sample-b.jsonl", [{"server_speech_latency_s": 3}])
    proc = subprocess.run(
        [sys.executable, "-m", "voice_agent.cli", "latency", str(tmp_path / "*.jsonl"), "--json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc.returncode == 0, proc.stderr
    stats = json.loads(proc.stdout)[SILENCE_METHOD]
    assert stats["count"] == 2 and stats["mean_s"] == 2 and stats["p90_s"] == 3


def test_cli_returns_failure_when_no_measurements_exist(tmp_path):
    path = tmp_path / "transcript.jsonl"
    write_rows(path, [{"role": "user", "ts": 1, "text": "question"}])
    proc = subprocess.run(
        [sys.executable, "-m", "voice_agent.cli", "latency", str(path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc.returncode == 1
    assert "mean=" not in proc.stdout
