import requests
import sqlite3

API_URL = "https://openlibrary.org/search.json"
DB_NAME = "books.db"


def fetch_books():
    params = {
        "q": "python",
        "limit": 10
    }

    response = requests.get(
        API_URL, params=params, timeout=10
    )

    response.raise_for_status()

    return response.json().get("docs", [])


def create_table(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_key TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            author TEXT,
            publication_year INTEGER
        )
    """)


def store_books(conn, books):
    for book in books:
        book_key = book.get("key")
        title = book.get("title")
        authors = book.get("author_name") or []
        author = ", ".join(authors) or None
        year = book.get("first_publish_year")

        if not book_key or not title:
            continue

        conn.execute("""
            INSERT INTO books
                (book_key, title, author, publication_year)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(book_key) DO UPDATE SET
                title = excluded.title,
                author = excluded.author,
                publication_year = excluded.publication_year
        """, (book_key, title, author, year))


def display_books(conn):
    cursor = conn.execute("""
        SELECT id, title, author, publication_year
        FROM books
        ORDER BY id
    """)

    records = cursor.fetchall()

    print("\nBOOK DATABASE")
    print("-" * 100)

    print(f"{'ID':<5} {'Title':<45} "
          f"{'Author':<35} {'Year':<10}")

    print("-" * 100)

    for book_id, title, author, year in records:
        print(
            f"{book_id:<5} "
            f"{title[:43]:<45} "
            f"{(author or 'Unknown')[:33]:<35} "
            f"{year if year is not None else 'Unknown'}"
        )

    print("-" * 100)
    print(f"Total books: {len(records)}")


def main():
    conn = None

    try:
        books = fetch_books()
        print(f"Successfully fetched {len(books)} books.")

        conn = sqlite3.connect(DB_NAME)

        with conn:
            create_table(conn)
            store_books(conn, books)

        print("Books stored successfully.")

        display_books(conn)

    except requests.exceptions.RequestException as error:
        print(f"API Error: {error}")

    except sqlite3.Error as error:
        print(f"Database Error: {error}")

    except ValueError as error:
        print(f"Data Processing Error: {error}")

    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    main()