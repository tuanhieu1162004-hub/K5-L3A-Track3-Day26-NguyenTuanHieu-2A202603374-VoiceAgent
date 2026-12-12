"""Read real latency records without loading providers, configuration or API keys."""

from __future__ import annotations

import glob
import json
import math
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import mean

SILENCE_METHOD = "pipecat_user_silence_to_bot_speech"
TURN_METHOD = "user_turn_end_to_bot_speech"
METRICS = {
    "server_speech_latency_s": SILENCE_METHOD,
    "turn_end_to_bot_speech_s": TURN_METHOD,
}


@dataclass(frozen=True)
class LatencyStats:
    count: int
    mean_s: float
    p90_s: float
    min_s: float
    max_s: float

    def as_dict(self) -> dict[str, int | float]:
        return asdict(self)


def summarize_latency(values: list[float]) -> LatencyStats:
    """p90 uses nearest rank: sorted_values[ceil(0.9 * n) - 1]."""
    if not values:
        raise ValueError("Không có mẫu latency")
    if any(
        isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x < 0
        for x in values
    ):
        raise ValueError("Latency phải là số hữu hạn, không âm")
    ordered = sorted(values)
    return LatencyStats(
        count=len(ordered),
        mean_s=mean(ordered),
        p90_s=ordered[math.ceil(0.9 * len(ordered)) - 1],
        min_s=ordered[0],
        max_s=ordered[-1],
    )


def _read_records(path: Path) -> list:
    try:
        if path.suffix == ".jsonl":
            records = []
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if line.strip():
                    try:
                        records.append(json.loads(line))
                    except json.JSONDecodeError as exc:
                        raise ValueError(f"{path}:{number}: JSON không hợp lệ") from exc
            return records
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: JSON không hợp lệ") from exc
    # The reviewed evaluation artifact contains only the selected first attempts.
    if not isinstance(raw, dict) or not isinstance(raw.get("results"), list):
        raise ValueError(f"{path}: cần JSONL hoặc báo cáo có danh sách results")
    if not all(isinstance(row, dict) for row in raw["results"]):
        raise ValueError(f"{path}: results phải chứa các object")
    return [
        row[field]
        for row in raw["results"]
        for field in ("server_latency_sample", "turn_latency_sample")
        if row.get(field) is not None
    ]


def latency_report(patterns: list[str]) -> dict[str, LatencyStats]:
    """Expand Windows globs and deduplicate copies in timing files/transcripts."""
    paths: dict[Path, None] = {}
    for pattern in patterns:
        matches = glob.glob(pattern)
        if not matches:
            raise ValueError(f"Không tìm thấy file: {pattern}")
        for name in matches:
            path = Path(name).resolve()
            if not path.is_file():
                raise ValueError(f"Không phải file: {name}")
            paths[path] = None
    groups: dict[str, list[float]] = defaultdict(list)
    seen: dict[tuple[str, str, int], float] = {}
    for path in paths:
        for record in _read_records(path):
            if not isinstance(record, dict):
                raise ValueError(f"{path}: mỗi bản ghi phải là object")
            fields = [field for field in METRICS if field in record]
            if not fields:
                continue  # User/assistant text and greetings are not timing measurements.
            if len(fields) != 1:
                raise ValueError(f"{path}: một bản ghi chỉ chứa một loại latency")
            field = fields[0]
            method = METRICS[field]
            if record.get("method", method) != method:
                raise ValueError(f"{path}: method không khớp loại latency")
            value = record[field]
            summarize_latency([value])  # Validate; do not silently discard bad measurements.
            session, sample = record.get("session"), record.get("sample")
            if isinstance(session, str) and type(sample) is int:
                key = (session, method, sample)
                if key in seen:
                    if seen[key] != value:
                        raise ValueError(f"{path}: bản sao của cùng một mẫu có latency khác nhau")
                    continue
                seen[key] = value
            groups[method].append(value)
    return {method: summarize_latency(values) for method, values in sorted(groups.items())}
