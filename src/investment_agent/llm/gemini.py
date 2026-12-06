"""Google Gemini Console / AI Studio LLM implementation (`Interactions API`) inheriting from BaseLLM."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

from google import genai

from investment_agent.llm.base import (
    BaseLLM,
    LLMConfig,
    LLMError,
    LLMMessage,
    LLMResponse,
    LLMUsage,
)

LEGACY_GEMINI_PREFIXES = ("gemini-2.5-", "gemini-2.0-", "gemini-1.5-")
DEFAULT_GEMINI_MODEL = "gemini-4-hydrogen"


def normalize_gemini_model(model_name: str) -> str:
    """Ensure deprecated pre-Gemini-4 models map cleanly to `gemini-4-hydrogen`."""
    cleaned = (model_name or DEFAULT_GEMINI_MODEL).strip()
    if cleaned.startswith(LEGACY_GEMINI_PREFIXES):
        return DEFAULT_GEMINI_MODEL
    return cleaned


class GeminiLLM(BaseLLM):
    """Google Gemini API provider (`google-genai` GA Interactions API) inheriting from `BaseLLM`."""

    def __init__(
        self,
        api_key: str,
        model_name: str = DEFAULT_GEMINI_MODEL,
        default_config: LLMConfig | None = None,
    ) -> None:
        super().__init__(
            model_name=normalize_gemini_model(model_name),
            default_config=default_config,
        )
        self._api_key = (api_key or "").strip()

    @property
    def provider_name(self) -> str:
        return "gemini"

    def is_configured(self) -> bool:
        return bool(self._api_key)

    def _build_client(self) -> genai.Client:
        if not self._api_key:
            raise LLMError("GEMINI_API_KEY is not configured.")
        return genai.Client(api_key=self._api_key)

    def _build_interaction_kwargs(
        self,
        messages: list[LLMMessage],
        config: LLMConfig,
    ) -> dict[str, Any]:
        """Build kwargs for `client.aio.interactions.create(...)`."""
        system_parts: list[str] = []
        steps: list[dict[str, Any]] = []

        for msg in messages:
            if msg.role == "system":
                system_parts.append(msg.content)
            elif msg.role == "assistant":
                steps.append(
                    {
                        "type": "model_output",
                        "content": [{"type": "text", "text": msg.content}],
                    }
                )
            else:
                steps.append(
                    {
                        "type": "user_input",
                        "content": [{"type": "text", "text": msg.content}],
                    }
                )

        if not steps:
            steps.append(
                {
                    "type": "user_input",
                    "content": [{"type": "text", "text": "\n\n".join(system_parts) or "Hello"}],
                }
            )
            system_parts = []

        # Single user turn can pass concise string directly; multi-turn passes typed steps
        if len(steps) == 1 and steps[0]["type"] == "user_input":
            interaction_input: Any = steps[0]["content"][0]["text"]
        else:
            interaction_input = steps

        kwargs: dict[str, Any] = {
            "model": self.model_name,
            "input": interaction_input,
            "store": False,
            "generation_config": {
                "temperature": config.temperature,
                "top_p": config.top_p,
                "max_output_tokens": config.max_tokens,
            },
        }
        if system_parts:
            kwargs["system_instruction"] = "\n\n".join(system_parts)
        if config.json_mode:
            kwargs["response_format"] = {
                "type": "text",
                "mime_type": "application/json",
            }
        return kwargs

    async def _agenerate_impl(
        self,
        messages: list[LLMMessage],
        config: LLMConfig,
    ) -> LLMResponse:
        client = self._build_client()
        kwargs = self._build_interaction_kwargs(messages, config)
        try:
            interaction = await client.aio.interactions.create(
                **kwargs,
                timeout=config.timeout_seconds,
            )
        except Exception as exc:
            raise LLMError(f"Gemini Interactions API failed ({self.model_name}): {exc}") from exc

        text = getattr(interaction, "output_text", None) or ""
        usage_obj = getattr(interaction, "usage", None)
        prompt_toks = getattr(usage_obj, "total_input_tokens", 0) or 0
        comp_toks = getattr(usage_obj, "total_output_tokens", 0) or 0
        total_toks = getattr(usage_obj, "total_tokens", 0) or (prompt_toks + comp_toks)

        return LLMResponse(
            content=text,
            provider=self.provider_name,
            model=self.model_name,
            usage=LLMUsage(
                prompt_tokens=int(prompt_toks),
                completion_tokens=int(comp_toks),
                total_tokens=int(total_toks),
            ),
            raw=interaction,
        )

    async def _astream_impl(
        self,
        messages: list[LLMMessage],
        config: LLMConfig,
    ) -> AsyncIterator[str]:
        client = self._build_client()
        kwargs = self._build_interaction_kwargs(messages, config)
        try:
            stream = await client.aio.interactions.create(
                **kwargs,
                stream=True,
                timeout=config.timeout_seconds,
            )
            async for event in stream:
                if getattr(event, "event_type", None) == "step.delta":
                    delta = getattr(event, "delta", None)
                    if getattr(delta, "type", None) == "text" and getattr(delta, "text", None):
                        yield str(delta.text)
        except Exception as exc:
            raise LLMError(f"Gemini streaming failed ({self.model_name}): {exc}") from exc
