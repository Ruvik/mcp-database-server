"""
Модуль для работы с SQLite базой данных.

Чистая логика работы с данными, без привязки к MCP.
Все функции принимают путь к БД как параметр.
"""

import sqlite3
from pathlib import Path


def _connect(db_path: Path) -> sqlite3.Connection:
    """Создаёт соединение с SQLite базой. row_factory = Row для доступа по имени колонки."""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def _validate_select(sql: str) -> None:
    """Проверяет, что запрос — только SELECT (безопасность)."""
    stripped = sql.strip().upper()
    if not stripped.startswith("SELECT"):
        raise ValueError(
            f"Only SELECT queries are allowed. Got: {sql[:50]}"
        )


def query_database(db_path: Path, sql: str) -> str:
    """Выполняет SELECT-запрос и возвращает результат как текст."""
    _validate_select(sql)

    conn = _connect(db_path)
    try:
        cursor = conn.execute(sql)
        rows = cursor.fetchall()

        if not rows:
            return "Query returned no results."

        columns = [desc[0] for desc in cursor.description]

        result_lines = [" | ".join(columns)]
        result_lines.append("-" * len(result_lines[0]))
        for row in rows:
            result_lines.append(" | ".join(str(value) for value in row))

        return "\n".join(result_lines)
    except sqlite3.Error as e:
        return f"SQL error: {e}"
    finally:
        conn.close()


def get_schema(db_path: Path) -> str:
    """Возвращает CREATE TABLE statements для всех таблиц."""
    conn = _connect(db_path)
    try:
        cursor = conn.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL"
        )
        schemas = [row["sql"] for row in cursor.fetchall()]

        if not schemas:
            return "No tables found in database."

        return "\n\n".join(schemas)
    except sqlite3.Error as e:
        return f"Error reading schema: {e}"
    finally:
        conn.close()


def get_table_stats(db_path: Path, table_name: str) -> str:
    """Возвращает статистику таблицы: количество строк, колонки, типы."""
    conn = _connect(db_path)
    try:
        # Проверяем что таблица существует (защита от SQL injection через имя таблицы)
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,),
        )
        if not cursor.fetchone():
            return f"Table '{table_name}' not found."

        count_cursor = conn.execute(f"SELECT COUNT(*) as cnt FROM [{table_name}]")
        row_count = count_cursor.fetchone()["cnt"]

        pragma_cursor = conn.execute(f"PRAGMA table_info([{table_name}])")
        columns = pragma_cursor.fetchall()

        lines = [
            f"Table: {table_name}",
            f"Row count: {row_count}",
            f"Columns ({len(columns)}):",
        ]
        for col in columns:
            pk_marker = " [PRIMARY KEY]" if col["pk"] else ""
            not_null = " NOT NULL" if col["notnull"] else ""
            lines.append(f"  - {col['name']} ({col['type']}{not_null}{pk_marker})")

        return "\n".join(lines)
    except sqlite3.Error as e:
        return f"Error getting stats for '{table_name}': {e}"
    finally:
        conn.close()


def list_tables(db_path: Path) -> str:
    """Возвращает список всех таблиц в базе данных."""
    conn = _connect(db_path)
    try:
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        tables = [row["name"] for row in cursor.fetchall()]

        if not tables:
            return "No tables found in database."

        return "Tables in database:\n" + "\n".join(f"  - {t}" for t in tables)
    except sqlite3.Error as e:
        return f"Error listing tables: {e}"
    finally:
        conn.close()
