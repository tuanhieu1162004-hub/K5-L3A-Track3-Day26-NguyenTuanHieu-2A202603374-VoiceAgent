from __future__ import annotations

import asyncio
import json

import pytest
from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    InterruptionFrame,
    UserStoppedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from voice_agent.config import load_config
from voice_agent.latency import SILENCE_METHOD, TURN_METHOD, latency_report
from voice_agent.measurements import (
    SessionMeasurements,
    build_latency_observer,
    build_turn_latency_observer,
)
from voice_agent.transcript import TranscriptLogger, read_transcript


def test_session_settings_exclude_secrets_and_keep_profile(base_env, tmp_path):
    cfg = load_config(base_env)
    SessionMeasurements("sample", cfg, "patient", tmp_path)
    raw = (tmp_path / "session-sample.json").read_text(encoding="utf-8")
    assert cfg.api_key("openai") not in raw
    assert "api_key" not in raw.lower()
    assert json.loads(raw)["profile"] == "patient"
    assert json.loads(raw)["vad_stop_secs"] == cfg.vad_stop_secs


def test_no_samples_until_actual_valid_latency(base_env, tmp_path):
    measurements = SessionMeasurements("sample", load_config(base_env), log_dir=tmp_path)
    for value in (-1, float("nan"), float("inf")):
        measurements.record_latency(value)
    assert not measurements.path.exists()


async def test_observer_records_silence_to_first_speech_once(base_env, tmp_path):
    measurements = SessionMeasurements("sample", load_config(base_env), log_dir=tmp_path)
    observer = build_latency_observer(measurements, time_source=lambda: 102.0)
    source = FrameProcessor(name="test-source")

    async def push(frame):
        await observer.on_push_frame(
            FramePushed(
                source=source,
                destination=source,
                frame=frame,
                direction=FrameDirection.DOWNSTREAM,
                timestamp=0,
            )
        )

    # A greeting is not a response to user speech and must not count.
    await push(BotStartedSpeakingFrame())
    await asyncio.sleep(0)
    assert not measurements.path.exists()
    await push(VADUserStoppedSpeakingFrame(timestamp=100.6, stop_secs=0.6))
    await push(BotStartedSpeakingFrame())
    await push(BotStartedSpeakingFrame())
    await asyncio.sleep(0)
    rows = [json.loads(line) for line in measurements.path.read_text().splitlines()]
    assert len(rows) == 1
    assert rows[0]["server_speech_latency_s"] == pytest.approx(2.0)
    await observer.cleanup()


def test_measurement_is_written_to_transcript_and_deduplicates(base_env, tmp_path):
    transcript = TranscriptLogger("sample", tmp_path)
    measurements = SessionMeasurements(
        "sample", load_config(base_env), log_dir=tmp_path, transcript=transcript
    )
    measurements.record_latency(2.5)
    row = read_transcript(transcript.path)[0]
    assert row["role"] == "metric" and row["server_speech_latency_s"] == 2.5
    stats = latency_report([str(tmp_path / "*.jsonl")])
    assert stats[SILENCE_METHOD].count == 1


async def test_turn_observer_ignores_greeting_and_duplicate_hops(base_env, tmp_path):
    measurements = SessionMeasurements("sample", load_config(base_env), log_dir=tmp_path)
    times = iter([10.0, 12.5])
    observer = build_turn_latency_observer(measurements, time_source=lambda: next(times))
    source = FrameProcessor(name="test-source")

    async def push(frame, first=True, direction=FrameDirection.DOWNSTREAM):
        await observer.on_push_frame(
            FramePushed(source, source, frame, direction, timestamp=0, first_push=first)
        )

    await push(BotStartedSpeakingFrame())
    await push(UserStoppedSpeakingFrame(), direction=FrameDirection.UPSTREAM)
    assert not measurements.path.exists()
    await push(UserStoppedSpeakingFrame())
    await push(UserStoppedSpeakingFrame(), first=False)
    await push(BotStartedSpeakingFrame())
    await push(BotStartedSpeakingFrame())
    stats = latency_report([str(measurements.path)])[TURN_METHOD]
    assert stats.count == 1 and stats.mean_s == 2.5
    row = json.loads(measurements.path.read_text())
    assert row["bot_started_at"] >= row["user_turn_stopped_at"]
    await observer.cleanup()


async def test_interruption_discards_abandoned_turn_measurement(base_env, tmp_path):
    measurements = SessionMeasurements("sample", load_config(base_env), log_dir=tmp_path)
    observer = build_turn_latency_observer(measurements)
    source = FrameProcessor(name="test-source")
    for frame in [UserStoppedSpeakingFrame(), InterruptionFrame(), BotStartedSpeakingFrame()]:
        await observer.on_push_frame(
            FramePushed(source, source, frame, FrameDirection.DOWNSTREAM, timestamp=0)
        )
    assert not measurements.path.exists()
    await observer.cleanup()
