import seaborn as sns
import pandas as pd
from pathlib import Path


def main():

    # Load the Titanic dataset
    df = sns.load_dataset("titanic")

    print("Dataset loaded successfully.")

    # Basic dataset information
    print()
    print("DATASET INFO")
    print()
    print(df.info())

    print()
    print("DESCRIPTIVE STATISTICS")
    print()
    print(df.describe())

    print()
    print("DATASET SHAPE")
    print(df.shape)

    # Missing percentage for columns with missing values
    missing_percentage = (
        df.isnull().mean() * 100
    )

    print()
    print("MISSING VALUES (%)")
    print(
        missing_percentage[
            missing_percentage > 0
        ]
    )

    # Save the raw loaded dataset immediately
    output_file = Path(
        "analytics/titanic.csv"
    )

    df.to_csv(
        output_file,
        index=False
    )

    print()
    print("Raw Titanic dataset saved to:")
    print(output_file)


if __name__ == "__main__":
    main()