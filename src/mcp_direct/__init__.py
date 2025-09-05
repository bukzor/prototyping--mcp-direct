"""
mcp-direct: Direct CLI access to MCP servers without LLM intermediary.

This package provides a command-line interface for calling MCP (Model Context Protocol)
server tools directly, bypassing the need for an LLM to mediate the interaction.
"""

__version__ = "0.1.0"
__author__ = "Buck"
__email__ = "buck@example.com"

from .client import MCPDirectClient
from .cli import main

__all__ = ["MCPDirectClient", "main"]