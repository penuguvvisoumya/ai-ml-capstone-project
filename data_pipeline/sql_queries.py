import sqlite3
from pathlib import Path


def main():

    database_file = Path(
        "data_pipeline/output/books.db"
    )

    output_file = Path(
        "data_pipeline/output/sql_query_results.txt"
    )

    connection = sqlite3.connect(database_file)

    # All five required SQL queries
    queries = {

        "QUERY 1 - SELECT + WHERE": """
            SELECT title, price_gbp, rating
            FROM books
            WHERE rating >= 4
        """,

        "QUERY 2 - ORDER BY + LIMIT": """
            SELECT title, price_gbp
            FROM books
            ORDER BY price_gbp DESC
            LIMIT 5
        """,

        "QUERY 3 - DISTINCT": """
            SELECT DISTINCT rating
            FROM books
            ORDER BY rating
        """,

        "QUERY 4 - BETWEEN": """
            SELECT title, price_gbp, rating
            FROM books
            WHERE price_gbp BETWEEN 20 AND 30
            ORDER BY price_gbp
        """,

        "QUERY 5 - JOIN": """
            SELECT
                books.title,
                books.price_gbp,
                categories.category_name
            FROM books
            JOIN categories
                ON books.category_id = categories.category_id
            ORDER BY books.title
            LIMIT 10
        """
    }

    # Store all output in memory first
    all_output = []

    for query_name, query in queries.items():

        results = connection.execute(query).fetchall()

        # Console output
        print()
        print("=" * 60)
        print(query_name)
        print("=" * 60)

        print()
        print("SQL:")
        print(query)

        print("RESULTS:")

        for row in results:
            print(row)

        # Prepare output for text file
        all_output.append("=" * 60)
        all_output.append(query_name)
        all_output.append("=" * 60)
        all_output.append("")
        all_output.append("SQL:")
        all_output.append(query)
        all_output.append("RESULTS:")

        for row in results:
            all_output.append(str(row))

        all_output.append("")

    connection.close()

    # Save all queries and results
    output_file.write_text(
        "\n".join(all_output),
        encoding="utf-8"
    )

    print()
    print("=" * 60)
    print("SQL query results saved to:")
    print(output_file)
    print("=" * 60)


if __name__ == "__main__":
    main()