import pandas as pd
from pathlib import Path


GBP_TO_INR = 105.50


def main():

    input_file = Path("data_pipeline/output/books_raw.csv")

    df = pd.read_csv(input_file)

    print("Raw data shape:", df.shape)

    print()
    print("Raw data types:")
    print(df.dtypes)

    print()
    print("Missing values:")
    print(df.isnull().sum())

    # Convert numeric columns safely
    df["price_gbp"] = pd.to_numeric(
        df["price_gbp"],
        errors="coerce"
    )

    df["rating"] = pd.to_numeric(
        df["rating"],
        errors="coerce"
    )

    print()
    print("Missing values after numeric conversion:")
    print(df[["price_gbp", "rating"]].isnull().sum())

    # Handle numeric parsing failures using median imputation
    for column in ["price_gbp", "rating"]:

        missing_count = df[column].isnull().sum()

        if missing_count > 0:

            median_value = df[column].median()

            df[column] = df[column].fillna(median_value)

            print(
                f"{column}: {missing_count} missing value(s) "
                f"imputed with median {median_value}"
            )

        else:

            print(
                f"{column}: no missing values, "
                f"no imputation required"
            )

    # Validate rating values
    invalid_ratings = df[
        ~df["rating"].isin([1, 2, 3, 4, 5])
    ]

    print()
    print("Invalid rating rows:", len(invalid_ratings))

    # Validate in_stock values
    invalid_in_stock = df[
        ~df["in_stock"].isin([True, False])
    ]

    print()
    print("Invalid in_stock rows:", len(invalid_in_stock))

    # Convert GBP price to INR using the fixed project rate
    df["price_inr"] = (
        df["price_gbp"] * GBP_TO_INR
    ).round(2)

    print()
    print("GBP to INR conversion rate:", GBP_TO_INR)

    print()
    print("Sample price conversion:")
    print(
        df[["price_gbp", "price_inr"]].head()
    )

    # Save final cleaned data
    output_file = Path(
        "data_pipeline/output/books_clean.csv"
    )

    df.to_csv(
        output_file,
        index=False,
        encoding="utf-8"
    )

    print()
    print("Cleaned DataFrame shape:", df.shape)
    print("Cleaned data saved to:", output_file)


if __name__ == "__main__":
    main()