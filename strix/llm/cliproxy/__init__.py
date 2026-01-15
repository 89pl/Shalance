"""
CLIProxyAPI Client Module - Direct HTTP communication with CLIProxyAPI.

This module provides direct HTTP-based communication with CLIProxyAPI,
bypassing litellm for more reliable and efficient API calls.

CLIProxyAPI provides OpenAI-compatible API endpoints that wrap various
LLM providers (Qwen, Gemini, Claude, etc.) via OAuth authentication.
"""

from .client import CLIProxyClient, CLIProxyConfig

__all__ = ["CLIProxyClient", "CLIProxyConfig"]
