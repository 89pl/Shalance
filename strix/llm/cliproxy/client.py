"""
CLIProxyAPI Client - Direct HTTP client for CLIProxyAPI.

This client provides direct HTTP communication with CLIProxyAPI endpoints,
supporting streaming responses and proper error handling without litellm dependency.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
from dataclasses import dataclass, field
from typing import Any, AsyncIterator

import httpx


logger = logging.getLogger(__name__)


@dataclass
class CLIProxyConfig:
    """Configuration for CLIProxyAPI client."""
    
    endpoint: str = field(default_factory=lambda: os.getenv("CLIPROXY_ENDPOINT", "http://127.0.0.1:8317/v1"))
    model: str = field(default_factory=lambda: os.getenv("CLIPROXY_MODEL", "qwen3-coder-plus"))
    timeout: int = 300
    max_retries: int = 5
    retry_delay: float = 1.0
    
    @classmethod
    def from_env(cls) -> "CLIProxyConfig":
        """Create config from environment variables."""
        return cls(
            endpoint=os.getenv("CLIPROXY_ENDPOINT", os.getenv("OPENAI_API_BASE", "http://127.0.0.1:8317/v1")),
            model=os.getenv("CLIPROXY_MODEL", os.getenv("STRIX_LLM", "qwen3-coder-plus")),
            timeout=int(os.getenv("CLIPROXY_TIMEOUT", "300")),
            max_retries=int(os.getenv("CLIPROXY_MAX_RETRIES", "5")),
            retry_delay=float(os.getenv("CLIPROXY_RETRY_DELAY", "1.0")),
        )


@dataclass
class CLIProxyResponse:
    """Response from CLIProxyAPI."""
    
    content: str
    finish_reason: str | None = None
    usage: dict[str, int] | None = None
    model: str | None = None


class CLIProxyClient:
    """
    Direct HTTP client for CLIProxyAPI.
    
    This client handles:
    - Streaming chat completions
    - Automatic retries with exponential backoff
    - Proper error handling
    - Token usage tracking
    """
    
    def __init__(self, config: CLIProxyConfig | None = None):
        self.config = config or CLIProxyConfig.from_env()
        self._client: httpx.AsyncClient | None = None
        self._total_tokens = 0
        self._total_requests = 0
    
    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create async HTTP client."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(self.config.timeout),
                headers={
                    "Content-Type": "application/json",
                    "Accept": "text/event-stream",
                },
            )
        return self._client
    
    async def close(self) -> None:
        """Close the HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None
    
    def _normalize_endpoint(self) -> str:
        """Normalize the endpoint URL."""
        endpoint = self.config.endpoint.rstrip("/")
        if not endpoint.endswith("/v1"):
            if "/v1" not in endpoint:
                endpoint = f"{endpoint}/v1"
        return endpoint
    
    async def get_models(self) -> list[str]:
        """Get available models from CLIProxyAPI."""
        client = await self._get_client()
        endpoint = self._normalize_endpoint()
        
        try:
            response = await client.get(f"{endpoint}/models")
            response.raise_for_status()
            data = response.json()
            return [m["id"] for m in data.get("data", [])]
        except Exception as e:
            logger.warning(f"Failed to get models: {e}")
            return []
    
    async def health_check(self) -> bool:
        """Check if CLIProxyAPI is healthy."""
        try:
            models = await self.get_models()
            return len(models) > 0
        except Exception:
            return False
    
    async def chat_completion(
        self,
        messages: list[dict[str, Any]],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        stream: bool = True,
        **kwargs: Any,
    ) -> AsyncIterator[CLIProxyResponse]:
        """
        Create a chat completion with CLIProxyAPI.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model to use (defaults to config model)
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
            stream: Whether to stream the response
            **kwargs: Additional parameters to pass to the API
            
        Yields:
            CLIProxyResponse objects with content chunks
        """
        client = await self._get_client()
        endpoint = self._normalize_endpoint()
        model = model or self.config.model
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "stream": stream,
            **kwargs,
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens
        
        self._total_requests += 1
        
        for attempt in range(self.config.max_retries):
            try:
                if stream:
                    async for response in self._stream_completion(client, endpoint, payload):
                        yield response
                    return
                else:
                    response = await self._sync_completion(client, endpoint, payload)
                    yield response
                    return
                    
            except httpx.HTTPStatusError as e:
                if e.response.status_code in (429, 500, 502, 503, 504):
                    wait_time = self.config.retry_delay * (2 ** attempt)
                    logger.warning(f"Rate limited or server error, retrying in {wait_time}s: {e}")
                    await asyncio.sleep(wait_time)
                    continue
                raise
            except httpx.TimeoutException:
                wait_time = self.config.retry_delay * (2 ** attempt)
                logger.warning(f"Timeout, retrying in {wait_time}s")
                await asyncio.sleep(wait_time)
                continue
            except Exception as e:
                if attempt < self.config.max_retries - 1:
                    wait_time = self.config.retry_delay * (2 ** attempt)
                    logger.warning(f"Error in chat completion, retrying in {wait_time}s: {e}")
                    await asyncio.sleep(wait_time)
                    continue
                raise
        
        raise RuntimeError(f"Failed to complete request after {self.config.max_retries} attempts")
    
    async def _stream_completion(
        self,
        client: httpx.AsyncClient,
        endpoint: str,
        payload: dict[str, Any],
    ) -> AsyncIterator[CLIProxyResponse]:
        """Handle streaming completion response."""
        url = f"{endpoint}/chat/completions"
        
        async with client.stream("POST", url, json=payload) as response:
            response.raise_for_status()
            
            accumulated_content = ""
            finish_reason = None
            usage = None
            model = payload.get("model")
            
            async for line in response.aiter_lines():
                if not line:
                    continue
                    
                if line.startswith("data: "):
                    data = line[6:]
                    
                    if data == "[DONE]":
                        break
                    
                    try:
                        chunk = json.loads(data)
                        
                        if "choices" in chunk and chunk["choices"]:
                            choice = chunk["choices"][0]
                            delta = choice.get("delta", {})
                            
                            if "content" in delta and delta["content"]:
                                accumulated_content += delta["content"]
                                yield CLIProxyResponse(
                                    content=accumulated_content,
                                    model=model,
                                )
                            
                            if "finish_reason" in choice and choice["finish_reason"]:
                                finish_reason = choice["finish_reason"]
                        
                        if "usage" in chunk:
                            usage = chunk["usage"]
                            self._total_tokens += usage.get("total_tokens", 0)
                            
                    except json.JSONDecodeError:
                        logger.debug(f"Failed to parse SSE chunk: {data}")
                        continue
            
            # Final response with accumulated content
            yield CLIProxyResponse(
                content=accumulated_content,
                finish_reason=finish_reason,
                usage=usage,
                model=model,
            )
    
    async def _sync_completion(
        self,
        client: httpx.AsyncClient,
        endpoint: str,
        payload: dict[str, Any],
    ) -> CLIProxyResponse:
        """Handle non-streaming completion response."""
        url = f"{endpoint}/chat/completions"
        payload["stream"] = False
        
        response = await client.post(url, json=payload)
        response.raise_for_status()
        
        data = response.json()
        
        content = ""
        finish_reason = None
        usage = None
        model = data.get("model")
        
        if "choices" in data and data["choices"]:
            choice = data["choices"][0]
            message = choice.get("message", {})
            content = message.get("content", "")
            finish_reason = choice.get("finish_reason")
        
        if "usage" in data:
            usage = data["usage"]
            self._total_tokens += usage.get("total_tokens", 0)
        
        return CLIProxyResponse(
            content=content,
            finish_reason=finish_reason,
            usage=usage,
            model=model,
        )
    
    @property
    def total_tokens(self) -> int:
        """Get total tokens used."""
        return self._total_tokens
    
    @property
    def total_requests(self) -> int:
        """Get total requests made."""
        return self._total_requests
    
    def reset_stats(self) -> None:
        """Reset usage statistics."""
        self._total_tokens = 0
        self._total_requests = 0


# Singleton instance for global access
_global_client: CLIProxyClient | None = None


def get_cliproxy_client() -> CLIProxyClient:
    """Get the global CLIProxyAPI client instance."""
    global _global_client
    if _global_client is None:
        _global_client = CLIProxyClient()
    return _global_client


def is_cliproxy_enabled() -> bool:
    """Check if CLIProxyAPI mode is enabled."""
    direct_mode = os.getenv("STRIX_DIRECT_API_MODE", "").lower() == "true"
    cliproxy_endpoint = os.getenv("CLIPROXY_ENDPOINT", "")
    openai_base = os.getenv("OPENAI_API_BASE", "")
    
    return direct_mode or bool(cliproxy_endpoint) or "8317" in openai_base
