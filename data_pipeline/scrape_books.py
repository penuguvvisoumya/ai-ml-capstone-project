import pandas as pd
from pathlib import Path
import requests
from bs4 import BeautifulSoup
import time


BASE_URL = "https://books.toscrape.com/"
TOTAL_PAGES = 5


def scrape_page(url):
    """Scrape all books from one page."""

    response = requests.get(url, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "html.parser")

    books = []

    for book in soup.select("article.product_pod"):

        # Get book URL
        book_link = book.select_one("h3 a")["href"]
        book_url = requests.compat.urljoin(url, book_link)

        # Open book page to get category
        book_response = requests.get(book_url, timeout=10)
        book_response.raise_for_status()

        book_soup = BeautifulSoup(
            book_response.content,
            "html.parser"
        )

        breadcrumb = book_soup.select("ul.breadcrumb li")
        category = breadcrumb[2].get_text(strip=True)

        # Title
        title = book.select_one("h3 a")["title"]

        # Price
        price_text = book.select_one(
            "p.price_color"
        ).get_text(strip=True)

        price_gbp = float(
            price_text.replace("£", "").replace("Â", "")
        )

        # Rating
        rating_text = book.select_one(
            "p.star-rating"
        )["class"][1]

        rating_map = {
            "One": 1,
            "Two": 2,
            "Three": 3,
            "Four": 4,
            "Five": 5
        }

        rating = rating_map.get(rating_text)

        # Availability
        availability = book.select_one(
            "p.instock.availability"
        ).get_text(" ", strip=True)

        # Convert availability to Boolean
        in_stock = "In stock" in availability

        books.append({
            "title": title,
            "price_gbp": price_gbp,
            "rating": rating,
            "availability": availability,
            "in_stock": in_stock,
            "category": category
        })

    return books


def main():

    # This is the container that will hold all books
    all_books = []

    # Scrape 5 pages
    for page_number in range(1, TOTAL_PAGES + 1):

        if page_number == 1:
            url = BASE_URL
        else:
            url = (
                f"{BASE_URL}catalogue/"
                f"page-{page_number}.html"
            )

        print(f"Scraping page {page_number}...")

        page_books = scrape_page(url)

        # Add this page's books to all_books
        all_books.extend(page_books)

        print(
            f"Books found on page {page_number}: "
            f"{len(page_books)}"
        )

        print(
            f"Total books collected: "
            f"{len(all_books)}"
        )

        # Small delay between pages
        if page_number < TOTAL_PAGES:
            time.sleep(1)

    # -----------------------------
    # Scraping completed
    # -----------------------------

    print()
    print("=" * 50)
    print(f"TOTAL BOOKS SCRAPED: {len(all_books)}")
    print("=" * 50)

    # Convert list of dictionaries to DataFrame
    df = pd.DataFrame(all_books)

    # Create output folder
    output_dir = Path("data_pipeline/output")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save CSV
    output_file = output_dir / "books_raw.csv"

    df.to_csv(
        output_file,
        index=False,
        encoding="utf-8"
    )

    print()
    print("DataFrame shape:", df.shape)
    print("Saved to:", output_file)

    print()
    print("First 5 books:")
    print(df.head())


if __name__ == "__main__":
    main()