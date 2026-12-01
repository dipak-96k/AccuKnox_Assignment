import csv
import os
import re
import sqlite3

CSV_FILE = "users.csv"
DB_NAME = "users.db"
EMAIL_PATTERN = re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$")

SAMPLE_USERS = [
    {"name": "Amit Sharma", "email": "amit.sharma@example.com"},
    {"name": "Priya Patel", "email": "priya.patel@example.com"},
    {"name": "Rahul Verma", "email": "rahul.verma@example.com"},
    {"name": "Sneha Iyer", "email": "sneha.iyer@example.com"},
    {"name": "Rohan Gupta", "email": "rohan.gupta@example.com"},
    {"name": "Neha Singh", "email": "invalid-email"},
    {"name": "", "email": "missing.name@example.com"},
    {"name": "Amit Sharma", "email": "amit.sharma@example.com"}
]


def create_sample_csv():
    if os.path.exists(CSV_FILE):
        return

    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["name", "email"])
        writer.writeheader()
        writer.writerows(SAMPLE_USERS)

    print(f"Sample file '{CSV_FILE}' created.")


def read_csv():
    with open(CSV_FILE, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("CSV file is empty.")

        headers = {h.strip().lower() for h in reader.fieldnames}

        if not {"name", "email"}.issubset(headers):
            raise ValueError("CSV must contain 'name' and 'email' columns.")

        return [
            {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
            for row in reader
        ]


def validate_rows(rows):
    valid, skipped = [], []

    for line, row in enumerate(rows, start=2):
        name = row.get("name", "")
        email = row.get("email", "").lower()

        if not name:
            skipped.append((line, "Missing name"))
        elif not EMAIL_PATTERN.match(email):
            skipped.append((line, f"Invalid email '{email}'"))
        else:
            valid.append((name, email))

    return valid, skipped


def create_table(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    """)


def insert_users(conn, users):
    inserted = 0

    for name, email in users:
        cursor = conn.execute(
            "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
            (name, email)
        )
        inserted += cursor.rowcount

    return inserted


def display_users(conn):
    records = conn.execute(
        "SELECT id, name, email FROM users ORDER BY id"
    ).fetchall()

    print("\nUSER DATABASE")
    print("-" * 70)
    print(f"{'ID':<5} {'Name':<25} {'Email':<40}")
    print("-" * 70)

    for user_id, name, email in records:
        print(f"{user_id:<5} {name[:23]:<25} {email[:38]:<40}")

    print("-" * 70)
    print(f"Total users: {len(records)}")


def main():
    conn = None

    try:
        create_sample_csv()

        rows = read_csv()
        print(f"Read {len(rows)} rows from '{CSV_FILE}'.")

        valid, skipped = validate_rows(rows)

        for line, reason in skipped:
            print(f"Skipped line {line}: {reason}")

        conn = sqlite3.connect(DB_NAME)

        with conn:
            create_table(conn)
            inserted = insert_users(conn, valid)

        print(f"\nInserted : {inserted}")
        print(f"Duplicates ignored : {len(valid) - inserted}")
        print(f"Invalid rows skipped : {len(skipped)}")

        display_users(conn)

    except FileNotFoundError:
        print(f"File Error: '{CSV_FILE}' not found.")

    except csv.Error as error:
        print(f"CSV Error: {error}")

    except sqlite3.Error as error:
        print(f"Database Error: {error}")

    except ValueError as error:
        print(f"Data Error: {error}")

    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    main()