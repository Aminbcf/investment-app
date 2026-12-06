"""Abstract BaseLLM interface and shared structured-output / helper logic."""

from __future__ import annotations

import asyncio
import json
import re
import time
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Literal, TypeVar

from pydantic import BaseModel, Field, ValidationError

T = TypeVar("T", bound=BaseModel)
MessageRole = Literal["system", "user", "assistant"]


class LLMError(RuntimeError):
    """Raised when an LLM provider fails or is misconfigured."""


class LLMMessage(BaseModel):
    """Unified chat message representation across all LLM providers."""

    role: MessageRole
    content: str


class LLMConfig(BaseModel):
    """Generation hyperparameters shared across all BaseLLM subclasses."""

    temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    max_tokens: int = Field(default=2500, ge=64, le=32768)
    top_p: float = Field(default=0.95, ge=0.0, le=1.0)
    json_mode: bool = False
    timeout_seconds: float = Field(default=60.0, ge=5.0, le=300.0)


class LLMUsage(BaseModel):
    """Token accounting returned by LLM calls."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class LLMResponse(BaseModel):
    """Normalized response returned by every BaseLLM implementation."""

    content: str
    provider: str
    model: str
    usage: LLMUsage = Field(default_factory=LLMUsage)
    latency_ms: float = 0.0
    raw: Any = Field(default=None, exclude=True)


def extract_json_object(text: str) -> Any:
    """Extract a JSON object or array from raw LLM text or fenced markdown."""
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Empty LLM response when expecting JSON.")

    # Direct parse first
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Strip ```json ... ``` markdown code fences
    fenced = re.search(r"```(?:json)?\s*(\{.*\}|\[.*\])\s*```", cleaned, flags=re.DOTALL)
    if fenced:
        return json.loads(fenced.group(1))

    # Find outermost balanced braces/brackets fallback
    first_obj = cleaned.find("{")
    last_obj = cleaned.rfind("}")
    if first_obj != -1 and last_obj != -1 and last_obj > first_obj:
        return json.loads(cleaned[first_obj : last_obj + 1])

    first_arr = cleaned.find("[")
    last_arr = cleaned.rfind("]")
    if first_arr != -1 and last_arr != -1 and last_arr > first_arr:
        return json.loads(cleaned[first_arr : last_arr + 1])

    raise ValueError(f"Could not locate valid JSON in LLM output: {cleaned[:240]}")


class BaseLLM(ABC):
    """Abstract base class for all Large Language Model providers.

    Subclasses (`GeminiLLM`, `OpenRouterLLM`, `ResilientRouterLLM`, etc.) must
    inherit from `BaseLLM` and implement `provider_name`, `is_configured()`,
    and `_agenerate_impl()`.
    """

    def __init__(
        self,
        model_name: str,
        default_config: LLMConfig | None = None,
    ) -> None:
        self.model_name = model_name
        self.default_config = default_config or LLMConfig()
        self.total_calls: int = 0
        self.total_tokens_used: int = 0

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Identifier of the underlying LLM provider (e.g. 'gemini', 'openrouter')."""

    @abstractmethod
    def is_configured(self) -> bool:
        """Return True if required credentials (API keys) are present."""

    @abstractmethod
    async def _agenerate_impl(
        self,
        messages: list[LLMMessage],
        config: LLMConfig,
    ) -> LLMResponse:
        """Provider-specific async generation implementation."""

    async def _astream_impl(
        self,
        messages: list[LLMMessage],
        config: LLMConfig,
    ) -> AsyncIterator[str]:
        """Provider-specific streaming implementation (defaults to single chunk)."""
        resp = await self._agenerate_impl(messages, config)
        if resp.content:
            yield resp.content

    def _resolve_config(self, config: LLMConfig | None) -> LLMConfig:
        return config if config is not None else self.default_config.model_copy()

    async def agenerate(
        self,
        messages: list[LLMMessage],
        config: LLMConfig | None = None,
    ) -> LLMResponse:
        """Execute an asynchronous chat completion and update telemetry."""
        if not messages:
            raise ValueError("messages must contain at least one LLMMessage.")
        if not self.is_configured():
            raise LLMError(
                f"LLM provider '{self.provider_name}' is not configured (missing API key)."
            )

        resolved_cfg = self._resolve_config(config)
        t0 = time.perf_counter()
        response = await self._agenerate_impl(messages, resolved_cfg)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        if response.latency_ms <= 0:
            response.latency_ms = round(elapsed_ms, 2)

        self.total_calls += 1
        self.total_tokens_used += response.usage.total_tokens
        return response

    def generate(
        self,
        messages: list[LLMMessage],
        config: LLMConfig | None = None,
    ) -> LLMResponse:
        """Synchronous convenience wrapper around `agenerate`."""
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return asyncio.run(self.agenerate(messages, config))

        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(asyncio.run, self.agenerate(messages, config))
            return future.result()

    async def astream(
        self,
        messages: list[LLMMessage],
        config: LLMConfig | None = None,
    ) -> AsyncIterator[str]:
        """Stream text tokens asynchronously from the provider."""
        if not self.is_configured():
            raise LLMError(
                f"LLM provider '{self.provider_name}' is not configured (missing API key)."
            )
        resolved_cfg = self._resolve_config(config)
        self.total_calls += 1
        async for chunk in self._astream_impl(messages, resolved_cfg):
            yield chunk

    async def aask(
        self,
        prompt: str,
        system_prompt: str | None = None,
        config: LLMConfig | None = None,
    ) -> str:
        """Simple prompt -> string helper built on `agenerate`."""
        msgs: list[LLMMessage] = []
        if system_prompt:
            msgs.append(LLMMessage(role="system", content=system_prompt))
        msgs.append(LLMMessage(role="user", content=prompt))
        resp = await self.agenerate(msgs, config=config)
        return resp.content

    def ask(
        self,
        prompt: str,
        system_prompt: str | None = None,
        config: LLMConfig | None = None,
    ) -> str:
        """Synchronous prompt -> string helper."""
        msgs: list[LLMMessage] = []
        if system_prompt:
            msgs.append(LLMMessage(role="system", content=system_prompt))
        msgs.append(LLMMessage(role="user", content=prompt))
        return self.generate(msgs, config=config).content

    async def agenerate_structured(
        self,
        messages: list[LLMMessage],
        schema: type[T],
        config: LLMConfig | None = None,
    ) -> T:
        """Generate a response and validate it into a Pydantic `schema`."""
        cfg = self._resolve_config(config).model_copy(update={"json_mode": True})
        schema_json = json.dumps(schema.model_json_schema(), indent=2)
        schema_instruction = (
            "Respond strictly with valid JSON conforming to the following JSON Schema. "
            "Do not include markdown commentary outside the JSON object.\n"
            f"JSON Schema:\n{schema_json}"
        )

        augmented = list(messages)
        if augmented and augmented[0].role == "system":
            augmented[0] = LLMMessage(
                role="system",
                content=f"{augmented[0].content}\n\n{schema_instruction}",
            )
        else:
            augmented.insert(0, LLMMessage(role="system", content=schema_instruction))

        resp = await self.agenerate(augmented, config=cfg)
        try:
            parsed = extract_json_object(resp.content)
            return schema.model_validate(parsed)
        except (ValueError, ValidationError) as first_err:
            # Single self-healing retry with explicit validation feedback
            retry_msgs = augmented + [
                LLMMessage(role="assistant", content=resp.content),
                LLMMessage(
                    role="user",
                    content=(
                        f"Your previous JSON failed validation: {first_err}. "
                        "Return ONLY a corrected valid JSON object matching the schema."
                    ),
                ),
            ]
            retry_resp = await self.agenerate(retry_msgs, config=cfg)
            parsed_retry = extract_json_object(retry_resp.content)
            return schema.model_validate(parsed_retry)

    def stats(self) -> dict[str, Any]:
        """Return runtime metadata and usage statistics for this LLM instance."""
        return {
            "provider": self.provider_name,
            "model": self.model_name,
            "configured": self.is_configured(),
            "total_calls": self.total_calls,
            "total_tokens_used": self.total_tokens_used,
        }
