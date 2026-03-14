"""
CrewAI агент с интеграцией MCP сервера.

Поток работы:
1. Валидируем конфиг (есть ли API ключ?)
2. MCPServerAdapter запускает mcp_server/server.py как subprocess
3. Через MCP протокол получаем список tools
4. Создаём CrewAI агента с этими tools
5. Агент сам решает какие tools вызвать и в каком порядке
6. Выходим из with блока — subprocess MCP сервера завершается

Запуск: python agent/main.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from crewai import Agent, Task, Crew
from crewai_tools import MCPServerAdapter
from mcp import StdioServerParameters
from config import Config

Config.validate()
Config.print_config()


def main() -> None:
    """Запускает агента для анализа базы данных книжного магазина."""

    server_params = StdioServerParameters(
        command="python",
        args=["mcp_server/server.py"],
    )

    # Всё что работает с агентом — ВНУТРИ with блока.
    # При выходе subprocess MCP сервера завершается и tools перестают работать.
    with MCPServerAdapter(server_params, connect_timeout=60) as mcp_tools:
        print(f"Connected to MCP server. Tools ({len(mcp_tools)}):")
        for tool in mcp_tools:
            print(f"  - {tool.name}")
        print()

        analyst = Agent(
            role="Database Analyst",
            goal="Analyze the bookstore database and provide detailed, accurate insights based on the data",
            backstory=(
                "You are an expert SQL analyst with deep experience in data analysis. "
                "You always start by exploring the database structure (list tables, get schema) "
                "before writing queries. You write clean, efficient SQL and present "
                "results in a clear, readable format."
            ),
            tools=mcp_tools,
            verbose=True,
            allow_delegation=False,
        )

        analysis_task = Task(
            description=(
                "Analyze the bookstore database and answer the following questions:\n"
                "1. What are the top 5 most expensive books in the store?\n"
                "2. Which author has the most books in the database?\n"
                "3. What is the average order value by city?\n"
                "4. Show the total sales by month (order_date and total_price).\n\n"
                "Start by listing tables and understanding the schema, "
                "then write SQL queries to answer each question."
            ),
            agent=analyst,
            expected_output=(
                "A structured analytical report with answers to all 4 questions, "
                "including the SQL queries used and their results."
            ),
        )

        crew = Crew(
            agents=[analyst],
            tasks=[analysis_task],
            verbose=True,
        )

        print("Starting analysis...\n")
        result = crew.kickoff()

        print("\n" + "=" * 80)
        print("ANALYSIS RESULT")
        print("=" * 80)
        print(f"\n{result}\n")


if __name__ == "__main__":
    main()
