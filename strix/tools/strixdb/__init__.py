"""
StrixDB Module - GitHub-based persistent storage for AI agent artifacts.

This module provides tools for the AI agent to interact with StrixDB,
a permanent GitHub repository for storing and retrieving useful artifacts
like scripts, exploits, tools, knowledge, methods, and more.

Features:
- Save and retrieve artifacts by category
- Search across all stored items
- Target tracking across sessions
- Repository knowledge extraction (manual analysis mode)
"""

from .strixdb_actions import (
    strixdb_create_category,
    strixdb_delete,
    strixdb_export,
    strixdb_get,
    strixdb_get_categories,
    strixdb_get_config_status,
    strixdb_get_stats,
    strixdb_import_item,
    strixdb_list,
    strixdb_save,
    strixdb_search,
    strixdb_update,
)

from .strixdb_targets import (
    strixdb_target_init,
    strixdb_target_session_start,
    strixdb_target_session_end,
    strixdb_target_add_finding,
    strixdb_target_add_endpoint,
    strixdb_target_get_history,
    strixdb_target_list,
)

__all__ = [
    # Core StrixDB operations
    "strixdb_create_category",
    "strixdb_delete",
    "strixdb_export",
    "strixdb_get",
    "strixdb_get_categories",
    "strixdb_get_config_status",
    "strixdb_get_stats",
    "strixdb_import_item",
    "strixdb_list",
    "strixdb_save",
    "strixdb_search",
    "strixdb_update",
    # Target tracking
    "strixdb_target_init",
    "strixdb_target_session_start",
    "strixdb_target_session_end",
    "strixdb_target_add_finding",
    "strixdb_target_add_endpoint",
    "strixdb_target_get_history",
    "strixdb_target_list",
]
