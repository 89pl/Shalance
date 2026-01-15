"""
StrixDB Target Tracking - Comprehensive per-target tracking across sessions.

This module provides tools for tracking targets across scanning sessions,
storing findings, endpoints, technologies, and progress information.

Features:
- Session continuity: Start where you left off
- Finding history: Complete vulnerability records with full PoCs
- Endpoint mapping: All discovered endpoints tracked with test status
- Technology stack: Identified technologies and versions
- Progress tracking: What has been tested, what's pending, what's blocked
"""

from __future__ import annotations

import json
import logging
import os
import uuid
from datetime import datetime, timezone
from typing import Any

from strix.tools.registry import register_tool


logger = logging.getLogger(__name__)


# In-memory target tracking (synced with StrixDB when available)
_targets: dict[str, dict[str, Any]] = {}
_sessions: dict[str, dict[str, Any]] = {}


def _generate_session_id() -> str:
    """Generate a unique session ID."""
    return f"session_{uuid.uuid4().hex[:12]}"


def _get_target_key(target: str) -> str:
    """Generate a consistent key for a target."""
    # Normalize the target URL/path
    return target.lower().replace("https://", "").replace("http://", "").rstrip("/").replace("/", "_")


@register_tool(sandbox_execution=False)
def strixdb_target_init(
    agent_state: Any,
    target: str,
    target_type: str = "web_application",
    description: str = "",
    tags: list[str] | None = None,
) -> dict[str, Any]:
    """
    Initialize or load tracking for a target.
    
    This sets up the target tracking structure and loads any existing data.
    
    Args:
        agent_state: Current agent state
        target: The target identifier (URL, IP, path, etc.)
        target_type: Type of target (web_application, api, repository, network)
        description: Optional description of the target
        tags: Optional tags for categorization
    
    Returns:
        Dictionary with target initialization status
    """
    target_key = _get_target_key(target)
    
    if target_key in _targets:
        # Target already exists, return existing data
        return {
            "success": True,
            "target": target,
            "target_key": target_key,
            "status": "loaded",
            "data": _targets[target_key],
            "message": "Target data loaded from previous sessions",
        }
    
    # Initialize new target
    _targets[target_key] = {
        "target": target,
        "target_key": target_key,
        "target_type": target_type,
        "description": description,
        "tags": tags or [],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "sessions": [],
        "findings": [],
        "endpoints": [],
        "technologies": [],
        "notes": [],
        "status": "active",
        "total_sessions": 0,
        "total_findings": 0,
    }
    
    return {
        "success": True,
        "target": target,
        "target_key": target_key,
        "status": "created",
        "data": _targets[target_key],
        "message": "New target tracking initialized",
    }


@register_tool(sandbox_execution=False)
def strixdb_target_session_start(
    agent_state: Any,
    target: str,
    objective: str = "",
    focus_areas: list[str] | None = None,
) -> dict[str, Any]:
    """
    Start a new session for a target.
    
    This loads all previous context and provides recommendations for the session.
    
    Args:
        agent_state: Current agent state
        target: The target identifier
        objective: What this session aims to accomplish
        focus_areas: Specific areas to focus on
    
    Returns:
        Dictionary with session info and previous context
    """
    target_key = _get_target_key(target)
    
    # Initialize target if not exists
    if target_key not in _targets:
        init_result = strixdb_target_init(agent_state, target)
        if not init_result["success"]:
            return init_result
    
    target_data = _targets[target_key]
    
    # Generate session ID
    session_id = _generate_session_id()
    
    # Create session
    session = {
        "session_id": session_id,
        "target": target,
        "target_key": target_key,
        "objective": objective,
        "focus_areas": focus_areas or [],
        "started_at": datetime.now(timezone.utc).isoformat(),
        "ended_at": None,
        "findings_this_session": [],
        "endpoints_discovered": [],
        "status": "active",
        "notes": [],
    }
    
    _sessions[session_id] = session
    target_data["sessions"].append(session_id)
    target_data["total_sessions"] += 1
    target_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    # Prepare context from previous sessions
    previous_findings = target_data.get("findings", [])
    previous_endpoints = target_data.get("endpoints", [])
    previous_technologies = target_data.get("technologies", [])
    
    # Generate recommendations
    recommendations = []
    
    if not previous_findings:
        recommendations.append("This is a fresh target - start with reconnaissance")
    else:
        recommendations.append(f"Found {len(previous_findings)} vulnerabilities in previous sessions")
        
        # Check for untested endpoints
        untested_endpoints = [e for e in previous_endpoints if not e.get("tested", False)]
        if untested_endpoints:
            recommendations.append(f"{len(untested_endpoints)} endpoints haven't been fully tested")
    
    if previous_technologies:
        recommendations.append(f"Technologies identified: {', '.join(t.get('name', 'unknown') for t in previous_technologies[:5])}")
    
    return {
        "success": True,
        "session_id": session_id,
        "target": target,
        "objective": objective,
        "previous_findings": previous_findings[-10:],  # Last 10 findings
        "previous_endpoints": previous_endpoints[-20:],  # Last 20 endpoints
        "technologies": previous_technologies,
        "recommendations": recommendations,
        "total_previous_sessions": target_data["total_sessions"] - 1,
        "message": "Session started - previous context loaded",
    }


@register_tool(sandbox_execution=False)
def strixdb_target_session_end(
    agent_state: Any,
    target: str,
    session_id: str,
    summary: str = "",
    immediate_follow_ups: list[str] | None = None,
    blockers: list[str] | None = None,
) -> dict[str, Any]:
    """
    End a session and save progress.
    
    Args:
        agent_state: Current agent state
        target: The target identifier
        session_id: The session ID to end
        summary: Summary of what was accomplished
        immediate_follow_ups: Things to do in next session
        blockers: Issues blocking further progress
    
    Returns:
        Dictionary with session summary
    """
    if session_id not in _sessions:
        return {
            "success": False,
            "error": f"Session '{session_id}' not found",
        }
    
    session = _sessions[session_id]
    session["ended_at"] = datetime.now(timezone.utc).isoformat()
    session["status"] = "completed"
    session["summary"] = summary
    session["immediate_follow_ups"] = immediate_follow_ups or []
    session["blockers"] = blockers or []
    
    target_key = _get_target_key(target)
    if target_key in _targets:
        _targets[target_key]["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    return {
        "success": True,
        "session_id": session_id,
        "summary": summary,
        "findings_count": len(session.get("findings_this_session", [])),
        "endpoints_discovered": len(session.get("endpoints_discovered", [])),
        "follow_ups": immediate_follow_ups or [],
        "blockers": blockers or [],
        "message": "Session ended and progress saved",
    }


@register_tool(sandbox_execution=False)
def strixdb_target_add_finding(
    agent_state: Any,
    target: str,
    session_id: str,
    title: str,
    severity: str,
    vulnerability_type: str,
    description: str = "",
    proof_of_concept: str = "",
    affected_component: str = "",
    remediation: str = "",
    cvss_score: float | None = None,
    references: list[str] | None = None,
) -> dict[str, Any]:
    """
    Add a finding (vulnerability) for a target.
    
    Args:
        agent_state: Current agent state
        target: The target identifier
        session_id: Current session ID
        title: Title of the finding
        severity: Severity level (critical, high, medium, low, info)
        vulnerability_type: Type of vulnerability (sqli, xss, ssrf, etc.)
        description: Detailed description
        proof_of_concept: PoC code or steps
        affected_component: Component affected
        remediation: Suggested fix
        cvss_score: CVSS score if known
        references: Related references/CVEs
    
    Returns:
        Dictionary with finding creation status
    """
    target_key = _get_target_key(target)
    
    if target_key not in _targets:
        return {
            "success": False,
            "error": f"Target '{target}' not initialized. Call strixdb_target_init first.",
        }
    
    finding_id = f"finding_{uuid.uuid4().hex[:8]}"
    
    finding = {
        "id": finding_id,
        "title": title,
        "severity": severity.lower(),
        "vulnerability_type": vulnerability_type,
        "description": description,
        "proof_of_concept": proof_of_concept,
        "affected_component": affected_component,
        "remediation": remediation,
        "cvss_score": cvss_score,
        "references": references or [],
        "session_id": session_id,
        "discovered_at": datetime.now(timezone.utc).isoformat(),
        "verified": False,
        "status": "new",
    }
    
    _targets[target_key]["findings"].append(finding)
    _targets[target_key]["total_findings"] += 1
    _targets[target_key]["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    if session_id in _sessions:
        _sessions[session_id]["findings_this_session"].append(finding_id)
    
    return {
        "success": True,
        "finding_id": finding_id,
        "title": title,
        "severity": severity,
        "message": f"Finding '{title}' added successfully",
    }


@register_tool(sandbox_execution=False)
def strixdb_target_add_endpoint(
    agent_state: Any,
    target: str,
    session_id: str,
    endpoint: str,
    method: str = "GET",
    parameters: list[str] | None = None,
    authentication_required: bool = False,
    vulnerable: bool | None = None,
    notes: str = "",
) -> dict[str, Any]:
    """
    Add a discovered endpoint for a target.
    
    Args:
        agent_state: Current agent state
        target: The target identifier
        session_id: Current session ID
        endpoint: The endpoint path/URL
        method: HTTP method
        parameters: List of parameters
        authentication_required: Whether auth is required
        vulnerable: Whether the endpoint is vulnerable (None = unknown)
        notes: Additional notes
    
    Returns:
        Dictionary with endpoint addition status
    """
    target_key = _get_target_key(target)
    
    if target_key not in _targets:
        return {
            "success": False,
            "error": f"Target '{target}' not initialized. Call strixdb_target_init first.",
        }
    
    endpoint_id = f"endpoint_{uuid.uuid4().hex[:8]}"
    
    endpoint_data = {
        "id": endpoint_id,
        "endpoint": endpoint,
        "method": method.upper(),
        "parameters": parameters or [],
        "authentication_required": authentication_required,
        "vulnerable": vulnerable,
        "tested": vulnerable is not None,
        "notes": notes,
        "session_id": session_id,
        "discovered_at": datetime.now(timezone.utc).isoformat(),
    }
    
    _targets[target_key]["endpoints"].append(endpoint_data)
    _targets[target_key]["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    if session_id in _sessions:
        _sessions[session_id]["endpoints_discovered"].append(endpoint_id)
    
    return {
        "success": True,
        "endpoint_id": endpoint_id,
        "endpoint": endpoint,
        "method": method,
        "message": f"Endpoint '{method} {endpoint}' added",
    }


@register_tool(sandbox_execution=False)
def strixdb_target_get_history(
    agent_state: Any,
    target: str,
    include_findings: bool = True,
    include_endpoints: bool = True,
    include_sessions: bool = True,
) -> dict[str, Any]:
    """
    Get the complete history for a target.
    
    Args:
        agent_state: Current agent state
        target: The target identifier
        include_findings: Include findings in response
        include_endpoints: Include endpoints in response
        include_sessions: Include session history
    
    Returns:
        Dictionary with target history
    """
    target_key = _get_target_key(target)
    
    if target_key not in _targets:
        return {
            "success": False,
            "error": f"Target '{target}' not found",
        }
    
    target_data = _targets[target_key]
    
    result: dict[str, Any] = {
        "success": True,
        "target": target,
        "target_key": target_key,
        "target_type": target_data.get("target_type"),
        "created_at": target_data.get("created_at"),
        "updated_at": target_data.get("updated_at"),
        "total_sessions": target_data.get("total_sessions", 0),
        "total_findings": target_data.get("total_findings", 0),
    }
    
    if include_findings:
        result["findings"] = target_data.get("findings", [])
        # Add severity breakdown
        severity_counts = {}
        for f in result["findings"]:
            sev = f.get("severity", "unknown")
            severity_counts[sev] = severity_counts.get(sev, 0) + 1
        result["findings_by_severity"] = severity_counts
    
    if include_endpoints:
        result["endpoints"] = target_data.get("endpoints", [])
        result["endpoints_tested"] = sum(1 for e in result["endpoints"] if e.get("tested"))
        result["endpoints_vulnerable"] = sum(1 for e in result["endpoints"] if e.get("vulnerable"))
    
    if include_sessions:
        result["sessions"] = [
            _sessions.get(sid, {"session_id": sid, "status": "unknown"})
            for sid in target_data.get("sessions", [])
        ]
    
    result["technologies"] = target_data.get("technologies", [])
    
    return result


@register_tool(sandbox_execution=False)
def strixdb_target_list(agent_state: Any) -> dict[str, Any]:
    """
    List all tracked targets.
    
    Args:
        agent_state: Current agent state
    
    Returns:
        Dictionary with list of all targets
    """
    targets_list = []
    
    for target_key, target_data in _targets.items():
        targets_list.append({
            "target": target_data.get("target"),
            "target_key": target_key,
            "target_type": target_data.get("target_type"),
            "total_sessions": target_data.get("total_sessions", 0),
            "total_findings": target_data.get("total_findings", 0),
            "status": target_data.get("status"),
            "created_at": target_data.get("created_at"),
            "updated_at": target_data.get("updated_at"),
        })
    
    return {
        "success": True,
        "total_targets": len(targets_list),
        "targets": targets_list,
    }
