# Shalance 🦉

## Advanced AI-Powered Security Scanner with Multi-Agent Orchestration

[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-Ready-green)](https://github.com/89pl/Shalance/actions)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue)](LICENSE)

Shalance is a comprehensive fork of [usestrix/strix](https://github.com/usestrix/strix) with major improvements including CLIProxyAPI integration, white box security testing, Commander mode multi-agent orchestration, target tracking, StrixDB persistent knowledge storage, and many more advanced features.

---

## ✨ Major Features

### 🔌 CLIProxyAPI Integration (No API Keys Required!)
- **Direct HTTP communication** with CLIProxyAPI - no litellm dependency
- Use your existing Qwen subscriptions via OAuth authentication
- **Automatic load balancing** across multiple accounts
- **Failover support** when quotas are exceeded
- **Round-robin routing** strategy for optimal distribution
- **Same encryption** as auth-token-collector.yml (AES-256-CBC with PBKDF2)

### 🎖️ Commander Mode - Active Multi-Agent Orchestration
- **Lead from the front** - Commander agents perform testing WHILE coordinating sub-agents
- **Multi-action mode** - Execute up to 7 tool calls per message
- **Specialized sub-agents** for parallel scanning
- **Work queue management** - Automatic task distribution
- **Collaboration protocol** - Claim/release targets, share findings, chain vulnerabilities

### 🔍 White Box Security Testing Mode
- **Full source code analysis** - unrestricted access to application code
- **Git repository integration** - Clone and analyze any repo
- **No restrictions** - Try EVERYTHING to find vulnerabilities
- **Comprehensive tooling** - Static analysis, dependency scanning, secret detection

#### White Box Tools Included:
- **SAST**: Semgrep, Bandit, CodeQL, Pylint, ESLint, Flake8, MyPy
- **Dependency Scanning**: npm audit, pip-audit, safety, snyk, Trivy, Grype
- **Secret Detection**: TruffleHog, detect-secrets, gitleaks
- **Web Security**: SQLMap, Nuclei, FFUF, Dalfox, XSStrike
- **Recon**: Subfinder, httpx, katana, waybackurls, gau, assetfinder
- **Analysis**: cloc, cppcheck, shellcheck, radare2, binwalk

### 📊 Flexible Scan Modes
- **Timeframe-based scanning**: Run for a specified duration (10 min - 12 hours)
- **Vulnerability-count scanning**: Continue until target number of vulnerabilities found
- **Deep/Standard/Quick modes**: Control scan depth

### 📚 StrixDB - Comprehensive Knowledge Repository
- **Permanent storage** in GitHub repository for scripts, exploits, tools, methods
- **Dynamic categories** - Create custom categories as needed
- **Full metadata** with tags, descriptions, version tracking
- **Search capabilities** - Find anything you've stored

#### Target Tracking System
- **Session continuity** - Never repeat work across sessions
- **Comprehensive profiles** - Store ALL data about each target
- **Progress tracking** - Know what's been tested and what's pending
- **Finding history** - Full PoCs, steps to reproduce, impact assessments
- **Smart recommendations** - Get suggestions based on previous work

```python
# Initialize target for tracking
strixdb_target_init(target="https://example.com", target_type="web_app")

# Start new session with context
session = strixdb_target_session_start(
    target="https://example.com",
    objective="Test authentication",
    focus_areas=["jwt", "oauth", "session"]
)
# Returns: previous_work, pending_work, recommendations

# Record findings as you go
strixdb_target_add_finding(
    target="https://example.com",
    session_id=session_id,
    title="JWT None Algorithm Bypass",
    severity="critical",
    proof_of_concept="...",
    steps_to_reproduce=[...]
)

# End session with continuation notes
strixdb_target_session_end(
    target="https://example.com",
    session_id=session_id,
    summary="Found 3 critical auth issues",
    immediate_follow_ups=["Test admin endpoints"],
    promising_leads=["Hidden /internal path"]
)
```

### 🤖 Advanced Multi-Agent Collaboration
- **Team coordination** - Create and manage agent teams
- **Target claiming** - Prevent duplicate work
- **Finding sharing** - Share for vulnerability chaining
- **Work queue** - Add discovered targets for coverage
- **Help requests** - Get specialized assistance

### 🌐 Real-Time Web Dashboard
- **Live activity monitoring** - Watch agents work in real-time
- **Collaboration network graph** - Visualize agent interactions
- **Vulnerability tracking** - See discoveries as they happen
- **Tool execution history** - Review what's been done
- **Time remaining countdown** - Progress visualization
- **Export functionality** - JSON/CSV export

### 💾 CVE Database Integration
- Search and research known vulnerabilities
- Get exploit information and references
- Automatic CVE matching for findings

### 🐳 Enhanced Docker Environment
Pre-installed with 50+ security tools:
- Full Kali Linux rolling base
- Go tools (httpx, nuclei, dalfox, etc.)
- Python tools (semgrep, bandit, etc.)
- Node tools (eslint, snyk, retire, etc.)
- Custom tools (jwt_tool, SecLists, PayloadsAllTheThings)
- Network tools (nmap, tcpdump, socat)
- Binary analysis (radare2, binwalk, xxd)

---

## 🚀 Quick Start

### Prerequisites
- GitHub repository with Actions enabled
- Qwen accounts (optional but recommended for AI capabilities)

### Setup

1. **Fork or Clone Repository**
   ```bash
   git clone https://github.com/89pl/Shalance.git
   cd Shalance
   ```

2. **Set Up Repository Secrets**
   - `QWEN_ALIASES`: Comma-separated aliases for your Qwen accounts
   - `STRIXDB_TOKEN`: GitHub PAT with repo access for StrixDB

3. **Collect Qwen Tokens**
   - Go to Actions → "Qwen Code Multi-Account Token Collection"
   - Enter number of accounts and encryption password
   - Complete OAuth authentication for each account
   - Token file is automatically encrypted and stored

4. **Run Security Scan**
   - Go to Actions → "Shalance - Advanced AI Security Scanner"
   - Enter decryption password
   - Configure target and scan parameters
   - Click "Run workflow"

---

## 📋 Workflow Configuration

### Main Scan Workflow (`shalance.yml`)

| Parameter | Description | Options |
|-----------|-------------|---------|
| `decryption_password` | Password for QWEN_TOKENS | Your password |
| `target` | Target to scan | URL, path, or repository |
| `prompt` | Custom instructions | Any additional guidance |
| `scan_type` | Scan mode | `timeframe` or `vulnerability_count` |
| `timeframe` | Duration (minutes) | 10, 15, 30, 60, 90, 120, 180, 240, 360, 480, 720 |
| `vulnerability_count` | Target vulns | 1, 3, 5, 10, 15, 20 |
| `warning_minutes` | Warning before end | 1-30 minutes |
| `scan_mode` | Depth level | quick, standard, deep |
| `white_box_mode` | Enable source analysis | true/false |
| `white_box_repo` | Repo URL for white box | GitHub URL |
| `white_box_path` | Local path for white box | File path |
| `model` | Qwen AI model | qwen3-coder-plus, qwen3-max, etc. |
| `enable_strixdb` | Enable artifact storage | true/false |
| `enable_dashboard` | Enable live dashboard | true/false |
| `enable_multi_agent` | Enable Commander mode | true/false |
| `enable_target_tracking` | Enable session continuity | true/false |

### Token Collection Workflow (`Qwen.yml`)

| Parameter | Description | Options |
|-----------|-------------|---------|
| `num_accounts` | Accounts to authenticate | 1-10 |
| `encryption_password` | Password for encryption | Your password |

---

## 🔧 Available Tools & APIs

### StrixDB Storage Tools
```python
strixdb_save(category, name, content, description, tags)
strixdb_search(query, category, tags)
strixdb_get(category, name)
strixdb_list(category, limit)
strixdb_create_category(category_name, description)
```

### Target Tracking Tools
```python
strixdb_target_init(target, target_type, description, scope)
strixdb_target_session_start(target, objective, focus_areas)
strixdb_target_add_finding(target, session_id, title, severity, ...)
strixdb_target_add_endpoint(target, session_id, endpoint, method, ...)
strixdb_target_add_note(target, session_id, note, category)
strixdb_target_add_technology(target, session_id, technology, version)
strixdb_target_update_progress(target, session_id, ...)
strixdb_target_session_end(target, session_id, summary, ...)
strixdb_target_get(target, include_findings, include_endpoints)
strixdb_target_list(limit, include_stats)
```

### Collaboration Tools
```python
claim_target(agent_state, target, test_type)
release_claim(agent_state, target, test_type)
share_finding(agent_state, title, vulnerability_type, ...)
get_collaboration_status(agent_state)
add_to_work_queue(agent_state, target, description, test_types)
get_next_work_item(agent_state, preferred_test_types)
request_help(agent_state, help_type, description)
broadcast_message(agent_state, message, message_type)
```

### CVE Database Tools
```python
search_cve(query, severity, year)
get_cve_details(cve_id)
check_exploits(cve_id)
```

### Custom Agent Tools
```python
create_custom_agent(name, specialization, capabilities)
assign_to_agent(agent_id, task)
get_agent_status(agent_id)
```

---

## 📁 Project Structure

```
Shalance/
├── .github/
│   ├── workflows/
│   │   ├── shalance.yml              # Main scan workflow
│   │   ├── Qwen.yml                  # Token collection workflow
│   │   └── build-release.yml         # Build workflow
│   └── ISSUE_TEMPLATE/
├── strix/
│   ├── agents/                       # Agent implementations
│   ├── config/                       # Configuration management
│   ├── dashboard/                    # Web dashboard
│   ├── interface/                    # CLI and TUI
│   │   └── tool_components/          # Tool renderers
│   ├── llm/
│   │   ├── cliproxy/                 # CLIProxyAPI client
│   │   ├── cliproxy_client.py        # Direct API client
│   │   ├── direct_api.py             # Direct HTTP API
│   │   └── request_queue.py          # Request management
│   ├── prompts/
│   │   ├── capabilities/
│   │   │   ├── multi_action.jinja    # Multi-action mode
│   │   │   ├── target_tracking.jinja # Target tracking guide
│   │   │   └── white_box_mode.jinja  # White box instructions
│   │   ├── coordination/
│   │   │   ├── active_commander.jinja # Commander mode
│   │   │   └── multi_agent_collaboration.jinja
│   │   └── vulnerabilities/          # Vulnerability-specific prompts
│   ├── runtime/                      # Docker and tool runtime
│   └── tools/
│       ├── collaboration/            # Team collaboration
│       ├── custom_agents/            # Custom sub-agents
│       ├── cve_database/             # CVE integration
│       ├── root_terminal/            # Privileged execution
│       ├── strixdb/                  # StrixDB storage & targets
│       ├── browser/                  # Web browser automation
│       ├── terminal/                 # Shell execution
│       ├── python/                   # Python runtime
│       └── proxy/                    # Traffic interception
├── containers/
│   ├── Dockerfile                    # Enhanced Docker image
│   └── docker-entrypoint.sh
├── pyproject.toml
└── README.md
```

---

## 🔒 Security Notes

- **Never expose API tokens** in code or logs
- **Use encrypted secrets** for all sensitive data
- **White box mode** is for authorized testing only
- **Only test applications** you own or have explicit permission to test
- **QWEN_TOKENS** are encrypted with AES-256-CBC (PBKDF2 key derivation)
- **Same decryption** as Hailer367/strix auth-token-collector.yml

---

## 🆕 What's New (Compared to Original Strix)

1. ✅ **CLIProxyAPI Integration** - Direct HTTP without litellm
2. ✅ **Same Token Encryption** - Compatible with auth-token-collector.yml
3. ✅ **Commander Mode** - Active multi-agent orchestration
4. ✅ **Multi-Action Mode** - Up to 7 actions per call
5. ✅ **Target Tracking** - Session continuity across scans
6. ✅ **StrixDB** - Permanent knowledge repository
7. ✅ **White Box Mode** - Full source code analysis
8. ✅ **Collaboration Tools** - Team coordination
9. ✅ **CVE Database** - Vulnerability research
10. ✅ **Custom Sub-Agents** - Specialized agents
11. ✅ **Real-Time Dashboard** - Live monitoring
12. ✅ **Enhanced Docker** - 50+ pre-installed tools
13. ✅ **Flexible Scan Modes** - Timeframe or vulnerability-based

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
- [Hailer367/strix](https://github.com/Hailer367/strix) - Advanced features inspiration
- [CLIProxyAPI](https://github.com/router-for-me/CLIProxyAPI) - API proxy integration

---

## ⚠️ Disclaimer

**Only test applications you own or have explicit permission to test.** 

Unauthorized security testing is illegal and unethical. You are solely responsible for ensuring your use of Shalance complies with all applicable laws and regulations.
