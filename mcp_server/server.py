"""
MCP сервер для работы с SQLite базой данных.

Принимает запросы по MCP протоколу и делегирует выполнение в db_tools.py.
Используем FastMCP — высокоуровневый API библиотеки mcp.
Транспорт: stdio (stdin/stdout).

Запуск: python mcp_server/server.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp.server.fastmcp import FastMCP
from config import Config
from mcp_server.db_tools import query_database, get_schema, get_table_stats, list_tables

mcp = FastMCP("database-server")


@mcp.tool()
def tool_query_database(sql: str) -> str:
    """Execute a SELECT SQL query on the bookstore database and return results.

    Use this tool to run analytical queries. Only SELECT statements are allowed.
    Example: SELECT title, price FROM books WHERE genre = 'Fiction' ORDER BY price DESC
    """
    return query_database(Config.DATABASE_PATH, sql)


@mcp.tool()
def tool_get_schema() -> str:
    """Get the database schema (CREATE TABLE statements for all tables).

    Use this first to understand the database structure before writing queries.
    Returns column names, types, and foreign key relationships.
    """
    return get_schema(Config.DATABASE_PATH)


@mcp.tool()
def tool_get_table_stats(table_name: str) -> str:
    """Get statistics for a specific table: row count, column names and types.

    Args:
        table_name: Name of the table (e.g. 'books', 'authors', 'orders', 'customers')
    """
    return get_table_stats(Config.DATABASE_PATH, table_name)


@mcp.tool()
def tool_list_tables() -> str:
    """List all available tables in the database.

    Start here to discover what data is available.
    """
    return list_tables(Config.DATABASE_PATH)


if __name__ == "__main__":
    mcp.run()
