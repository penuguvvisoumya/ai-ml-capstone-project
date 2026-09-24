import sqlite3
from pathlib import Path
import pandas as pd


def main():

    database_file = Path(
        "data_pipeline/output/books.db"
    )

    connection = sqlite3.connect(database_file)

    # SQL Query 1
    query_1 = """
        SELECT title, price_gbp, rating
        FROM books
        WHERE rating >= 4
    """

    df_query_1 = pd.read_sql(
        query_1,
        connection
    )

    print("QUERY 1 USING pd.read_sql()")
    print(df_query_1.head())
    print()
    print("Rows returned:", len(df_query_1))

    # SQL Query 2
    query_2 = """
        SELECT title, price_gbp
        FROM books
        ORDER BY price_gbp DESC
        LIMIT 5
    """

    df_query_2 = pd.read_sql(
        query_2,
        connection
    )

    print()
    print("QUERY 2 USING pd.read_sql()")
    print(df_query_2)
    print()
    print("Rows returned:", len(df_query_2))

    

    connection.close()


if __name__ == "__main__":
    main()