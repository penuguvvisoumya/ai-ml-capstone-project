import sqlite3
from pathlib import Path
import pandas as pd


def main():

    database_file = Path("data_pipeline/output/books.db")

    connection = sqlite3.connect(database_file)

    connection.execute("PRAGMA foreign_keys = ON")

    print("Database connected successfully.")

    # Create categories table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            category_id INTEGER PRIMARY KEY,
            category_name TEXT NOT NULL UNIQUE
        )
    """)

    # Create books table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS books (
            book_id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            price_gbp REAL,
            price_inr REAL,
            rating INTEGER,
            in_stock BOOLEAN,
            category_id INTEGER NOT NULL,
            FOREIGN KEY (category_id)
                REFERENCES categories(category_id)
        )
    """)

    # Read cleaned book data
    input_file = Path(
        "data_pipeline/output/books_clean.csv"
    )

    df = pd.read_csv(input_file)

    print("Cleaned books loaded:", len(df))

    # Get unique categories
    unique_categories = df["category"].dropna().unique()

    print(
        "Unique categories found:",
        len(unique_categories)
    )

    # Insert categories
    for category in unique_categories:

        connection.execute(
            """
            INSERT OR IGNORE INTO categories (category_name)
            VALUES (?)
            """,
            (category,)
        )
        # Insert books
    for _, row in df.iterrows():

        category_result = connection.execute(
            """
            SELECT category_id
            FROM categories
            WHERE category_name = ?
            """,
            (row["category"],)
        )

        category_id = category_result.fetchone()[0]

        connection.execute(
            """
            INSERT INTO books (
                title,
                price_gbp,
                price_inr,
                rating,
                in_stock,
                category_id
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                row["title"],
                row["price_gbp"],
                row["price_inr"],
                row["rating"],
                row["in_stock"],
                category_id
            )
        )

    print("Books inserted:", len(df))

    connection.commit()

    print(
        "Unique categories inserted:",
        len(unique_categories)
    )

    connection.close()

    print("Database setup completed successfully.")


if __name__ == "__main__":
    main()