# MCP-Direct: CLI Tool for Direct MCP Server Access

## Problem Statement

**The Gap**: Model Context Protocol (MCP) is powerful but requires an LLM intermediary for all operations. This creates friction for:

- **Bulk data operations** - All data must flow through LLM token processing
- **Automation/scripting** - Can't integrate MCP tools into CI/CD pipelines  
- **Testing MCP servers** - Need full LLM setup just to test a server
- **Simple queries** - Overkill to spin up LLM for basic API calls

**Current State**: To get 100 Sentry issues, you must:
1. Ask Claude to call `mcp__sentry__search_issues(limit=100)`
2. Claude processes all 100 issues through its working memory
3. Claude formats/presents the results
4. Manual copy-paste to get data to disk

**Desired State**: Direct CLI access:
```bash
mcp-direct sentry search_issues --limit=100 > issues.json
```

## Solution Design

### Architecture

```
┌─────────────────┐    JSON-RPC over stdio    ┌─────────────────┐
│   mcp-direct    │◄─────────────────────────►│   MCP Server    │
│   CLI Client    │                            │   (e.g. Sentry) │
└─────────────────┘                            └─────────────────┘
         │                                              │
         ▼                                              ▼
┌─────────────────┐                            ┌─────────────────┐
│   Local Files   │                            │  External APIs  │
│   stdout/pipes  │                            │   (Sentry, etc) │
└─────────────────┘                            └─────────────────┘
```

### Core Features

#### 1. Server Discovery & Connection
```bash
# List available MCP servers (from Claude Code config)
mcp-direct list-servers

# Connect to specific server and show capabilities
mcp-direct sentry info
mcp-direct sentry list-tools
```

#### 2. Direct Tool Execution
```bash
# Call any MCP tool directly
mcp-direct SERVER TOOL [--param=value] [--output=file.json]

# Examples:
mcp-direct sentry search_issues --organizationSlug=sentry --limit=100
mcp-direct filesystem read --path=/etc/hosts
mcp-direct database query --sql="SELECT * FROM users"
```

#### 3. Output Formats & Piping
```bash
# JSON output (default)
mcp-direct sentry search_issues --limit=10 > issues.json

# Pretty-printed for humans
mcp-direct sentry search_issues --limit=10 --pretty

# Pipe between tools
mcp-direct sentry search_issues --limit=100 | \
  jq '.[] | select(.status=="unresolved")' | \
  mcp-direct filesystem write --path=unresolved.json
```

#### 4. Authentication Handling
- Reuse existing MCP server auth (from Claude Code config)
- Support environment variables
- CLI flags for override auth

### Implementation Plan

#### Phase 1: Core Infrastructure
- [x] Project structure
- [ ] MCP Python SDK integration
- [ ] Basic CLI framework (Click)
- [ ] Server discovery from Claude Code config
- [ ] JSON-RPC client wrapper

#### Phase 2: Tool Execution
- [ ] Dynamic tool discovery
- [ ] Parameter validation
- [ ] Error handling & user-friendly messages
- [ ] Output formatting (JSON, pretty-print)

#### Phase 3: Advanced Features  
- [ ] Streaming for large responses
- [ ] Batch operations
- [ ] Configuration management
- [ ] Shell completion

#### Phase 4: Ecosystem Integration
- [ ] Documentation & examples
- [ ] Package for pip/homebrew
- [ ] Integration with common workflows

### Technical Details

#### Dependencies
```toml
[project]
dependencies = [
    "mcp>=0.1.0",           # Official MCP Python SDK
    "click>=8.0.0",         # CLI framework
    "rich>=13.0.0",         # Pretty output formatting
    "pydantic>=2.0.0",      # Data validation
    "httpx>=0.25.0",        # HTTP client for SSE transport
    "anyio>=3.0.0",         # Async support
]
```

#### MCP Server Configuration Discovery
```python
# Read from Claude Code's MCP configuration
# ~/.claude/settings.json or similar
def discover_mcp_servers():
    config_paths = [
        "~/.claude/settings.json",
        "~/.config/claude-code/settings.json",
        "./claude_code_mcp_settings.json"
    ]
    # Parse MCP server configurations
```

#### CLI Interface Design
```python
@click.group()
def cli():
    """Direct CLI access to MCP servers"""
    pass

@cli.command()
@click.argument('server')
@click.argument('tool')
@click.option('--output', '-o', help='Output file')
@click.option('--pretty', is_flag=True, help='Human-readable output')
def call(server, tool, output, pretty, **kwargs):
    """Call a tool on an MCP server"""
    # Implementation here
```

### Use Cases & Examples

#### 1. Sentry Bulk Export (Original Use Case)
```bash
# Export all thread leak issues to JSON
mcp-direct sentry search_issues \
  --organizationSlug=sentry \
  --projectSlugOrId=proj-thread-leaks \
  --limit=100 \
  --output=thread_leaks.json

# Process with existing tools
cat thread_leaks.json | jq '.[] | select(.culprit | contains("test_"))' > test_issues.json
```

#### 2. CI/CD Integration
```bash
#!/bin/bash
# Check for critical errors before deployment
CRITICAL_ERRORS=$(mcp-direct sentry search_issues \
  --naturalLanguageQuery="critical errors last 1 hour" \
  --limit=1 | jq '. | length')

if [ "$CRITICAL_ERRORS" -gt "0" ]; then
  echo "❌ Critical errors detected, blocking deployment"
  exit 1
fi
```

#### 3. MCP Server Testing
```bash
# Test all tools on a server
for tool in $(mcp-direct myserver list-tools --json | jq -r '.[]'); do
  echo "Testing $tool..."
  mcp-direct myserver "$tool" --help || echo "❌ $tool failed"
done
```

#### 4. Data Pipeline Automation
```bash
# Daily data export pipeline
mcp-direct database query --sql="SELECT * FROM daily_metrics" | \
  jq '.[] | {date, users, revenue}' | \
  mcp-direct sheets append --spreadsheet="metrics" --worksheet="daily"
```

### Advantages Over Current Approach

| Current (LLM-mediated) | MCP-Direct | 
|------------------------|------------|
| All data through LLM tokens | Direct data flow |
| Interactive only | Scriptable/automatable |
| Manual copy-paste | Standard I/O redirection |
| Context window limits | No token limits |
| Requires LLM running | Lightweight CLI |
| Human-in-the-loop | Fully automated |

### Future Enhancements

#### Tool Composition
```bash
# Chain MCP tools together
mcp-direct sentry search_issues --limit=100 | \
  mcp-direct-transform extract-test-files | \
  mcp-direct filesystem batch-edit --pattern="@pytest.mark.thread_leak_allowlist"
```

#### Configuration Profiles
```bash
# Save common operations
mcp-direct config save sentry-thread-leaks \
  "sentry search_issues --organizationSlug=sentry --projectSlugOrId=proj-thread-leaks"

# Run saved operation
mcp-direct run sentry-thread-leaks --limit=50
```

#### Interactive Mode
```bash
# REPL for exploring MCP servers
mcp-direct interactive sentry
> list-tools
> search_issues --limit=5
> get_issue_details PROJ-THREAD-LEAKS-1A
```

## Development Workflow

### Getting Started
```bash
cd ~/claude/mcp-direct
python -m venv venv
source venv/bin/activate
pip install -e .

# Test against Sentry MCP server
mcp-direct sentry list-tools
```

### Testing Strategy
- Unit tests for core MCP client functionality
- Integration tests with real MCP servers
- Mock MCP server for reliable testing
- CLI integration tests

### Documentation
- README.md for users
- API documentation for developers
- Example scripts for common workflows
- Troubleshooting guide

## Success Metrics

### Technical Success
- [ ] Can connect to any MCP server
- [ ] Can call any exposed tool
- [ ] Proper error handling & user experience
- [ ] Performance suitable for bulk operations
- [ ] Stable API for scripting

### Adoption Success
- [ ] Solves Buck's thread leak allowlist task efficiently
- [ ] Community interest in MCP ecosystem
- [ ] Integration into developer workflows
- [ ] Reduces friction for MCP server development

## Open Questions

1. **Server Discovery**: How to reliably find and connect to MCP servers?
2. **Authentication**: How to handle different auth methods across servers?
3. **Error Handling**: How to provide useful errors without LLM interpretation?
4. **Streaming**: How to handle large responses efficiently?
5. **Backwards Compatibility**: How to handle MCP protocol evolution?

## Related Work

- **MCP Python SDK**: Official protocol implementation
- **Claude Code**: MCP client integration reference
- **mcp-cli**: Existing but LLM-dependent
- **Cursor**: Another MCP client implementation

---

**Next Steps**: Implement Phase 1 - Core Infrastructure

1. Set up Python project with proper dependencies
2. Create basic CLI framework
3. Implement MCP server discovery
4. Build JSON-RPC client wrapper
5. Test with Sentry MCP server