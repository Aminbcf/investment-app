"""LLM router and factory supporting Gemini + OpenRouter with automatic failover."""

from __future__ import annotations

from collections.abc import AsyncIterator

from investment_agent.config import AppSettings
from investment_agent.llm.base import (
    BaseLLM,
    LLMConfig,
    LLMError,
    LLMMessage,
    LLMResponse,
)
from investment_agent.llm.gemini import GeminiLLM
from investment_agent.llm.openrouter import OpenRouterLLM


class ResilientRouterLLM(BaseLLM):
    """Composite LLM inheriting from `BaseLLM` that routes to primary and falls back cleanly."""

    def __init__(
        self,
        primary: BaseLLM,
        fallback: BaseLLM | None = None,
        default_config: LLMConfig | None = None,
    ) -> None:
        super().__init__(
            model_name=primary.model_name,
            default_config=default_config or primary.default_config,
        )
        self.primary = primary
        self.fallback = fallback
        self.last_used_provider: str = primary.provider_name

    @property
    def provider_name(self) -> str:
        if self.primary.is_configured():
            return self.primary.provider_name
        if self.fallback and self.fallback.is_configured():
            return self.fallback.provider_name
        return self.primary.provider_name

    def is_configured(self) -> bool:
        return self.primary.is_configured() or bool(
            self.fallback and self.fallback.is_configured()
        )

    def _ordered_candidates(self) -> list[BaseLLM]:
        candidates: list[BaseLLM] = []
        if self.primary.is_configured():
            candidates.append(self.primary)
        if self.fallback and self.fallback.is_configured():
            candidates.append(self.fallback)
        return candidates

    async def _agenerate_impl(
        self,
        messages: list[LLMMessage],
        config: LLMConfig,
    ) -> LLMResponse:
        candidates = self._ordered_candidates()
        if not candidates:
            raise LLMError(
                "Neither GEMINI_API_KEY nor OPENROUTER_API_KEY is configured."
            )

        errors: list[str] = []
        for llm in candidates:
            try:
                resp = await llm.agenerate(messages, config=config)
                self.last_used_provider = llm.provider_name
                self.model_name = llm.model_name
                return resp
            except Exception as exc:
                errors.append(f"{llm.provider_name}({llm.model_name}): {exc}")

        raise LLMError("All configured LLM providers failed: " + " | ".join(errors))

    async def _astream_impl(
        self,
        messages: list[LLMMessage],
        config: LLMConfig,
    ) -> AsyncIterator[str]:
        candidates = self._ordered_candidates()
        if not candidates:
            raise LLMError(
                "Neither GEMINI_API_KEY nor OPENROUTER_API_KEY is configured."
            )

        last_err: Exception | None = None
        for llm in candidates:
            try:
                async for token in llm.astream(messages, config=config):
                    yield token
                self.last_used_provider = llm.provider_name
                return
            except Exception as exc:
                last_err = exc
        raise LLMError(f"Streaming failed across all providers: {last_err}")


def create_llm(
    settings: AppSettings,
    provider: str | None = None,
    model: str | None = None,
    with_fallback: bool = True,
) -> BaseLLM:
    """Instantiate a `BaseLLM` subclass (`GeminiLLM`, `OpenRouterLLM`, or `ResilientRouterLLM`)."""
    chosen = (provider or settings.default_llm_provider or "gemini").lower().strip()

    gemini = GeminiLLM(
        api_key=settings.gemini_api_key,
        model_name=model if (model and chosen == "gemini") else settings.gemini_model,
    )
    openrouter = OpenRouterLLM(
        api_key=settings.openrouter_api_key,
        model_name=model if (model and chosen == "openrouter") else settings.openrouter_model,
        site_url=settings.openrouter_site_url,
        app_name=settings.openrouter_app_name,
    )

    if chosen == "openrouter":
        primary, secondary = openrouter, gemini
    elif chosen == "gemini":
        primary, secondary = gemini, openrouter
    else:
        raise ValueError(f"Unsupported LLM provider '{chosen}'. Expected 'gemini' or 'openrouter'.")

    if not with_fallback:
        return primary
    return ResilientRouterLLM(primary=primary, fallback=secondary)
