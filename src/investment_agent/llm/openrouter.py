"""OpenRouter LLM implementation inheriting from BaseLLM."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any

import httpx

from investment_agent.llm.base import (
    BaseLLM,
    LLMConfig,
    LLMError,
    LLMMessage,
    LLMResponse,
    LLMUsage,
)

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"


class OpenRouterLLM(BaseLLM):
    """OpenRouter multi-model provider inheriting from `BaseLLM`."""

    def __init__(
        self,
        api_key: str,
        model_name: str = "openai/gpt-4o-mini",
        site_url: str = "http://localhost:8000",
        app_name: str = "PersonalInvestmentAgent",
        base_url: str = OPENROUTER_API_URL,
        default_config: LLMConfig | None = None,
    ) -> None:
        super().__init__(model_name=model_name, default_config=default_config)
        self._api_key = (api_key or "").strip()
        self.site_url = site_url
        self.app_name = app_name
        self.base_url = base_url

    @property
    def provider_name(self) -> str:
        return "openrouter"

    def is_configured(self) -> bool:
        return bool(self._api_key)

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": self.site_url,
            "X-Title": self.app_name,
        }

    def _build_payload(
        self,
        messages: list[LLMMessage],
        config: LLMConfig,
        *,
        stream: bool = False,
        include_json_format: bool = True,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self.model_name,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": config.temperature,
            "top_p": config.top_p,
            "max_tokens": config.max_tokens,
            "stream": stream,
        }
        if config.json_mode and include_json_format:
            payload["response_format"] = {"type": "json_object"}
        return payload

    async def _agenerate_impl(
        self,
        messages: list[LLMMessage],
        config: LLMConfig,
    ) -> LLMResponse:
        payload = self._build_payload(messages, config, stream=False, include_json_format=True)

        async with httpx.AsyncClient(timeout=config.timeout_seconds) as client:
            try:
                resp = await client.post(self.base_url, headers=self._headers(), json=payload)
                # Some OpenRouter upstream models reject response_format={"type":"json_object"}
                if resp.status_code == 400 and config.json_mode:
                    fallback_payload = self._build_payload(
                        messages, config, stream=False, include_json_format=False
                    )
                    resp = await client.post(
                        self.base_url, headers=self._headers(), json=fallback_payload
                    )
                resp.raise_for_status()
                data = resp.json()
            except httpx.HTTPStatusError as exc:
                body = exc.response.text[:400] if exc.response is not None else str(exc)
                raise LLMError(
                    f"OpenRouter HTTP {exc.response.status_code} ({self.model_name}): {body}"
                ) from exc
            except Exception as exc:
                raise LLMError(f"OpenRouter request failed ({self.model_name}): {exc}") from exc

        choices = data.get("choices") or []
        if not choices:
            raise LLMError(f"OpenRouter returned no choices: {data}")

        message_obj = choices[0].get("message") or {}
        content = message_obj.get("content") or ""
        usage_raw = data.get("usage") or {}
        prompt_toks = int(usage_raw.get("prompt_tokens") or 0)
        comp_toks = int(usage_raw.get("completion_tokens") or 0)
        total_toks = int(usage_raw.get("total_tokens") or (prompt_toks + comp_toks))

        return LLMResponse(
            content=content,
            provider=self.provider_name,
            model=data.get("model") or self.model_name,
            usage=LLMUsage(
                prompt_tokens=prompt_toks,
                completion_tokens=comp_toks,
                total_tokens=total_toks,
            ),
            raw=data,
        )

    async def _astream_impl(
        self,
        messages: list[LLMMessage],
        config: LLMConfig,
    ) -> AsyncIterator[str]:
        payload = self._build_payload(messages, config, stream=True, include_json_format=False)

        async with httpx.AsyncClient(timeout=config.timeout_seconds) as client:
            try:
                async with client.stream(
                    "POST", self.base_url, headers=self._headers(), json=payload
                ) as resp:
                    resp.raise_for_status()
                    async for line in resp.aiter_lines():
                        if not line or not line.startswith("data:"):
                            continue
                        raw_chunk = line[len("data:") :].strip()
                        if raw_chunk == "[DONE]":
                            break
                        try:
                            event = json.loads(raw_chunk)
                        except json.JSONDecodeError:
                            continue
                        choices = event.get("choices") or []
                        if choices:
                            delta = (choices[0].get("delta") or {}).get("content")
                            if delta:
                                yield delta
            except Exception as exc:
                raise LLMError(
                    f"OpenRouter stream failed ({self.model_name}): {exc}"
                ) from exc
