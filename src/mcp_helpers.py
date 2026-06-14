"""
mcp_helpers.py
--------------
Small, reusable helpers for the "Using MCP in LangChain" lab.

Keeping this logic in one place (instead of repeating it in every notebook cell)
follows DRY/KISS: the notebook stays readable and focused on *demonstrating*
concepts, while the mechanical wiring lives here and can be unit-tested or reused.

Public API
    build_filesystem_server(docs_dir)   -> dict   (server config for MultiServerMCPClient)
    build_energy_server(server_path)    -> dict   (server config for the custom MCP server)
    get_chat_model()                    -> a LangChain chat model (Anthropic, else OpenAI)
    describe_tools(tools)               -> str    (human-readable tool listing)
    resources_to_context(blobs)         -> str    (flatten MCP resources into a prompt string)
    extract_final_text(agent_result)    -> str    (pull the agent's last message text)
"""
from __future__ import annotations

import os
import shutil
from typing import Any, Iterable


# --------------------------------------------------------------------------- servers
def build_filesystem_server(docs_dir: str) -> dict:
    """Return a MultiServerMCPClient config entry for the official filesystem server.

    On a normal machine this is launched with `npx`, which downloads the package on
    first run. If npx is unavailable we fall back to a locally installed binary.
    """
    docs_dir = os.path.abspath(docs_dir)
    if shutil.which("npx"):
        command, args = "npx", ["-y", "@modelcontextprotocol/server-filesystem", docs_dir]
    else:  # fallback: `npm install @modelcontextprotocol/server-filesystem` in the project
        local_bin = os.path.abspath("node_modules/.bin/mcp-server-filesystem")
        command, args = local_bin, [docs_dir]
    return {"command": command, "args": args, "transport": "stdio"}


def build_energy_server(server_path: str) -> dict:
    """Return a MultiServerMCPClient config entry for our custom energy-grid server."""
    return {
        "command": "python",
        "args": [os.path.abspath(server_path)],
        "transport": "stdio",
    }


# ----------------------------------------------------------------------------- model
def get_chat_model(temperature: float = 0.0):
    """Return a LangChain chat model based on whichever API key is present.

    Preference order: Anthropic (Claude) -> OpenAI. Raises a clear error if neither
    key is set so the notebook fails fast with an actionable message.
    """
    if os.getenv("ANTHROPIC_API_KEY"):
        from langchain_anthropic import ChatAnthropic
        model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")
        return ChatAnthropic(model=model, temperature=temperature)
    if os.getenv("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI
        model = os.getenv("OPENAI_MODEL", "gpt-4.1")
        return ChatOpenAI(model=model, temperature=temperature)
    raise RuntimeError(
        "No LLM key found. Set ANTHROPIC_API_KEY (or OPENAI_API_KEY) in your .env file."
    )


# ------------------------------------------------------------------------- utilities
def describe_tools(tools: Iterable[Any]) -> str:
    """Return a readable, numbered listing of LangChain tools."""
    lines = []
    for i, t in enumerate(tools, 1):
        desc = (t.description or "").strip().splitlines()[0] if t.description else ""
        lines.append(f"{i:>2}. {t.name} - {desc[:80]}")
    return "\n".join(lines)


def resources_to_context(blobs: Iterable[Any]) -> str:
    """Flatten MCP resource Blob objects into a single context string for a prompt."""
    chunks = []
    for b in blobs:
        uri = b.metadata.get("uri", "resource") if getattr(b, "metadata", None) else "resource"
        chunks.append(f"### {uri}\n{b.as_string().strip()}")
    return "\n\n".join(chunks)


def extract_final_text(agent_result: dict) -> str:
    """Pull the text of the agent's final message from a create_agent result."""
    messages = agent_result.get("messages", [])
    if not messages:
        return "(no messages returned)"
    last = messages[-1]
    content = getattr(last, "content", last)
    if isinstance(content, list):  # content blocks
        return "".join(
            block.get("text", "") for block in content if isinstance(block, dict)
        ).strip()
    return str(content).strip()
