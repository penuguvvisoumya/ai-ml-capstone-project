# Module 1: Data Pipeline

## Overview

This module collects book information from Books to Scrape, cleans the data, converts the prices from GBP to INR, stores the data in SQLite, and runs SQL queries on the stored data.

The main Python files used in this module are:

* `scrape_books.py`
* `clean_books.py`
* `create_database.py`
* `verify_database.py`
* `sql_queries.py`
* `compare_sql_pandas.py`

The generated files are stored in the `output` folder.

## Data Collection

The scraper uses the first five pages of the Books to Scrape product listing.

The scraping code uses `requests` to download the pages and `BeautifulSoup` to extract the required information.

The following fields were collected:

* title
* price_gbp
* rating
* availability
* in_stock
* category

A total of 100 books were collected from the five pages. The data contains 29 different categories.

The raw data is saved in:

`data_pipeline/output/books_raw.csv`

## Data Cleaning

The raw CSV file is read using pandas.

The `price_gbp` and `rating` columns are converted to numeric values using `pd.to_numeric()` with `errors="coerce"`.

If numeric conversion produces missing values, the code uses the median value of that column for imputation.

For this dataset, there were no missing values after conversion, so no imputation was required.

The rating column was also checked to make sure that all values were between 1 and 5. There were no invalid rating values.

The `in_stock` column was checked for Boolean values. There were no invalid values.

The cleaned data is saved as:

`data_pipeline/output/books_clean.csv`

## GBP to INR Conversion

The project uses the fixed conversion rate specified in the assignment:

`1 GBP = 105.50 INR`

The INR price is calculated using the GBP price and the fixed conversion rate.

The result is rounded to two decimal places because the value represents a currency amount.

For example:

`51.77 GBP = 5461.74 INR`

The final cleaned dataset contains 100 rows and 7 columns.

## SQLite Database

The cleaned data is stored in:

`data_pipeline/output/books.db`

Two tables were created: `categories` and `books`.

The `categories` table contains:

* category_id
* category_name

The `books` table contains:

* book_id
* title
* price_gbp
* price_inr
* rating
* in_stock
* category_id

`category_id` in the `books` table is a foreign key referring to `category_id` in the `categories` table.

The database contains 29 categories and 100 books.

A separate verification script was used to check the number of records and to test the relationship between the two tables.

## SQL Queries

Five SQL queries were created to demonstrate the required SQL operations.

The first query uses `SELECT` and `WHERE` to find books with a rating of 4 or higher.

The second query uses `ORDER BY` and `LIMIT` to find the five most expensive books.

The third query uses `DISTINCT` to find the different rating values in the dataset.

The fourth query uses `BETWEEN` to find books with prices between 20 and 30 GBP.

The fifth query uses a `JOIN` between the `books` and `categories` tables.

The SQL queries and their outputs are saved in:

`data_pipeline/output/sql_query_results.txt`

## Pandas and SQL Comparison

Two SQL queries were read into pandas DataFrames using `pd.read_sql()`.

The SQL JOIN was also reproduced using `pd.merge()`.

The two results were sorted in the same way and compared using `DataFrame.equals()`.

The comparison returned:

`Do SQL JOIN and pandas merge match?: True`

This shows that the pandas merge produced the same result as the SQL JOIN for the rows that were compared.

## Running the Module

From the project root, the scripts can be run in this order:

```text
python data_pipeline\scrape_books.py
python data_pipeline\clean_books.py
python data_pipeline\create_database.py
python data_pipeline\verify_database.py
python data_pipeline\sql_queries.py
python data_pipeline\compare_sql_pandas.py
```

## Output Files

The main output files are:

`books_raw.csv`

`books_clean.csv`

`books.db`

`sql_query_results.txt`
