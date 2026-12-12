"""Print measured session statistics. Does not infer correctness from latency."""

from __future__ import annotations

import json
from pathlib import Path

from voice_agent.config import PROJECT_ROOT
from voice_agent.latency import SILENCE_METHOD, latency_report


def main() -> None:
    rows = []
    for path in sorted((PROJECT_ROOT / "logs").glob("session-*.json")):
        settings = json.loads(path.read_text(encoding="utf-8"))
        timing = Path(path.parent / f"timing-{settings['session']}.jsonl")
        samples = (
            [json.loads(line) for line in timing.read_text(encoding="utf-8").splitlines()]
            if timing.exists()
            else []
        )
        values = [s["server_speech_latency_s"] for s in samples if "server_speech_latency_s" in s]
        stats = latency_report([str(timing)]) if timing.exists() else {}
        silence = stats.get(SILENCE_METHOD)
        rows.append(
            {
                "session": settings["session"],
                "profile": settings["profile"],
                "samples": len(values),
                "mean_server_speech_latency_s": round(silence.mean_s, 3) if silence else None,
                "p90_server_speech_latency_s": round(silence.p90_s, 3) if silence else None,
                "methods": {method: result.as_dict() for method, result in stats.items()},
                "latencies_s": values,
            }
        )
    print(json.dumps({"sessions": rows, "browser_playback_delay_included": False}, indent=2))


if __name__ == "__main__":
    main()
