# mcp-direct

**Direct CLI access to MCP (Model Context Protocol) servers without requiring an LLM intermediary.**

## Quick Start

```bash
# Install
pip install mcp-direct

# List available MCP servers  
mcp-direct list-servers

# Call any MCP tool directly
mcp-direct sentry search_issues --organizationSlug=myorg --limit=10 > issues.json

# Pretty-print for humans
mcp-direct sentry search_issues --limit=5 --pretty
```

## Why mcp-direct?

MCP is powerful but currently requires an LLM for all operations. This creates friction for:

- **Bulk data operations** - Export 1000s of records without token limits
- **Automation** - Integrate MCP tools into CI/CD pipelines
- **Testing** - Test MCP servers without full LLM setup
- **Scripting** - Build data pipelines with standard Unix tools

## Examples

### Sentry Integration
```bash
# Export all critical errors
mcp-direct sentry search_issues \
  --naturalLanguageQuery="critical errors last 24h" \
  --limit=100 > critical_errors.json

# Get issue details
mcp-direct sentry get_issue_details --issueId=PROJECT-123
```

### CI/CD Pipeline
```bash
#!/bin/bash
# Check for errors before deployment
errors=$(mcp-direct sentry search_issues --limit=1 | jq '. | length')
if [ "$errors" -gt "0" ]; then
  echo "❌ Errors detected, blocking deployment"
  exit 1
fi
```

### Data Processing Pipeline
```bash
# Chain operations with standard Unix tools
mcp-direct sentry search_issues --limit=1000 | \
  jq '.[] | select(.status=="unresolved")' | \
  mcp-direct filesystem write --path=unresolved.json
```

## Installation

```bash
# From PyPI (when available)
pip install mcp-direct

# From source
git clone https://github.com/your-username/mcp-direct
cd mcp-direct
pip install -e .
```

## Configuration

mcp-direct automatically discovers MCP servers from your existing Claude Code configuration. No additional setup required!

## Status

🚧 **Early Development** - Core functionality working, API may change

- [x] Basic CLI framework
- [x] MCP server discovery
- [x] Tool execution  
- [ ] Streaming responses
- [ ] Advanced error handling
- [ ] Package distribution

## Contributing

See [CLAUDE.md](CLAUDE.md) for detailed architecture and development information.

## License

MIT License - see LICENSE file for details.