import pandas as pd
from pathlib import Path


def main():
    input_file = Path("analytics/titanic.csv")
    output_file = Path("analytics/titanic_clean.csv")

    # Read the raw Titanic dataset
    df = pd.read_csv(input_file)

    print("RAW DATA")
    print("Shape:", df.shape)
    print()
    print("Missing values before cleaning:")
    print(df.isnull().sum())

    # 1. Drop rows where embarked or embark_town is missing
    df = df.dropna(subset=["embarked", "embark_town"])

    # 2. Fill missing age values with the median age
    age_median = df["age"].median()
    df["age"] = df["age"].fillna(age_median)

    # 3. Drop deck because 77.22% of its values are missing
    df = df.drop(columns=["deck"])

    print()
    print("CLEANING DECISIONS")
    print("embarked: dropped rows with missing values")
    print("embark_town: dropped rows with missing values")
    print("age: missing values filled with median =", age_median)
    print("deck: column dropped because of very high missing percentage")

    print()
    print("CLEANED DATA")
    print("Shape:", df.shape)
    print()
    print("Missing values after cleaning:")
    print(df.isnull().sum())

    # Save cleaned dataset
    df.to_csv(output_file, index=False)

    print()
    print("Cleaned dataset saved to:")
    print(output_file)


if __name__ == "__main__":
    main()