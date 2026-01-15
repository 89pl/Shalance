# Shalance 🛡️

## AI-Powered Security Scanner with Advanced Features

[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-Ready-green)](https://github.com/89pl/Shalance/actions)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue)](LICENSE)

Shalance is an enhanced fork of [usestrix/strix](https://github.com/usestrix/strix) with major improvements including CLIProxyAPI integration, white box security testing, advanced multi-agent orchestration, and persistent knowledge storage via StrixDB.

---

## ✨ Major Features

### 🔌 CLIProxyAPI Integration (No API Keys Required!)
- **Direct HTTP communication** with CLIProxyAPI - no litellm dependency
- Use your existing Qwen subscriptions via OAuth
- Automatic load balancing across multiple accounts
- Failover support when quotas are exceeded

### 📊 Flexible Scan Modes
- **Timeframe-based scanning**: Run for a specified duration (10 min - 12 hours)
- **Vulnerability-count scanning**: Continue until target number of vulnerabilities found

### 🔍 White Box Security Testing Mode
- **Full source code analysis** - unrestricted access to application code
- **Comprehensive SAST tools** - Semgrep, Bandit, CodeQL, and more
- **Dependency scanning** - npm audit, pip-audit, safety, snyk
- **Secret detection** - TruffleHog, detect-secrets
- **No restrictions** - Try everything to find vulnerabilities

### 📚 StrixDB - Permanent Knowledge Repository
- Store scripts, exploits, tools, and methods in GitHub
- **Target tracking** - Never repeat work across sessions
- Persistent artifact storage for future reference
- Categories: scripts, exploits, knowledge, methods, tools, configs, and more

### 🤖 Advanced Multi-Agent Orchestration
- **Task Management** with priority queues and dependencies
- **Team Coordination** - Create and manage agent teams
- **Workload Balancing** - Automatic task distribution
- **Checkpoint Synchronization** - Coordinate multi-agent operations

### 📝 Enhanced Knowledge Management
- Hierarchical organization with collections
- Entry linking and relationships
- Full-text search with relevance ranking
- Templates for common entry types
- Version history with rollback

### 🐳 Enhanced Docker Environment
Pre-installed tools for white box testing:
- **SAST**: Semgrep, Bandit, CodeQL, Pylint, ESLint
- **Dependency Scanning**: npm audit, pip-audit, safety, snyk
- **Secret Detection**: TruffleHog, detect-secrets
- **Web Security**: SQLMap, Nuclei, FFUF, Dalfox
- **Recon**: Subfinder, httpx, katana, waybackurls
- **Analysis**: cloc, cppcheck, shellcheck

---

## 🚀 Quick Start

### Prerequisites
- GitHub repository with Actions enabled
- CLIProxyAPI with Qwen tokens (optional but recommended)

### Setup

1. **Clone and Configure**
   ```bash
   git clone https://github.com/89pl/Shalance.git
   cd Shalance
   ```

2. **Set Up Qwen Tokens (Optional)**
   - Run the `Qwen.yml` workflow to collect and encrypt tokens
   - Set `QWEN_TOKENS` secret in your repository

3. **Run Security Scan**
   - Go to Actions → "Shalance - AI Security Scanner"
   - Configure scan parameters
   - Click "Run workflow"

---

## 📋 Workflow Configuration

### Main Scan Workflow (`shalance.yml`)

| Parameter | Description | Options |
|-----------|-------------|---------|
| `decryption_password` | Password for QWEN_TOKENS | Your password |
| `target` | Target to scan | URL, path, or repository |
| `scan_type` | Scan mode | `timeframe` or `vulnerability_count` |
| `timeframe` | Duration (minutes) | 10-720 |
| `vulnerability_count` | Target vulns | 1-20 |
| `white_box_mode` | Enable source analysis | true/false |
| `white_box_repo` | Repo URL for white box | GitHub URL |
| `model` | Qwen AI model | qwen3-coder-plus, etc. |
| `enable_strixdb` | Enable StrixDB | true/false |

### Token Collection Workflow (`Qwen.yml`)

Used to collect and encrypt Qwen authentication tokens:
- Supports multiple accounts (1-10)
- Uses same AES-256-CBC encryption as strixer.yml
- Automatically updates `QWEN_TOKENS` secret

---

## 🔧 New Tools & APIs

### StrixDB Tools
```python
# Save artifacts
strixdb_save(category, name, content, description, tags)

# Search artifacts
strixdb_search(query, category, tags)

# Target tracking
strixdb_target_init(target, target_type)
strixdb_target_session_start(target, objective)
strixdb_target_add_finding(target, session_id, title, severity, ...)
strixdb_target_session_end(target, session_id, summary)
```

### Orchestration Tools
```python
# Task management
create_task(title, description, priority, auto_assign)
assign_task(task_id, target_agent_id)
update_task_status(task_id, status)

# Team coordination
create_agent_team(name, initial_members)
broadcast_message(message, team_id)
synchronize_agents(agent_ids, sync_point)
```

### Knowledge Tools
```python
# Knowledge entries
create_knowledge_entry(title, content, category, priority, tags)
search_knowledge(query, category)
link_entries(source_id, target_id, relationship_type)

# Collections
create_knowledge_collection(name, description)
add_to_collection(collection_id, entry_ids)
```

---

## 📁 Project Structure

```
Shalance/
├── .github/workflows/
│   ├── shalance.yml          # Main scan workflow
│   └── Qwen.yml              # Token collection workflow
├── strix/
│   ├── llm/
│   │   └── cliproxy/         # CLIProxyAPI client
│   ├── tools/
│   │   ├── strixdb/          # StrixDB integration
│   │   ├── orchestration/    # Multi-agent orchestration
│   │   └── knowledge/        # Knowledge management
│   └── prompts/
│       └── capabilities/
│           └── white_box_mode.jinja
├── containers/
│   └── Dockerfile            # Enhanced Docker image
└── README.md
```

---

## 🔒 Security Notes

- **Never expose API tokens** in frontend code
- **Use encrypted secrets** for sensitive data
- **White box mode** is for authorized testing only
- **Only test apps** you own or have permission to test

---

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

---

## 📜 License

Apache License 2.0 - See [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgements

- [usestrix/strix](https://github.com/usestrix/strix) - Original project
- [Hailer367/strix](https://github.com/Hailer367/strix) - Enhanced features inspiration
- [CLIProxyAPI](https://github.com/router-for-me/CLIProxyAPI) - API proxy integration

---

## ⚠️ Disclaimer

Only test applications you own or have explicit permission to test. You are responsible for using Shalance ethically and legally.
