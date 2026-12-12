"""Opt-in real API regression of tool selection and guarded FAQ answers (text only)."""

from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from loguru import logger
from openai import OpenAI

from voice_agent.config import PROJECT_ROOT, load_config
from voice_agent.evaluation import load_cases
from voice_agent.grounding import PIPELINE_REVISION, GroundingState, speech_answer
from voice_agent.knowledge import KnowledgeBase
from voice_agent.prompts import build_system_prompt
from voice_agent.tools import SEARCH_KNOWLEDGE, knowledge_tool_schema, search_knowledge


def main() -> None:
    logger.remove()  # Keep optional API-check output machine-readable under PowerShell redirection.
    cfg = load_config()
    cfg.validate()
    if cfg.llm_provider != "openai":
        raise ValueError("This opt-in check uses the configured OpenAI-compatible LLM only.")
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    cases = load_cases(PROJECT_ROOT / "eval" / "questions.json")
    by_heading = {entry.question: speech_answer(entry.answer) for entry in kb.entries}
    client = OpenAI(
        api_key=cfg.api_key("openai"),
        base_url=cfg.llm_base_url or None,
        timeout=30,
        max_retries=1,
    )

    def check(item):
        number, case = item
        state = GroundingState(cfg)
        state.begin(number, case.question)
        messages = [
            {"role": "system", "content": build_system_prompt(cfg)},
            {"role": "user", "content": case.question},
        ]
        found_headings = []
        generated = ""
        started = time.perf_counter()
        for _ in range(4):
            response = client.chat.completions.create(
                model=cfg.model_for("llm"),
                messages=messages,
                tools=[{"type": "function", "function": knowledge_tool_schema().to_default_dict()}],
                tool_choice="none" if state.smalltalk or state.tool_attempted else "required",
                temperature=cfg.llm_temperature,
                max_tokens=cfg.llm_max_tokens,
            )
            message = response.choices[0].message
            if not message.tool_calls:
                generated = message.content or ""
                break
            calls = [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments,
                    },
                }
                for call in message.tool_calls
            ]
            messages.append({"role": "assistant", "content": message.content, "tool_calls": calls})
            for call in message.tool_calls:
                if call.function.name != SEARCH_KNOWLEDGE:
                    raise ValueError("Unexpected tool in model response")
                arguments = json.loads(call.function.arguments)
                result = search_knowledge(kb, cfg, arguments.get("query", ""))
                state.accept(result)
                if result["results"]:
                    found_headings.append(result["results"][0]["question"])
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": json.dumps(result, ensure_ascii=False),
                    }
                )
        else:
            raise ValueError("Tool loop did not finish within four requests")
        reply = state.reply(generated)
        expected = by_heading[case.expect] if case.expect is not None else state.not_found
        passed = reply == expected
        print(f"case {number}: {'PASS' if passed else 'FAIL'}", flush=True)
        return {
            "case_id": number,
            "expected_heading": case.expect,
            "retrieved_headings": found_headings,
            "passed": passed,
            "guard_replaced_model_text": reply != generated,
            "text_api_duration_s": round(time.perf_counter() - started, 3),
        }

    try:
        with ThreadPoolExecutor(max_workers=3) as pool:
            results = list(pool.map(check, enumerate(cases, 1)))
    finally:
        client.close()
    report = {
        "mode": "real_api_text_only_not_micro_or_tts",
        "pipeline_revision": PIPELINE_REVISION,
        "model": cfg.model_for("llm"),
        "total": len(results),
        "passed": sum(row["passed"] for row in results),
        "results": results,
    }
    output = PROJECT_ROOT / "report" / "grounding-regression.json"
    Path(output).write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Text-only guarded accuracy: {report['passed']}/{report['total']}")
    if report["passed"] != report["total"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
