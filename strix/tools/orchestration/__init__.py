"""
Advanced Multi-Agent Orchestration Module.

This module provides significantly enhanced multi-agent coordination with:
- Priority-based task scheduling with dependencies
- Agent workload balancing and capacity management
- Team-based coordination
- Workflow automation
- Resource allocation
- Health monitoring and metrics
- Checkpoint synchronization
"""

from .orchestration_actions import (
    # Task Management
    create_task,
    assign_task,
    update_task_status,
    get_task_status,
    list_tasks,
    create_task_dependency,
    get_task_dependencies,
    # Priority Queue
    get_priority_queue,
    reorder_priority,
    # Workload Management
    get_agent_workload,
    balance_workload,
    set_agent_capacity,
    # Team Management
    create_agent_team,
    add_to_team,
    remove_from_team,
    dissolve_team,
    list_teams,
    get_team_status,
    # Coordination
    broadcast_message,
    request_coordination,
    synchronize_agents,
    create_checkpoint,
    wait_for_checkpoint,
    # Health & Monitoring
    get_agent_health,
    get_system_metrics,
    get_orchestration_dashboard,
)

__all__ = [
    # Task Management
    "create_task",
    "assign_task",
    "update_task_status",
    "get_task_status",
    "list_tasks",
    "create_task_dependency",
    "get_task_dependencies",
    # Priority Queue
    "get_priority_queue",
    "reorder_priority",
    # Workload Management
    "get_agent_workload",
    "balance_workload",
    "set_agent_capacity",
    # Team Management
    "create_agent_team",
    "add_to_team",
    "remove_from_team",
    "dissolve_team",
    "list_teams",
    "get_team_status",
    # Coordination
    "broadcast_message",
    "request_coordination",
    "synchronize_agents",
    "create_checkpoint",
    "wait_for_checkpoint",
    # Health & Monitoring
    "get_agent_health",
    "get_system_metrics",
    "get_orchestration_dashboard",
]
