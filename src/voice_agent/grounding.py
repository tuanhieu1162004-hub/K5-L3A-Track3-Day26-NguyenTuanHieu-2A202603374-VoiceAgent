"""Restrict spoken knowledge answers to the current turn's retrieved KB content."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from .config import AgentConfig
from .knowledge import normalize
from .prompts import NOT_FOUND_REPLY

PIPELINE_REVISION = "grounded_faq_v5"


def speech_answer(answer: str) -> str:
    """Remove source annotations/Markdown without changing Git flags or conditions."""
    lines = [
        line
        for line in answer.splitlines()
        if not re.match(r"^\s*Nguồn:\s*https?://", line, re.IGNORECASE)
    ]
    return " ".join(" ".join(lines).replace("`", "").split())


@dataclass
class GroundingState:
    cfg: AgentConfig
    turn_key: object = None
    answers: list[str] = field(default_factory=list)
    smalltalk: str = ""
    missing: bool = False
    tool_attempted: bool = False
    question: str = ""
    init_tracking_mismatch: bool = False

    @property
    def not_found(self) -> str:
        return NOT_FOUND_REPLY.get(self.cfg.language, NOT_FOUND_REPLY["en"])

    def begin(self, key: object, question: str) -> None:
        if key == self.turn_key:
            return
        self.turn_key = key
        self.answers.clear()
        self.missing = False
        self.tool_attempted = False
        self.question = question
        self.init_tracking_mismatch = False
        self.smalltalk = ""
        query = normalize(question)
        if query in {"", "xin chao", "chao", "hello", "hi"}:
            self.smalltalk = self.cfg.greeting or (
                f"Xin chào, mình là {self.cfg.agent_name}. Bạn muốn hỏi gì?"
                if self.cfg.language == "vi"
                else f"Hello, I'm {self.cfg.agent_name}."
            )
        elif query in {"cam on", "cam on ban", "thanks", "thank you"}:
            self.smalltalk = (
                "Rất vui được giúp bạn." if self.cfg.language == "vi" else "You're welcome."
            )
        elif query in {"tam biet", "bye", "goodbye"}:
            self.smalltalk = "Tạm biệt bạn." if self.cfg.language == "vi" else "Goodbye."

    def accept(self, result: dict[str, Any]) -> None:
        self.tool_attempted = True
        if not result.get("found") or not result.get("results"):
            self.missing = True
            return
        # Keep the best result of each tool call, exactly as stored in the KB.
        answer = speech_answer(result["results"][0]["answer"])
        # A recognisable command alone is not enough: init's FAQ cannot answer
        # a question about already-tracked files. Ask rather than silently
        # changing the transcript or guessing that the speaker meant gitignore.
        question = normalize(self.question)
        if re.search(r"\bgit init\b", normalize(answer)) and re.search(
            r"\b(?:theo doi|tracked|tracking)\b", question
        ):
            self.init_tracking_mismatch = True
            return
        if answer and answer not in self.answers:
            self.answers.append(answer)

    def reply(self, generated: str) -> str:
        if self.answers:
            pieces = [*self.answers, self.not_found] if self.missing else self.answers
            return " ".join(pieces)
        if self.smalltalk:
            return self.smalltalk
        if self.init_tracking_mismatch:
            return (
                "Bạn đang hỏi về khởi tạo kho bằng git init hay bỏ qua file bằng gitignore?"
                if self.cfg.language == "vi"
                else "Do you mean initializing a repository with git init or ignoring files "
                "with gitignore?"
            )
        query = normalize(generated)
        if query.startswith(
            (
                "ban co the noi ro",
                "ban vui long noi lai",
                "ban muon hoi",
                "minh chua nghe ro",
                "could you clarify",
            )
        ):
            return (
                "Bạn có thể nói rõ hơn tên lệnh hoặc thao tác Git bạn muốn hỏi không?"
                if self.cfg.language == "vi"
                else "Could you clarify the command or topic?"
            )
        return self.not_found


def build_grounding_processors(state: GroundingState):
    from pipecat.frames.frames import (
        FunctionCallsStartedFrame,
        InterruptionFrame,
        LLMContextFrame,
        LLMFullResponseEndFrame,
        LLMFullResponseStartFrame,
        LLMTextFrame,
    )
    from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

    class TurnTracker(FrameProcessor):
        async def process_frame(self, frame, direction):
            await super().process_frame(frame, direction)
            if direction == FrameDirection.DOWNSTREAM and isinstance(frame, LLMContextFrame):
                messages = frame.context.messages
                last_user = next(
                    (
                        (i, message)
                        for i, message in reversed(list(enumerate(messages)))
                        if isinstance(message, dict) and message.get("role") == "user"
                    ),
                    None,
                )
                if last_user is not None:
                    index, message = last_user
                    content = message.get("content", "")
                    if isinstance(content, list):
                        content = " ".join(
                            part.get("text", "") for part in content if isinstance(part, dict)
                        )
                    state.begin((id(frame.context), index, str(content)), str(content))
                else:
                    state.begin((id(frame.context), "greeting"), "")
                # First inference must retrieve; after the tool round allow a final answer,
                # rather than relying on a prompt or forcing an endless tool loop.
                frame.context.set_tool_choice(
                    "none" if state.smalltalk or state.tool_attempted else "required"
                )
            await self.push_frame(frame, direction)

    class AnswerGuard(FrameProcessor):
        def __init__(self):
            super().__init__()
            self.parts: list[str] = []
            self.requested_tools = False

        async def process_frame(self, frame, direction):
            await super().process_frame(frame, direction)
            if direction != FrameDirection.DOWNSTREAM:
                await self.push_frame(frame, direction)
                return
            if isinstance(frame, LLMFullResponseStartFrame):
                self.parts.clear()
                self.requested_tools = False
            elif isinstance(frame, FunctionCallsStartedFrame):
                self.requested_tools = True
            elif isinstance(frame, LLMTextFrame):
                self.parts.append(frame.text)
                return
            elif isinstance(frame, InterruptionFrame):
                self.parts.clear()
                self.requested_tools = False
            elif isinstance(frame, LLMFullResponseEndFrame):
                if self.parts and not self.requested_tools:
                    await self.push_frame(LLMTextFrame(state.reply("".join(self.parts))), direction)
                self.parts.clear()
            await self.push_frame(frame, direction)

    return TurnTracker(), AnswerGuard()
