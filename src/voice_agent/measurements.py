"""Local session settings and server speech latency; never stores credentials."""

from __future__ import annotations

import hashlib
import json
import math
import time
from importlib.metadata import version
from pathlib import Path

from .config import AgentConfig
from .grounding import PIPELINE_REVISION
from .latency import SILENCE_METHOD, TURN_METHOD
from .prompts import build_system_prompt
from .transcript import LOG_DIR, TranscriptLogger


class SessionMeasurements:
    def __init__(
        self,
        session: str,
        cfg: AgentConfig,
        profile: str = "manual",
        log_dir: Path = LOG_DIR,
        transcript: TranscriptLogger | None = None,
    ):
        log_dir.mkdir(parents=True, exist_ok=True)
        self.session = session
        self.path = log_dir / f"timing-{session}.jsonl"
        self.count = 0
        self.turn_count = 0
        self.transcript = transcript
        # Explicit allowlist: no API key, endpoint, persona or user text.
        settings = {
            "session": session,
            "profile": profile,
            "created_at": time.time(),
            "pipecat_version": version("pipecat-ai"),
            "pipeline_revision": PIPELINE_REVISION,
            "stt_prompt_enabled": bool(cfg.stt_prompt),
            "stt_prompt_sha256": hashlib.sha256(cfg.stt_prompt.encode("utf-8")).hexdigest(),
            "system_prompt_sha256": hashlib.sha256(
                build_system_prompt(cfg).encode("utf-8")
            ).hexdigest(),
            "knowledge_sha256": hashlib.sha256(cfg.knowledge_path.read_bytes()).hexdigest(),
            "stt": f"{cfg.stt_provider}:{cfg.model_for('stt')}",
            "llm": f"{cfg.llm_provider}:{cfg.model_for('llm')}",
            "tts": f"{cfg.tts_provider}:{cfg.model_for('tts')}",
            "language": cfg.language,
            "voice": cfg.tts_voice,
            "tts_speed": cfg.tts_speed,
            "max_tokens": cfg.llm_max_tokens,
            "temperature": cfg.llm_temperature,
            "vad_stop_secs": cfg.vad_stop_secs,
            "vad_confidence": cfg.vad_confidence,
            "allow_interruptions": cfg.allow_interruptions,
            "kb_top_k": cfg.kb_top_k,
            "kb_min_score": cfg.kb_min_score,
        }
        (log_dir / f"session-{session}.json").write_text(
            json.dumps(settings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    def record_latency(self, seconds: float) -> None:
        if not math.isfinite(seconds) or seconds < 0:
            return
        self.count += 1
        row = {
            "session": self.session,
            "sample": self.count,
            "ts": time.time(),
            "server_speech_latency_s": round(seconds, 6),
            "method": SILENCE_METHOD,
        }
        self._write_metric(row)

    def record_turn_latency(
        self, seconds: float, *, user_stopped_at: float, bot_started_at: float
    ) -> None:
        if not math.isfinite(seconds) or seconds < 0:
            return
        self.turn_count += 1
        self._write_metric(
            {
                "session": self.session,
                "sample": self.turn_count,
                "ts": bot_started_at,
                "turn_end_to_bot_speech_s": round(seconds, 6),
                "user_turn_stopped_at": user_stopped_at,
                "bot_started_at": bot_started_at,
                "method": TURN_METHOD,
            }
        )

    def _write_metric(self, row: dict) -> None:
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
        if self.transcript is not None:
            self.transcript.write("metric", "response_latency", **row)


def build_latency_observer(measurements: SessionMeasurements, **kwargs):
    from pipecat.observers.user_bot_latency_observer import UserBotLatencyObserver

    observer = UserBotLatencyObserver(**kwargs)

    @observer.event_handler("on_latency_measured")
    async def on_latency_measured(observer, latency_seconds):
        measurements.record_latency(latency_seconds)

    return observer


def build_turn_latency_observer(measurements: SessionMeasurements, time_source=time.monotonic):
    """Advanced C: turn-release to first server speech, distinct from VAD silence."""
    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        InterruptionFrame,
        UserStoppedSpeakingFrame,
        VADUserStartedSpeakingFrame,
    )
    from pipecat.observers.base_observer import BaseObserver
    from pipecat.processors.frame_processor import FrameDirection

    class TurnLatencyObserver(BaseObserver):
        def __init__(self):
            super().__init__(observe_every_push=False)
            self.stopped: tuple[float, float] | None = None

        async def on_push_frame(self, data):
            if data.direction != FrameDirection.DOWNSTREAM or not data.first_push:
                return
            if isinstance(data.frame, (VADUserStartedSpeakingFrame, InterruptionFrame)):
                self.stopped = None
            elif isinstance(data.frame, UserStoppedSpeakingFrame):
                self.stopped = (time_source(), time.time())
            elif isinstance(data.frame, BotStartedSpeakingFrame) and self.stopped is not None:
                started_mono, started_wall = time_source(), time.time()
                stopped_mono, stopped_wall = self.stopped
                self.stopped = None
                measurements.record_turn_latency(
                    started_mono - stopped_mono,
                    user_stopped_at=stopped_wall,
                    bot_started_at=started_wall,
                )

    return TurnLatencyObserver()
