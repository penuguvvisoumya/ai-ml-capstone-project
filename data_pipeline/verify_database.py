import sqlite3
from pathlib import Path


def main():

    database_file = Path(
        "data_pipeline/output/books.db"
    )

    connection = sqlite3.connect(database_file)

    connection.execute("PRAGMA foreign_keys = ON")

    # Count categories
    category_count = connection.execute(
        "SELECT COUNT(*) FROM categories"
    ).fetchone()[0]

    # Count books
    book_count = connection.execute(
        "SELECT COUNT(*) FROM books"
    ).fetchone()[0]

    print("Number of categories:", category_count)
    print("Number of books:", book_count)

    # Show a few books with their categories
    results = connection.execute("""
        SELECT
            books.book_id,
            books.title,
            categories.category_name
        FROM books
        JOIN categories
            ON books.category_id = categories.category_id
        LIMIT 5
    """).fetchall()

    print()
    print("Sample books with categories:")

    for row in results:
        print(row)

    connection.close()


if __name__ == "__main__":
    main()