"""
Advanced Knowledge Management Module.

Features:
- Hierarchical organization with collections
- Note linking and relationships (bidirectional, typed)
- Priority and importance levels (critical, high, medium, low)
- Full-text search with relevance ranking
- Advanced filtering and faceted search
- Knowledge export/import (JSON, Markdown)
- Templates for common entry types
- Version history with rollback
- Cross-agent knowledge sharing
"""

from .knowledge_actions import (
    create_knowledge_entry,
    get_knowledge_entry,
    update_knowledge_entry,
    delete_knowledge_entry,
    search_knowledge,
    advanced_search,
    link_entries,
    unlink_entries,
    get_related_entries,
    create_knowledge_collection,
    add_to_collection,
    remove_from_collection,
    list_collections,
    export_knowledge,
    import_knowledge,
    create_from_template,
    list_templates,
    get_entry_history,
    revert_entry,
    share_with_agent,
    get_shared_knowledge,
    get_knowledge_stats,
    get_knowledge_graph,
)

__all__ = [
    "create_knowledge_entry",
    "get_knowledge_entry",
    "update_knowledge_entry",
    "delete_knowledge_entry",
    "search_knowledge",
    "advanced_search",
    "link_entries",
    "unlink_entries",
    "get_related_entries",
    "create_knowledge_collection",
    "add_to_collection",
    "remove_from_collection",
    "list_collections",
    "export_knowledge",
    "import_knowledge",
    "create_from_template",
    "list_templates",
    "get_entry_history",
    "revert_entry",
    "share_with_agent",
    "get_shared_knowledge",
    "get_knowledge_stats",
    "get_knowledge_graph",
]
