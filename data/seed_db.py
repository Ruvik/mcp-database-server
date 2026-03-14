"""
Seed-скрипт для создания и наполнения тестовой SQLite базы данных.

Создаёт схему и заполняет тестовыми данными.
При каждом запуске пересоздаёт базу с нуля (DROP IF EXISTS).

Домен: книжный онлайн-магазин.
Таблицы: authors, books, customers, orders.

Запуск: python data/seed_db.py
"""

import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import Config


def create_schema(cursor: sqlite3.Cursor) -> None:
    """Создаёт схему базы данных (4 таблицы)."""
    cursor.executescript("""
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS books;
        DROP TABLE IF EXISTS authors;
        DROP TABLE IF EXISTS customers;

        CREATE TABLE authors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            country TEXT NOT NULL,
            birth_year INTEGER NOT NULL
        );

        CREATE TABLE books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author_id INTEGER NOT NULL,
            genre TEXT NOT NULL,
            price REAL NOT NULL,
            published_year INTEGER NOT NULL,
            rating REAL NOT NULL,
            FOREIGN KEY (author_id) REFERENCES authors(id)
        );

        CREATE TABLE customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            city TEXT NOT NULL
        );

        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            book_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            total_price REAL NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(id),
            FOREIGN KEY (book_id) REFERENCES books(id)
        );
    """)


def seed_data(cursor: sqlite3.Cursor) -> None:
    """Заполняет таблицы тестовыми данными."""

    authors = [
        ("George Orwell", "United Kingdom", 1903),
        ("Gabriel García Márquez", "Colombia", 1927),
        ("Haruki Murakami", "Japan", 1949),
        ("Margaret Atwood", "Canada", 1939),
        ("Fyodor Dostoevsky", "Russia", 1821),
        ("Chimamanda Ngozi Adichie", "Nigeria", 1977),
        ("Jorge Luis Borges", "Argentina", 1899),
        ("Ursula K. Le Guin", "United States", 1929),
        ("Albert Camus", "France", 1913),
        ("Olga Tokarczuk", "Poland", 1962),
    ]
    cursor.executemany(
        "INSERT INTO authors (name, country, birth_year) VALUES (?, ?, ?)",
        authors,
    )

    # author_id соответствует порядку вставки авторов (1-10)
    books = [
        ("1984", 1, "Dystopia", 12.99, 1949, 4.7),
        ("Animal Farm", 1, "Satire", 9.99, 1945, 4.6),
        ("One Hundred Years of Solitude", 2, "Magic Realism", 14.99, 1967, 4.8),
        ("Love in the Time of Cholera", 2, "Romance", 13.49, 1985, 4.5),
        ("Norwegian Wood", 3, "Fiction", 11.99, 1987, 4.3),
        ("Kafka on the Shore", 3, "Surrealism", 13.99, 2002, 4.4),
        ("The Handmaid's Tale", 4, "Dystopia", 14.49, 1985, 4.6),
        ("Oryx and Crake", 4, "Science Fiction", 12.99, 2003, 4.2),
        ("Crime and Punishment", 5, "Classic", 10.99, 1866, 4.7),
        ("The Brothers Karamazov", 5, "Classic", 13.99, 1880, 4.8),
        ("Americanah", 6, "Fiction", 14.99, 2013, 4.5),
        ("Half of a Yellow Sun", 6, "Historical Fiction", 12.49, 2006, 4.6),
        ("Ficciones", 7, "Short Stories", 11.49, 1944, 4.7),
        ("The Aleph", 7, "Short Stories", 10.99, 1949, 4.5),
        ("The Left Hand of Darkness", 8, "Science Fiction", 12.99, 1969, 4.6),
        ("A Wizard of Earthsea", 8, "Fantasy", 10.49, 1968, 4.5),
        ("The Stranger", 9, "Existentialism", 9.99, 1942, 4.5),
        ("The Plague", 9, "Existentialism", 11.99, 1947, 4.6),
        ("Flights", 10, "Fiction", 13.49, 2007, 4.3),
        ("Drive Your Plow Over the Bones of the Dead", 10, "Mystery", 12.99, 2009, 4.4),
    ]
    cursor.executemany(
        "INSERT INTO books (title, author_id, genre, price, published_year, rating) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        books,
    )

    customers = [
        ("Alice Johnson", "alice@example.com", "New York"),
        ("Bob Smith", "bob@example.com", "London"),
        ("Carlos Rivera", "carlos@example.com", "Madrid"),
        ("Diana Chen", "diana@example.com", "Tokyo"),
        ("Eva Müller", "eva@example.com", "Berlin"),
        ("Frank Wilson", "frank@example.com", "New York"),
        ("Grace Kim", "grace@example.com", "Tokyo"),
        ("Henry Brown", "henry@example.com", "London"),
    ]
    cursor.executemany(
        "INSERT INTO customers (name, email, city) VALUES (?, ?, ?)",
        customers,
    )

    # Разброс по месяцам для анализа трендов
    orders = [
        (1, 1, 2, "2024-01-15", 25.98),
        (1, 3, 1, "2024-02-20", 14.99),
        (2, 5, 1, "2024-01-10", 11.99),
        (2, 9, 3, "2024-03-05", 32.97),
        (3, 2, 1, "2024-02-14", 9.99),
        (3, 7, 2, "2024-04-22", 28.98),
        (4, 6, 1, "2024-03-18", 13.99),
        (4, 10, 1, "2024-05-30", 13.99),
        (5, 15, 2, "2024-04-12", 25.98),
        (5, 17, 1, "2024-06-01", 9.99),
        (6, 1, 1, "2024-05-20", 12.99),
        (6, 11, 2, "2024-07-15", 29.98),
        (7, 6, 1, "2024-06-10", 13.99),
        (7, 14, 3, "2024-08-05", 32.97),
        (8, 3, 1, "2024-07-22", 14.99),
        (8, 18, 2, "2024-09-11", 23.98),
        (1, 12, 1, "2024-08-30", 12.49),
        (2, 16, 2, "2024-09-15", 20.98),
        (3, 19, 1, "2024-10-01", 13.49),
        (4, 20, 1, "2024-10-18", 12.99),
        (5, 4, 2, "2024-11-05", 26.98),
        (6, 8, 1, "2024-11-20", 12.99),
        (7, 13, 1, "2024-12-01", 11.49),
        (8, 10, 2, "2024-12-15", 27.98),
        (1, 7, 1, "2025-01-10", 14.49),
        (2, 15, 1, "2025-01-25", 12.99),
        (3, 1, 2, "2025-02-14", 25.98),
        (4, 9, 1, "2025-02-28", 10.99),
        (5, 20, 1, "2025-03-10", 12.99),
        (6, 3, 3, "2025-03-15", 44.97),
    ]
    cursor.executemany(
        "INSERT INTO orders (customer_id, book_id, quantity, order_date, total_price) "
        "VALUES (?, ?, ?, ?, ?)",
        orders,
    )


def main() -> None:
    """Точка входа: создаёт директорию, базу, схему и заполняет данными."""
    Config.DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(Config.DATABASE_PATH)
    cursor = conn.cursor()

    # В SQLite foreign keys отключены по умолчанию
    cursor.execute("PRAGMA foreign_keys = ON")

    create_schema(cursor)
    seed_data(cursor)

    conn.commit()
    conn.close()

    print(f"Database created successfully: {Config.DATABASE_PATH}")
    print("Tables: authors (10), books (20), customers (8), orders (30)")


if __name__ == "__main__":
    main()
