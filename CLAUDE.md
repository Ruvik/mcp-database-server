# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

MCP (Model Context Protocol) server for SQLite database operations, integrated with a CrewAI agent. This is a homework assignment for the AI Agents PRO course (Fwdays Academy). The project demonstrates MCP's language-agnostic nature by implementing the server in Python.

## Architecture

```
[CrewAI Agent] ←MCPServerAdapter→ [MCP Server (Python)] ←sqlite3→ [SQLite DB]
```

- **MCP Server** (`mcp_server/server.py`): FastMCP-based server with stdio transport. Exposes 4 tools. Tool docstrings are read by the LLM agent to decide which tool to call — keep them descriptive and in English.
- **DB Tools** (`mcp_server/db_tools.py`): Pure SQLite logic, no MCP dependency. Separated so it can be tested or reused independently.
- **CrewAI Agent** (`agent/main.py`): Database Analyst agent connected via `MCPServerAdapter` + `StdioServerParameters`. All agent work must be inside the `with MCPServerAdapter(...)` block — exiting kills the MCP subprocess.
- **Config** (`config.py`): `Config` class with `validate()` and `print_config()` methods (pattern from module4). API keys loaded from `.env`.
- **Seed Script** (`data/seed_db.py`): Creates `data/sample.db` with bookstore schema (authors, books, customers, orders). Idempotent — safe to re-run.

## Commands

```bash
# Setup
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # then add OPENAI_API_KEY

# Seed the test database
python data/seed_db.py

# Run MCP server standalone (stdio, waits for MCP commands)
python mcp_server/server.py

# Run the CrewAI agent (connects to MCP server as subprocess)
python agent/main.py
```

## Key Technical Constraints

- **Python >=3.10, <3.14** (CrewAI requirement)
- MCP server must use **stdio transport** (stdin/stdout communication)
- Database queries restricted to **SELECT only** (security)
- MCP server must be **Python, not Node.js** — demonstrates protocol language-agnosticism
- Uses **OpenAI GPT-4o-mini** as the LLM backend

## Teaching Mode

This is a **learning project**. Code should include:
- Explanatory comments on key decisions and alternative approaches
- Type hints on all functions
- Comprehensive docstrings
- Clean, iterative implementation following the step-by-step plan in the PRD

## Reference

- Course module4 repo for patterns: https://github.com/agentspro/module4
- PRD document in repo root (`PRD`) contains full requirements in Ukrainian
