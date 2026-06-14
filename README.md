# Using MCP in LangChain — Week 9 Lab

A LangChain 1.x agent that accesses external systems through the **Model Context Protocol (MCP)**.
It connects to the official **filesystem** MCP server and to a **custom energy-grid** MCP server
(tools *and* resources), then builds agents that use them — framed around an energy / power-grid
consulting use case.

## What it demonstrates
- Connecting to MCP servers with `MultiServerMCPClient`
- Loading MCP **tools** into LangChain (`get_tools()`)
- Accessing MCP **resources** as agent context (`get_resources()`)
- Building agents with `create_agent` (LangChain 1.x)
- A **multi-server** agent and a **custom** MCP server (extension activities)
- A practical **document-analysis** agent over energy documents

## Requirements
- macOS / Linux / Windows, **Python 3.10+** (developed on 3.12)
- **Node.js 18+** (only for the official filesystem server, launched via `npx`)
- An **Anthropic** API key (default) or an **OpenAI** key

## Setup
```bash
# 1. create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate          # macOS/Linux
# .venv\Scripts\activate           # Windows PowerShell

# 2. install dependencies
pip install -r requirements.txt

# 3. add your key
cp .env.example .env               # then edit .env and paste your key

# 4. (optional) pre-install the filesystem server so the first run is instant
npm install @modelcontextprotocol/server-filesystem
```

## Run
Open the notebook and run cells top to bottom:
```bash
jupyter lab notebooks/mcp_langchain_lab.ipynb
```
The custom energy server (`src/energy_grid_server.py`) is launched automatically by the
notebook as a subprocess — you do not start it manually.

### Quick non-LLM check (no API key needed)
To verify MCP connectivity, tool loading and resources without calling an LLM, see
`outputs/verified_run_log.txt` for a captured run, or run the smoke logic in `src/mcp_helpers.py`.

## File map
```
mcp-langchain-lab/
├── notebooks/
│   └── mcp_langchain_lab.ipynb     # MAIN deliverable: full step-by-step walkthrough
├── src/
│   ├── energy_grid_server.py       # custom MCP server (energy tools + resources)
│   └── mcp_helpers.py              # reusable wiring (DRY): client config, model, formatting
├── documents/                      # sample energy docs for the filesystem server
│   ├── grid_balancing_report.md
│   ├── scada_alarms.txt
│   └── entso_e_notes.md
├── outputs/
│   └── verified_run_log.txt        # captured proof of MCP connection/tools/resources
├── build_notebook.py               # regenerates the notebook from source (optional)
├── requirements.txt
├── .env.example
├── lab_summary.md                  # required MCP-vs-direct-API paragraph
└── README.md
```

## Notebook structure (maps to the lab brief)
| Step | What it covers |
|------|----------------|
| 1 | Setup, env vars, version check |
| 2 | Connect to the filesystem MCP server, list tools |
| 3 | Load/inspect MCP tools as LangChain tools (direct call) |
| 4 | Build an agent that uses MCP tools |
| 5 | Access MCP **resources** via the custom energy server |
| 6 | Combined **multi-server** agent |
| 7 | (optional) MCP vs direct API comparison |
| 8 | (optional) practical document-analysis agent |

## Notes
- The lab brief references illustrative method names (`get_langchain_tools()`); the current
  `langchain-mcp-adapters` (0.3.x) uses **`get_tools()`** and **`get_resources()`**.
- `MultiServerMCPClient` is **stateless** in this version — no explicit `disconnect()` is needed.
