# MCP Database Server (SQLite)

Custom MCP (Model Context Protocol) server for SQLite database operations, integrated with a CrewAI agent.

Homework assignment for AI Agents PRO course (Fwdays Academy).

## Architecture

```
[CrewAI Agent] ←MCPServerAdapter→ [MCP Server (Python)] ←sqlite3→ [SQLite DB]
     |                                      |
     |-- role: Database Analyst              |-- tool: query_database
     |-- goal: Analyze data                  |-- tool: get_schema
     |-- tools: mcp_tools                    |-- tool: get_table_stats
                                             |-- tool: list_tables
                                             |-- transport: stdio
```

**Data flow:**
1. `agent/main.py` launches `mcp_server/server.py` as a subprocess (stdio transport)
2. `MCPServerAdapter` converts MCP tools into CrewAI-compatible tools
3. CrewAI Agent decides which tools to call and in what order
4. Results return to the agent via MCP protocol

## MCP Tools

| Tool | Description |
|------|-------------|
| `tool_query_database(sql)` | Execute SELECT query and return results |
| `tool_get_schema()` | Get CREATE TABLE statements for all tables |
| `tool_get_table_stats(table_name)` | Get row count, columns, and types for a table |
| `tool_list_tables()` | List all tables in the database |

**Security:** Only SELECT queries are allowed. INSERT/UPDATE/DELETE are rejected.

## Test Database

Bookstore domain with 4 tables:
- **authors** (10 records) — name, country, birth_year
- **books** (20 records) — title, author_id, genre, price, published_year, rating
- **customers** (8 records) — name, email, city
- **orders** (30 records) — customer_id, book_id, quantity, order_date, total_price

## Setup & Run

### Prerequisites
- Python 3.10–3.13
- OpenAI API Key

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd mcp-database-server

# Create virtual environment (requires Python 3.10–3.13, NOT 3.14)
python3.13 -m venv venv
source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### Run

```bash
# Step 1: Seed the test database
python data/seed_db.py

# Step 2: Run the agent
python agent/main.py
```

The agent will connect to the MCP server, analyze the bookstore database, and answer questions like:
- What are the top 5 most expensive books?
- Which author has the most books?
- What is the average order value by city?
- Show total sales by month

## Project Structure

```
mcp-database-server/
├── mcp_server/
│   ├── server.py          # MCP server (entry point, FastMCP)
│   └── db_tools.py        # SQLite interaction logic (pure, no MCP dependency)
├── agent/
│   └── main.py            # CrewAI agent with MCP integration
├── data/
│   ├── seed_db.py         # Script to create and populate test database
│   └── sample.db          # SQLite database (generated, git-ignored)
├── config.py              # Centralized configuration (Config class)
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
└── .env                   # Real API keys (git-ignored)
```

## Tech Stack

- **[MCP](https://modelcontextprotocol.io/)** (mcp >= 1.6.0) — Model Context Protocol server
- **[CrewAI](https://docs.crewai.com/)** (>= 0.80.0) — AI agent framework
- **crewai-tools[mcp]** (>= 1.3.0) — MCP adapter for CrewAI
- **LangChain + OpenAI** — LLM integration (GPT-4o-mini)
- **SQLite3** — embedded database (Python standard library)
