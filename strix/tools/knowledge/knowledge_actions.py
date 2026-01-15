"""
Knowledge Actions - Enhanced knowledge and notes management system.
"""

import json
import uuid
from datetime import UTC, datetime
from typing import Any

from strix.tools.registry import register_tool

# Data Structures
_knowledge_entries: dict[str, dict[str, Any]] = {}
_knowledge_collections: dict[str, dict[str, Any]] = {}
_entry_relationships: list[dict[str, Any]] = []
_entry_history: dict[str, list[dict[str, Any]]] = {}
_shared_knowledge: dict[str, list[str]] = {}

VALID_CATEGORIES = ["general", "findings", "methodology", "questions", "plan", "reconnaissance", "exploitation", "credentials", "research"]
VALID_PRIORITIES = ["critical", "high", "medium", "low"]
VALID_RELATIONSHIP_TYPES = ["related_to", "depends_on", "blocks", "references", "contradicts", "confirms", "supersedes", "extends"]

_knowledge_templates: dict[str, dict[str, Any]] = {
    "vulnerability": {"name": "Vulnerability Report", "schema": {"title": "string", "severity": "string", "description": "string", "poc": "string"}, "default_category": "findings", "default_priority": "high", "default_tags": ["vulnerability"]},
    "credential": {"name": "Credential Entry", "schema": {"title": "string", "service": "string", "username": "string", "password": "string"}, "default_category": "credentials", "default_priority": "critical", "default_tags": ["credential"]},
    "endpoint": {"name": "Endpoint", "schema": {"title": "string", "url": "string", "method": "string", "notes": "string"}, "default_category": "reconnaissance", "default_priority": "medium", "default_tags": ["endpoint"]},
}

def _generate_id() -> str:
    return f"ke_{uuid.uuid4().hex[:8]}"

def _calculate_relevance(entry: dict[str, Any], query: str) -> float:
    score = 0.0
    query_lower = query.lower()
    title = entry.get("title", "").lower()
    content = entry.get("content", "").lower()
    tags = [t.lower() for t in entry.get("tags", [])]
    if query_lower in title: score += 10.0
    for word in query_lower.split():
        if word in title: score += 3.0
        score += min(content.count(word) * 0.5, 5.0)
        if word in tags: score += 2.0
    priority_boost = {"critical": 2.0, "high": 1.5, "medium": 1.0, "low": 0.5}
    score *= priority_boost.get(entry.get("priority", "medium"), 1.0)
    return score

def _save_history(entry_id: str, entry: dict[str, Any], action: str) -> None:
    if entry_id not in _entry_history: _entry_history[entry_id] = []
    _entry_history[entry_id].append({"version": len(_entry_history[entry_id]) + 1, "timestamp": datetime.now(UTC).isoformat(), "action": action, "snapshot": entry.copy()})

@register_tool(sandbox_execution=False)
def create_knowledge_entry(title: str, content: str, category: str = "general", priority: str = "medium", tags: list[str] | None = None, metadata: dict[str, Any] | None = None, collection_id: str | None = None) -> dict[str, Any]:
    """Create a new knowledge entry."""
    if not title or not title.strip(): return {"success": False, "error": "Title cannot be empty"}
    if not content or not content.strip(): return {"success": False, "error": "Content cannot be empty"}
    if category not in VALID_CATEGORIES: return {"success": False, "error": f"Invalid category: {category}"}
    if priority not in VALID_PRIORITIES: return {"success": False, "error": f"Invalid priority: {priority}"}
    entry_id = _generate_id()
    timestamp = datetime.now(UTC).isoformat()
    entry = {"title": title.strip(), "content": content.strip(), "category": category, "priority": priority, "tags": tags or [], "metadata": metadata or {}, "created_at": timestamp, "updated_at": timestamp, "version": 1, "views": 0, "linked_entries": []}
    _knowledge_entries[entry_id] = entry
    _save_history(entry_id, entry, "created")
    if collection_id and collection_id in _knowledge_collections: _knowledge_collections[collection_id]["entries"].append(entry_id)
    return {"success": True, "entry_id": entry_id, "message": f"Entry '{title}' created", "category": category, "priority": priority}

@register_tool(sandbox_execution=False)
def get_knowledge_entry(entry_id: str) -> dict[str, Any]:
    """Get a knowledge entry by ID."""
    if entry_id not in _knowledge_entries: return {"success": False, "error": f"Entry '{entry_id}' not found"}
    entry = _knowledge_entries[entry_id]
    entry["views"] = entry.get("views", 0) + 1
    related = []
    for rel in _entry_relationships:
        if rel["source"] == entry_id: related.append({"entry_id": rel["target"], "relationship": rel["type"], "direction": "outgoing"})
        elif rel["target"] == entry_id: related.append({"entry_id": rel["source"], "relationship": rel["type"], "direction": "incoming"})
    return {"success": True, "entry_id": entry_id, "entry": entry, "related_entries": related, "history_count": len(_entry_history.get(entry_id, []))}

@register_tool(sandbox_execution=False)
def update_knowledge_entry(entry_id: str, title: str | None = None, content: str | None = None, category: str | None = None, priority: str | None = None, tags: list[str] | None = None, metadata: dict[str, Any] | None = None, append_content: bool = False) -> dict[str, Any]:
    """Update an existing knowledge entry."""
    if entry_id not in _knowledge_entries: return {"success": False, "error": f"Entry '{entry_id}' not found"}
    entry = _knowledge_entries[entry_id]
    updates = []
    if title is not None: entry["title"] = title.strip(); updates.append("title")
    if content is not None: entry["content"] = (entry["content"] + "\n\n" + content.strip() if append_content else content.strip()); updates.append("content")
    if category is not None and category in VALID_CATEGORIES: entry["category"] = category; updates.append("category")
    if priority is not None and priority in VALID_PRIORITIES: entry["priority"] = priority; updates.append("priority")
    if tags is not None: entry["tags"] = tags; updates.append("tags")
    if metadata is not None: entry["metadata"] = {**entry.get("metadata", {}), **metadata}; updates.append("metadata")
    entry["updated_at"] = datetime.now(UTC).isoformat()
    entry["version"] = entry.get("version", 1) + 1
    _save_history(entry_id, entry, "updated")
    return {"success": True, "entry_id": entry_id, "updates": updates, "version": entry["version"]}

@register_tool(sandbox_execution=False)
def delete_knowledge_entry(entry_id: str, hard_delete: bool = False) -> dict[str, Any]:
    """Delete a knowledge entry."""
    if entry_id not in _knowledge_entries: return {"success": False, "error": f"Entry '{entry_id}' not found"}
    entry_title = _knowledge_entries[entry_id]["title"]
    for collection in _knowledge_collections.values():
        if entry_id in collection.get("entries", []): collection["entries"].remove(entry_id)
    _entry_relationships[:] = [r for r in _entry_relationships if r["source"] != entry_id and r["target"] != entry_id]
    del _knowledge_entries[entry_id]
    if hard_delete and entry_id in _entry_history: del _entry_history[entry_id]
    return {"success": True, "entry_id": entry_id, "message": f"Entry '{entry_title}' deleted"}

@register_tool(sandbox_execution=False)
def search_knowledge(query: str, category: str | None = None, priority: str | None = None, tags: list[str] | None = None, limit: int = 20) -> dict[str, Any]:
    """Search knowledge entries."""
    results = []
    for entry_id, entry in _knowledge_entries.items():
        if category and entry.get("category") != category: continue
        if priority and entry.get("priority") != priority: continue
        if tags and not any(t in entry.get("tags", []) for t in tags): continue
        relevance = _calculate_relevance(entry, query)
        if relevance > 0:
            results.append({"entry_id": entry_id, "title": entry["title"], "category": entry["category"], "priority": entry["priority"], "tags": entry["tags"], "created_at": entry["created_at"], "relevance_score": round(relevance, 2), "snippet": entry["content"][:200] + "..." if len(entry["content"]) > 200 else entry["content"]})
    results.sort(key=lambda x: x["relevance_score"], reverse=True)
    return {"success": True, "query": query, "total_results": len(results), "results": results[:limit]}

@register_tool(sandbox_execution=False)
def advanced_search(query: str | None = None, category: list[str] | None = None, priority: list[str] | None = None, tags: list[str] | None = None, created_after: str | None = None, created_before: str | None = None, sort_by: str = "relevance", sort_order: str = "desc", limit: int = 50, offset: int = 0) -> dict[str, Any]:
    """Advanced search with multiple filters."""
    results = []
    for entry_id, entry in _knowledge_entries.items():
        if category and entry.get("category") not in category: continue
        if priority and entry.get("priority") not in priority: continue
        if tags and not all(t in entry.get("tags", []) for t in tags): continue
        relevance = _calculate_relevance(entry, query) if query else 0
        if not query or relevance > 0: results.append({"entry_id": entry_id, "entry": entry, "relevance_score": round(relevance, 2)})
    if sort_by == "relevance": results.sort(key=lambda x: x["relevance_score"], reverse=(sort_order == "desc"))
    elif sort_by == "created_at": results.sort(key=lambda x: x["entry"].get("created_at", ""), reverse=(sort_order == "desc"))
    total = len(results)
    return {"success": True, "total_results": total, "returned_results": len(results[offset:offset + limit]), "results": [{"entry_id": r["entry_id"], "title": r["entry"]["title"], "category": r["entry"]["category"], "priority": r["entry"]["priority"]} for r in results[offset:offset + limit]]}

@register_tool(sandbox_execution=False)
def link_entries(source_id: str, target_id: str, relationship_type: str = "related_to", bidirectional: bool = True, description: str | None = None) -> dict[str, Any]:
    """Create a link between two entries."""
    if source_id not in _knowledge_entries: return {"success": False, "error": f"Source '{source_id}' not found"}
    if target_id not in _knowledge_entries: return {"success": False, "error": f"Target '{target_id}' not found"}
    if source_id == target_id: return {"success": False, "error": "Cannot link entry to itself"}
    link_id = f"link_{uuid.uuid4().hex[:8]}"
    _entry_relationships.append({"id": link_id, "source": source_id, "target": target_id, "type": relationship_type, "bidirectional": bidirectional, "description": description, "created_at": datetime.now(UTC).isoformat()})
    _knowledge_entries[source_id].setdefault("linked_entries", []).append(target_id)
    if bidirectional: _knowledge_entries[target_id].setdefault("linked_entries", []).append(source_id)
    return {"success": True, "link_id": link_id, "source": _knowledge_entries[source_id]["title"], "target": _knowledge_entries[target_id]["title"]}

@register_tool(sandbox_execution=False)
def unlink_entries(source_id: str, target_id: str) -> dict[str, Any]:
    """Remove a link between two entries."""
    for i, rel in enumerate(_entry_relationships):
        if (rel["source"] == source_id and rel["target"] == target_id) or (rel.get("bidirectional") and rel["source"] == target_id and rel["target"] == source_id):
            _entry_relationships.pop(i)
            if source_id in _knowledge_entries: _knowledge_entries[source_id].get("linked_entries", []).remove(target_id) if target_id in _knowledge_entries[source_id].get("linked_entries", []) else None
            if target_id in _knowledge_entries: _knowledge_entries[target_id].get("linked_entries", []).remove(source_id) if source_id in _knowledge_entries[target_id].get("linked_entries", []) else None
            return {"success": True, "message": "Link removed"}
    return {"success": False, "error": "Link not found"}

@register_tool(sandbox_execution=False)
def get_related_entries(entry_id: str, relationship_type: str | None = None, depth: int = 1) -> dict[str, Any]:
    """Get all entries related to a specific entry."""
    if entry_id not in _knowledge_entries: return {"success": False, "error": f"Entry '{entry_id}' not found"}
    visited = {entry_id}
    related = []
    current_level = [entry_id]
    for current_depth in range(min(depth, 3)):
        next_level = []
        for current_id in current_level:
            for rel in _entry_relationships:
                target, direction = (rel["target"], "outgoing") if rel["source"] == current_id else (rel["source"], "incoming") if rel["target"] == current_id else (None, None)
                if target and target not in visited and (relationship_type is None or rel["type"] == relationship_type):
                    visited.add(target)
                    next_level.append(target)
                    entry = _knowledge_entries.get(target, {})
                    related.append({"entry_id": target, "title": entry.get("title", "Unknown"), "relationship": rel["type"], "direction": direction, "depth": current_depth + 1})
        current_level = next_level
    return {"success": True, "source_entry": _knowledge_entries[entry_id]["title"], "related_count": len(related), "related": related}

@register_tool(sandbox_execution=False)
def create_knowledge_collection(name: str, description: str | None = None, parent_collection_id: str | None = None) -> dict[str, Any]:
    """Create a collection for organizing entries."""
    collection_id = f"coll_{uuid.uuid4().hex[:8]}"
    _knowledge_collections[collection_id] = {"name": name.strip(), "description": description, "parent_id": parent_collection_id, "entries": [], "created_at": datetime.now(UTC).isoformat()}
    return {"success": True, "collection_id": collection_id, "name": name}

@register_tool(sandbox_execution=False)
def add_to_collection(collection_id: str, entry_ids: list[str]) -> dict[str, Any]:
    """Add entries to a collection."""
    if collection_id not in _knowledge_collections: return {"success": False, "error": f"Collection '{collection_id}' not found"}
    collection = _knowledge_collections[collection_id]
    added = [eid for eid in entry_ids if eid in _knowledge_entries and eid not in collection["entries"]]
    collection["entries"].extend(added)
    return {"success": len(added) > 0, "collection_id": collection_id, "added_count": len(added)}

@register_tool(sandbox_execution=False)
def remove_from_collection(collection_id: str, entry_ids: list[str]) -> dict[str, Any]:
    """Remove entries from a collection."""
    if collection_id not in _knowledge_collections: return {"success": False, "error": f"Collection '{collection_id}' not found"}
    collection = _knowledge_collections[collection_id]
    removed = [eid for eid in entry_ids if eid in collection["entries"]]
    for eid in removed: collection["entries"].remove(eid)
    return {"success": True, "collection_id": collection_id, "removed_count": len(removed)}

@register_tool(sandbox_execution=False)
def list_collections() -> dict[str, Any]:
    """List all knowledge collections."""
    return {"success": True, "total_count": len(_knowledge_collections), "collections": [{"collection_id": cid, "name": c["name"], "entry_count": len(c.get("entries", [])), "created_at": c.get("created_at")} for cid, c in _knowledge_collections.items()]}

@register_tool(sandbox_execution=False)
def export_knowledge(format_type: str = "json", entry_ids: list[str] | None = None, collection_id: str | None = None, include_relationships: bool = True) -> dict[str, Any]:
    """Export knowledge entries."""
    entries_to_export = {}
    if entry_ids: entries_to_export = {eid: _knowledge_entries[eid] for eid in entry_ids if eid in _knowledge_entries}
    elif collection_id and collection_id in _knowledge_collections: entries_to_export = {eid: _knowledge_entries[eid] for eid in _knowledge_collections[collection_id]["entries"] if eid in _knowledge_entries}
    else: entries_to_export = _knowledge_entries.copy()
    if format_type == "json": return {"success": True, "format": "json", "data": {"entries": entries_to_export, "relationships": _entry_relationships if include_relationships else []}, "entry_count": len(entries_to_export)}
    return {"success": True, "format": "markdown", "data": "\n\n".join([f"## {e['title']}\n{e['content']}" for e in entries_to_export.values()]), "entry_count": len(entries_to_export)}

@register_tool(sandbox_execution=False)
def import_knowledge(content: str, format_type: str = "json", overwrite_existing: bool = False) -> dict[str, Any]:
    """Import knowledge entries."""
    if format_type != "json": return {"success": False, "error": "Only JSON import supported"}
    try:
        data = json.loads(content)
        entries = data.get("entries", {})
        imported = []
        for eid, entry in entries.items():
            if eid not in _knowledge_entries or overwrite_existing: _knowledge_entries[eid] = entry; imported.append(eid)
        return {"success": True, "imported_count": len(imported)}
    except json.JSONDecodeError as e:
        return {"success": False, "error": f"Invalid JSON: {e}"}

@register_tool(sandbox_execution=False)
def create_from_template(template_name: str, data: dict[str, Any]) -> dict[str, Any]:
    """Create entry from template."""
    if template_name not in _knowledge_templates: return {"success": False, "error": f"Template '{template_name}' not found"}
    if "title" not in data: return {"success": False, "error": "Title required"}
    template = _knowledge_templates[template_name]
    content = "\n\n".join([f"**{k.replace('_', ' ').title()}:** {v}" for k, v in data.items() if k != "title" and v])
    return create_knowledge_entry(title=data["title"], content=content or "No details", category=template["default_category"], priority=data.get("priority", template["default_priority"]), tags=data.get("tags", []) + template["default_tags"], metadata={"template": template_name, "template_data": data})

@register_tool(sandbox_execution=False)
def list_templates() -> dict[str, Any]:
    """List available templates."""
    return {"success": True, "templates": [{"name": n, "display_name": t["name"], "default_category": t["default_category"]} for n, t in _knowledge_templates.items()]}

@register_tool(sandbox_execution=False)
def get_entry_history(entry_id: str) -> dict[str, Any]:
    """Get version history of an entry."""
    if entry_id not in _knowledge_entries: return {"success": False, "error": f"Entry '{entry_id}' not found"}
    return {"success": True, "entry_id": entry_id, "current_version": _knowledge_entries[entry_id].get("version", 1), "history": _entry_history.get(entry_id, [])}

@register_tool(sandbox_execution=False)
def revert_entry(entry_id: str, version: int) -> dict[str, Any]:
    """Revert entry to previous version."""
    if entry_id not in _knowledge_entries: return {"success": False, "error": f"Entry '{entry_id}' not found"}
    for h in _entry_history.get(entry_id, []):
        if h["version"] == version:
            _save_history(entry_id, _knowledge_entries[entry_id], "reverted")
            _knowledge_entries[entry_id] = h["snapshot"].copy()
            _knowledge_entries[entry_id]["version"] = _knowledge_entries[entry_id].get("version", 1) + 1
            return {"success": True, "entry_id": entry_id, "reverted_to_version": version}
    return {"success": False, "error": f"Version {version} not found"}

@register_tool(sandbox_execution=False)
def share_with_agent(agent_state: Any, entry_ids: list[str], target_agent_id: str) -> dict[str, Any]:
    """Share entries with another agent."""
    if target_agent_id not in _shared_knowledge: _shared_knowledge[target_agent_id] = []
    shared = [eid for eid in entry_ids if eid in _knowledge_entries and eid not in _shared_knowledge[target_agent_id]]
    _shared_knowledge[target_agent_id].extend(shared)
    return {"success": len(shared) > 0, "shared_count": len(shared)}

@register_tool(sandbox_execution=False)
def get_shared_knowledge(agent_state: Any) -> dict[str, Any]:
    """Get entries shared with current agent."""
    shared_ids = _shared_knowledge.get(agent_state.agent_id, [])
    return {"success": True, "shared_count": len(shared_ids), "entries": [{"entry_id": eid, "title": _knowledge_entries[eid]["title"]} for eid in shared_ids if eid in _knowledge_entries]}

@register_tool(sandbox_execution=False)
def get_knowledge_stats() -> dict[str, Any]:
    """Get knowledge base statistics."""
    category_dist = {}
    for entry in _knowledge_entries.values(): category_dist[entry.get("category", "general")] = category_dist.get(entry.get("category", "general"), 0) + 1
    return {"success": True, "total_entries": len(_knowledge_entries), "total_collections": len(_knowledge_collections), "total_relationships": len(_entry_relationships), "category_distribution": category_dist}

@register_tool(sandbox_execution=False)
def get_knowledge_graph() -> dict[str, Any]:
    """Get knowledge graph for visualization."""
    nodes = [{"id": eid, "label": e["title"], "category": e["category"]} for eid, e in _knowledge_entries.items()]
    edges = [{"source": r["source"], "target": r["target"], "type": r["type"]} for r in _entry_relationships]
    return {"success": True, "node_count": len(nodes), "edge_count": len(edges), "nodes": nodes, "edges": edges}
